import hashlib
import json

import pytest

from pipeline.output_versions import new_version
from pipeline.render_retention import family_lock,prune_versions


def chapter(parent,n,*,done=True):
    folder=parent/f"V{n}"
    folder.mkdir(parents=True)
    (folder/"Production_Files").mkdir()
    if done:
        (folder/"Narration_Only.mp4").write_bytes(b"video")
        (folder/"report.json").write_text(json.dumps({
            "status":"rendered_candidate","scenes":[{"ok":True}],
            "review_video":"Narration_Only.mp4"}))
    return folder


def publish(parent,folder):
    (parent/"latest.json").write_text(json.dumps({"folder":folder.name,
        "report_sha256":hashlib.sha256((folder/"report.json").read_bytes()).hexdigest()}))


def test_keep_two_completed_and_numbering(tmp_path):
    a=chapter(tmp_path,1)
    b=chapter(tmp_path,2)
    failed=chapter(tmp_path,3,done=False)
    c=chapter(tmp_path,4)
    d=chapter(tmp_path,5)
    newer=chapter(tmp_path,6,done=False)
    archived=chapter(tmp_path/"Incomplete_Runs",1,done=False)
    unknown=tmp_path/"V7"
    unknown.mkdir()
    (unknown/"personal.txt").write_text("preserve")
    external=tmp_path/"external"
    external.mkdir()
    (tmp_path/"V8").symlink_to(external,target_is_directory=True)
    publish(tmp_path,d)
    with family_lock(tmp_path):
        expected={a,b,failed,archived}
        assert set(prune_versions(tmp_path,"chapter",apply=False))==expected
        assert all(p.exists() for p in expected)
        assert set(prune_versions(tmp_path,"chapter"))==expected
        assert not any(p.exists() for p in expected)
        assert all(p.exists() for p in (c,d,newer,unknown,external,tmp_path/"V8"))
        assert new_version(tmp_path).name=="V9"


def test_invalid_or_unpublished_latest_is_not_pruned(tmp_path):
    a=chapter(tmp_path,1)
    b=chapter(tmp_path,2)
    c=chapter(tmp_path,3)
    with family_lock(tmp_path):
        assert prune_versions(tmp_path,"chapter")==[]
        publish(tmp_path,b)
        assert prune_versions(tmp_path,"chapter")==[]
        assert c.exists()
        publish(tmp_path,c)
        (c/"report.json").write_text("{}")
        assert prune_versions(tmp_path,"chapter")==[]
        assert a.exists()


def test_preflight_families_independent(tmp_path):
    for prefix in ("documentary-ch04-preflight-","documentary-ch03-preflight-"):
        for n in (1,2,10):
            folder=tmp_path/f"{prefix}V{n}"
            folder.mkdir()
            (folder/"report.json").write_text('{"status":"synthetic_preflight_pass"}')
    with family_lock(tmp_path,"documentary-ch04-preflight-"):
        with pytest.raises(RuntimeError,match="already active"):
            with family_lock(tmp_path,"documentary-ch04-preflight-"):
                pass
        with family_lock(tmp_path,"documentary-ch03-preflight-"):
            pass
        assert [p.name for p in prune_versions(tmp_path,"preflight",prefix="documentary-ch04-preflight-")]==["documentary-ch04-preflight-V1"]
    assert (tmp_path/"documentary-ch03-preflight-V1").exists()
    assert (tmp_path/"documentary-ch04-preflight-V2").exists()
    assert (tmp_path/"documentary-ch04-preflight-V10").exists()
