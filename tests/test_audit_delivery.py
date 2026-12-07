import numpy as np
from pipeline.audit_delivery import audit, boundaries, quiet_metrics
from pipeline.review_audio import alternatives, REVISED


def fixture():
    # A list gap followed by tight spacing and then a normal sentence gap.
    words=[{"word":"Two","start":.1,"duration":.2},
           {"word":"three","start":.708,"duration":.2},
           {"word":"and","start":.922,"duration":.05},
           {"word":"five","start":.986,"duration":.15},
           {"word":"Prime","start":1.536,"duration":.2}]
    group={"id":"g1","scene_id":"s01","start_frame":0,"frames":2000,
           "text":"Two, three and five. Prime.","words":words}
    return {"sample_rate":1000,"frames":2000,"groups":[group]}


def test_distinguishes_list_and_sentence_gaps():
    result=audit(fixture())
    g=result["thought_groups"][0]
    assert result["counts"]["intervals"]==4
    assert g["candidate_count"]==1
    assert g["gaps"][0]["boundary"]=="clause"
    assert g["gaps"][0]["gap_seconds"]==.408
    assert g["gaps"][0]["next_gap_seconds"]==.014
    assert g["gaps"][1]["boundary"]=="sentence"
    assert not g["gaps"][1]["candidate"]


def test_waveform_quiet_windows_are_measured():
    data=fixture()
    pcm=np.full(2000,8000,dtype=np.int16)
    pcm[300:708]=0
    r=audit(data,pcm)
    assert r["waveform_checked"]
    assert r["thought_groups"][0]["gaps"][0]["pcm_gap"]["longest_quiet_seconds"]==.408
    assert quiet_metrics(np.array([8000]*100),1000)["quiet_fraction"]==0


def test_unmatched_provider_token_does_not_shift_punctuation():
    g=fixture()["groups"][0]
    g["words"].insert(1,{"word":"extra","start":.35,"duration":.1})
    mapping=boundaries(g)
    assert 1 not in mapping
    assert mapping[2]=="three"


def test_revised_opening_can_still_generate_comparisons():
    tail=" Four is two times two."
    assert all(t.endswith(tail) for t in alternatives(REVISED+tail).values())
