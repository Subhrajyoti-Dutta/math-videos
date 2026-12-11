import argparse
import fcntl
from contextlib import contextmanager
import os
import sys
from pipeline.project import ROOT, project_dir, read_yaml
from pipeline.render_profiles import add_profile_arguments, load_profile, locate_video
from shared.core.theme import project_theme_path, load_theme
from pipeline.normalize_render import normalize_video
from pipeline.render_progress import run_logged,say,scene_progress


@contextmanager
def output_lock(folder):
    # Fedora/Linux: release automatically if process exits; lock inode stays local.
    with (folder / '.render.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError(f'Render already active for {folder}') from exc
        try:
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def positive_int(value, name):
    if type(value) is not int or value < 1:
        raise ValueError(f'{name} must be a positive integer')
    return value


def render(video_id, scene_id, preview=False, resolution=None, fps=None, *,
           profile=None, threads=None, log_path=None, cancel_event=None):
    root = project_dir(video_id)
    manifest = read_yaml(root / "video.yaml")
    scenes = manifest["scenes"]
    matches = [s for s in scenes if s["id"] == scene_id]
    if len(matches) != 1:
        raise ValueError(f"Scene {scene_id} is not registered as renderable")
    scene = matches[0]
    if manifest.get("narration_migration") == "pending" and scene.get("kind") != "diagnostic":
        raise ValueError("Production rendering blocked until revised narration and storyboard are realigned")
    source = (root / scene["file"]).resolve()
    if not source.is_relative_to(root.resolve()) or not source.is_file():
        raise ValueError("Invalid scene source")
    profile = profile or load_profile(preview, resolution, fps)
    out = profile.media_dir(root, scene_id, preview)
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
    theme_path = project_theme_path(root, manifest)
    env.pop("MATH_VIDEO_THEME", None)
    env["MATH_VIDEO_RENDER_DIR"] = str(out)
    env["MATH_VIDEO_PROJECT_DIR"] = str(root)
    env["MATH_VIDEO_SCENE_ID"] = scene_id
    env["PYTHONPATH"] = str(source.parent) + os.pathsep + env["PYTHONPATH"]
    if theme_path is not None:
        load_theme(theme_path)
        env["MATH_VIDEO_THEME"] = str(theme_path)
    if threads is not None:
        threads = positive_int(threads, "threads_per_worker")
        for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
            env[name] = str(threads)
    cmd = [sys.executable, "-m", "manim", "--config_file", str(ROOT / "manim.cfg"),
           *profile.manim_args(), "--media_dir", str(out), str(source), scene["class"]]
    if scene.get("timed"):
        cmd.insert(cmd.index("--media_dir"), "--disable_caching")
    say(f"{scene_id}: render profile {profile.tag}")
    with scene_progress(scene_id), output_lock(out):
        (out / 'timing_report.json').unlink(missing_ok=True)
        for edge in ('entry', 'exit'):
            (out / (edge + '_anchor.json')).unlink(missing_ok=True)
        # Single-scene renders use the same fixed-width monitor as batches.
        run_logged(cmd,cwd=ROOT,env=env,log_path=log_path if log_path is not None else out/"render.log",
                   label=scene_id,cancel_event=cancel_event)
        video = locate_video(out, scene["class"])
        normalize_video(video, profile)
        if scene.get('timed'):
            from pipeline.timing_plan import verify_rendered
            verify_rendered(root, scene_id, profile, preview)
    return video


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("video_id")
    parser.add_argument("--scene", required=True)
    parser.add_argument("--preview", action="store_true")
    add_profile_arguments(parser)
    args = parser.parse_args()
    render(args.video_id, args.scene, args.preview, args.resolution, args.fps)
