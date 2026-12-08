"""Build a local compact alignment candidate from validated, measured PCM metadata."""
import argparse
from copy import deepcopy
from dataclasses import asdict
from hashlib import sha256
import json
import math
import re
import unicodedata
import yaml
from shared.core.timing import compile_board, frame_at

RATE=24000
GRID=30
STEP=RATE//GRID


def norm(text):
    return " ".join(re.findall(r"[^\W_]+",unicodedata.normalize("NFKC",text).casefold()))


def find_word(words,phrase):
    target=norm(phrase)
    matches=[]
    for i in range(len(words)):
        parts=[]
        for j in range(i,len(words)):
            parts.append(norm(words[j]["word"]))
            current=" ".join(parts)
            if current==target:
                matches.append(i)
                break
            if not target.startswith(current+" "):
                break
    if len(matches)!=1:
        raise ValueError(f"Missing/ambiguous measured cue {phrase!r}: {matches}")
    return matches[0]


def build(legacy,old_transitions,plan,spec,data,raw_hash):
    if data["scope"]!="compact" or data["sample_rate"]!=RATE or spec["editorial_revision"]!=plan["editorial_revision"]:
        raise ValueError("Compact edition/identity mismatch")
    board=deepcopy(legacy)
    trans=deepcopy(old_transitions)
    scenes=board["scenes"]
    if not len(scenes)==len(plan["segments"])==len(data["segments"])==len(trans["transitions"])+1:
        raise ValueError("Incomplete scene coverage")
    cue_map={}
    for c in spec["cues"]:
        cue_map.setdefault((c["scene_id"],c["group"]),[]).append(c)
    lookup={g["id"]:g for g in data["groups"]}
    seen=[];used=set();holds=[];frame=0;reserve=0.
    for i,(s,e,seg) in enumerate(zip(scenes,plan["segments"],data["segments"])):
        if (s["id"],s["chapter_id"],seg["id"])!=(e["scene_id"],e["chapter_id"],e["segment_id"]):
            raise ValueError("Scene identity mismatch")
        a=round(seg["start"]*RATE)
        b=round(data["segments"][i+1]["start"]*RATE) if i+1<len(scenes) else data["frames"]
        if not 0<=a<b<=data["frames"]:
            raise ValueError("Invalid source interval")
        t=trans["transitions"][i] if i<len(trans["transitions"]) else None
        old_reserve=round(t["boundary"]-t["start"],3) if t else 7.547
        reserve+=old_reserve
        end_frame=frame_at(b/RATE+reserve,GRID)
        v=frame/GRID;end=end_frame/GRID
        offset=v-a/RATE
        slice_end=v+(b-a)/RATE
        records=[];cues=[];word_index=0
        for n,authored in enumerate(e["groups"],1):
            gid=f"{seg['id']}_g{n:02d}"
            g=lookup[gid];seen.append(gid)
            words=g["words"]
            if g["text"]!=authored["text"] or g["scene_id"]!=s["id"] or words!=seg["words"][word_index:word_index+len(words)]:
                raise ValueError(f"Stale group or word coverage: {gid}")
            first=words[0]["start"]+offset
            last=max(w["start"]+w["duration"] for w in words)+offset
            gap_start=frame_at(last,GRID)
            target=g["editorial"]["target_seconds"]
            gap_end=gap_start+frame_at(target,GRID)
            if n<len(e["groups"]):
                next_first=lookup[f"{seg['id']}_g{n+1:02d}"]["words"][0]["start"]+offset
                if gap_end>frame_at(next_first,GRID):
                    raise ValueError(f"Insufficient internal gap: {gid}")
            phases=[];cursor=gap_start;elapsed=0.
            for k,phase in enumerate(g["editorial"]["phases"],1):
                elapsed+=phase["seconds"]
                finish=gap_start+frame_at(elapsed,GRID)
                if not cursor<finish<=gap_end:
                    raise ValueError(f"Invalid phase {gid}")
                phases.append(dict(phase,id=f"{gid}:phase:{k}",start=cursor/GRID,end=finish/GRID))
                cursor=finish
            records.append({"id":gid,"text":g["text"],"during_speech":authored["during_speech"],
                            "speech_start":first,"speech_end":last,"gap_start":gap_start/GRID,"gap_end":gap_end/GRID,
                            "target_gap_seconds":target,"phases":phases})
            if phases:
                holds.append({"id":gid,"planned_seconds":target,"scheduled_frames_30":gap_end-gap_start})
            local=[(0,words[0]["word"],authored["during_speech"])]
            key=(s["id"],n)
            for c in cue_map.get(key,[]):
                local.append((find_word(words,c["phrase"]),c["phrase"],c["event"]))
            if key in cue_map:used.add(key)
            for idx,phrase,event in sorted(local,key=lambda x:x[0]):
                w=words[idx]
                cues.append({"phrase":phrase,"event":event,"group_id":gid,"word_index":word_index+idx,
                             "source_seconds":w["start"],"video_seconds":w["start"]+offset})
            word_index+=len(words)
        if word_index!=len(seg["words"]):
            raise ValueError("Unmapped word metadata")
        transition_frame=max(math.ceil(slice_end*GRID-1e-8),gap_end)
        if t:
            if (t["from_scene"],t["to_scene"],t["anchor"])!=(s["id"],scenes[i+1]["id"],e["exit_anchor"]):
                raise ValueError("Transition identity mismatch")
            settle=max(3,frame_at(round(t["boundary"]-t["motion_end"],3),GRID))
            motion_end=end_frame-settle
            if transition_frame>=motion_end:
                raise ValueError(f"Insufficient transition reserve: {s['id']}")
            t.update(start=transition_frame/GRID,motion_end=motion_end/GRID,boundary=end,
                     previous_reserved_seconds=old_reserve,actual_motion_seconds=(motion_end-transition_frame)/GRID)
        elif transition_frame>=end_frame:
            raise ValueError("Insufficient ending reserve")
        visual=" ".join(g["during_speech"] for g in records)
        ending=t["outgoing"] if t else "Settle final mathematical composition for separate outro bridge."
        s.update(video_start=v,video_end=end,duration_seconds=(end_frame-frame)/GRID,
                 estimated_seconds=round(end)-round(v),audio_start=a/RATE,audio_end=b/RATE,
                 audio_start_frame=a,audio_end_frame=b,output_start_sample=frame*STEP,output_end_sample=end_frame*STEP,
                 pad_samples=(end_frame-frame)*STEP-(b-a),pause_start=slice_end,extra_pause_seconds=end-slice_end,
                 visual=visual,visual_pause=ending,teaching_goal=e["teaching_goal"],
                 required_on_screen_information=e["required_on_screen_information"],music_direction=e["music_direction"],
                 editorial_groups=records,legacy_paragraph_ids=e["legacy_paragraph_ids"])
        if s["pad_samples"]<0:raise ValueError("Audio slice would be truncated")
        beat={"segment_id":seg["id"],"narration":seg["text"],"source_start":a/RATE,
              "source_end":seg["start"]+seg["duration"],"video_start":v,
              "video_end":seg["start"]+seg["duration"]+offset,
              "first_word_video":seg["words"][0]["start"]+offset,"visual":visual,"cues":cues}
        s["beats"]=[beat]
        s["choreography"].update(entry_anchor=e["entry_anchor"],exit_anchor=e["exit_anchor"],
              viewer_question=e["teaching_goal"],pause_action=ending,
              shots=[{"segments":[seg["id"]],"start":v,"end":beat["video_end"],"action":visual}])
        frame=end_frame
    if used!=set(cue_map) or seen!=[g["id"] for g in data["groups"]] or len(holds)!=plan["summary"]["visual_holds"]:
        raise ValueError("Unmapped cues, groups or holds")
    if scenes[0]["audio_start_frame"]!=0 or scenes[-1]["audio_end_frame"]!=data["frames"]:
        raise ValueError("Source endpoint mismatch")
    for x,y in zip(scenes,scenes[1:]):
        if x["audio_end_frame"]!=y["audio_start_frame"] or x["output_end_sample"]!=y["output_start_sample"]:
            raise ValueError("Discontinuous PCM or frame grid")
        if x["choreography"]["exit_anchor"]!=y["choreography"]["entry_anchor"]:
            raise ValueError("Anchor mismatch")
    for ch in board["chapters"]:
        ss=[s for s in scenes if s["chapter_id"]==ch["id"]]
        ch.update(video_start=ss[0]["video_start"],video_end=ss[-1]["video_end"],
                  duration_seconds=ss[-1]["video_end"]-ss[0]["video_start"],
                  audio_seconds=(ss[-1]["audio_end_frame"]-ss[0]["audio_start_frame"])/RATE,
                  extra_pause_seconds=sum(s["pad_samples"] for s in ss)/RATE)
    duration=frame/GRID
    board.update(edition="compact",timing_status="narration_aligned",approval_status="compact_timing_candidate",
                 narration_seconds=data["frames"]/RATE,added_visual_seconds=sum(s["pad_samples"] for s in scenes)/RATE,
                 target_duration_seconds=duration,script_hash=data["script_hash"],settings_hash=data["settings_hash"],
                 timestamp_file_sha256=raw_hash,identity=data["identity"],frame_grid_fps=GRID,
                 timing_policy="Measured compact PCM slices; 30fps grid exact at 60fps; scene-end padding only. Word cues use nearest-frame provider metadata, not acoustic forced alignment. Demonstration phases before transition; no legacy word cues.")
    schedules={fps:compile_board(board,trans["transitions"],fps) for fps in (30,60)}
    for fps,items in schedules.items():
        for s,clip in zip(scenes,items):
            if clip.frames!=(s["output_end_sample"]-s["output_start_sample"])*fps//RATE:
                raise ValueError("Grid/compiled schedule mismatch")
    outro=plan["proposed_outro_seconds"]
    report={"edition":"compact","status":"structural_candidate","identity":data["identity"],
            "timestamp_file_sha256":raw_hash,"scene_count":len(scenes),"groups":len(seen),
            "word_cues":sum(len(s["beats"][0]["cues"]) for s in scenes),"authored_cues":len(spec["cues"]),
            "visual_holds":len(holds),"holds":holds,"transition_count":len(trans["transitions"]),
            "minimum_settled_frames_30":min(frame_at(t["boundary"],30)-frame_at(t["motion_end"],30) for t in trans["transitions"]),
            "source_samples":data["frames"],"output_samples":frame*STEP,
            "runtime_excluding_outro_seconds":duration,"proposed_outro_seconds":outro,
            "runtime_including_outro_seconds":duration+outro,"within_target":1200<=duration+outro<=1500,
            "frames_30":frame,"frames_60":frame*2,
            "limitations":"Metadata-based word alignment, not listening/forced alignment. Readability, choreography, anchor pixels, music and outro require rendered review."}
    return board,trans,schedules,report


