"""Render two separate documentary storytelling prototypes using approved local audio.

No new TTS. No legacy timestamps. Never concatenate non-adjacent story excerpts.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from pipeline.output_versions import new_version, is_version_name
from pipeline.render_retention import family_lock,prune_versions
from pipeline.preview_paths import prototype_previews
import subprocess
import threading
import wave
import numpy as np

from pipeline.project import ROOT,project_dir,read_yaml, edition_dir
from pipeline.validate_documentary import validate
from pipeline.audition_documentary import PAUSE_POLICY,CONCEPT_ENDINGS,groups_for,file_hash
from pipeline.documentary_timing import PROTOTYPES,schedule_for,encode_schedule
from pipeline.preview_compact import render_one,mux
from pipeline.render import output_lock,positive_int
from pipeline.render_batch import execute_jobs
from pipeline.render_profiles import load_profile,add_profile_arguments
from pipeline.math_data import prepare
from pipeline.motion_review import contact_sheet
from pipeline.audition_music import LIBRARY,CACHE,write_pcm
from pipeline.compact_music_bed import build_bed
from shared.narration.cache import SAMPLE_RATE,fingerprint,frame_count,write_json
from shared.narration.pacing import mix_music
from shared.narration.music import load_music_settings


def approved_audition(root,*,allow_unsampled_revision=False):
    validate(root)
    edition=edition_dir(root,"documentary")
    beats={b["id"]:b for p in sorted((edition/"chapters").glob("ch*.json"))
           for b in json.loads(p.read_text())["beats"]}
    parent=root/"audio/documentary_auditions"
    locator=json.loads((parent/"latest.json").read_text())
    folder=parent/locator["folder"]
    if folder.parent!=parent or not is_version_name(folder.name):
        raise ValueError("Unsafe audition locator")
    report_path=folder/"report.json"
    if file_hash(report_path)!=locator["report_sha256"]:
        raise ValueError("Audition report checksum mismatch")
    report=json.loads(report_path.read_text())
    ident=report["identity"]
    config=read_yaml(ROOT/"config/pacing.yaml")
    if (ident["edition"]!="documentary" or ident["scope"]!="listening_audition_only"
        or (not allow_unsampled_revision and (ident["script_sha256"]!=file_hash(edition/"script.md") or ident["chapter_hash"]!=fingerprint(beats)))
        or ident["pause_policy"]!=PAUSE_POLICY or ident["concept_endings_hash"]!=fingerprint(CONCEPT_ENDINGS)
        or ident["voice"] not in config["allowed_voices"] or any(ident[k]!=config[k] for k in ("rate","pitch","volume"))):
        raise ValueError("Stale audition; generate and approve the current pacing revision first")
    samples={r["id"]:r for r in report["samples"]}
    for spec in (*PROTOTYPES.values(),{"sample":"02_basel_to_zeta","beats":("d07",)}):
        sample=samples[spec["sample"]]
        expected,targets=groups_for([beats[i] for i in spec["beats"]])
        actual=sample["planned"]["groups"]
        if len(actual)!=len(expected) or any(
            g["text"]!=e["text"] or g["beat_id"]!=e["beat_id"] or
            g["pause_kind"]!=e["pause_kind"] or g["target_gap_after_seconds"]!=t
            for g,e,t in zip(actual,expected,targets)):
            raise ValueError("Stale thought-group metadata")
        audio=folder/sample["planned_file"]
        if audio.parent!=folder or file_hash(audio)!=sample["planned_sha256"] or frame_count(audio)!=sample["planned"]["frames"]:
            raise ValueError("Audition PCM checksum/length mismatch")
    return folder,ident,beats,samples


def padded_voice(source,target,schedule):
    with wave.open(str(source),"rb") as src:
        pcm=src.readframes(src.getnframes())
        params=src.getparams()
    total=schedule.frames*SAMPLE_RATE//schedule.fps
    pad=total-len(pcm)//2
    if pad<0:
        raise ValueError("Audio exceeds rendered frame grid")
    with wave.open(str(target),"wb") as out:
        out.setparams(params)
        out.writeframes(pcm+b"\0\0"*pad)
    if frame_count(target)!=total:
        raise ValueError("Voice/frame mismatch")
    return np.frombuffer(pcm+b"\0\0"*pad,dtype="<i2").astype(float)/32768.


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--samples",nargs="+",choices=tuple(PROTOTYPES),default=list(PROTOTYPES))
    parser.add_argument("--workers",type=int)
    parser.add_argument("--voice-only",action="store_true",help="Skip music mix")
    add_profile_arguments(parser)
    args=parser.parse_args()
    if len(set(args.samples))!=len(args.samples):
        raise ValueError("Duplicate review samples")
    root=project_dir(args.video_id)
    profile=load_profile(True,args.resolution,args.fps)
    if profile.renderer!="cairo" or profile.fps not in (30,60):
        raise ValueError("Cairo at 30/60fps required")
    settings=read_yaml(ROOT/"config/rendering.yaml")
    workers=positive_int(args.workers if args.workers is not None else settings["workers"],"workers")
    threads=positive_int(settings["threads_per_worker"],"threads_per_worker")
    bundle,identity,beats,samples=approved_audition(root)
    print("Approved audition identity and WAV checksums verified.",flush=True)
    _,math_manifest,_=prepare(root)
    parent=prototype_previews(root,"documentary")
    parent.mkdir(parents=True,exist_ok=True)
    with family_lock(parent):
        out=new_version(parent)
        plans={};holds={}
        for name in args.samples:
            plans[name],holds[name]=schedule_for(name,beats,samples[PROTOTYPES[name]["sample"]],profile.fps)
            print(f"{name}: {plans[name].frames/profile.fps:.3f}s, {len(plans[name].events)} measured events",flush=True)
        plan_path=out/"documentary_plan.json"
        write_json(plan_path,{"edition":"documentary","identity":identity,
                              "schedules":{k:encode_schedule(v) for k,v in plans.items()},"holds":holds})
        cancel=threading.Event()
        def job(name):
            source={"file":"scenes/documentary/prototypes.py","class":PROTOTYPES[name]["class"]}
            return render_one(root,source,name,profile,out/name,plan_path,plans[name],threads,cancel,
                              plan_env="MATH_VIDEO_DOCUMENTARY_PLAN")
        print(f"Review folder: {out}",flush=True)
        results=execute_jobs(args.samples,workers,job,cancel_event=cancel,fail_fast=True)
        write_json(out/"render_results.json",results)
        if not all(r["ok"] for r in results):
            raise ValueError(f"Documentary prototype render failed; see {out/'render_results.json'}")
        lib=json.loads(LIBRARY.read_text())
        tracks=[next(t for t in lib["tracks"] if t["id"]==tid) for tid in ("cylinder_01","cylinder_02","cylinder_05")]
        playlist=["#EXTM3U"]
        reviews=[]
        for r in results:
            name=r["scene"]
            folder=out/name
            sample=samples[PROTOTYPES[name]["sample"]]
            schedule=plans[name]
            voice=padded_voice(bundle/sample["planned_file"],folder/"Narration.wav",schedule)
            clip=Path(r["video"])
            mux(clip,folder/"Narration.wav",folder/"Narration_Only.mp4")
            video=folder/"Narration_Only.mp4"
            music_info=None
            if not args.voice_only:
                CACHE.mkdir(parents=True,exist_ok=True)
                with output_lock(CACHE):
                    music,placements=build_bed(tracks,len(voice),4.0)
                mixed,mix=mix_music(voice,music,sample["planned"]["groups"],load_music_settings())
                write_pcm(folder/"Narration_and_Music.wav",mixed)
                mux(clip,folder/"Narration_and_Music.wav",folder/"Narration_and_Music.mp4")
                video=folder/"Narration_and_Music.mp4"
                music_info={"placements":placements,"mix":mix,"license":lib["license"],
                            "license_url":lib["license_url"],"artist":lib["artist"],
                            "changes":"Excerpt, fades, volume adjustments, crossfades if used"}
            for check in r["layout"]["checks"]:
                frame=min(schedule.frames-1,check["frame"])
                subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",f"{frame/profile.fps:.9f}",
                                "-i",str(clip),"-frames:v","1",str(folder/f"layout_{check['name']}.png")],check=True)
            motion=[contact_sheet(clip,folder,name,w,profile,schedule.frames) for w in r["layout"]["motion_checks"]]
            playlist.append(str(video.relative_to(out)))
            reviews.append({"sample":name,"seconds":schedule.frames/profile.fps,"frames":schedule.frames,
                            "source_audio_samples":sample["planned"]["frames"],"output_audio_samples":len(voice),
                            "video":str(video.relative_to(out)),"video_sha256":file_hash(video),
                            "music":music_info,"motion_reviews":motion,"holds":holds[name]})
            print(f"{name} audiovisual candidate: {video}",flush=True)
        (out/"review.m3u").write_text("\n".join(playlist)+"\n",encoding="utf-8")
        write_json(out/"report.json",{"edition":"documentary","status":"prototype_review","identity":identity,
                   "math_key":math_manifest["key"],"profile":profile.tag,"reviews":reviews,
                   "limitations":"Independent excerpts, not a continuous film. Word timings are estimates; actual layout and motion review required. New score placement and full script remain unapproved. No TTS generated."})
        write_json(parent/"latest.json",{"folder":out.name,"report_sha256":file_hash(out/"report.json")})
        prune_versions(parent,"documentary")
        print(f"Documentary prototype playlist: {out/'review.m3u'}")
        print("Review full-speed playback and decoded frames. No full narration or production render generated.")



if __name__=="__main__":
    main()
