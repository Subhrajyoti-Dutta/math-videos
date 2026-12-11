"""Render connected compact candidates in independent Manim subprocesses.

Build from validated local Andrew data, never from tracked legacy timings.
No publication or full production activation. Audio is assembled once over
the connected sequence so music does not restart at a scene boundary.
"""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
from pipeline.output_versions import new_version, is_version_name
from pipeline.render_retention import family_lock,prune_versions
from pipeline.preview_paths import prototype_previews
import subprocess
import sys
import threading
import numpy as np
from PIL import Image
from pipeline.project import ROOT,project_dir,read_yaml, project_input, edition_dir
from pipeline.render_profiles import load_profile,add_profile_arguments,locate_video
from pipeline.render import output_lock,positive_int
from pipeline.render_batch import execute_jobs
from pipeline.render_progress import run_logged
from pipeline.render_storage import require_space,discard_uncached_partials
from pipeline.motion_review import contact_sheet
from shared.core.theme import load_theme,typography_identity
from pipeline.normalize_render import normalize_video,probe,inspect
from pipeline.timing_plan import verify_report
from pipeline.validate_transition import compare_states,edge_frames,difference,verify_metrics
from pipeline.math_data import prepare
from pipeline.generate_paced_narration import latest,validate_bundle
from pipeline.align_compact import build
from pipeline.audition_music import LIBRARY,CACHE,acquire,excerpt,decode_track,write_pcm
from pipeline.compact_music_bed import build_bed
from shared.narration.pacing import mix_music
from shared.narration.music import load_music_settings
from shared.narration.cache import SAMPLE_RATE,write_json


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def render_one(root,source,scene_id,profile,folder,plan_path,schedule,threads,cancel_event,*,plan_env="MATH_VIDEO_COMPACT_PLAN"):
    require_space(folder,stage=f"{scene_id} render")
    folder.mkdir(parents=True,exist_ok=True)
    file=(root/source["file"]).resolve()
    if not file.is_relative_to(root.resolve()) or not file.is_file():
        raise ValueError("Invalid prototype scene file")
    font=typography_identity(load_theme(root/read_yaml(root/'video.yaml')['theme_file']))
    env=os.environ.copy()
    env.update(MATH_VIDEO_TEXT_FONT=font['selected_font'],PYTHONPATH=str(file.parent)+os.pathsep+str(ROOT)+os.pathsep+env.get("PYTHONPATH",""),
               MATH_VIDEO_THEME=str(root/read_yaml(root/"video.yaml")["theme_file"]),
               MATH_VIDEO_RENDER_DIR=str(folder),MATH_VIDEO_PROJECT_DIR=str(root),
               MATH_VIDEO_SCENE_ID=scene_id,MATH_VIDEO_STALL_TRACE_SECONDS="45")
    env[plan_env]=str(plan_path)
    for name in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","BLIS_NUM_THREADS"):
        env[name]=str(threads)
    log=folder/"render.log"
    with output_lock(folder):
        try:
            run_logged([sys.executable,"-m","manim","--config_file",str(ROOT/"manim.cfg"),*profile.manim_args(),
                "--disable_caching","--media_dir",str(folder),str(file),source["class"]],
                cwd=ROOT,env=env,log_path=log,label=scene_id,total_frames=schedule.frames,cancel_event=cancel_event)
            clip=locate_video(folder,source["class"])
            normalize_video(clip,profile)
            verify_report(schedule,json.loads((folder/"timing_report.json").read_text()))
            info=probe(clip)
            inspect(info,profile,exact=True)
            layout=json.loads((folder/"layout_report.json").read_text())
            if layout["typography"]!=font or not layout["checks"] or not layout["motion_checks"]:
                raise ValueError("Missing or inconsistent typography/layout audit")
            if len(info["packets"])!=schedule.frames:
                raise ValueError("Encoded frame count mismatch")
            discard_uncached_partials(clip,source["class"])
        except Exception as exc:
            raise RuntimeError(f"{exc}; see {log}") from exc
    return {"video":str(clip),"frames":schedule.frames,"log":str(log),"layout":layout}


