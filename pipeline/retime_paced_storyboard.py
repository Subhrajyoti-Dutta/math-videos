"""Build a local Andrew-aligned storyboard, retaining legacy semantic scene identities.

Never publish new timings into tracked production files automatically.
"""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re
import yaml

from pipeline.project import project_dir,read_yaml, project_input
from pipeline.generate_paced_narration import latest,validate_bundle
from pipeline.validate_storyboard import validate, ms, valid_cue
from shared.core.timing import compile_board
from shared.narration.cache import write_json


def norm(text):
    return re.sub(r"[^a-z0-9]+"," ",text.lower()).strip()


def match_cue(seg,phrase,old_cue,old_beat):
    """Use actual TTS boundary words, disambiguate by relative occurrence in old beat."""
    target=norm(phrase); candidates=[]
    for i,w in enumerate(seg["words"]):
        phrase_now=""
        for next_word in seg["words"][i:i+12]:
            phrase_now=(phrase_now+" "+norm(next_word["word"])).strip()
            if phrase_now==target or (phrase_now.startswith(target+" ") and i==len(seg["words"])-1):
                candidates.append(ms(w["start"]));break
            if not target.startswith(phrase_now):break
        else:continue
    if not candidates:
        # Legacy metadata occasionally contains multiword tokens.
        candidates=[ms(w["start"]) for w in seg["words"] if target in norm(w["word"]).split()]
    if not candidates:
        raise ValueError(f"Unmatched cue {seg['id']}: {phrase}")
    relative=(old_cue["source_seconds"]-old_beat["source_start"])/max(.001,old_beat["source_end"]-old_beat["source_start"])
    expected=seg["start"]+relative*seg["duration"]
    return min(set(candidates),key=lambda c:abs(c/1000-expected))


