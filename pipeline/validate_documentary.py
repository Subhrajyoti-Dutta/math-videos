"""Validate the independent documentary editorial candidate; no synthesis/render."""
import argparse
import json
import re
from pathlib import Path
from pipeline.project import project_dir, read_yaml, project_input, edition_dir


def validate(root: Path):
    edition = edition_dir(root,"documentary")
    summary = json.loads((edition / "summary.json").read_text())
    chapters = [json.loads(p.read_text()) for p in sorted((edition / "chapters").glob("ch*.json"))]
    if [c["id"] for c in chapters] != [f"ch{i:02}" for i in range(1, 7)]:
        raise ValueError("Incomplete documentary chapters")
    register = read_yaml(project_input(root,"sources.yaml"))
    # Source register has multiple sections; recursively collect ID fields.
    def ids(obj):
        if isinstance(obj, dict):
            return ({obj["id"]} if isinstance(obj.get("id"), str) else set()) | set().union(*(ids(v) for v in obj.values()))
        if isinstance(obj, list):
            return set().union(*(ids(v) for v in obj))
        return set()
    known = ids(register)
    beats = [b for c in chapters for b in c["beats"]]
    if [b["id"] for b in beats] != [f"d{i:02}" for i in range(1, len(beats)+1)]:
        raise ValueError("Missing or duplicate beat IDs")
    if summary["edition"] != "documentary" or summary["status"] != "editorial_review":
        raise ValueError("Documentary must remain editorial review")
    script = (edition / "script.md").read_text()
    actual = re.findall(r"<!-- narration:start -->\n(.*?)\n<!-- narration:end -->", script, re.S)
    if actual != [b["narration"] for b in beats]:
        raise ValueError("Reading copy differs from canonical narration")
    board = (edition / "storyboard.md").read_text()
    words = holds = seconds = cues = 0
    prior_exit = "opening_black"
    for c in chapters:
        if not c["source_ids"] or not set(c["source_ids"]) <= known:
            raise ValueError(f"Unknown source reference in {c['id']}")
        for b in c["beats"]:
            if b["entry"] != prior_exit or not b["exit"] or not b["question"]:
                raise ValueError(f"Broken semantic handoff at {b['id']}")
            prior_exit = b["exit"]
            text = b["narration"]
            words += len(text.split())
            prior = -1
            hold_end = -1
            if not b["shots"]:
                raise ValueError("Missing visual plan")
            for shot in b["shots"]:
                cue, visual = shot["cue"], shot["visual"]
                index = text.find(cue)
                if text.count(cue) != 1 or index <= prior or index < hold_end:
                    raise ValueError(f"Missing, ambiguous, or out-of-order cue: {b['id']} {cue}")
                if not visual or cue not in board or visual not in board:
                    raise ValueError(f"Missing reading-copy direction: {b['id']}")
                prior = index
                cues += 1
                hold = shot["hold_after_seconds"]
                if not isinstance(hold, (int, float)) or not 0 <= hold <= 20:
                    raise ValueError("Invalid editorial hold")
                if hold:
                    phrase = shot.get("pause_after", "")
                    pos = text.find(phrase, index)
                    if not phrase or pos < 0 or phrase[-1] not in ".!?" or phrase not in board:
                        raise ValueError(f"Invalid observation hold: {b['id']}")
                    hold_end = pos + len(phrase)
                    holds += 1
                    seconds += hold
    if prior_exit != "outro_bridge":
        raise ValueError("Missing ending bridge")
    actual_counts = (words, len(beats), cues, holds, seconds)
    expected_counts = tuple(summary[k] for k in ("words", "beats", "shot_cues", "observation_holds", "observation_seconds"))
    if actual_counts != expected_counts:
        raise ValueError(f"Documentary summary mismatch: {actual_counts} != {expected_counts}")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    args = parser.parse_args()
    s = validate(project_dir(args.video_id))
    print(f"Documentary editorial PASS: {s['words']} words, {s['beats']} beats, {s['shot_cues']} shot cues, "
          f"{s['observation_holds']} observation holds ({s['observation_seconds']}s planned).")
    print("Structural editorial validation only; no audio, measured timings or render approval.")


if __name__ == "__main__":
    main()
