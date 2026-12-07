"""Offline Chapter 1 geometry and timing smoke render.

Synthetic words are for exercising the real scene code only. Never promote
them to narration, production timings or approved video. No TTS or music.
"""
import argparse
import json
import math
from pathlib import Path
import tempfile
import threading
import subprocess

from pipeline.project import project_dir
from pipeline.documentary_chapter import SCENES,CHAPTER_CUES,CHAPTER_CONCEPT_ENDINGS
from pipeline.audition_documentary import groups_for
from pipeline.documentary_timing import schedule_for,encode_schedule
from pipeline.documentary_revision import revise_sample,REVISION
from pipeline.preview_compact import render_one,boundary
from pipeline.render_batch import execute_jobs
from pipeline.render_profiles import load_profile,locate_video
from pipeline.math_data import prepare
from pipeline.motion_review import contact_sheet
from shared.narration.cache import SAMPLE_RATE,write_json
from pipeline.validate_documentary import validate


def synthetic_samples(beats,spec):
    bid=spec["beats"][0]
    groups,targets=groups_for([beats[bid]],**({"concept_endings":CHAPTER_CONCEPT_ENDINGS} if bid!="d01" else {}))
    actual=[];cursor=0
    for g,target in zip(groups,targets):
        words=[{"word":w,"start":cursor+.14+j*.36,"duration":.26}
               for j,w in enumerate(g["text"].split())]
        last=words[-1]["start"]+.26
        duration=last-cursor+.12
        actual.append({**g,"start":cursor,"duration":duration,"words":words})
        cursor=last+target-.14
    frames=math.ceil((cursor+.14)*SAMPLE_RATE)
    return {"beats":list(spec["beats"]),"planned":{"groups":actual,"frames":frames}}


def run(root,workers=2,resolution=270):
    validate(root)
    beats={b["id"]:b for p in sorted((root/"editions/documentary/chapters").glob("ch*.json"))
           for b in json.loads(p.read_text())["beats"]}
    prepare(root)
    profile=load_profile(True,resolution,30)
    parent=root/"qa/generated"
    parent.mkdir(parents=True,exist_ok=True)
    out=Path(tempfile.mkdtemp(prefix="documentary-preflight-",dir=parent))
    plan_path=out/"synthetic_plan.json"
    plans={};holds={}
    for name,spec in SCENES.items():
        plans[name],holds[name]=schedule_for(name,beats,revise_sample(name,synthetic_samples(beats,spec)),30,
                                             specification=spec,extra_cues=CHAPTER_CUES)
    write_json(plan_path,{"edition":"documentary","chapter":"ch01","status":"SYNTHETIC_OFFLINE_QA_ONLY","visual_revision":REVISION,
                          "schedules":{k:encode_schedule(v) for k,v in plans.items()},"holds":holds})
    cancel=threading.Event()
    def job(name):
        filename="prototypes.py" if name=="opening" else "chapter_one.py"
        source={"file":f"scenes/documentary/{filename}","class":SCENES[name]["class"]}
        return render_one(root,source,name,profile,out/name,plan_path,plans[name],1,cancel,
                          plan_env="MATH_VIDEO_DOCUMENTARY_PLAN")
    print(f"Offline visual preflight: {out}",flush=True)
    results=execute_jobs(list(SCENES),workers,job,cancel_event=cancel,fail_fast=True)
    write_json(out/"render_results.json",results)
    if not all(r["ok"] for r in results):
        raise ValueError("Synthetic visual preflight failed; inspect render logs")
    clips=[Path(r["video"]) for r in results]
    boundaries={}
    for i,(a,b) in enumerate(zip(SCENES,list(SCENES)[1:])):
        pair=out/f"boundary_{a}_{b}";pair.mkdir()
        boundaries[f"{a}_{b}"]=boundary(clips[i],clips[i+1],out/a,out/b,profile,pair,require_raw=True)
    motion=[]
    review_windows={"opening":{"sum_actual_waves"},
                    "d02":{"reveal_prime_leaves","align_matching_prime_multisets"},
                    "d03":{"one_left_over","five_consecutive_integers"},
                    "d04":{"count_each_prime_once","scale_to_hundred","scale_to_thousand","scale_to_million",
                           "zoom_to_half_million","zoom_back_to_million","measure_density","accumulate_density_slices"},
                    "d05":{"signed_vertical_differences","transfer_to_zero_baseline","magnify_actual_residual"}}
    for r in results:
        name=r["scene"]
        for check in r["layout"]["checks"]:
            frame=min(plans[name].frames-1,check["frame"])
            subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",f"{frame/30:.9f}",
                            "-i",r["video"],"-frames:v","1",str(out/name/f"layout_{check['name']}.png")],check=True)
        for window in r["layout"]["motion_checks"]:
            if window["name"] in review_windows[name]:
                motion.append(dict(scene=name,**contact_sheet(r["video"],out/name,name,window,profile,plans[name].frames)))
    if len(motion)!=sum(map(len,review_windows.values())):
        raise ValueError("Missing selected motion review windows")
    write_json(out/"report.json",{"status":"synthetic_preflight_pass","boundaries":boundaries,"motion_reviews":motion,
               "results":results,"limitations":"Synthetic timing only, no narration or score, no actual playback approval."})
    print(f"Offline Chapter 1 preflight PASS: five actual visual renders, four decoded boundaries; {out}")
    return out