def main():
    from pipeline.project import project_dir,read_yaml, project_input, edition_dir
    from pipeline.generate_paced_narration import latest,validate_bundle
    from shared.narration.cache import write_json
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    root=project_dir(parser.parse_args().video_id)
    folder=latest(root,edition="compact")
    data=validate_bundle(root,folder,edition="compact")
    edition=edition_dir(root,"compact")
    board,trans,schedules,report=build(read_yaml(project_input(root,"storyboard.yaml")),
        json.loads((project_input(root,"transitions.json")).read_text()),json.loads((edition/"pacing_plan.json").read_text()),
        json.loads((edition/"word_cues.json").read_text()),data,sha256((folder/"timestamps.json").read_bytes()).hexdigest())
    out=folder/"alignment";out.mkdir(exist_ok=True)
    (out/"storyboard.yaml").write_text(yaml.safe_dump(board,sort_keys=False,allow_unicode=True))
    write_json(out/"transitions.json",trans)
    for fps,items in schedules.items():
        write_json(out/f"timing_plan_{fps}fps.json",{"fps":fps,"total_frames":sum(s.frames for s in items),"scenes":[asdict(s) for s in items]})
    write_json(out/"review_report.json",report)
    print(f"Compact alignment PASS: {report['scene_count']} scenes, {report['groups']} groups, {report['word_cues']} grounded cues, {report['visual_holds']} full holds, {report['transition_count']} handoffs.")
    print(f"30fps: {report['frames_30']} frames; 60fps: {report['frames_60']} frames.")
    print(f"Runtime: {report['runtime_including_outro_seconds']:.3f}s including proposed outro; target {'WITHIN' if report['within_target'] else 'REVIEW REQUIRED'}")
    print(f"Local candidate: {out}")
    print(report["limitations"])


if __name__=="__main__":
    main()
