import argparse
import os
import subprocess
import sys
from pipeline.project import ROOT, project_dir, read_yaml

def render(video_id, scene_id, preview=False):
    root = project_dir(video_id)
    scenes = read_yaml(root / "video.yaml")["scenes"]
    matches = [s for s in scenes if s["id"] == scene_id]
    if len(matches) != 1:
        raise ValueError(f"Scene {scene_id} is not registered as renderable")
    scene = matches[0]
    source = (root / scene["file"]).resolve()
    if not source.is_relative_to(root.resolve()) or not source.is_file():
        raise ValueError("Invalid scene source")
    out = root / ("previews" if preview else "renders") / scene_id
    out.mkdir(parents=True, exist_ok=True)
    settings = read_yaml(ROOT / "config/rendering.yaml")
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
    cmd = [sys.executable, "-m", "manim",
           "-q" + settings["preview_quality" if preview else "final_quality"],
           "--renderer", settings["renderer"], "--media_dir", str(out)]
    if not preview:
        cmd += ["-r", f"{settings['width']},{settings['height']}", "--fps", str(settings["fps"])]
    cmd += [str(source), scene["class"]]
    subprocess.run(cmd, cwd=ROOT, env=env, check=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("video_id")
    parser.add_argument("--scene", required=True)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    render(args.video_id, args.scene, args.preview)
