"""Measured compact audio review; this is not an activated storyboard."""
import argparse
import json
from hashlib import sha256
from pathlib import Path
from pipeline.project import project_dir, project_input, edition_dir
from pipeline.generate_paced_narration import latest, validate_bundle
from shared.narration.cache import SAMPLE_RATE, write_json
from shared.core.timing import frame_at


def review(root,folder,data):
    if data["scope"]!="compact" or data["identity"].get("edition")!="compact":
        raise ValueError("Compact audio required")
    plan=json.loads((edition_dir(root,"compact")/"pacing_plan.json").read_text())
    transitions=json.loads((project_input(root,"transitions.json")).read_text())["transitions"]
    by_scene={t["from_scene"]:t for t in transitions}
    groups=data["groups"]
    scenes=[];offset=0.;holds=[];segments=data["segments"]
    # Audio slices use exact PCM indices, not rounded floating-point milliseconds.
    for i,(entry,seg) in enumerate(zip(plan["segments"],segments)):
        if entry["segment_id"]!=seg["id"]:
            raise ValueError("Compact scene/segment mismatch")
        start=round(seg["start"]*SAMPLE_RATE)
        stop=round(segments[i+1]["start"]*SAMPLE_RATE) if i+1<len(segments) else data["frames"]
        t=by_scene.get(entry["scene_id"])
        reserve=round((t["boundary"]-t["start"]),3) if t else 7.547
        a=start/SAMPLE_RATE+offset
        b=stop/SAMPLE_RATE+offset
        end=b+reserve
        scene={"scene_id":entry["scene_id"],"chapter_id":entry["chapter_id"],
               "segment_id":seg["id"],"audio_start_frame":start,"audio_end_frame":stop,
               "video_start_seconds":a,"speech_slice_end_seconds":b,
               "transition_or_final_hold_seconds":reserve,"video_end_seconds":end,
               "entry_anchor":entry["entry_anchor"],"exit_anchor":entry["exit_anchor"],
               "groups":[]}
        for j,g in enumerate(groups):
            if g["segment_id"]!=seg["id"]:continue
            if g["scene_id"]!=entry["scene_id"]:
                raise ValueError("Group scene mismatch")
            first=g["words"][0]["start"]
            last=max(w["start"]+w["duration"] for w in g["words"])
            next_word=groups[j+1]["words"][0]["start"] if j+1<len(groups) else data["duration_seconds"]
            available=max(0.,min(next_word,stop/SAMPLE_RATE)-last)
            row={"group_id":g["id"],"speech_start_seconds":first+offset,
                 "speech_end_seconds":last+offset,"gap_end_seconds":min(next_word,stop/SAMPLE_RATE)+offset,
                 "available_gap_seconds":round(available,6),
                 "target_gap_seconds":g["editorial"]["target_seconds"],
                 "phases":g["editorial"]["phases"]}
            if row["phases"]:
                row["shortfall_seconds"]=round(max(0.,row["target_gap_seconds"]-available),6)
                holds.append(row)
            scene["groups"].append(row)
        if not scene["groups"] or stop<=start:
            raise ValueError("Empty compact scene")
        scenes.append(scene);offset+=reserve
    if len(scenes)!=len(plan["segments"]) or len(scenes)!=len(segments):
        raise ValueError("Incomplete scene coverage")
    if len(holds)!=plan["summary"]["visual_holds"]:
        raise ValueError("Visual hold coverage mismatch")
    if scenes[0]["audio_start_frame"]!=0 or scenes[-1]["audio_end_frame"]!=data["frames"]:
        raise ValueError("Incomplete PCM coverage")
    for a,b in zip(scenes,scenes[1:]):
        if a["audio_end_frame"]!=b["audio_start_frame"] or abs(a["video_end_seconds"]-b["video_start_seconds"])>1e-8:
            raise ValueError("Discontinuous review timeline")
    for fps in (30,60):
        for s in scenes:
            s[f"start_frame_{fps}"]=frame_at(s["video_start_seconds"],fps)
            s[f"end_frame_{fps}"]=frame_at(s["video_end_seconds"],fps)
    runtime=data["duration_seconds"]+offset
    outro=plan["proposed_outro_seconds"]
    report={"status":"audio_review_candidate","edition":"compact","identity":data["identity"],
            "timestamp_file_sha256":sha256((folder/"timestamps.json").read_bytes()).hexdigest(),
            "speech_pcm_seconds":data["speech_pcm_frames"]/SAMPLE_RATE,
            "inserted_silence_seconds":data["inserted_silence_frames"]/SAMPLE_RATE,
            "narration_seconds":data["duration_seconds"],"legacy_transition_and_final_reserve_seconds":offset,
            "estimated_total_from_measured_audio_seconds":runtime+outro,
            "proposed_outro_seconds":outro,"target_seconds":[1200,1500],
            "within_target":1200<=runtime+outro<=1500,"scene_count":len(scenes),
            "hold_count":len(holds),"hold_shortfalls":[h for h in holds if h["shortfall_seconds"]>.05],
            "scenes":scenes,
            "limitations":"Measured audio plus proposed transition/ending reserves; not final storyboard, word-cue authoring, visual QA, or approved outro."}
    write_json(folder/"compact_review.json",report)
    print(f"Compact narration: {data['duration_seconds']:.3f}s")
    print(f"Measured audio + reserved transitions/ending + proposed outro: {runtime+outro:.3f}s ({(runtime+outro)/60:.2f} min)")
    print(f"Target 20–25 minutes: {'WITHIN' if report['within_target'] else 'REVIEW REQUIRED'}")
    print(f"Visual holds: {len(holds)}; {len(report['hold_shortfalls'])} need more time at scene boundaries")
    print(f"Review report: {folder/'compact_review.json'}")
    print("New compact storyboard and word cues still required. No legacy audio/timeline overwritten.")
    return report


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    root=project_dir(parser.parse_args().video_id)
    folder=latest(root,edition="compact")
    review(root,folder,validate_bundle(root,folder,edition="compact"))
