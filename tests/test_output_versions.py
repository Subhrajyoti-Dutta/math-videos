import json
import hashlib
from concurrent.futures import ThreadPoolExecutor

import pytest

from pipeline.output_versions import new_version,is_version_name
from pipeline.rename_preview_versions import migrate


def test_numbered_versions_reserve_existing_history(tmp_path):
    (tmp_path/"review-abc").mkdir()
    (tmp_path/"review-def").mkdir()
    assert new_version(tmp_path).name=="V3"
    assert new_version(tmp_path).name=="V4"
    assert new_version(tmp_path,prefix="batch-",legacy_prefix="batch-").name=="batch-V1"
    assert is_version_name("review-abc")
    assert is_version_name("V42")
    assert not is_version_name("../V42")
    assert not is_version_name("V0")


def test_atomic_unique_versions(tmp_path):
    with ThreadPoolExecutor(max_workers=8) as pool:
        result=list(pool.map(lambda _:new_version(tmp_path),range(20)))
    assert len(set(result))==20
    assert {p.name for p in result}=={f"V{i}" for i in range(1,21)}


def test_migration_preserves_media_and_latest(tmp_path,monkeypatch):
    from pipeline import rename_preview_versions as migration
    for name in ("review-zzz","review-aaa"):
        folder=tmp_path/name
        folder.mkdir()
        (folder/"02_with_music.mp4").write_bytes(b"unchanged video")
        (folder/"d11_revised.wav").write_bytes(b"unchanged audio")
        (folder/"report.json").write_text(json.dumps({
            "review_video":"02_with_music.mp4",
            "review_sha256":hashlib.sha256(b"unchanged video").hexdigest(),
            "scenes":[{"video":str(folder/"02_with_music.mp4")}],
            "files":{"02_with_music.mp4":"hash"},
            "source_audio_folder":"review-other"}))
    monkeypatch.setattr(migration,"timestamp",lambda p:(1 if p.name=="review-zzz" else 2,"test time"))
    (tmp_path/"latest.json").write_text(json.dumps({"folder":"review-aaa","report_sha256":
        hashlib.sha256((tmp_path/"review-aaa/report.json").read_bytes()).hexdigest()}))
    assert new_version(tmp_path).name=="V3"
    assert migrate(tmp_path)==2
    assert (tmp_path/"review-aaa").is_dir()
    assert migrate(tmp_path,apply=True)==2
    assert (tmp_path/"V1/Narration_and_Music.mp4").read_bytes()==b"unchanged video"
    assert (tmp_path/"V2/D11_Timed_Narration.wav").read_bytes()==b"unchanged audio"
    pointer=json.loads((tmp_path/"latest.json").read_text())
    assert pointer["folder"]=="V2"
    assert pointer["report_sha256"]==hashlib.sha256((tmp_path/"V2/report.json").read_bytes()).hexdigest()
    report=json.loads((tmp_path/"V2/report.json").read_text())
    assert report["review_video"]=="Narration_and_Music.mp4"
    assert report["scenes"][0]["video"]==str(tmp_path/"V2/Narration_and_Music.mp4")
    assert report["source_audio_folder"]=="review-other"
    assert report["files"]=={"Narration_and_Music.mp4":"hash"}
    assert migrate(tmp_path,apply=True)==0
    assert new_version(tmp_path).name=="V4"


def test_migration_refuses_existing_media_name(tmp_path):
    old=tmp_path/"review-abc"
    old.mkdir()
    (old/"02_with_music.mp4").write_bytes(b"old")
    (old/"Narration_and_Music.mp4").write_bytes(b"new")
    with pytest.raises(ValueError,match="collision"):
        migrate(tmp_path,apply=True)
    assert old.is_dir()
    assert (old/"02_with_music.mp4").read_bytes()==b"old"
