"""Check script/outline consistency and registered source references (offline)."""
import argparse
import re
from pipeline.project import project_dir, read_yaml, project_input
from shared.narration.script_parser import parse_script


def validate_content(root):
    script = (project_input(root,"script.md")).read_text(encoding="utf-8")
    chapters = parse_script(script)
    sources = read_yaml(project_input(root,"sources.yaml"))["sources"]
    index = {s["id"]: s for s in sources}
    if len(index) != len(sources):
        raise ValueError("Duplicate source IDs")
    references = re.findall(r"^\*\*Claim sources \(not spoken\):\*\* ([^.]+)\.", script, re.M)
    if len(references) != len(chapters):
        raise ValueError("Each chapter requires one claim-source declaration")
    for group in references:
        for ref in map(str.strip, group.split(",")):
            if ref not in index or not index[ref].get("url"):
                raise ValueError(f"Missing source URL or ID: {ref}")
            if index[ref].get("audit_status") in {"pending", "unverified", "missing_direct_link"}:
                raise ValueError(f"Unverified narration source: {ref}")
    print(f"Script: {len(chapters)} chapters, {sum(len(p.split()) for c in chapters for p in c.paragraphs)} spoken words; source IDs PASS")
    outline_path = project_input(root,"outline.md")
    manifest = read_yaml(root / "video.yaml")
    if outline_path.exists():
        outline = outline_path.read_text(encoding="utf-8")
        ids = re.findall(r"^- Chapter ID: \x60(ch\d+)\x60", outline, re.M)
        if ids != [c.id for c in chapters]:
            raise ValueError("Outline and script chapter order differ")
        minutes = [int(x) for x in re.findall(r"^- Editorial duration: (\d+) minutes?", outline, re.M)]
        if len(minutes) != len(chapters) or sum(minutes) * 60 != manifest.get("target_duration_seconds"):
            raise ValueError("Outline and manifest duration differ")
        print(f"Outline and target duration: {sum(minutes)} minutes PASS")
    storyboard = read_yaml(project_input(root,"storyboard.yaml"))
    from pipeline.validate_storyboard import validate_choreography, validate_transition_file
    validate_choreography(storyboard)
    validate_transition_file(storyboard, project_input(root,"storyboard.yaml").parent)
    estimated = sum(s.get("estimated_seconds", 0) for s in storyboard["scenes"])
    if estimated != manifest.get("target_duration_seconds"):
        if storyboard.get("timing_status") != "provisional":
            raise ValueError("Nonprovisional storyboard duration does not match target")
        print(f"WARNING: provisional storyboard is {estimated}s; target {manifest.get('target_duration_seconds')}s. Reconcile at storyboard stage.")
    if manifest.get("editorial_pacing_plan"):
        from pipeline.validate_pacing_plan import validate_plan
        validate_plan(root)
    if manifest.get("narration_migration") == "pending":
        print("WARNING: storyboard timing belongs to legacy Ava narration; revised script requires regeneration and realignment.")
    print("Source mapping verified structurally, not a fresh factual or citation-content audit.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    validate_content(project_dir(parser.parse_args().video_id))
