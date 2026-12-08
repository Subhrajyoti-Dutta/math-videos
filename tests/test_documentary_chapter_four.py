"""Chapter 4 cue coverage, exact arithmetic and settled layouts."""
import json
import numpy as np
import pytest
from pipeline.project import project_dir
from pipeline.documentary_chapter_two import chapter_config,scene_file
from pipeline.preflight_documentary_chapter import synthetic_samples
from pipeline.documentary_revision import revise_sample
from pipeline.documentary_timing import schedule_for
from shared.narration.cache import SAMPLE_RATE


def test_chapter_four_schedule_and_handoffs():
    root=project_dir("001")
    chapter=json.loads((root/"documentary/chapters/ch04.json").read_text())
    previous=json.loads((root/"documentary/chapters/ch03.json").read_text())
    following=json.loads((root/"documentary/chapters/ch05.json").read_text())
    beats={b["id"]:b for b in chapter["beats"]}
    scenes,cues,_,reuse=chapter_config(4)
    assert not reuse
    assert [b for spec in scenes.values() for b in spec["beats"]]==list(beats)
    assert previous["beats"][-1]["exit"]==chapter["beats"][0]["entry"]
    assert chapter["beats"][-1]["exit"]==following["beats"][0]["entry"]
    assert all(a["exit"]==b["entry"] for a,b in zip(chapter["beats"],chapter["beats"][1:]))
    for name,spec in scenes.items():
        assert scene_file(4,name)=="chapter_four.py"
        sample=revise_sample(name,synthetic_samples(beats,spec,chapter=4),chapter=4)
        assert sample["visual_revision"]["max_estimated_inter_group_gap_seconds"]<=3.0+1/SAMPLE_RATE
        for fps in (30,60):
            plan,holds=schedule_for(name,beats,sample,fps,specification=spec,extra_cues=cues)
            assert plan.frames*SAMPLE_RATE//fps>=sample["planned"]["frames"]
            assert len(holds)==sum(bool(q["hold_after_seconds"]) for q in beats[name]["shots"])
            if name=="d16":
                assert plan.event("revision:blank:end").frame==round(.5*fps)
                assert plan.event("revision:card:end").frame==2*fps


def test_weighted_counter_and_actual_pair_math():
    from shared.mathematics.number_theory import prime_power_events
    from shared.mathematics.distributions import chebyshev_values
    from shared.mathematics.explicit_formula import pair_correction,baseline,reconstruct
    events=prime_power_events(60)
    values=chebyshev_values(np.arange(14),events)
    jumps=np.diff(values)
    assert np.allclose(jumps[[1,3,7]],np.log(2))
    assert np.allclose(jumps[[2,8]],np.log(3))
    assert jumps[5]==0
    assert np.isclose(chebyshev_values([13],events,midpoint=True)[0],values[13]-np.log(13)/2)
    rho=.5+14.134725141734693j
    x=np.array([2.,13.,60.])
    z=-np.exp(rho*np.log(x))/rho
    assert np.allclose(pair_correction(x,rho),(z+np.conj(z)).real)
    assert np.all(np.abs(pair_correction(x,rho))<=2*np.sqrt(x)/abs(rho)+1e-12)
    _,r=reconstruct(x,[rho],[0,1])
    assert np.allclose(r[0],baseline(x))
    assert np.allclose(r[1]-r[0],pair_correction(x,rho))
    assert 10000**.5==100 and 10000**.75==1000


def test_chapter_four_layouts(monkeypatch):
    from shared.core.anchors import state_digest
    from shared.core.layout_audit import check_regions
    from shared.mathematics.number_theory import prime_power_events,primes_up_to
    from shared.mathematics.explicit_formula import reconstruct,baseline
    from shared.mathematics.complex_analysis import zeta_zero
    from shared.mathematics.distributions import step_vertices
    root=project_dir("001")
    monkeypatch.setenv("MATH_VIDEO_THEME",str(root/"theme.yaml"))
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from chapter_four_layout import (weighted_count_and_product,log_derivative_and_zeros,
        explicit_formula_pair,actual_zero_waves,reconstructed_staircase,bounded_fluctuation,
        reconstruction_stage,stage,weight_bars,contour_plot)
    # Use the same verified numerical zero table as production. The reduced
    # x grid is only a unit-test fixture; render jobs use the full data bundle.
    zeros=np.asarray([complex(zeta_zero(i)) for i in range(1,51)])
    x=np.linspace(2,60,581)
    events=np.asarray(prime_power_events(60))
    waves,approx=reconstruct(x,zeros,[0,1,5,20,50])
    arrays={"zeros":zeros,"reconstruction_x":x,"pair_waves":waves,
        "baseline":baseline(x),"reconstruction":approx,"primes":np.asarray(primes_up_to(60)),
        "prime_power_events":events,
        "psi_vertices":step_vertices([(int(q),np.log(p)) for q,p,k in events],start=2,end=60)}
    for fn in (weighted_count_and_product,log_derivative_and_zeros,explicit_formula_pair,
               actual_zero_waves,reconstructed_staircase,bounded_fluctuation):
        anchor=fn(arrays)
        check_regions(anchor.objects)
        assert state_digest(anchor)==state_digest(fn(arrays))
    for k in (0,1,5,20,50):
        check_regions(reconstruction_stage(arrays,k).objects)
        check_regions(reconstruction_stage(arrays,k,zoom=True,compare=k==50).objects)
    check_regions(stage("filter","The Explicit Formula",plot=weight_bars(arrays,n=16,half_at=13)).objects)
    check_regions(stage("contour","The Explicit Formula",plot=contour_plot(arrays,shifted=True)).objects)


def test_v4_selected_motion_windows_match_choreography():
    """The V4 derivations must not retain the pre-rewrite motion identifiers."""
    from pipeline.preflight_documentary_chapter import (
        selected_motion_windows,validate_selected_motion_windows,
    )
    registered={
        "d16": "ordinary prime_bars echoes weights accumulate trend return_to_product",
        "d17": "log_product one_factor exponential_slope relative_change chain_rule "
               "all_primes geometric_echoes recover_weights simple_zero double_zero local_factor zero_bridge",
        "d18": "gate ratio vertical_integral circle residue closure half_gate weighted_gate "
               "shift pole_one zero_residue small_terms complete_formula isolate_pair",
        "d19": "identify_zero complex_power rotate_contributions cancel_imaginary logarithmic_waves ordinary_x",
        "d20": "smooth_baseline add_one add_five add_twenty zoom_thirteen add_fifty compare_midpoint return_to_opening",
        "d21": "actual_half hypothetical_zeros growth_comparison sum_warning equivalence return_to_counts",
    }
    required=selected_motion_windows(4)
    results=[{"scene":scene,"layout":{"motion_checks":[{"name":n} for n in names.split()]}}
             for scene,names in registered.items()]
    validate_selected_motion_windows(results,required)
    assert {"chain_rule","simple_zero","double_zero","local_factor"}<=required["d17"]
    assert {"circle","residue","closure","half_gate","zero_residue","complete_formula"}<=required["d18"]
    # A duplicate cannot hide a missing required registration.
    checks=results[1]["layout"]["motion_checks"]
    checks[:]=[w for w in checks if w["name"]!="double_zero"]
    checks.append({"name":"simple_zero"})
    with pytest.raises(ValueError,match=r"missing d17:double_zero; duplicate d17:simple_zero"):
        validate_selected_motion_windows(results,required)
