"""First connected documentary chapter, preserving the approved opening audio."""
import argparse
import asyncio
import json
from pathlib import Path
from pipeline.output_versions import new_version, is_version_name
from pipeline.render_retention import family_lock,prune_versions
from pipeline.preview_paths import chapter_previews
from pipeline.chapter_output_layout import (create_folders,scene_folder,timed_narration,
    audio_folder,report_folder,boundary_folder,chapter_report)
import threading
import subprocess
import numpy as np

from pipeline.project import project_dir
from pipeline.documentary_chapter_two import chapter_config,scene_file
from pipeline.documentary_chapter_four import render_schedules
from pipeline.documentary_timing import schedule_for,encode_schedule
from pipeline.documentary_revision import revise_sample,REVISION
from pipeline.generate_documentary_chapter import generate,latest,validate_bundle
from pipeline.preview_documentary import padded_voice
from pipeline.audition_documentary import file_hash
from pipeline.preview_compact import render_one,boundary,concat_clips,mux
from pipeline.render_profiles import load_profile,add_profile_arguments
from pipeline.render_batch import execute_jobs,render_worker_settings
from pipeline.render import output_lock
from pipeline.render_storage import require_space,assembly_extra
from pipeline.math_data import prepare
from pipeline.motion_review import contact_sheet
from pipeline.audition_music import LIBRARY,CACHE,write_pcm
from pipeline.compact_music_bed import build_bed
from shared.narration.cache import SAMPLE_RATE,write_json,assemble
from shared.narration.pacing import mix_music
from shared.narration.music import load_music_settings


def recover_latest(root,chapter,version):
    """Publish an existing completed candidate after a failed locator write."""
    if not is_version_name(version,legacy_prefix=""):
        raise ValueError("Select an explicit numbered version, e.g. V7")
    parent=chapter_previews(root,chapter)
    with family_lock(parent):
        out=parent/version
        if out.is_symlink() or not out.is_dir():
            raise ValueError("Missing or unsafe preview version")
        path=chapter_report(out)
        if not path.is_file() or not path.resolve().is_relative_to(out.resolve()):
            raise ValueError("No completed chapter report; cannot recover without further rendering")
        report=json.loads(path.read_text())
        if (report["edition"]!="documentary" or report["chapter"]!=f"ch{chapter:02d}"
                or report["status"]!="rendered_candidate" or not report["scenes"]
                or not all(r["ok"] for r in report["scenes"])):
            raise ValueError("Not a completed, validated chapter candidate")
        review=out/report["review_video"]
        if (review.parent!=out or review.is_symlink() or not review.is_file()
                or file_hash(review)!=report["review_sha256"]):
            raise ValueError("Review video missing or checksum mismatch")
        # Do not silently roll latest back to an older version.
        pointer=parent/"latest.json"
        if pointer.exists():
            previous=json.loads(pointer.read_text()).get("folder","")
            if is_version_name(previous,legacy_prefix="") and int(previous[1:])>int(version[1:]):
                raise ValueError("A newer preview is already published")
        with output_lock(parent):
            write_json(pointer,{"folder":out.name,"report_file":str(path.relative_to(out)),
                                "report_sha256":file_hash(path)})
        prune_versions(parent,"chapter")
        print(f"Recovered Chapter {chapter} {version}: {review}")
        return review



