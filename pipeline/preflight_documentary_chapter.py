"""Offline Chapter 1 geometry and timing smoke render.

Synthetic words are for exercising the real scene code only. Never promote
them to narration, production timings or approved video. No TTS or music.
"""
import argparse
import json
import math
from pathlib import Path
from pipeline.output_versions import new_version, is_version_name
from pipeline.render_retention import family_lock,prune_versions
import threading
import subprocess

from pipeline.project import project_dir, edition_dir
from pipeline.documentary_chapter import SCENES,CHAPTER_CUES,CHAPTER_CONCEPT_ENDINGS
from pipeline.documentary_chapter_two import chapter_config,scene_file
from pipeline.documentary_chapter_four import render_schedules,D18_PARTS,D18_WINDOWS
from pipeline.audition_documentary import groups_for
from pipeline.documentary_timing import schedule_for,encode_schedule
from pipeline.documentary_revision import revise_sample,REVISION
from pipeline.preview_compact import render_one,boundary
from pipeline.render_batch import execute_jobs,render_worker_settings
from pipeline.render_storage import require_space
from pipeline.render_profiles import load_profile,locate_video
from pipeline.math_data import prepare
from pipeline.motion_review import contact_sheet
from shared.narration.cache import SAMPLE_RATE,write_json
from pipeline.validate_documentary import validate


def synthetic_samples(beats,spec,*,chapter=1):
    _,_,concepts,reuse=chapter_config(chapter)
    groups,targets=groups_for([beats[bid] for bid in spec["beats"]],
        **({} if spec["sample"] in reuse.values() else {"concept_endings":concepts}))
    actual=[];cursor=0
    for g,target in zip(groups,targets):
        words=[{"word":w,"start":cursor+.14+j*.36,"duration":.26}
               for j,w in enumerate(g["text"].split())]
        last=words[-1]["start"]+.26
        duration=last-cursor+.12
        padding=max(0,cursor-actual[-1]["start"]-actual[-1]["duration"]) if actual else 0
        actual.append({**g,"start":cursor,"duration":duration,"words":words,"inserted_before_seconds":padding})
        cursor=last+target-.14
    frames=math.ceil((cursor+.14)*SAMPLE_RATE)
    return {"beats":list(spec["beats"]),"planned":{"groups":actual,"frames":frames,
            "trailing_inserted_seconds":max(0,frames/SAMPLE_RATE-actual[-1]["start"]-actual[-1]["duration"])}}


def preflight_prefix(chapter):
    return "documentary-preflight-" if chapter==1 else f"documentary-ch{chapter:02d}-preflight-"


def check_scene_syntax(root):
    """Compile documentary sources without importing Manim or writing bytecode."""
    sources=sorted((root/"scenes/documentary").rglob("*.py"))
    if not sources:
        raise ValueError("Missing documentary scene sources")
    for path in sources:
        compile(path.read_bytes(),str(path),"exec")


