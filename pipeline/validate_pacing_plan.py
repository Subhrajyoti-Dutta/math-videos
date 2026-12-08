"""Check exact editorial coverage before new narration generation."""
import argparse
import json
import re
from pipeline.project import ROOT, project_dir, read_yaml, project_input
from shared.narration.script_parser import parse_script
from shared.narration.pacing import pause_plan


def validate_plan(root, plan=None):
    if plan is None:
        plan=json.loads((project_input(root,"pacing_plan.json")).read_text(encoding="utf-8"))
    if plan["schema"]!=1 or plan["status"]!="editorial_draft":
        raise ValueError("Unsupported editorial plan")
    chapters=parse_script((project_input(root,"script.md")).read_text(encoding="utf-8"))
    expected={f"{c.id}_p{i:03d}":t for c in chapters for i,t in enumerate(c.paragraphs,1)}
    segments=plan["segments"]
    if [s["segment_id"] for s in segments]!=list(expected):
        raise ValueError("Editorial plan missing, duplicate or reordered paragraphs")
    if plan["chapters"]!=[{"id":c.id,"paragraphs":len(c.paragraphs)} for c in chapters]:
        raise ValueError("Editorial chapter coverage mismatch")
    board=read_yaml(project_input(root,"storyboard.yaml"))
    beats={b["segment_id"]:(s["id"],b) for s in board["scenes"] for b in s["beats"]}
    config=read_yaml(ROOT/"config/pacing.yaml")
    def norm(text):
        return re.sub(r"[^a-z0-9]+"," ",text.lower()).strip()
    groups=[]
    for s in segments:
        sid=s["segment_id"]
        if sid not in beats or s["scene_id"]!=beats[sid][0]:
            raise ValueError(f"{sid}: legacy scene identity mismatch")
        if not s["groups"] or any(not g["text"].strip() or not g["visual_intent"].strip() for g in s["groups"]):
            raise ValueError(f"{sid}: empty thought group or direction")
        joined=" ".join(g["text"] for g in s["groups"])
        if joined!=expected[sid]:
            raise ValueError(f"{sid}: spoken text mismatch")
        for cue in beats[sid][1]["cues"]:
            if norm(cue["phrase"]) in norm(beats[sid][1]["narration"]) and norm(cue["phrase"]) not in norm(joined):
                raise ValueError(f"{sid}: existing cue phrase lost")
        groups.extend(s["groups"])
    compiled=pause_plan(groups,config)
    summary={"segments":len(segments),"groups":len(groups),"visual_holds":sum(bool(g.get("visual_hold")) for g in groups),
             "extended_holds":sum(r["review_required"] for r in compiled),
             "planned_minimum_gap_seconds":round(sum(r["target_seconds"] for r in compiled),2),
             "words":sum(len(t.split()) for t in expected.values())}
    for key,value in summary.items():
        if plan["summary"][key]!=value:
            raise ValueError(f"Stale editorial summary: {key}")
    print(f"Editorial pacing PASS: {len(chapters)} chapters, {summary['segments']} paragraphs, {summary['groups']} thought groups, {summary['visual_holds']} visual holds.")
    print(f"Planned minimum gaps {summary['planned_minimum_gap_seconds']:.2f}s (includes natural speech gaps; not extra silence or measured runtime).")
    print("New narration and timing migration still required; editorial estimates are not rendered timings.")
    return summary


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    validate_plan(project_dir(parser.parse_args().video_id))
