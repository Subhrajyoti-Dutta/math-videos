"""Run saved checks, with a durable local QA report. No audio or video regeneration by default."""
import argparse
from datetime import datetime, timezone
import subprocess
import sys

from pipeline.project import ROOT, project_dir, read_yaml, project_input, edition_dir
from pipeline.render_profiles import add_profile_arguments
from shared.narration.cache import write_json


def active_stages(root,manifest):
    if manifest.get('preferred_next_edition') in ('documentary','editions/documentary'):
        stages={'environment','project','tests','documentary'}
        if (root/'data/computation.yaml').is_file():
            stages.add('math')
        return stages
    return None  # Older projects retain their original validation suite.


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--stage", choices=("active", "all", "documentary", "environment", "project", "content", "tests", "render", "narration", "storyboard", "math", "timing", "pacing", "andrew", "compact", "compact-audio", "compact-timing", "outro"), default="active", help="Active edition by default; all also includes historical checks")
    parser.add_argument("--scene", default="s00")
    parser.add_argument("--render", action="store_true", help="Render selected scene before checking")
    parser.add_argument("--frames", action="store_true", help="Extract preview frames for manual QA")
    parser.add_argument("--final", action="store_true", help="Validate the final render profile rather than preview")
    add_profile_arguments(parser)
    args = parser.parse_args()
    root = project_dir(args.video_id)
    selected=active_stages(root,read_yaml(root/"video.yaml")) if args.stage=="active" else None
    out = root / "qa" / "generated"
    out.mkdir(parents=True, exist_ok=True)
    commands = {
        "environment": ["-m", "pipeline.validate_environment"],
        "project": ["-m", "pipeline.validate", args.video_id],
        "content": ["-m", "pipeline.validate_content", args.video_id],
        "tests": ["-m", "pytest", "-q"],
        "render": ["-m", "pipeline.validate_render", args.video_id, "--scene", args.scene] + (["--render"] if args.render else []) + (["--frames"] if args.frames else []),
        "narration": ["-m", "pipeline.validate_narration", args.video_id],
    }
    if args.final:
        commands["render"].append("--final")
    if args.resolution is not None:
        commands["render"] += ["--resolution", str(args.resolution)]
    if args.fps is not None:
        commands["render"] += ["--fps", str(args.fps)]
    if args.stage == "storyboard" or read_yaml(project_input(root,"storyboard.yaml")).get("timing_status") == "narration_aligned":
        commands["storyboard"] = ["-m", "pipeline.validate_storyboard", args.video_id]
    if args.stage == "math" or (root / "data/computation.yaml").is_file():
        commands["math"] = ["-m", "pipeline.math_data", args.video_id, "--validate"]
    if args.stage == "timing" or read_yaml(project_input(root,"storyboard.yaml")).get("timing_status") == "narration_aligned":
        cmd = ["-m", "pipeline.timing_plan", args.video_id]
        if args.final:
            cmd.append("--final")
        if args.resolution is not None:
            cmd += ["--resolution", str(args.resolution)]
        if args.fps is not None:
            cmd += ["--fps", str(args.fps)]
        commands["timing"] = cmd
    if args.stage == "pacing" or (project_input(root,"pacing_plan.json")).is_file():
        commands["pacing"] = ["-m", "pipeline.validate_pacing_plan", args.video_id]
    if args.stage == "andrew":
        commands["andrew"] = ["-m", "pipeline.generate_paced_narration", args.video_id, "--validate"]
    if (edition_dir(root,"compact")/"pacing_plan.json").is_file():
        commands["compact"] = ["-m", "pipeline.validate_compact_edition", args.video_id]
    if args.stage == "compact-audio":
        commands["compact-audio"] = ["-m", "pipeline.generate_paced_narration", args.video_id, "--edition", "compact", "--validate"]
    if args.stage == "compact-timing":
        commands["compact-timing"] = ["-m", "pipeline.align_compact", args.video_id]
    if (edition_dir(root,"documentary")/"chapters").is_dir() or args.stage=="documentary":
        commands["documentary"] = ["-m", "pipeline.validate_documentary", args.video_id]
    if args.stage == "outro":
        commands["outro"] = ["-m", "pipeline.preview_outro", args.video_id, "--validate"]
    results = []
    for stage, cmd in commands.items():
        if args.stage=="active":
            if selected is not None and stage not in selected:
                continue
        elif args.stage not in ("all", stage):
            continue
        print(f"\n=== {stage.upper()} ===", flush=True)
        result = subprocess.run([sys.executable, *cmd], cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        print(result.stdout, end="")
        results.append({"stage": stage, "exit_code": result.returncode, "output": result.stdout})
    if not results:
        parser.error(f"No checks available for {args.stage}")
    report = {"video_id": args.video_id, "checked_at": datetime.now(timezone.utc).isoformat(),
              "checks": results, "passed": all(r["exit_code"] == 0 for r in results)}
    path = out / "validation_report.json"
    write_json(path, report)
    print("\n" + "\n".join(f"{r['stage']}: {'PASS' if r['exit_code'] == 0 else 'FAIL'}" for r in results))
    print(f"Local report: {path}")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
