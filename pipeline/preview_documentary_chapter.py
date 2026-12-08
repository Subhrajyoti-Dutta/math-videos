"""First connected documentary chapter, preserving the approved opening audio."""
import argparse
import asyncio
import json
from pathlib import Path
from pipeline.output_versions import new_version, is_version_name
from pipeline.preview_paths import chapter_previews
from pipeline.chapter_output_layout import (create_folders,scene_folder,timed_narration,
    audio_folder,report_folder,boundary_folder)
import threading
import subprocess
import numpy as np

from pipeline.project import ROOT,project_dir,read_yaml
from pipeline.documentary_chapter_two import chapter_config,scene_file
from pipeline.documentary_timing import schedule_for,encode_schedule
from pipeline.documentary_revision import revise_sample,REVISION
from pipeline.generate_documentary_chapter import generate,latest,validate_bundle
from pipeline.preview_documentary import padded_voice
from pipeline.audition_documentary import file_hash
from pipeline.preview_compact import render_one,boundary,concat_clips,mux
from pipeline.render_profiles import load_profile,add_profile_arguments
from pipeline.render_batch import execute_jobs
from pipeline.render import output_lock,positive_int
from pipeline.math_data import prepare
from pipeline.motion_review import contact_sheet
from pipeline.audition_music import LIBRARY,CACHE,write_pcm
from pipeline.compact_music_bed import build_bed
from shared.narration.cache import SAMPLE_RATE,write_json,assemble
from shared.narration.pacing import mix_music
from shared.narration.music import load_music_settings


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--chapter",type=int,choices=(1,2,3,4),default=1)
    parser.add_argument("--workers",type=int)
    parser.add_argument("--audio-only",action="store_true",help="Prepare and validate Chapter 1 narration only")
    parser.add_argument("--reuse-audio",action="store_true",help="Use existing validated Chapter 1 audio without synthesis")
    parser.add_argument("--voice-only",action="store_true",help="Skip music placement")
    add_profile_arguments(parser)
    args=parser.parse_args()
    root=project_dir(args.video_id)
    chapter=args.chapter
    SCENES,CHAPTER_CUES,_,_=chapter_config(chapter)
    bundle=latest(root,chapter=chapter) if args.reuse_audio else asyncio.run(generate(root,chapter=chapter))
    audio,beats=validate_bundle(root,bundle,chapter=chapter)
    if args.audio_only:
        print(f"Chapter {chapter} voice playlist: {bundle/('Narration_Playlist.m3u' if (bundle/'Narration_Playlist.m3u').is_file() else 'review.m3u')}")
        return
    profile=load_profile(True,args.resolution,args.fps)
    if profile.renderer!="cairo" or profile.fps not in (30,60):
        raise ValueError("Documentary chapter requires Cairo at 30/60fps")
    rendering=read_yaml(ROOT/"config/rendering.yaml")
    workers=positive_int(args.workers if args.workers is not None else rendering["workers"],"workers")
    threads=positive_int(rendering["threads_per_worker"],"threads_per_worker")
    _,math_manifest,_=prepare(root)
    parent=chapter_previews(root,chapter)
    parent.mkdir(parents=True,exist_ok=True)
    out=new_version(parent)
    create_folders(out)
    scene_dirs={name:scene_folder(out,name,spec['class']) for name,spec in SCENES.items()}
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
    plan_path=reports/"Timing_Plan.json"
    write_json(plan_path,{"edition":"documentary","chapter":f"ch{chapter:02d}","visual_revision":REVISION,"identity":audio["audition_identity"],
                          "schedules":{k:encode_schedule(v) for k,v in plans.items()},"holds":holds})
    cancel=threading.Event()
    def job(name):
        filename=scene_file(chapter,name)
        source={"file":f"scenes/documentary/{filename}","class":SCENES[name]["class"]}
        return render_one(root,source,name,profile,scene_dirs[name],plan_path,plans[name],threads,cancel,
                          plan_env="MATH_VIDEO_DOCUMENTARY_PLAN")
    print(f"Chapter review folder: {out}",flush=True)
    results=execute_jobs(list(SCENES),workers,job,cancel_event=cancel,fail_fast=True)
    write_json(reports/"Render_Results.json",results)
    if not all(r["ok"] for r in results):
        raise ValueError(f"Chapter render failed; see {reports/'Render_Results.json'}; reuse audio on retry")
    clips=[Path(r["video"]) for r in results]
    boundaries={}
    for i,(a,b) in enumerate(zip(SCENES,list(SCENES)[1:])):
        pair=boundary_folder(out,a,b);pair.mkdir()
        boundaries[f"{a}_{b}"]=boundary(clips[i],clips[i+1],scene_dirs[a],scene_dirs[b],profile,pair,require_raw=True)
    total=sum(p.frames for p in plans.values())
    silent=concat_clips(clips,out,profile,total,listing=reports/"Clip_Sequence.txt")
    voices=[];groups=[];cursor=0
    for name,spec in SCENES.items():
        sample=revised[name]
        voice=padded_voice(timed_files[name],scene_dirs[name]/"Narration.wav",plans[name])
        voices.append(voice)
        for g in sample["planned"]["groups"]:
            groups.append({"words":[dict(w,start=w["start"]+cursor/SAMPLE_RATE) for w in g["words"]]})
        cursor+=len(voice)
    voice=np.concatenate(voices)
    if len(voice)*profile.fps!=total*SAMPLE_RATE:
        raise ValueError("Chapter PCM/frame mismatch")
    # Copy original padded PCM chunks, not a rescaled float conversion.
    if assemble([(scene_dirs[name]/"Narration.wav",0) for name in SCENES],audio_dir/"Narration.wav")!=len(voice):
        raise ValueError("Raw voice assembly mismatch")
    mux(silent,audio_dir/"Narration.wav",out/"Narration_Only.mp4")
    music_info=None
    review=out/"Narration_Only.mp4"
    if not args.voice_only:
        lib=json.loads(LIBRARY.read_text())
        order=("cylinder_01","cylinder_02","cylinder_05","cylinder_09","cylinder_03") if chapter==1 else ("cylinder_05","cylinder_09","cylinder_03","cylinder_01","cylinder_02")
        tracks=[next(t for t in lib["tracks"] if t["id"]==tid) for tid in order]
        CACHE.mkdir(parents=True,exist_ok=True)
        with output_lock(CACHE):
            music,placements=build_bed(tracks,len(voice),4.0)
        mixed,mix=mix_music(voice,music,groups,load_music_settings(),reference_samples=len(voices[0]))
        write_pcm(audio_dir/"Narration_and_Music.wav",mixed)
        mux(silent,audio_dir/"Narration_and_Music.wav",out/"Narration_and_Music.mp4")
        review=out/"Narration_and_Music.mp4"
        music_info={"placements":placements,"mix":mix,"artist":lib["artist"],
                    "artist_source":lib["artist_source"],"license":lib["license"],
                    "license_url":lib["license_url"],"changes":"Edited excerpts, fades, crossfades and gain"}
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
    write_json(parent/"latest.json",{"folder":out.name,"report_file":str(report_path.relative_to(out)),
                                      "report_sha256":file_hash(report_path)})
    print(f"Chapter {chapter} PASS: {total} frames, {len(voice)} PCM samples, {total/profile.fps:.3f}s; additional {added:.3f}s")
    print(f"Watch: {review}")
    print(f"Report: {report_path}")
    print(report["limitations"])


if __name__=="__main__":
    main()