def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--chapter",type=int,choices=(1,2,3,4),default=1)
    parser.add_argument("--workers",type=int,help="Override concurrent Manim processes (default: config/rendering.yaml)")
    parser.add_argument("--audio-only",action="store_true",help="Prepare and validate Chapter 1 narration only")
    parser.add_argument("--reuse-audio",action="store_true",help="Use existing validated Chapter 1 audio without synthesis")
    parser.add_argument("--voice-only",action="store_true",help="Skip music placement")
    parser.add_argument("--recover-latest",metavar="VERSION",help="Validate an existing completed preview and restore latest.json without rendering")
    add_profile_arguments(parser)
    args=parser.parse_args()
    root=project_dir(args.video_id)
    chapter=args.chapter
    if args.recover_latest:
        recover_latest(root,chapter,args.recover_latest)
        return
    require_space(root/"audio",stage="chapter narration")
    if not args.audio_only:
        require_space(chapter_previews(root,chapter),stage="chapter preview")
    SCENES,CHAPTER_CUES,_,_=chapter_config(chapter)
    bundle=latest(root,chapter=chapter) if args.reuse_audio else asyncio.run(generate(root,chapter=chapter))
    audio,beats=validate_bundle(root,bundle,chapter=chapter)
    if args.audio_only:
        print(f"Chapter {chapter} voice playlist: {bundle/('Narration_Playlist.m3u' if (bundle/'Narration_Playlist.m3u').is_file() else 'review.m3u')}")
        return
    profile=load_profile(True,args.resolution,args.fps)
    if profile.renderer!="cairo" or profile.fps not in (30,60):
        raise ValueError("Documentary chapter requires Cairo at 30/60fps")
    workers,threads=render_worker_settings(args.workers)
    _,math_manifest,_=prepare(root)
    parent=chapter_previews(root,chapter)
    parent.mkdir(parents=True,exist_ok=True)
    with family_lock(parent):
        out=new_version(parent)
        create_folders(out)
        source_specs=SCENES
        source_dirs={name:scene_folder(out,name,spec["class"]) for name,spec in source_specs.items()}
        for folder in source_dirs.values():
            folder.mkdir(parents=True,exist_ok=True)
        timed_files={name:timed_narration(out,name,spec['class']) for name,spec in SCENES.items()}
        audio_dir=audio_folder(out)
        reports=report_folder(out)
        plans={};holds={};revised={}
        for name,spec in SCENES.items():
            source=audio["samples"][name]
            revised[name]=revise_sample(name,source,bundle/source["file"],timed_files[name],chapter=chapter)
            plans[name],holds[name]=schedule_for(name,beats,revised[name],profile.fps,
                                                specification=spec,extra_cues=CHAPTER_CUES)
            print(f"{name}: {plans[name].frames/profile.fps:.3f}s | {len(plans[name].events)} measured events",flush=True)
        source_plans=plans
        SCENES,plans=render_schedules(chapter,source_specs,source_plans)
        scene_dirs={name:scene_folder(out,name,spec["class"]) for name,spec in SCENES.items()}
        plan_path=reports/"Timing_Plan.json"
        write_json(plan_path,{"edition":"documentary","chapter":f"ch{chapter:02d}","visual_revision":REVISION,"identity":audio["audition_identity"],
                              "source_schedules":{k:encode_schedule(v) for k,v in source_plans.items()},
                              "schedules":{k:encode_schedule(v) for k,v in plans.items()},"holds":holds})
        cancel=threading.Event()
        def job(name):
            filename=scene_file(chapter,name)
            source={"file":f"scenes/documentary/{filename}","class":SCENES[name]["class"]}
            return render_one(root,source,name,profile,scene_dirs[name],plan_path,plans[name],threads,cancel,
                              plan_env="MATH_VIDEO_DOCUMENTARY_PLAN")
        print(f"Chapter review folder: {out}",flush=True)
        print(f"{len(SCENES)} render jobs | up to {min(workers,len(SCENES))} parallel Manim processes | {threads} numerical thread(s) per worker",flush=True)
        priority=sorted(SCENES,key=lambda name:-plans[name].frames) if chapter==4 else list(SCENES)
        completed=execute_jobs(priority,workers,job,cancel_event=cancel,fail_fast=True)
        by_name={r["scene"]:r for r in completed}
        results=[by_name[name] for name in SCENES]
        write_json(reports/"Render_Results.json",results)
        if not all(r["ok"] for r in results):
            raise ValueError(f"Chapter render failed; see {reports/'Render_Results.json'}; reuse audio on retry")
        clips=[Path(r["video"]) for r in results]
        total=sum(p.frames for p in plans.values())
        require_space(out,extra=assembly_extra(clips,total*SAMPLE_RATE//profile.fps,music=not args.voice_only),
                      stage="connected preview assembly")
        boundaries={}
        for i,(a,b) in enumerate(zip(SCENES,list(SCENES)[1:])):
            pair=boundary_folder(out,a,b);pair.mkdir()
            boundaries[f"{a}_{b}"]=boundary(clips[i],clips[i+1],scene_dirs[a],scene_dirs[b],profile,pair,require_raw=True)
        silent=concat_clips(clips,out,profile,total,listing=reports/"Clip_Sequence.txt")
        voices=[];groups=[];cursor=0
        for name,spec in source_specs.items():
            sample=revised[name]
            voice=padded_voice(timed_files[name],source_dirs[name]/"Narration.wav",source_plans[name])
            voices.append(voice)
            for g in sample["planned"]["groups"]:
                groups.append({"words":[dict(w,start=w["start"]+cursor/SAMPLE_RATE) for w in g["words"]]})
            cursor+=len(voice)
        voice=np.concatenate(voices)
        if len(voice)*profile.fps!=total*SAMPLE_RATE:
            raise ValueError("Chapter PCM/frame mismatch")
        # Copy original padded PCM chunks, not a rescaled float conversion.
        if assemble([(source_dirs[name]/"Narration.wav",0) for name in source_specs],audio_dir/"Narration.wav")!=len(voice):
            raise ValueError("Raw voice assembly mismatch")
        mux(silent,audio_dir/"Narration.wav",out/"Narration_Only.mp4")
        music_info=None
        review=out/"Narration_Only.mp4"
        if not args.voice_only:
            from pipeline.documentary_music import mix_chapter_score
            review,music_info=mix_chapter_score(chapter,voice,groups,len(voices[0]),silent,audio_dir,out)
        require_space(out,stage="decoded-frame QA and final report")
        motion=[]
        for r in results:
            name=r["scene"]
            folder=scene_dirs[name]
            for check in r["layout"]["checks"]:
                frame=min(plans[name].frames-1,check["frame"])
                subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",f"{frame/profile.fps:.9f}",
                                "-i",r["video"],"-frames:v","1",str(folder/f"layout_{check['name']}.png")],check=True)
            motion.extend(dict(scene=name,**contact_sheet(r["video"],folder,name,w,profile,plans[name].frames))
                          for w in r["layout"]["motion_checks"])
        added=(total-(plans["opening"].frames if chapter==1 else 0))/profile.fps
        report={"edition":"documentary","chapter":f"ch{chapter:02d}","status":"rendered_candidate",
                "audition_identity":audio["audition_identity"],"source_audio_folder":bundle.name,
                "source_audio_report_sha256":file_hash(bundle/"report.json"),"math_key":math_manifest["key"],
                "profile":profile.tag,"frames":total,"audio_samples":len(voice),
                "seconds":total/profile.fps,"additional_seconds":added,
                "visual_revision":REVISION,"audio_edits":{k:r["visual_revision"] for k,r in revised.items()},
                "boundaries":boundaries,"holds":holds,"scenes":results,"motion_reviews":motion,
                "music":music_info,"review_video":review.name,"review_sha256":file_hash(review),
                "limitations":f"Chapter {chapter} only. Source speech PCM unchanged; extra chapter-card and observation silence inserted; new score placement and later scenes require full-speed review. Provider timestamps are estimates. No publication or full documentary approval."}
        report_path=reports/"Chapter_Report.json"
        write_json(report_path,report)
        try:
            write_json(parent/"latest.json",{"folder":out.name,"report_file":str(report_path.relative_to(out)),
                                              "report_sha256":file_hash(report_path)})
        except OSError as exc:
            if exc.errno==28:
                raise OSError(28,f"Completed video and report retained at {out}. Free disk space, then run "
                                 f"python -m pipeline.preview_documentary_chapter {args.video_id} "
                                 f"--chapter {chapter} --recover-latest {out.name}") from exc
            raise
        prune_versions(parent,"chapter")
        print(f"Chapter {chapter} PASS: {total} frames, {len(voice)} PCM samples, {total/profile.fps:.3f}s; additional {added:.3f}s")
        print(f"Watch: {review}")
        print(f"Report: {report_path}")
        print(report["limitations"])



if __name__=="__main__":
    main()