def selected_motion_windows(chapter):
    review_windows={"opening":{"sum_actual_waves"},
                    "d02":{"reveal_prime_leaves","align_matching_prime_multisets"},
                    "d03":{"one_left_over","five_consecutive_integers"},
                    "d04":{"count_each_prime_once","scale_to_hundred","scale_to_thousand","scale_to_million",
                           "zoom_to_half_million","zoom_back_to_million","measure_density","accumulate_density_slices"},
                    "d05":{"signed_vertical_differences","transfer_to_zero_baseline","settle_actual_residual"}}
    if chapter==2:
        review_windows={"d06":{"half_steps","harmonic_blocks"},"d07":{"square_terms","basel_partial_sums","specialize_exponents"},"d08":{"vary_exponent","approach_one","prime_bases"},"euler":{"build_twelve","build_thirty","integer_examples","expand_nine_products","expand_all_primes","cancel_matching_powers","contract_rows","reveal_euler_identity"}}
    if chapter==3:
        review_windows={"d11":{"rotate_unit","rectangular_coordinates","multiplication_setup","multiply_angles"},"d12":{"rotating_terms","partial_sum_motion"},"d13":{"square_grid","zeta_grid"},"d14":{"geometric_extension","functional_equation","reflect_input","continue_grid"},"d15":{"trivial_zeros","critical_strip","reveal_zeros","extended_critical_line","critical_line"}}
    if chapter==4:
        # V4's worked examples replace the earlier three-stage derivations.
        # Keep the new explanatory transitions subject to decoded-frame QA.
        review_windows={"d16":{"ordinary_trace","prime_bars","echoes","weights","accumulate","trend","return_to_product"},
                        "d17":{"one_factor","take_log","chain_rule","substitute_two",
                               "geometric_echoes","repeat_three","all_primes","sum_log_derivative",
                               "recover_weights","define_rho","local_factor","zero_bridge"},
                        **{sid:set(D18_WINDOWS[first-1:last])
                           for sid,first,last,_ in D18_PARTS},
                        "d19":{"rotate_contributions","cancel_imaginary","logarithmic_waves","ordinary_x"},
                        "d20":{"add_one","add_twenty","zoom_thirteen","add_fifty","compare_midpoint","return_to_opening"},
                        "d21":{"hypothetical_zeros","growth_comparison","equivalence"}}
    return review_windows


def validate_selected_motion_windows(results,required):
    """Report exact missing or duplicated registrations before decoding frames."""
    missing=[];duplicates=[]
    for result in results:
        scene=result["scene"]
        names=[window["name"] for window in result["layout"]["motion_checks"]]
        for name in sorted(required[scene]):
            count=names.count(name)
            if count==0:
                missing.append(f"{scene}:{name}")
            elif count>1:
                duplicates.append(f"{scene}:{name}")
    rendered={result["scene"] for result in results}
    for scene in sorted(required.keys()-rendered):
        missing.extend(f"{scene}:{name}" for name in sorted(required[scene]))
    if missing or duplicates:
        details=[]
        if missing:
            details.append("missing "+", ".join(missing))
        if duplicates:
            details.append("duplicate "+", ".join(duplicates))
        raise ValueError("Invalid selected motion review windows: "+"; ".join(details))


