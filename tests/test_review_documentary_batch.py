"""Batch mode must gate all previews on all offline checks."""
import subprocess
import pytest
from pipeline.review_documentary_batch import run


def test_all_preflights_before_any_preview(monkeypatch):
    calls=[]
    monkeypatch.setattr(subprocess,"run",lambda args,check: calls.append(args))
    run("001",2)
    assert len(calls)==6
    assert [a[a.index("--chapter")+1] for a in calls]==["1","2","3","1","2","3"]
    assert all("pipeline.preflight_documentary_chapter" in a for a in calls[:3])
    assert all("--reuse-audio" in a for a in calls[3:])


def test_failed_preflight_stops_batch(monkeypatch):
    calls=[]
    def invoke(args,check):
        calls.append(args)
        if len(calls)==2:
            raise subprocess.CalledProcessError(1,args)
    monkeypatch.setattr(subprocess,"run",invoke)
    with pytest.raises(subprocess.CalledProcessError):
        run("001")
    assert len(calls)==2


def test_refresh_only_chapter_three(monkeypatch):
    calls=[]
    monkeypatch.setattr(subprocess,"run",lambda args,check:calls.append(args))
    run("001",2,refresh_chapter_three=True)
    assert all("--reuse-audio" in a for a in calls[3:5])
    assert "--reuse-audio" not in calls[5]


def test_scene_syntax_gate_rejects_bad_source_before_render(tmp_path,monkeypatch):
    from pipeline import review_documentary_batch as batch
    folder=tmp_path/"scenes/documentary"
    folder.mkdir(parents=True)
    (folder/"chapter_one.py").write_text("x = 1\n")
    (folder/"chapter_three.py").write_text("x = [1)]\n")
    monkeypatch.setattr(batch,"project_dir",lambda _:tmp_path)
    calls=[]
    monkeypatch.setattr(subprocess,"run",lambda args,check:calls.append(args))
    with pytest.raises(SyntaxError,match="closing parenthesis"):
        batch.run("001")
    assert calls==[]



def test_new_chapter_only(monkeypatch):
    calls=[]
    monkeypatch.setattr(subprocess,"run",lambda args,check:calls.append(args))
    run("001",chapters=(4,))
    assert len(calls)==2
    assert all(a[a.index("--chapter")+1]=="4" for a in calls)
    assert "--reuse-audio" not in calls[-1]


@pytest.mark.parametrize("override,expected", [(None,8),(3,3)])
def test_both_stages_share_worker_budget(monkeypatch,override,expected):
    calls=[]
    monkeypatch.setattr(subprocess,"run",lambda args,check:calls.append(args))
    run("001",override,chapters=(4,))
    assert len(calls)==2
    assert all(a[a.index("--workers")+1]==str(expected) for a in calls)


def test_direct_preflight_cli_leaves_worker_default_to_config(monkeypatch):
    import sys
    from pipeline import preflight_documentary_chapter as preflight
    calls=[]
    monkeypatch.setattr(preflight,"run",lambda root,workers,resolution,chapter: calls.append((workers,chapter)))
    monkeypatch.setattr(sys,"argv",["preflight","001","--chapter","4"])
    preflight.main()
    assert calls==[(None,4)]
    monkeypatch.setattr(sys,"argv",["preflight","001","--chapter","4","--workers","3"])
    preflight.main()
    assert calls[-1]==(3,4)
