import json
import math
from collections import Counter
import numpy as np
from pipeline.project import project_dir,read_yaml
from shared.core.layout_audit import check_regions
from shared.mathematics.number_theory import primes_up_to
from shared.mathematics.distributions import logarithmic_integral
from shared.components.compact_chapters import (
    prime_line_open_end,gap_cursor_line,pi_state,pi_curve_1e6,pi_li_overlay,
    density_state,residual_trace,convergent_series_tiles,halving_state,harmonic_blocks,
    zeta_sum_row,zeta_real_plot,prime_geometric_rows,tuple_state,unique_tuple_product,
    zeta_domain_boundary,PRIME_ROWS)
from pipeline.compact_music_bed import append_crossfade,build_bed
from manim import VGroup


def sample_arrays():
    p=np.asarray(primes_up_to(1_000_000))
    x=np.unique(np.r_[np.geomspace(2,1_000_000,80),10,100,1000])
    return {"primes":p,"prime_x":x,"prime_pi":np.searchsorted(p,x,side="right"),
            "li_from_two":logarithmic_integral(x,from_two=True)}


def verify(objects):
    objects=dict(objects)
    for a,b in (("line","cursor"),("grid","selection")):
        if a in objects and b in objects:
            objects[a]=VGroup(objects[a],objects.pop(b))
    check_regions(objects)


def test_batch_numeric_values_and_layout(monkeypatch):
    monkeypatch.setenv("MATH_VIDEO_THEME",str(project_dir("001")/"theme.yaml"))
    arrays=sample_arrays()
    assert [int(np.searchsorted(arrays["primes"],n,side="right")) for n in (10,100,1000,1_000_000)]==[4,25,168,78498]
    for k in range(2,7):
        assert (math.factorial(6)+k)%k==0
    for a,b in ((3,4),(5,8),(9,16)):
        assert sum(1/n for n in range(a,b+1))>=.5
    for n,exponents in ((12,(2,1,0,0)),(30,(1,1,1,0)),(45,(0,2,1,0)),(60,(2,1,1,0))):
        assert math.prod(p**k for p,k in zip(PRIME_ROWS,exponents))==n
        verify(tuple_state(n,exponents))
    for anchor in (prime_line_open_end(arrays),gap_cursor_line(arrays),
                   pi_curve_1e6(arrays),pi_li_overlay(arrays),residual_trace(arrays),
                   convergent_series_tiles(),zeta_sum_row(),prime_geometric_rows(),
                   unique_tuple_product(),zeta_domain_boundary()):
        verify(anchor.objects)
    for n in (10,100,1000):
        verify(pi_state(arrays,n))
    for state in (*density_state(),halving_state(1),halving_state(6),harmonic_blocks(),harmonic_blocks(True),zeta_real_plot()):
        verify(state)


def test_batch_anchor_names_and_scope():
    root=project_dir("001")
    plan=json.loads((root/"archive/Compact_Edition/pacing_plan.json").read_text())
    spec=read_yaml(root/"archive/Compact_Edition/prototypes.yaml")
    assert spec["sequence"]==[f"s{i:02d}" for i in range(1,14)]
    assert [s["scene_id"] for s in plan["segments"][:13]]==spec["sequence"]
    assert all(a["exit_anchor"]==b["entry_anchor"] for a,b in zip(plan["segments"][:13],plan["segments"][1:14]))
    assert plan["segments"][12]["exit_anchor"]=="zeta_domain_boundary"


def test_continuous_bed_sample_count_and_overlap():
    a=np.ones((100,2))
    b=np.full((100,2),3.)
    c=append_crossfade(a,b,20)
    assert c.shape==(180,2)
    assert np.all(c[:81]==1)
    assert np.all(c[99:]==3)
    tracks=[{"id":"a"},{"id":"b"}]
    def acquire(t):
        return t["id"],{"duration_seconds":1.25,"title":t["id"]}
    def decode(path,n):
        return np.full((n,2),1. if path=="a" else 3.)
    bed,placements=build_bed(tracks,160,.2,rate=100,acquire_track=acquire,decode=decode)
    assert bed.shape==(160,2)
    assert placements[1]["start_sample"]==80
    assert placements[1]["end_sample"]==160
    assert placements[1]["crossfade_in_samples"]==20
