"""Check compact edition exact text, complete legacy mapping and runtime budget."""
import argparse
import json
import math
from pipeline.project import ROOT,project_dir,read_yaml
from shared.narration.script_parser import parse_script
from shared.narration.pacing import pause_plan


def validate_compact(root):
    folder=root/"editions/compact"
    plan=json.loads((folder/"pacing_plan.json").read_text())
    chapters=parse_script((folder/"script.md").read_text())
    old=parse_script((root/"script.md").read_text())
    legacy=read_yaml(root/"storyboard.yaml")
    config=read_yaml(ROOT/"config/pacing.yaml")
    expected={f"{c.id}_p{i:03d}":t for c in chapters for i,t in enumerate(c.paragraphs,1)}
    old_ids=[f"{c.id}_p{i:03d}" for c in old for i,_ in enumerate(c.paragraphs,1)]
    segments=plan["segments"]
    if plan["edition"]!="compact" or plan["target_minutes"]!=[20,25]:
        raise ValueError("Invalid compact edition")
    if [s["segment_id"] for s in segments]!=list(expected):
        raise ValueError("Compact spoken paragraph coverage mismatch")
    if [s["scene_id"] for s in segments]!=[s["id"] for s in legacy["scenes"]]:
        raise ValueError("Compact scene order mismatch")
    if [i for s in segments for i in s["legacy_paragraph_ids"]]!=old_ids:
        raise ValueError("Legacy paragraph coverage mismatch")
    for s,old_scene in zip(segments,legacy["scenes"]):
        if s["legacy_paragraph_ids"]!=[b["segment_id"] for b in old_scene["beats"]]:
            raise ValueError("Legacy scene mapping mismatch")
        if s["chapter_id"]!=old_scene["chapter_id"] or not s["segment_id"].startswith(s["chapter_id"]+"_"):
            raise ValueError("Chapter identity mismatch")
        if " ".join(g["text"] for g in s["groups"])!=expected[s["segment_id"]]:
            raise ValueError("Spoken text mismatch")
        if not s["required_on_screen_information"] or not all(t.strip() for t in s["required_on_screen_information"]):
            raise ValueError("Missing visual information requirement")
    groups=[g for s in segments for g in s["groups"]]
    pauses=pause_plan(groups,config)
    words=sum(len(t.split()) for t in expected.values())
    gap=math.fsum(t["target_seconds"] for t in pauses)
    ref=plan["legacy_reference"]
    speech=words*(ref["measured_narration_seconds"]-ref["inserted_silence_seconds"])/ref["words"]
    transitions=json.loads((root/"transitions.json").read_text())["transitions"]
    motion=math.fsum(t["boundary"]-t["start"] for t in transitions)
    estimate=speech+gap+motion+7.547+plan["proposed_outro_seconds"]
    checks={"words":words,"groups":len(groups),"scenes":len(segments),"legacy_paragraphs":len(old_ids),
            "visual_holds":sum(bool(g.get("visual_hold")) for g in groups),"minimum_gap_seconds":round(gap,2),
            "legacy_transition_seconds":round(motion,3),"estimated_speech_seconds":round(speech,3),
            "conservative_runtime_estimate_seconds":round(estimate,3)}
    for k,v in checks.items():
        if not math.isclose(v,plan["summary"][k],abs_tol=.001):
            raise ValueError(f"Stale summary: {k}")
    print(f"Compact edition PASS: {len(chapters)} chapters, {len(segments)} scenes, {words} words, {len(groups)} thought groups, {len(old_ids)} mapped legacy paragraphs.")
    print(f"Planning budget including outro: {estimate/60:.2f} min (not measured audio).")
    if not 1200<=estimate<=1500:
        print("WARNING: planning estimate outside 20–25 minute target; review after actual synthesis.")
    print("Structural coverage only; information equivalence, readability and animation timing require review.")
    return checks


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    validate_compact(project_dir(parser.parse_args().video_id))