def boundary(a,b,af,bf,profile,out,*,require_raw=False):
    compare_states(json.loads((af/"exit_anchor.json").read_text()),json.loads((bf/"entry_anchor.json").read_text()),profile)
    left,right=edge_frames(a,profile,last=True),edge_frames(b,profile)
    metrics={"boundary":difference(left[-1],right[0]),"outgoing_settle":difference(left[0],left[-1]),"incoming_settle":difference(right[0],right[-1])}
    for key,frames in (("out",left),("in",right)):
        for i,frame in enumerate(frames):
            Image.fromarray(frame).save(out/f"boundary_{key}_{i+1}.png")
    if require_raw:
        def raw_frames(folder,edge):
            images=[]
            for i in range(1,4):
                with Image.open(folder/f"raw_{edge}_{i}.png") as im:
                    frame=np.asarray(im.convert("RGB"))
                if frame.shape!=(profile.height,profile.width,3):
                    raise ValueError("Raw anchor frame dimensions differ")
                images.append(frame)
            return images
        raw_left,raw_right=raw_frames(af,"exit"),raw_frames(bf,"entry")
        metrics.update(raw_boundary=difference(raw_left[-1],raw_right[0]),
                       raw_outgoing_settle=difference(raw_left[0],raw_left[-1]),
                       raw_incoming_settle=difference(raw_right[0],raw_right[-1]))
        for side,frames in (("out",raw_left),("in",raw_right)):
            for i,frame in enumerate(frames):
                Image.fromarray(frame).save(out/f"raw_boundary_{side}_{i+1}.png")
    write_json(out/"boundary_metrics.json",metrics)
    for name,result in metrics.items():
        try:
            verify_metrics(result)
        except ValueError as exc:
            raise ValueError(f"{af.name} -> {bf.name}: {name}: {exc}; frames and metrics: {out}") from exc
    return metrics


def concat_clips(clips,out,profile,expected,*,listing=None):
    listing=out/"concat.txt" if listing is None else listing
    # All generated filenames are local; escape concat demuxer quoting.
    listing.write_text("\n".join("file '"+str(p.resolve()).replace("'","'\\''")+"'" for p in clips)+"\n")
    target=out/"Animation_Only.mp4"
    subprocess.run(["ffmpeg","-nostdin","-v","error","-f","concat","-safe","0","-i",str(listing),"-c","copy",str(target)],check=True)
    normalize_video(target,profile)
    data=probe(target)
    inspect(data,profile,exact=True)
    if len(data["packets"])!=expected:
        raise ValueError("Connected clip frame count mismatch")
    return target


