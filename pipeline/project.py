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