def run(root,workers=None,resolution=270,*,chapter=1):
    require_space(root/"qa/generated",stage="offline preflight")
    workers,threads=render_worker_settings(workers)
    check_scene_syntax(root)
    SCENES,CHAPTER_CUES,_,_=chapter_config(chapter)
    validate(root)
    beats={b["id"]:b for p in sorted((edition_dir(root,"documentary")/"chapters").glob("ch*.json"))
           for b in json.loads(p.read_text())["beats"]}
    prepare(root)
    profile=load_profile(True,resolution,30)
    parent=root/"qa/generated"
    parent.mkdir(parents=True,exist_ok=True)
    with family_lock(parent,preflight_prefix(chapter)):
        out=new_version(parent,prefix=preflight_prefix(chapter),legacy_prefix=preflight_prefix(chapter))
        plan_path=out/"synthetic_plan.json"
        plans={};holds={}
        for name,spec in SCENES.items():
            plans[name],holds[name]=schedule_for(name,beats,revise_sample(name,synthetic_samples(beats,spec,chapter=chapter),chapter=chapter),30,
                                                 specification=spec,extra_cues=CHAPTER_CUES)
        source_plans=plans
        SCENES,plans=render_schedules(chapter,SCENES,source_plans)
        write_json(plan_path,{"edition":"documentary","chapter":f"ch{chapter:02d}","status":"SYNTHETIC_OFFLINE_QA_ONLY","visual_revision":REVISION,
                              "source_schedules":{k:encode_schedule(v) for k,v in source_plans.items()},
                              "schedules":{k:encode_schedule(v) for k,v in plans.items()},"holds":holds})
        cancel=threading.Event()
        def job(name):
            filename=scene_file(chapter,name)
            source={"file":f"scenes/documentary/{filename}","class":SCENES[name]["class"]}
            return render_one(root,source,name,profile,out/name,plan_path,plans[name],threads,cancel,
                              plan_env="MATH_VIDEO_DOCUMENTARY_PLAN")
        print(f"Offline visual preflight: {out}",flush=True)
        print(f"{len(SCENES)} preflight jobs | up to {min(workers,len(SCENES))} parallel Manim processes | {threads} numerical thread(s) per worker",flush=True)
        priority=sorted(SCENES,key=lambda name:-plans[name].frames) if chapter==4 else list(SCENES)
        completed=execute_jobs(priority,workers,job,cancel_event=cancel,fail_fast=True)
        by_name={r["scene"]:r for r in completed}
        results=[by_name[name] for name in SCENES]
        write_json(out/"render_results.json",results)
        if not all(r["ok"] for r in results):
            raise ValueError("Synthetic visual preflight failed; inspect render logs")
        clips=[Path(r["video"]) for r in results]
        boundaries={}
        for i,(a,b) in enumerate(zip(SCENES,list(SCENES)[1:])):
            pair=out/f"boundary_{a}_{b}";pair.mkdir()
            boundaries[f"{a}_{b}"]=boundary(clips[i],clips[i+1],out/a,out/b,profile,pair,require_raw=True)
        motion=[]
        review_windows=selected_motion_windows(chapter)
        validate_selected_motion_windows(results,review_windows)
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
            raise ValueError("Incomplete selected motion review contact sheets")
        write_json(out/"report.json",{"status":"synthetic_preflight_pass","boundaries":boundaries,"motion_reviews":motion,
                   "results":results,"limitations":"Synthetic timing only, no narration or score, no actual playback approval."})
        prune_versions(parent,"preflight",prefix=preflight_prefix(chapter))
        print(f"Offline Chapter {chapter} preflight PASS: {len(SCENES)} actual visual renders, {len(boundaries)} decoded boundaries; {out}")
        return out



def inspect_existing(root,folder,resolution=270,*,chapter=1):
    SCENES,_,_,_=chapter_config(chapter)
    """Diagnose every boundary in an existing offline run; never rerender."""
    parent=(root/"qa/generated").resolve()
    folder=Path(folder).resolve()
    if folder.parent!=parent or not is_version_name(folder.name,preflight_prefix(chapter),preflight_prefix(chapter)):
        raise ValueError("Select an existing Chapter 1 offline preflight directory")
    with family_lock(parent,preflight_prefix(chapter)):
        profile=load_profile(True,resolution,30)
        from pipeline.documentary_timing import decode_schedule
        plan=json.loads((folder/"synthetic_plan.json").read_text())
        if chapter==4 and "d18" not in plan["schedules"]:
            source={k:decode_schedule(v) for k,v in plan["source_schedules"].items()}
            SCENES,_=render_schedules(chapter,SCENES,source)
        stored=json.loads((folder/"render_results.json").read_text())
        if not all(r["ok"] for r in stored) or {r["scene"] for r in stored}!=set(SCENES):
            raise ValueError("All independent chapter renders must have passed")
        out=new_version(folder,prefix="boundary-diagnostics-",legacy_prefix="boundary-diagnostics-")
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
    parser.add_argument("--chapter",type=int,choices=(1,2,3,4),default=1)
    parser.add_argument("--workers",type=int,help="Override concurrent Manim processes (default: config/rendering.yaml)")
    parser.add_argument("--resolution",type=int,default=270)
    parser.add_argument("--inspect-existing",type=Path,help="Check all four boundaries in an existing preflight run without rendering")
    args=parser.parse_args()
    root=project_dir(args.video_id)
    if args.inspect_existing is not None:
        raise SystemExit(0 if inspect_existing(root,args.inspect_existing,args.resolution,chapter=args.chapter) else 1)
    run(root,args.workers,args.resolution,chapter=args.chapter)


if __name__=="__main__":
    main()
