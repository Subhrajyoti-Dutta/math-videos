import json
import wave
import numpy as np
import pytest
from shared.branding.outro_design import settings,curve_points,phasors
from pipeline.preview_outro import padded_voice
from shared.narration.cache import SAMPLE_RATE


def test_outro_geometry_and_reserve():
    cfg=settings()
    p=curve_points(cfg)
    assert np.allclose(p[0],p[-1],atol=1e-10)
    assert np.isfinite(p).all()
    assert p.shape==(cfg["curve"]["sample_count"],3)
    a,b=phasors(.7,cfg)
    assert abs(abs(a)-cfg["curve"]["radius"])<1e-10
    assert abs(abs(b-a)-cfg["curve"]["radius"]*cfg["curve"]["secondary_ratio"])<1e-10
    assert cfg["header_box"][3]<cfg["overlay_clear_box"][1]
    assert cfg["duration_seconds"]==18


def test_outro_voice_padding_preserves_all_samples(tmp_path):
    p=tmp_path/"voice.wav"
    samples=np.arange(100,dtype="<i2")
    with wave.open(str(p),"wb") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(SAMPLE_RATE)
        w.writeframes(samples.tobytes())
    cfg=settings()
    voice,group,lead,tail=padded_voice(p,[{"word":"If","start":0.001,"duration":.002}],cfg)
    assert len(voice)==18*SAMPLE_RATE
    np.testing.assert_array_equal(voice[lead:lead+100]*32768,samples)
    assert not voice[:lead].any() and not voice[lead+100:].any()
    assert lead+100+tail==len(voice)
    assert group["words"][0]["start"]==pytest.approx(cfg["narration_start_seconds"]+.001)
    with pytest.raises(ValueError):
        padded_voice(p,[{"word":"If","start":.001,"duration":.002}],dict(cfg,narration_start_seconds=17.99))
