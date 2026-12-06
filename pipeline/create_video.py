import argparse
import re
import shutil
from pipeline.project import ROOT, VIDEOS, read_yaml, write_yaml

def create_video(title):
    title = title.strip()
    slug = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    if not slug:
        raise ValueError("Title must contain an ASCII letter or digit")
    index_path = VIDEOS / "index.yaml"
    index = read_yaml(index_path)
    if any(p["directory"].split("_", 1)[1] == slug for p in index["videos"]):
        raise ValueError("A project with this slug already exists")
    number = max((int(p["id"]) for p in index["videos"]), default=0) + 1
    video_id = f"{number:03d}"
    name = f"{video_id}_{slug}"
    dest = VIDEOS / name
    shutil.copytree(ROOT / "templates/video_template", dest)
    write_yaml(dest / "video.yaml", {"id":video_id, "title":title,
                "status":"planning", "scenes":[]})
    index["videos"].append({"id":video_id, "directory":name})
    write_yaml(index_path, index)
    return dest

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("title")
    print(create_video(parser.parse_args().title))
