import numpy as np
import pytest
from shared.narration.music import load_music_settings,pause_envelope
from shared.narration.pacing import mix_music
from pipeline.review_audio import alternatives,ORIGINAL


def test_music_lifts_only_meaningful_pauses():
    rate=1000
    config=load_music_settings()
    groups=[{"words":[{"start":.2,"duration":.3},{"start":.65,"duration":.35},
                     {"start":2.5,"duration":.4}]}]
    gain,intervals=pause_envelope(3300,groups,config,rate)
    assert np.all(gain[200:1000]==1)
    assert np.all(gain[2420:2980]==1)
    assert gain[1800]==pytest.approx(1.25)
    assert gain.max()<=1.25
    assert len(intervals)==1
    assert np.max(np.abs(np.diff(gain)))<.003
    voice=np.zeros(3300)
    voice[200:500]=.2;voice[650:1000]=.2;voice[2500:2900]=.2
    music=np.full((3300,2),.2)
    mixed,metrics=mix_music(voice,music,groups,config,rate)
    # Here fade is complete at 800, and the pause at 1800 is fully raised.
    assert mixed[1800,0]/(mixed[800,0]-.2)==pytest.approx(1.25)
    assert metrics["pause_gain_multiplier"]==pytest.approx(1.25)
    assert metrics["peak_gain"]==1


def test_speech_auditions_preserve_rest_of_group():
    tail=" Four is two times two; one does not qualify."
    variants=alternatives(ORIGINAL+tail)
    assert len(variants)==2
    assert all(t.endswith(tail) for t in variants.values())
    with pytest.raises(ValueError):
        alternatives("Unexpected script.")
