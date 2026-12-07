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
