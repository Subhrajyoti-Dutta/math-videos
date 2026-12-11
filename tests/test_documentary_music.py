"""Regression for a chapter longer than the original five music tracks."""
import json
import numpy as np
from pipeline.documentary_music import track_order
from pipeline.audition_music import LIBRARY
from pipeline.compact_music_bed import build_bed


def test_chapter_four_score_covers_reported_24_minute_render():
    lib=json.loads(LIBRARY.read_text())
    tracks={t["id"]:t for t in lib["tracks"]}
    order=track_order(4)
    assert len(set(order))==5 and len(order)>5
    assert len(track_order(1))==len(track_order(2))==len(track_order(3))==5
    rate=100
    count=round(24.3*60*rate)
    acquire=lambda t:(t["id"],{"duration_seconds":t["duration_seconds_approx"],"track_id":t["id"]})
    def decode(path,length):
        return np.full((length,2),.1,dtype=float)
    bed,placements=build_bed([tracks[t] for t in order],count,4.,rate=rate,acquire_track=acquire,decode=decode)
    assert bed.shape==(count,2)
    assert placements[-1]["end_sample"]==count
    assert placements[0]["start_sample"]==0
    assert all(b["start_sample"]==a["end_sample"]-400 for a,b in zip(placements,placements[1:]))
