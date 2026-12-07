import json
import wave
import numpy as np
from pipeline.audition_music import LIBRARY,media_url,excerpt
from shared.narration.cache import SAMPLE_RATE


def test_preferred_library():
    lib=json.loads(LIBRARY.read_text())
    assert [t["id"] for t in lib["tracks"]]==["cylinder_01","cylinder_02","cylinder_05","cylinder_09","cylinder_03"]
    assert lib["license_url"]=="https://creativecommons.org/licenses/by/4.0/"
    assert all(media_url(t["file"]).startswith("https://upload.wikimedia.org/wikipedia/commons/") for t in lib["tracks"])


def test_excerpt_preserves_source_and_pad(tmp_path):
    p=tmp_path/"voice.wav"
    with wave.open(str(p),"wb") as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(SAMPLE_RATE)
        f.writeframes(np.arange(100,dtype="<i2").tobytes())
    scene={"audio_start_frame":10,"audio_end_frame":50,"pad_samples":20,"video_start":5,
           "editorial_groups":[{"speech_start":5.001,"speech_end":5.002}]}
    voice,groups=excerpt(p,scene)
    np.testing.assert_array_equal(voice[:40]*32768,np.arange(10,50))
    assert len(voice)==60 and not voice[40:].any()
    assert abs(groups[0]["words"][0]["start"]-.001)<1e-8


def test_excerpt_uses_actual_word_boundaries(tmp_path):
    p=tmp_path/"voice.wav"
    with wave.open(str(p),"wb") as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(SAMPLE_RATE)
        f.writeframes(np.arange(100,dtype="<i2").tobytes())
    scene={"id":"s02","audio_start_frame":10,"audio_end_frame":50,"pad_samples":20,
           "video_start":5,"editorial_groups":[{"speech_start":5.001,"speech_end":5.002}]}
    groups=[{"scene_id":"s01","words":[{"word":"Ignore","start":0.0,"duration":.0001}]},
            {"scene_id":"s02","words":[{"word":"Two","start":12/SAMPLE_RATE,"duration":3/SAMPLE_RATE},
                                     {"word":"three","start":20/SAMPLE_RATE,"duration":4/SAMPLE_RATE}]}]
    voice,measured=excerpt(p,scene,word_groups=groups)
    assert len(voice)==60
    assert [w["word"] for w in measured[0]["words"]]==["Two","three"]
    np.testing.assert_allclose([w["start"] for w in measured[0]["words"]],np.array([2,10])/SAMPLE_RATE)
    assert groups[1]["words"][0]["start"]==12/SAMPLE_RATE
