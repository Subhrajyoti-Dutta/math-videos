from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
VIDEOS = ROOT / "videos"

def read_yaml(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))

def write_yaml(path, value):
    path.write_text(yaml.safe_dump(value, sort_keys=False, allow_unicode=True), encoding="utf-8")

def project_dir(video_id):
    projects = read_yaml(VIDEOS / "index.yaml")["videos"]
    matches = [p for p in projects if p["id"] == str(video_id).zfill(3)]
    if len(matches) != 1:
        raise ValueError(f"Unknown or duplicate video ID: {video_id}")
    path = (VIDEOS / matches[0]["directory"]).resolve()
    if path.parent != VIDEOS.resolve():
        raise ValueError("Invalid project directory")
    return path


# Canonical locations for the archived original edition and shared evidence.
# Older project templates and synthetic fixtures still use their flat layout.
LEGACY_INPUTS=frozenset(("outline.md","pacing_plan.json","pacing_preview.yaml",
    "script.md","script_editorial_review.md","storyboard.md","storyboard.yaml",
    "timestamps.json","transitions.json","transitions.md","visual_direction.md"))
RESEARCH_INPUTS=frozenset(("research.md","sources.yaml","recording_source_review.md"))


def legacy_dir(root):
    root=Path(root)
    folder=root/"editions"/"legacy"
    return folder if folder.is_dir() else root


def project_input(root,name):
    """Resolve shared evidence or original-edition inputs, never active script.

    Once an organized category exists it is authoritative. Missing archived
    files are errors at the calling validator, not a reason to use stale copies.
    """
    root=Path(root)
    if name in LEGACY_INPUTS:
        return legacy_dir(root)/name
    if name in RESEARCH_INPUTS and (root/"research").is_dir():
        return root/"research"/name
    return root/name
