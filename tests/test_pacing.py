import asyncio
import json
import wave
import numpy as np
import pytest
from pipeline.project import ROOT, project_dir, read_yaml, project_input
from pipeline.preview_pacing import load_groups, resolve_voice, generate_preview
from shared.narration.pacing import gap_frames, build_version, mix_music
from shared.narration.cache import SAMPLE_RATE, frame_count


def make_wav(path, value=1000):
    with wave.open(str(path),"wb") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(SAMPLE_RATE)
        w.writeframes(np.full(SAMPLE_RATE,value,dtype="<i2").tobytes())


def test_minimum_gap_not_blind_silence(tmp_path):
    a={"frames":SAMPLE_RATE,"words":[{"word":"A","start":.1,"duration":.7}]}
    b={"frames":SAMPLE_RATE,"words":[{"word":"B","start":.1,"duration":.7}]}
    added,natural=gap_frames(a,b,.5)
    assert natural==7200 and added==4800
    assert gap_frames(a,b,.2)[0]==0
    paths=[tmp_path/"a.wav",tmp_path/"b.wav"]
    for path in paths: make_wav(path)
    groups=[{"text":t,"visual_intent":"Observe"} for t in ("A","B")]
    dest=tmp_path/"out.wav"
    report=build_version(groups,list(zip(paths,[a,b])),[.5,.4],dest)
    assert report["groups"][1]["words"][0]["start"]==pytest.approx(1.3)
    assert frame_count(dest)==57600
    with wave.open(str(dest),"rb") as w:
        data=np.frombuffer(w.readframes(w.getnframes()),dtype="<i2")
    assert np.count_nonzero(data==1000)==48000
    assert np.count_nonzero(data==0)==9600


def test_music_mix():
    rate=1000
    voice=np.zeros(3000);voice[200:800]=.2;voice[1900:2500]=.2
    music=np.full((3000,2),.2)
    groups=[{"words":[{"start":.2,"duration":.6}]},{"words":[{"start":1.9,"duration":.6}]}]
    settings=read_yaml(ROOT/"config/pacing.yaml")["music"]
    mixed,metrics=mix_music(voice,music,groups,settings,rate)
    assert mixed.shape==(3000,2)
    assert np.max(np.abs(mixed))<=settings["peak_limit"]
    assert mixed[1300,0] > mixed[500,0]-.2
    assert metrics["peak_gain"]==1


def test_original_text_and_selected_voice(tmp_path):
    assert len(load_groups(project_dir("001")))==7
    settings=read_yaml(ROOT/"config/pacing.yaml")
    with pytest.raises(ValueError,match="Audition report"):
        resolve_voice(tmp_path,settings)
    assert resolve_voice(tmp_path,settings,"en-US-AndrewNeural")=="en-US-AndrewNeural"
    with pytest.raises(ValueError):
        resolve_voice(tmp_path,settings,"en-US-AvaNeural")


def test_preview_preserves_production(tmp_path,monkeypatch):
    import pipeline.preview_pacing as module
    root=project_dir("001")
    for name in ("script.md","pacing_preview.yaml"):
        (tmp_path/name).write_bytes(project_input(root,name).read_bytes())
    production=tmp_path/"audio/narration_full.wav"
    production.parent.mkdir()
    production.write_bytes(b"untouched")
    sample=tmp_path/"sample.wav";make_wav(sample)
    async def fake_cache(text,settings,folder,version,provider,force):
        return "key",sample,None,{"frames":SAMPLE_RATE,"words":[{"word":"test","start":.1,"duration":.7}]},False
    monkeypatch.setattr(module,"cached_segment",fake_cache)
    config=read_yaml(ROOT/"config/pacing.yaml")
    report=asyncio.run(generate_preview(tmp_path,config,{},"test",voice="en-US-AndrewNeural"))
    assert report["paced"]["frames"]>report["comparison"]["frames"]
    assert production.read_bytes()==b"untouched"
    assert (production.parent/"pacing_preview/latest.m3u").is_file()


def test_dynamic_visual_budget():
    from shared.narration.pacing import pause_plan
    config=read_yaml(ROOT/"config/pacing.yaml")
    result=pause_plan(load_groups(project_dir("001")),config)
    assert result[0]["target_seconds"]==pytest.approx(2.5)
    assert result[1]["target_seconds"]==pytest.approx(.6)
    assert result[2]["target_seconds"]==pytest.approx(5.)
    assert result[5]["target_seconds"]==pytest.approx(2.5)
    group={"gap_after":"ordinary","visual_intent":"Compare",
           "visual_hold":{"reason":"Observe a complete sweep","phases":[{"action":"Sweep","seconds":15.}]}}
    long=pause_plan([group],config)[0]
    assert long["target_seconds"]==15
    assert long["review_required"]
    a={"frames":SAMPLE_RATE,"words":[{"word":"A","start":.1,"duration":.7}]}
    added,natural=gap_frames(a,a,long["target_seconds"])
    assert added+natural==15*SAMPLE_RATE
    group["visual_hold"]["phases"][0]["seconds"]=-1
    with pytest.raises(ValueError):
        pause_plan([group],config)
