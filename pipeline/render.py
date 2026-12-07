import argparse
import os
import subprocess
import sys
from pipeline.project import ROOT, project_dir, read_yaml
from pipeline.render_profiles import add_profile_arguments, load_profile, locate_video


def render(video_id, scene_id, preview=False, resolution=None, fps=None):
    root = project_dir(video_id)
    scenes = read_yaml(root / "video.yaml")["scenes"]
    matches = [s for s in scenes if s["id"] == scene_id]
    if len(matches) != 1:
        raise ValueError(f"Scene {scene_id} is not registered as renderable")
    scene = matches[0]
    source = (root / scene["file"]).resolve()
    if not source.is_relative_to(root.resolve()) or not source.is_file():
        raise ValueError("Invalid scene source")
    profile = load_profile(preview, resolution, fps)
    out = profile.media_dir(root, scene_id, preview)
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
    cmd = [sys.executable, "-m", "manim", "--config_file", str(ROOT / "manim.cfg"),
           *profile.manim_args(), "--media_dir", str(out), str(source), scene["class"]]
    print(f"Render profile: {profile.tag}", flush=True)
    subprocess.run(cmd, cwd=ROOT, env=env, check=True)
    video = locate_video(out, scene["class"])
    print(f"Rendered: {video}")
    return video


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("video_id")
    parser.add_argument("--scene", required=True)
    parser.add_argument("--preview", action="store_true")
    add_profile_arguments(parser)
    args = parser.parse_args()
    render(args.video_id, args.scene, args.preview, args.resolution, args.fps)
