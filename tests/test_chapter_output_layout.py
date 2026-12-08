import json
import hashlib

import pytest

from pipeline.chapter_output_layout import (scene_folder,timed_narration,chapter_report,
    create_folders,boundary_folder)
from pipeline.organize_chapter_files import organize_version
from pipeline.organize_previews import incomplete_versions


def test_new_chapter_layout(tmp_path):
    create_folders(tmp_path)
    assert scene_folder(tmp_path,"d11")==tmp_path/"Production_Files/Scenes/D11_Complex_Numbers"
    assert timed_narration(tmp_path,"d12").name=="D12_Rotating_Arrows_Timed_Narration.wav"
    assert boundary_folder(tmp_path,"d11","d12")==tmp_path/"Production_Files/Quality_Checks/D11_to_D12"


def test_existing_chapter_migration(tmp_path):
    version=tmp_path/"V1"
    version.mkdir()
    scene=version/"d11"
    scene.mkdir()
    clip=scene/"ComplexNumbers.mp4"
    clip.write_bytes(b"scene")
    audio=version/"D11_Timed_Narration.wav"
    audio.write_bytes(b"speech")
    review=version/"Narration_and_Music.mp4"
    review.write_bytes(b"movie")
    (version/"boundary_d11_d12").mkdir()
    (version/"concat.txt").write_text(f"file '{clip}'\n")
    report=version/"report.json"
    report.write_text(json.dumps({"scene":"d11","scenes":[{"scene":"d11","video":str(clip)}],
                                 "review_video":review.name,"audio_edits":{"d11":{}}}))
    (tmp_path/"latest.json").write_text(json.dumps({"folder":"V1","report_sha256":
        hashlib.sha256(report.read_bytes()).hexdigest()}))
    assert organize_version(version)==5
    assert scene.is_dir()
    assert organize_version(version,apply=True)==5
    new_clip=scene_folder(version,"d11")/"ComplexNumbers.mp4"
    assert new_clip.read_bytes()==b"scene"
    assert timed_narration(version,"d11").read_bytes()==b"speech"
    assert review.read_bytes()==b"movie"
    assert chapter_report(version).name=="Chapter_Report.json"
    saved=json.loads(chapter_report(version).read_text())
    assert saved["scenes"][0]["video"]==str(new_clip)
    assert saved["scene"]=="d11" and saved["audio_edits"]=={"d11":{}}
    assert (version/"Production_Files/Reports/Clip_Sequence.txt").read_text()==f"file '{new_clip}'\n"
    pointer=json.loads((tmp_path/"latest.json").read_text())
    assert pointer["folder"]=="V1"
    assert pointer["report_sha256"]==hashlib.sha256(chapter_report(version).read_bytes()).hexdigest()
    assert incomplete_versions(tmp_path)==[]
    assert organize_version(version,apply=True)==0


def test_refuse_collision(tmp_path):
    (tmp_path/"d11").mkdir()
    scene_folder(tmp_path,"d11").mkdir(parents=True)
    with pytest.raises(ValueError,match="collision"):
        organize_version(tmp_path,apply=True)
    assert (tmp_path/"d11").is_dir()
