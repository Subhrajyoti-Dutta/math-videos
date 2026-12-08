"""Validate a settled visual handoff between two independently rendered scenes."""
import argparse
import json
from pathlib import Path
from pipeline.output_versions import new_version, is_version_name
import subprocess

import numpy as np
from PIL import Image

from pipeline.project import project_dir, read_yaml
from pipeline.normalize_render import probe, inspect
from pipeline.render_profiles import load_profile, add_profile_arguments, locate_video
from shared.narration.cache import write_json


def compare_states(a, b, profile):
    for record, edge in ((a, "exit"), (b, "entry")):
        if record["edge"] != edge:
            raise ValueError("Incorrect anchor edge")
        if record["resolution"] != [profile.width, profile.height] or record["fps"] != profile.fps:
            raise ValueError("Anchor render profile mismatch")
    for key in ("anchor", "digest", "object_ids"):
        if a[key] != b[key]:
            raise ValueError(f"Anchor {key} mismatch")


def edge_frames(path, profile, last=False, count=3):
    data = probe(path)
    inspect(data, profile, exact=True)
    n = len(data["packets"])
    if n < count:
        raise ValueError("Clip too short for settled boundary check")
    first = n-count if last else 0
    # Seek at or just before the desired presentation timestamp, never after it.
    seconds_us = first*1_000_000 // profile.fps
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-threads", "1",
           "-ss", f"{seconds_us/1_000_000:.6f}", "-i", str(path),
           "-map", "0:v:0", "-frames:v", str(count), "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-threads", "1", "pipe:1"]
    raw = subprocess.check_output(cmd)
    if len(raw) != count*profile.width*profile.height*3:
        raise ValueError("Could not decode all boundary frames")
    return np.frombuffer(raw, dtype=np.uint8).reshape(count, profile.height, profile.width, 3)


def difference(a, b):
    if a.shape != b.shape:
        raise ValueError("Frame dimensions differ")
    d = np.abs(a.astype(np.int16)-b.astype(np.int16))
    return {"mean_absolute": float(d.mean()),
            "fraction_pixels_gt_12": float((d.max(axis=-1)>12).mean())}


def verify_metrics(metrics, *, mean_limit=.8, fraction_limit=.005):
    if metrics["mean_absolute"] > mean_limit or metrics["fraction_pixels_gt_12"] > fraction_limit:
        raise ValueError(f"Visible discontinuity: {metrics}")


def validate_transition(video_id, from_scene, to_scene, *, preview=True, resolution=None, fps=None):
    root = project_dir(video_id)
    profile = load_profile(preview, resolution, fps)
    scenes = {s["id"]: s for s in read_yaml(root/"video.yaml")["scenes"]}
    if from_scene == to_scene or from_scene not in scenes or to_scene not in scenes:
        raise ValueError("Two distinct registered scenes required")
    af, bf = (profile.media_dir(root, s, preview) for s in (from_scene, to_scene))
    a, b = (locate_video(f, scenes[s]["class"]) for f, s in ((af, from_scene), (bf, to_scene)))
    exit_state = json.loads((af/"exit_anchor.json").read_text())
    entry_state = json.loads((bf/"entry_anchor.json").read_text())
    parent = root/"qa"/"generated"
    parent.mkdir(parents=True, exist_ok=True)
    dest = new_version(parent,prefix=f"transition-{from_scene}-{to_scene}-",legacy_prefix=f"transition-{from_scene}-{to_scene}-")
    report = {"from_scene": from_scene, "to_scene": to_scene, "profile": profile.tag,
              "anchor": exit_state["anchor"], "passed": False}
    try:
        compare_states(exit_state, entry_state, profile)
        outgoing, incoming = edge_frames(a, profile, last=True), edge_frames(b, profile)
        for name, frames in (("out", outgoing), ("in", incoming)):
            for i, frame in enumerate(frames):
                Image.fromarray(frame).save(dest/f"{name}-{i+1}.png")
        metrics = {"boundary": difference(outgoing[-1], incoming[0]),
                   "outgoing_settle": difference(outgoing[0], outgoing[-1]),
                   "incoming_settle": difference(incoming[0], incoming[-1])}
        report["metrics"] = metrics
        for name, result in metrics.items():
            try:
                verify_metrics(result)
            except ValueError as exc:
                raise ValueError(f"{name}: {exc}") from exc
        report["passed"] = True
        print(f"Transition PASS: {from_scene} -> {to_scene}, anchor {exit_state['anchor']}")
        print(json.dumps(metrics, indent=2))
    except Exception as exc:
        report["error"] = str(exc)
        raise
    finally:
        write_json(dest/"report.json", report)
        print(f"Boundary QA: {dest}")
    print("Settled anchor state and decoded boundary frames passed; motion and teaching quality require playback review.")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--from", dest="from_scene", required=True)
    parser.add_argument("--to", dest="to_scene", required=True)
    parser.add_argument("--final", action="store_true")
    add_profile_arguments(parser)
    args = parser.parse_args()
    validate_transition(args.video_id, args.from_scene, args.to_scene, preview=not args.final,
                        resolution=args.resolution, fps=args.fps)


if __name__ == "__main__":
    main()
