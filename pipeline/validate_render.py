"""Check a previously rendered Manim scene; optionally render or extract QA frames."""
import argparse
import json
import subprocess

from pipeline.project import project_dir, read_yaml
from pipeline.render import render
from pipeline.normalize_render import validate_timing
from pipeline.render_profiles import add_profile_arguments, load_profile, locate_video


def validate_render(video_id, scene_id="s00", final=False, refresh=False, frames=False, resolution=None, fps=None):
    root = project_dir(video_id)
    matches = [s for s in read_yaml(root / "video.yaml")["scenes"] if s["id"] == scene_id]
    if len(matches) != 1:
        raise ValueError(f"Unknown registered scene: {scene_id}")
    profile = load_profile(not final, resolution, fps)
    if refresh:
        render(video_id, scene_id, preview=not final, resolution=resolution, fps=fps)
    folder = profile.media_dir(root, scene_id, not final)
    video = locate_video(folder, matches[0]["class"])
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)
    ]))
    streams = [s for s in info["streams"] if s["codec_type"] == "video"]
    duration = float(info["format"]["duration"])
    if len(streams) != 1 or duration <= 0 or min(streams[0]["width"], streams[0]["height"]) <= 0:
        raise ValueError("Invalid video stream or duration")
    profile.validate_stream(streams[0])
    validate_timing(video, profile)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(video),
                    "-map", "0:v:0", "-f", "null", "-"], check=True)
    stream = streams[0]
    print(f"{video}: {stream['width']}x{stream['height']}, {duration:.3f}s, {stream['avg_frame_rate']} fps ratio; decode PASS")
    if frames:
        from tempfile import mkdtemp
        out = root / "qa" / "generated"
        out.mkdir(parents=True, exist_ok=True)
        from pathlib import Path
        dest = Path(mkdtemp(prefix=scene_id + "-", dir=out))
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(video),
                        "-vf", "fps=2", str(dest / "frame-%04d.png")], check=True)
        if not list(dest.glob("frame-*.png")):
            raise RuntimeError("No QA frames extracted")
        print(f"Review extracted frames manually: {dest}")
    print("Visual quality and playback appearance still require manual review.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--scene", default="s00")
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--render", action="store_true")
    parser.add_argument("--frames", action="store_true")
    add_profile_arguments(parser)
    args = parser.parse_args()
    validate_render(args.video_id, args.scene, args.final, args.render, args.frames, args.resolution, args.fps)