def inspect_existing(root,folder,resolution=270):
    """Diagnose every boundary in an existing offline run; never rerender."""
    parent=(root/"qa/generated").resolve()
    folder=Path(folder).resolve()
    if folder.parent!=parent or not folder.name.startswith("documentary-preflight-"):
        raise ValueError("Select an existing Chapter 1 offline preflight directory")
    profile=load_profile(True,resolution,30)
    stored=json.loads((folder/"render_results.json").read_text())
    if not all(r["ok"] for r in stored) or {r["scene"] for r in stored}!=set(SCENES):
        raise ValueError("All five independent renders must have passed")
    out=Path(tempfile.mkdtemp(prefix="boundary-diagnostics-",dir=folder))
    records={}
    for a,b in zip(SCENES,list(SCENES)[1:]):
        name=f"{a}_{b}"
        pair=out/f"boundary_{name}"
        pair.mkdir()
        record={"passed":False}
        try:
            left=locate_video(folder/a,SCENES[a]["class"])
            right=locate_video(folder/b,SCENES[b]["class"])
            record["metrics"]=boundary(left,right,folder/a,folder/b,profile,pair,
                                       require_raw=(folder/a/"raw_exit_1.png").exists() or (folder/b/"raw_entry_1.png").exists())
            record["passed"]=True
        except ValueError as exc:
            record["error"]=str(exc)
            path=pair/"boundary_metrics.json"
            if path.exists():
                record["metrics"]=json.loads(path.read_text())
        records[name]=record
        print(f"{a} -> {b}: {'PASS' if record['passed'] else 'FAIL'}")
        for key,m in record.get("metrics",{}).items():
            print(f"  {key}: mean={m['mean_absolute']:.6f}; fraction={m['fraction_pixels_gt_12']:.6f}")
        if not record["passed"]:
            print(f"  {record['error']}")
    write_json(out/"report.json",{"source_folder":str(folder),"profile":profile.tag,"boundaries":records})
    print(f"Boundary diagnostics: {out}")
    print("Existing clips only; no rendering, narration synthesis, or relaxed thresholds.")
    return all(r["passed"] for r in records.values())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--workers",type=int,default=2)
    parser.add_argument("--resolution",type=int,default=270)
    parser.add_argument("--inspect-existing",type=Path,help="Check all four boundaries in an existing preflight run without rendering")
    args=parser.parse_args()
    root=project_dir(args.video_id)
    if args.inspect_existing is not None:
        raise SystemExit(0 if inspect_existing(root,args.inspect_existing,args.resolution) else 1)
    run(root,args.workers,args.resolution)


if __name__=="__main__":
    main()
