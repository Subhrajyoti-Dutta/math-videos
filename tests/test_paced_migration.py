import json
import wave
from pathlib import Path
import pytest
from pipeline.project import project_dir,ROOT,read_yaml
from pipeline.generate_paced_narration import group_rows,write_assembled
from pipeline.retime_paced_storyboard import match_cue,retime
from shared.narration.cache import SAMPLE_RATE


def test_pcm_assembly_preserves_segments(tmp_path):
    plan={"segments":[{"segment_id":"ch01_p001","scene_id":"s01","groups":[
        {"text":"First.","gap_after":"question","visual_intent":"Think."},
        {"text":"Second.","gap_after":"ordinary","visual_intent":"Observe."}]}]}
    config=read_yaml(ROOT/"config/pacing.yaml")
    rows=group_rows(plan,config);cached=[]
    for i,word in enumerate(("First","Second")):
        path=tmp_path/f"{i}.wav"
        with wave.open(str(path),"wb") as w:
            w.setnchannels(1);w.setsampwidth(2);w.setframerate(SAMPLE_RATE)
            w.writeframes(b"\x01\x00"*SAMPLE_RATE)
        cached.append((str(i),path,{"frames":SAMPLE_RATE,"words":[{"word":word,"start":.1,"duration":.7}]}))
    data=write_assembled(tmp_path,rows,cached,{"script_hash":"test","settings_hash":"test"},tmp_path)
    assert data["speech_pcm_frames"]==2*SAMPLE_RATE
    assert len(data["segments"])==1
    assert data["groups"][1]["gap_before_frames"]==26400
    assert data["groups"][1]["words"][0]["start"]==pytest.approx(2.2)
    assert data["frames"]==84000
    with wave.open(str(tmp_path/"narration_full.wav"),"rb") as w:
        assert w.readframes(w.getnframes()).count(b"\x01\x00")==48000


def test_word_matching_uses_actual_boundaries():
    seg={"id":"p","start":10.,"duration":4.,"words":[{"word":"one","start":10.2},{"word":"half","start":10.5},
            {"word":"one","start":12.8},{"word":"half","start":13.0}]}
    assert match_cue(seg,"one half",{"source_seconds":3.},{"source_start":0.,"source_end":4.})==12800
    with pytest.raises(ValueError,match="Unmatched"):
        match_cue(seg,"not present",{"source_seconds":1.},{"source_start":0.,"source_end":4.})
