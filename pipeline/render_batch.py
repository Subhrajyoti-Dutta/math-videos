"""Bounded parallel scene rendering: one independent Manim subprocess per job."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from pipeline.output_versions import new_version, is_version_name
from pipeline.render_retention import family_lock,prune_versions
import json
import subprocess
import time
import threading

from pipeline.project import ROOT, project_dir, read_yaml
from pipeline.render import render, positive_int
from pipeline.normalize_render import validate_timing
from pipeline.render_progress import say,scene_progress
from pipeline.render_profiles import add_profile_arguments, load_profile
from shared.narration.cache import write_json


def select_scenes(manifest, requested=None):
    registered = manifest["scenes"]
    ids = [s["id"] for s in registered]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate registered scene IDs")
    if requested is None:
        chosen = [s["id"] for s in registered
                  if s.get("kind") != "diagnostic" and s["id"] != "s00"]
    else:
        chosen = list(requested)
        if len(set(chosen)) != len(chosen):
            raise ValueError("Duplicate requested scene IDs")
        if set(chosen) - set(ids):
            raise ValueError(f"Unregistered scenes: {sorted(set(chosen) - set(ids))}")
    if not chosen:
        raise ValueError("No renderable scenes selected; production scenes are not registered yet")
    # Keep path/log identifiers safe.
    if any(not isinstance(s, str) or not s.isascii() or not s.replace("_", "").isalnum() for s in chosen):
        raise ValueError("Invalid scene ID")
    return chosen


def probe_profile(video, profile):
    data = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_streams",
        "-show_format", "-of", "json", str(video)
    ]))
    if len(data["streams"]) != 1 or float(data["format"]["duration"]) <= 0:
        raise ValueError("Invalid rendered video")
    profile.validate_stream(data["streams"][0])
    validate_timing(video, profile)


def render_worker_settings(workers=None, *, settings=None):
    """Resolve the shared process budget and per-worker numerical threads."""
    if settings is None:
        settings = read_yaml(ROOT / "config/rendering.yaml")
    return (positive_int(settings["workers"] if workers is None else workers, "workers"),
            positive_int(settings["threads_per_worker"], "threads_per_worker"))


def execute_jobs(scene_ids, workers, job, *, cancel_event=None, fail_fast=False):
    """Orchestrate independent subprocess jobs; return results in requested order."""
    positive_int(workers, "workers")
    results = {}
    if fail_fast and cancel_event is None:
        raise ValueError("Fail-fast requires a shared cancellation event")
    def monitored_job(sid):
        with scene_progress(sid):
            return job(sid)
    with ThreadPoolExecutor(max_workers=min(workers, len(scene_ids))) as pool:
        pending = {pool.submit(monitored_job, sid): sid for sid in scene_ids}
        try:
            for future in as_completed(pending):
                sid = pending[future]
                try:
                    results[sid] = {"scene": sid, "ok": True, **future.result()}
                except Exception as exc:
                    results[sid] = {"scene": sid, "ok": False, "error": str(exc)}
                if not results[sid]["ok"]:
                    say(results[sid]["error"])
                    if fail_fast and not cancel_event.is_set():
                        say("Connected preview cannot be assembled; cancelling remaining render jobs.")
                        cancel_event.set()
        except KeyboardInterrupt:
            if cancel_event is not None:
                cancel_event.set()
            for future in pending:
                future.cancel()
            raise
    return [results[sid] for sid in scene_ids]


def render_batch(video_id, *, requested=None, preview=False, resolution=None, fps=None, workers=None):
    root = project_dir(video_id)
    settings = read_yaml(ROOT / "config/rendering.yaml")
    workers, threads = render_worker_settings(workers, settings=settings)
    profile = load_profile(preview, resolution, fps, settings=settings)
    chosen = select_scenes(read_yaml(root / "video.yaml"), requested)
    parent = root / "qa" / "generated"
    parent.mkdir(parents=True, exist_ok=True)
    with family_lock(parent,"batch-"):
        out = new_version(parent,prefix="batch-",legacy_prefix="batch-")
        print(f"{len(chosen)} scenes | up to {min(workers, len(chosen))} parallel Manim processes | {profile.tag}", flush=True)

        cancel_event=threading.Event()

        def job(sid):
            started = time.monotonic()
            log = out / (sid + ".log")
            try:
                video = render(video_id, sid, preview, profile=profile, threads=threads, log_path=log, cancel_event=cancel_event)
                probe_profile(video, profile)
            except Exception as exc:
                raise RuntimeError(f"{exc}; log: {log}") from exc
            return {"video": str(video), "log": str(log),
                    "elapsed_seconds": round(time.monotonic()-started, 3)}

        results = execute_jobs(chosen, workers, job,cancel_event=cancel_event)
        report = {"video_id": video_id, "profile": profile.tag, "preview": preview,
                  "workers": workers, "threads_per_worker": threads,
                  "checked_at": datetime.now(timezone.utc).isoformat(),
                  "results": results, "passed": all(r["ok"] for r in results)}
        write_json(out / "report.json", report)
        if report["passed"]:
            prune_versions(parent,"batch",prefix="batch-")
        print(f"Batch report: {out / 'report.json'}")
        return report



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--scenes", nargs="+", help="Explicit registered IDs, including diagnostic scenes")
    group.add_argument("--all", action="store_true", help="All registered production scenes, excluding diagnostics")
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--workers", type=int, help="Override concurrent Manim processes")
    add_profile_arguments(parser)
    args = parser.parse_args()
    report = render_batch(args.video_id, requested=args.scenes, preview=args.preview,
                          resolution=args.resolution, fps=args.fps, workers=args.workers)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
