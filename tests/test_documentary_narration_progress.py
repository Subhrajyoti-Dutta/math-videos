"""Offline regression tests for the documentary narration progress display."""
import asyncio
import json

import pytest

from pipeline import generate_documentary_chapter as module


@pytest.fixture
def narration_fixture(tmp_path,monkeypatch):
    audition=tmp_path/"audition"
    audition.mkdir()
    approved=audition/"approved.wav"
    approved.write_bytes(b"approved PCM")
    identity={"provider_version":"test","voice":"voice","rate":"+0%","pitch":"+0Hz","volume":"+0%"}
    scenes={"opening":{"beats":("d01",)},"d16":{"beats":("d16",)},"d17":{"beats":("d17",)}}
    beats={"d16":"d16","d17":"d17"}
    samples={"approved":{"planned_file":approved.name,"planned_sha256":module.file_hash(approved),
                         "planned":{"frames":12}}}
    monkeypatch.setattr(module,"chapter_config",lambda chapter:(scenes,{}, {},{"opening":"approved"}))
    monkeypatch.setattr(module,"approved_audition",lambda *a,**kw:(audition,identity,beats,samples))
    monkeypatch.setattr(module,"version",lambda _: "test")
    monkeypatch.setattr(module,"load_settings",lambda: {})
    def groups_for(selected,**kw):
        count=2 if selected==["d16"] else 1
        return ([{"text":f"{selected[0]}-{i}","beat_id":selected[0],"pause_kind":"beat"}
                 for i in range(count)],[1.0]*count)
    monkeypatch.setattr(module,"groups_for",groups_for)
    calls=[]
    async def cached(text,*args):
        calls.append(text)
        return "key",approved,None,{},text!="d16-1"
    monkeypatch.setattr(module,"cached_segment",cached)
    def build(groups,cached,targets,dest):
        dest.write_bytes(b"assembled PCM")
        return {"groups":[{} for _ in groups],"frames":24,"duration_seconds":.001}
    monkeypatch.setattr(module,"build_version",build)
    monkeypatch.setattr(module,"validate_bundle",lambda *a,**kw: None)
    return calls


class RecordingBar:
    def __init__(self,**kwargs):
        self.kwargs=kwargs
        self.n=0
        self.updates=[]
        self.statuses=[]
        self.closed=False
    def __enter__(self):
        return self
    def __exit__(self,*args):
        self.closed=True
    def set_postfix_str(self,status,refresh=True):
        self.statuses.append(status)
    def update(self,n):
        self.n+=n
        self.updates.append(self.n)


def test_progress_counts_cache_hits_and_generated_segments(tmp_path,monkeypatch,narration_fixture,capsys):
    bars=[]
    def bar(**kwargs):
        result=RecordingBar(**kwargs)
        bars.append(result)
        return result
    monkeypatch.setattr(module,"tqdm",bar)
    monkeypatch.setattr(module,"interactive",lambda:True)
    folder=asyncio.run(module.generate(tmp_path,chapter=4))
    progress,=bars
    assert progress.kwargs["total"]==3
    assert progress.kwargs["disable"] is False
    assert progress.updates==[1,2,3]
    assert progress.closed
    assert any("d16 2/2: processing" in s for s in progress.statuses)
    assert any("d17: assembling WAV" in s for s in progress.statuses)
    assert "segments ready; validating WAVs" in progress.statuses[-2]
    assert progress.statuses[-1]=="validated | cached 2 | generated 1 | approved WAVs 1"
    assert narration_fixture==["d16-0","d16-1","d17-0"]
    report=json.loads((folder/"report.json").read_text())
    assert report["samples"]["opening"]["reused"]
    assert (folder/"OPENING_Narration.wav").read_bytes()==b"approved PCM"
    output=capsys.readouterr().out
    assert "d16 1/2: cached" not in output
    assert "Narration segments: 3 | cached 2 | generated 1 | approved WAVs 1" in output


def test_redirected_output_keeps_readable_logs(tmp_path,monkeypatch,narration_fixture,capsys):
    monkeypatch.setattr(module,"interactive",lambda:False)
    asyncio.run(module.generate(tmp_path,chapter=4))
    output=capsys.readouterr().out
    assert "d16 1/2: cached" in output
    assert "d16 2/2: generated" in output
    assert "Narration segments ready; validating WAVs" in output
    assert "\r" not in output


def test_failed_segment_does_not_advance_or_publish(tmp_path,monkeypatch,narration_fixture):
    bars=[]
    def bar(**kwargs):
        result=RecordingBar(**kwargs)
        bars.append(result)
        return result
    monkeypatch.setattr(module,"tqdm",bar)
    monkeypatch.setattr(module,"interactive",lambda:True)
    original=module.cached_segment
    async def failing(text,*args):
        if text=="d16-1":
            raise RuntimeError("offline provider failure")
        return await original(text,*args)
    monkeypatch.setattr(module,"cached_segment",failing)
    with pytest.raises(RuntimeError,match="offline provider failure"):
        asyncio.run(module.generate(tmp_path,chapter=4))
    progress,=bars
    assert progress.updates==[1]
    assert progress.closed
    assert not (tmp_path/"audio/documentary_ch04/latest.json").exists()
