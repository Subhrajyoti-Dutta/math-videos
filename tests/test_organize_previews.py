import json
import hashlib

import pytest

from pipeline.preview_paths import chapter_previews,prototype_previews,scene_previews
from pipeline.organize_previews import organize
from pipeline.output_versions import new_version


def test_new_paths(tmp_path):
    assert chapter_previews(tmp_path,1)==tmp_path/"previews/Chapter_01"
    assert prototype_previews(tmp_path,"compact")==tmp_path/"archive/Experimental_Previews/Compact_Prototypes"
    assert scene_previews(tmp_path,"qa01")==tmp_path/"qa/generated/Scene_Previews/qa01"


def test_moves_categories_and_preserves_version_identity(tmp_path):
    old=tmp_path/"previews/documentary_ch03"
    version=old/"V4"
    version.mkdir(parents=True)
    media=version/"Narration_and_Music.mp4"
    media.write_bytes(b"untouched")
    report=version/"report.json"
    report.write_text(json.dumps({"video":str(media)}))
    (old/"latest.json").write_text(json.dumps({"folder":"V4","report_sha256":
        hashlib.sha256(report.read_bytes()).hexdigest()}))
    diagnostic=tmp_path/"previews/qa01"
    diagnostic.mkdir()
    (diagnostic/"frame.png").write_bytes(b"frame")
    compact=tmp_path/"previews/compact_prototypes/V2"
    compact.mkdir(parents=True)
    (compact/"report.json").write_text("{}")
    unknown=tmp_path/"previews/custom"
    unknown.mkdir()
    assert chapter_previews(tmp_path,3)==old
    assert organize(tmp_path)==3
    assert old.exists()
    assert organize(tmp_path,apply=True)==3
    new=chapter_previews(tmp_path,3)
    assert new==tmp_path/"previews/Chapter_03"
    assert not old.exists()
    assert (new/"V4/Narration_and_Music.mp4").read_bytes()==b"untouched"
    assert json.loads((new/"V4/report.json").read_text())["video"]==str(new/"V4/Narration_and_Music.mp4")
    pointer=json.loads((new/"latest.json").read_text())
    assert pointer["folder"]=="V4"
    assert pointer["report_sha256"]==hashlib.sha256((new/"V4/report.json").read_bytes()).hexdigest()
    # Simulate a completed next run, not an abandoned empty reservation.
    next_version=new_version(new)
    assert next_version.name=="V5"
    (next_version/"report.json").write_text("{}")
    assert (scene_previews(tmp_path,"qa01")/"frame.png").read_bytes()==b"frame"
    assert (prototype_previews(tmp_path,"compact")/"V2").is_dir()
    assert unknown.is_dir()
    assert organize(tmp_path,apply=True)==0


def test_refuse_collision(tmp_path):
    (tmp_path/"previews/documentary_ch01").mkdir(parents=True)
    (tmp_path/"previews/Chapter_01").mkdir()
    with pytest.raises(ValueError,match="Destination already exists"):
        organize(tmp_path,apply=True)
    assert (tmp_path/"previews/documentary_ch01").exists()



def test_incomplete_runs_are_preserved_and_numbers_never_reused(tmp_path):
    parent=tmp_path/"previews/Chapter_02"
    incomplete=parent/"V5"
    incomplete.mkdir(parents=True)
    (incomplete/"render.log").write_text("interrupted render")
    completed=parent/"V3"
    completed.mkdir()
    (completed/"report.json").write_text("{}")
    # Never move the latest pointer target, even if its report is missing.
    latest=parent/"V4"
    latest.mkdir()
    (parent/"latest.json").write_text('{"folder":"V4"}')
    assert organize(tmp_path)==1
    assert organize(tmp_path,apply=True)==1
    assert (parent/"Incomplete_Runs/V5/render.log").read_text()=="interrupted render"
    assert completed.is_dir() and latest.is_dir()
    assert new_version(parent).name=="V6"



def test_relocate_existing_archive_and_smoke_test(tmp_path):
    from pipeline.preview_paths import scene_renders
    old=tmp_path/"previews/Archive/Documentary_Prototypes/V1"
    old.mkdir(parents=True)
    (old/"report.json").write_text("{}")
    diagnostic=tmp_path/"renders/s00"
    diagnostic.mkdir(parents=True)
    (diagnostic/"SmokeTest.mp4").write_bytes(b"diagnostic")
    assert organize(tmp_path)==2
    assert organize(tmp_path,apply=True)==2
    assert not (tmp_path/"previews/Archive").exists()
    assert (prototype_previews(tmp_path,"documentary")/"V1/report.json").is_file()
    assert (scene_renders(tmp_path,"s00")/"SmokeTest.mp4").read_bytes()==b"diagnostic"
    assert organize(tmp_path,apply=True)==0
