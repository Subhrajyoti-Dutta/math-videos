import argparse
from pipeline.project import VIDEOS, project_dir, read_yaml, project_input

def validate(video_id=None):
    entries = read_yaml(VIDEOS / "index.yaml")["videos"]
    ids = [p["id"] for p in entries]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate video IDs")
    selected = [str(video_id).zfill(3)] if video_id else ids
    for vid in selected:
        root = project_dir(vid)
        for name in ("video.yaml", "research.md", "sources.yaml", "script.md", "storyboard.yaml", "timestamps.json"):
            if not project_input(root,name).is_file():
                raise ValueError(f"{vid}: missing {name}")
        manifest = read_yaml(root / "video.yaml")
        if manifest["id"] != vid:
            raise ValueError(f"{vid}: manifest ID mismatch")
        scenes = manifest["scenes"]
        scene_ids = [s["id"] for s in scenes]
        if len(scene_ids) != len(set(scene_ids)):
            raise ValueError(f"{vid}: duplicate scene IDs")
        for scene in scenes:
            path = (root / scene["file"]).resolve()
            if not path.is_relative_to(root.resolve()) or not path.is_file():
                raise ValueError(f"{vid}: missing or unsafe scene file {scene['file']}")
        beats = read_yaml(project_input(root,"storyboard.yaml"))["scenes"]
        if len({s["id"] for s in beats}) != len(beats):
            raise ValueError(f"{vid}: duplicate storyboard scene IDs")
        print(f"{vid}: structure valid ({len(scenes)} registered renderable scenes)")
    return len(selected)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("video_id", nargs="?")
    validate(parser.parse_args().video_id)
