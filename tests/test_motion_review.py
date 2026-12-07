from pipeline.motion_review import sample_frames
import pytest


def test_motion_sampling_includes_both_sides():
    frames=sample_frames(100,220,300)
    assert frames[0]==99 and frames[-1]==220
    assert 160 in frames and 219 in frames
    assert frames==sorted(set(frames))
    assert sample_frames(0,1,1)==[0]
    with pytest.raises(ValueError):
        sample_frames(10,9,20)