def mux(clip,audio,target):
    subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(clip),"-i",str(audio),
        "-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",str(target)],check=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--final",action="store_true",help="Render prototype in configured final profile, still a candidate")
    parser.add_argument("--workers",type=int)
    parser.add_argument("--through",help="Render a connected prefix ending at this scene (default: all implemented)")
    add_profile_arguments(parser)
    args=parser.parse_args()
    root=project_dir(args.video_id);edition=edition_dir(root,"compact")
    spec=read_yaml(edition/"prototypes.yaml")
    profile=load_profile(not args.final,args.resolution,args.fps)
    if profile.renderer!="cairo" or profile.fps not in (30,60):
        raise ValueError("Compact prototype requires Cairo at 30 or 60fps")
    rendering=read_yaml(ROOT/"config/rendering.yaml")
    workers=positive_int(args.workers if args.workers is not None else rendering["workers"],"workers")
    threads=positive_int(rendering["threads_per_worker"],"threads_per_worker")
    font=typography_identity(load_theme(root/read_yaml(root/"video.yaml")["theme_file"]))
    print(f"Typography: {font['selected_font']} | preferred: {font['preferred_font']} | fallback: {font['fallback_used']}",flush=True)
    print("Checking compact narration and measured alignment...",flush=True)
    bundle=latest(root,edition="compact")
    data=validate_bundle(root,bundle,edition="compact")
    board,trans,schedules,alignment=build(read_yaml(project_input(root,"storyboard.yaml")),json.loads((project_input(root,"transitions.json")).read_text()),
        json.loads((edition/"pacing_plan.json").read_text()),json.loads((edition/"word_cues.json").read_text()),
        data,sha(bundle/"timestamps.json"))
    print("Preparing or validating cached numerical data...",flush=True)
    _,math_manifest,_=prepare(root)
    selected=spec["sequence"]
    if args.through:
        if args.through not in selected:
            raise ValueError("Requested end scene is not implemented")
        selected=selected[:selected.index(args.through)+1]
    expected_prefix=[s["id"] for s in board["scenes"][:len(selected)]]
    if len(selected)<2 or selected!=expected_prefix or any(s not in spec["scenes"] for s in selected):
        raise ValueError("Prototype must be a contiguous opening sequence")
    parent=prototype_previews(root,"compact")
    parent.mkdir(parents=True,exist_ok=True)
    with family_lock(parent):
        out=new_version(parent)
        plan_path=out/"compact_plan.json"
        write_json(plan_path,{"board":board,"transitions":trans,"alignment":alignment})
        schedule={s.scene_id:s for s in schedules[profile.fps]}
        print(f"Rendering {len(selected)} connected scenes with up to {min(workers,len(selected))} workers | {profile.tag}",flush=True)
        print(f"Review folder: {out}",flush=True)
        approved_prefix=min(spec.get("approved_opening_scenes",0),len(selected))
        new_seconds=sum(schedule[s].frames for s in selected[approved_prefix:])/profile.fps
        print(f"Additional material after approved opening: {new_seconds:.3f}s",flush=True)
        for sid in selected:
            print(f"  {sid}: {schedule[sid].frames} frames ({schedule[sid].frames/profile.fps:.2f}s)",flush=True)
        cancel_event=threading.Event()
        results=execute_jobs(selected,workers,lambda sid:render_one(root,spec["scenes"][sid],sid,profile,out/sid,plan_path,schedule[sid],threads,cancel_event),
                             cancel_event=cancel_event,fail_fast=True)
        write_json(out/"render_results.json",results)
        if not all(r["ok"] for r in results):
            raise ValueError(f"Prototype render failed: {out/'render_results.json'}")
        clips=[Path(r["video"]) for r in results]
        print("Checking anchor states and decoded boundary pixels...",flush=True)
        metrics={}
        for i,(a,b) in enumerate(zip(selected,selected[1:])):
            pair_dir=out/f"boundary_{a}_{b}"
            pair_dir.mkdir()
            metrics[f"{a}_{b}"]=boundary(clips[i],clips[i+1],out/a,out/b,profile,pair_dir)
        total=sum(schedule[s].frames for s in selected)
        print("Joining verified clips...",flush=True)
        silent=concat_clips(clips,out,profile,total)
        voices=[];groups=[];cursor=0
        for s in board["scenes"][:len(selected)]:
            voice,gs=excerpt(bundle/"narration_full.wav",s,word_groups=data["groups"])
            voices.append(voice)
            for g in gs:
                groups.append({"words":[dict(w,start=w["start"]+cursor/SAMPLE_RATE) for w in g["words"]]})
            cursor+=len(voice)
        voice=np.concatenate(voices)
        if len(voice)*profile.fps!=total*SAMPLE_RATE:
            raise ValueError("PCM and video grids disagree")
        lib=json.loads(LIBRARY.read_text())
        track_ids=spec.get("music_tracks",[spec["music_track"]])
        tracks=[next(t for t in lib["tracks"] if t["id"]==tid) for tid in track_ids]
        CACHE.mkdir(parents=True,exist_ok=True)
        print("Mixing continuous music and exact narration samples...",flush=True)
        with output_lock(CACHE):
            music,placements=build_bed(tracks,len(voice),spec.get("music_crossfade_seconds",4.0))
        # Keep the approved s01–s02 reference level rather than allowing later
        # tracks or scenes to change the opening normalization. Fades and global
        # peak headroom may differ from the earlier isolated audition.
        reference_scenes=min(len(selected),spec.get("approved_audio_reference_scenes",len(selected)))
        reference_samples=sum(schedule[s].frames for s in selected[:reference_scenes])*SAMPLE_RATE//profile.fps
        mixed,mix=mix_music(voice,music,groups,load_music_settings(),reference_samples=reference_samples)
        rights=placements[0] if len(placements)==1 else placements
        write_pcm(out/"Narration.wav",voice)
        write_pcm(out/"Narration_and_Music.wav",mixed)
        mux(silent,out/"Narration.wav",out/"Narration_Only.mp4")
        mux(silent,out/"Narration_and_Music.wav",out/"Narration_and_Music.mp4")
        print("Extracting representative review frames...",flush=True)
        # Extract representative actual decoded frames, saved for human review.
        for i,fraction in enumerate((.025,.10,.18,.30,.48,.60,.78,.92)):
            frame=min(total-1,int(total*fraction))
            subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",f"{frame/profile.fps:.9f}","-i",str(silent),
                "-frames:v","1",str(out/f"frame_{i+1:02d}.png")],check=True)
        # Capture actual settled layouts (not only arbitrary time fractions).
        for result in results:
            sid=result["scene"]
            for check in result["layout"]["checks"]:
                frame=min(schedule[sid].frames-1,check["frame"])
                path=out/f"{sid}_layout_{check['name']}.png"
                subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",f"{frame/profile.fps:.9f}","-i",result["video"],
                    "-frames:v","1",str(path)],check=True)
                if not path.is_file():
                    raise ValueError(f"Missing layout checkpoint {path}")
        print("Extracting motion review contact sheets...",flush=True)
        motion_reviews=[]
        for result in results:
            sid=result["scene"]
            for window in result["layout"]["motion_checks"]:
                motion_reviews.append(dict(scene_id=sid,**contact_sheet(result["video"],out,sid,window,profile,schedule[sid].frames)))
        report={"additional_seconds":new_seconds,"motion_reviews":motion_reviews,"typography":font,"status":"rendered_candidate","edition":"compact","identity":data["identity"],"alignment_sha256":sha(plan_path),
            "math_data_key":math_manifest["key"],"profile":profile.tag,"scenes":results,"frame_count":total,"audio_samples":len(voice),
            "duration_seconds":total/profile.fps,"boundary_metrics":metrics,"music":rights,"mix":mix,
            "music_placements":placements,"music_status":spec["music_status"],
            "credits":f"{', '.join(p['title'] for p in placements)} by {lib['artist']}, {lib['artist_source']}, {lib['license']} ({lib['license_url']}); edited excerpts, crossfades and volume adjustments.",
            "files":{name:sha(out/name) for name in ("Animation_Only.mp4","Narration_Only.mp4","Narration_and_Music.mp4","Narration.wav","Narration_and_Music.wav")},
            "limitations":"Structural, numerical, frame and boundary checks only. Contact sheets sample actual motion; full-speed playback is mandatory to approve smoothness. Information coverage, dated source review and full production approval outstanding."}
        write_json(out/"report.json",report)
        write_json(parent/"latest.json",{"folder":out.name,"report_sha256":sha(out/"report.json")})
        prune_versions(parent,"compact")
        print(f"Connected prototype PASS: {total} frames, {len(voice)} samples, {total/profile.fps:.3f}s")
        print(f"Review with music: {out/'Narration_and_Music.mp4'}")
        print(f"Review report: {out/'report.json'}")
        print(report["limitations"])



if __name__=="__main__":
    main()