def retime(legacy,old_transitions,data,raw_hash):
    board=deepcopy(legacy);transitions=deepcopy(old_transitions)
    by_id={s["id"]:s for s in data["segments"]}
    groups={}
    next_group={}
    for i,g in enumerate(data["groups"]):
        groups.setdefault(g["segment_id"],[]).append(g)
        next_group[g["id"]]=data["groups"][i+1] if i+1<len(data["groups"]) else None
    final=0;source=0;pauses=0
    # Retain reserved outgoing transition windows; absorb other old holds into newly authored narration gaps.
    # Preserve the last scene's full concluding hold. Round only final end up to a whole second for legacy validator.
    for i,(old,scene) in enumerate(zip(legacy["scenes"],board["scenes"])):
        ids=[b["segment_id"] for b in scene["beats"]]
        a=ms(by_id[ids[0]]["start"])
        b=ms(by_id[legacy["scenes"][i+1]["beats"][0]["segment_id"]]["start"]) if i+1<len(board["scenes"]) else ms(data["duration_seconds"])
        if a!=source:raise ValueError("Gap or overlap in source coverage")
        if i<len(transitions["transitions"]):
            t=transitions["transitions"][i]
            motion=ms(t["motion_end"])-ms(t["start"])
            settle=ms(t["boundary"])-ms(t["motion_end"])
            pause=motion+settle
        else:
            pause=ms(old["extra_pause_seconds"])
            pause+=(-(final+b-a+pause))%1000
        end=final+b-a+pause
        scene.update(audio_start=a/1000,audio_end=b/1000,video_start=final/1000,video_end=end/1000,
                     duration_seconds=(end-final)/1000,estimated_seconds=round(end/1000)-round(final/1000),
                     pause_start=(final+b-a)/1000,extra_pause_seconds=pause/1000)
        for oldbeat,beat in zip(old["beats"],scene["beats"]):
            seg=by_id[beat["segment_id"]];x=ms(seg["start"]);y=x+ms(seg["duration"])
            beat.update(source_start=x/1000,source_end=y/1000,video_start=(final+x-a)/1000,
                        video_end=(final+y-a)/1000,first_word_video=(final+ms(seg["words"][0]["start"])-a)/1000,
                        narration=seg["text"])
            for oc,c in zip(oldbeat["cues"],beat["cues"]):
                tms=match_cue(seg,c["phrase"],oc,oldbeat)
                c.update(source_seconds=tms/1000,video_seconds=(final+tms-a)/1000)
                if not valid_cue(seg,c):raise ValueError(f"Invalid matched cue {seg['id']} {c['phrase']}")
            # Expose editorial silence windows with measured word endpoints.
            holds=[]
            for g in groups[seg["id"]]:
                if not g["editorial"]["phases"]:continue
                start=max(w["start"]+w["duration"] for w in g["words"])
                nextg=next_group[g["id"]]
                stop=nextg["words"][0]["start"] if nextg else data["duration_seconds"]
                # At a scene cut the next speech lead belongs to the next scene.
                # Reserve the complete demonstration in the outgoing scene;
                # a shortfall is exposed for review, not hidden inside the transition.
                stop=min(stop,b/1000)
                available=max(0.,stop-start)
                holds.append({"group_id":g["id"],"start":round(final/1000+start-a/1000,3),
                              "end":round(final/1000+max(start,stop)-a/1000,3),
                              "planned_seconds":g["editorial"]["target_seconds"],
                              "available_seconds":round(available,3),
                              "review_shortfall_seconds":round(max(0.,g["editorial"]["target_seconds"]-available),3),
                              "phases":g["editorial"]["phases"]})
            beat["editorial_holds"]=holds
        lookup={b["segment_id"]:b for b in scene["beats"]}
        for shot in scene["choreography"]["shots"]:
            shot["start"]=lookup[shot["segments"][0]]["video_start"]
            shot["end"]=lookup[shot["segments"][-1]]["video_end"]
        if i<len(transitions["transitions"]):
            t.update(start=(end-pause)/1000,motion_end=(end-settle)/1000,boundary=end/1000)
        final=end;source=b;pauses+=pause
    for ch in board["chapters"]:
        ss=[s for s in board["scenes"] if s["chapter_id"]==ch["id"]]
        ch.update(video_start=ss[0]["video_start"],video_end=ss[-1]["video_end"],
                  duration_seconds=(ms(ss[-1]["video_end"])-ms(ss[0]["video_start"]))/1000,
                  audio_seconds=(ms(ss[-1]["audio_end"])-ms(ss[0]["audio_start"]))/1000,
                  extra_pause_seconds=sum(ms(s["extra_pause_seconds"]) for s in ss)/1000)
    board.update(timing_status="narration_aligned",approval_status="andrew_timing_review",
                 narration_seconds=source/1000,added_visual_seconds=pauses/1000,target_duration_seconds=final//1000,
                 script_hash=data["script_hash"],settings_hash=data["settings_hash"],timestamp_file_sha256=raw_hash,
                 timing_policy="Measured Andrew PCM and word boundaries; editorial gaps embedded in audio, retain transition windows plus concluding hold. Runtime is a review candidate, not final approved duration. Outro not included.")
    return board,transitions


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    args=parser.parse_args();root=project_dir(args.video_id);folder=latest(root)
    data=validate_bundle(root,folder)
    board,transitions=retime(read_yaml(project_input(root,"storyboard.yaml")),json.loads((project_input(root,"transitions.json")).read_text()),data,
                             sha256((folder/"timestamps.json").read_bytes()).hexdigest())
    out=folder/"alignment";out.mkdir(exist_ok=True)
    (out/"storyboard.yaml").write_text(yaml.safe_dump(board,sort_keys=False,allow_unicode=True))
    write_json(out/"transitions.json",transitions)
    validate(out/"storyboard.yaml",folder/"timestamps.json",project_input(root,"sources.yaml"))
    for fps in (30,60):
        schedules=compile_board(board,transitions["transitions"],fps)
        print(f"{fps}fps: {sum(s.frames for s in schedules)} frames")
    holds=[h for s in board["scenes"] for b in s["beats"] for h in b["editorial_holds"]]
    shortfalls=[h for h in holds if h["review_shortfall_seconds"]>.05]
    write_json(out/"review_report.json",{"status":"candidate","narration_seconds":board["narration_seconds"],
               "transition_and_final_hold_seconds":board["added_visual_seconds"],
               "runtime_seconds_excluding_outro":board["target_duration_seconds"],
               "visual_hold_count":len(holds),"hold_shortfalls":shortfalls,
               "requires_visual_review":True})
    print(f"Visual holds: {len(holds)}; {len(shortfalls)} need review for available time")
    print(f"Andrew timing candidate: {out/'storyboard.yaml'}")
    print("Review runtime, holds and transition playback before promoting. Legacy tracked files untouched. Outro excluded.")


if __name__=="__main__":
    main()
