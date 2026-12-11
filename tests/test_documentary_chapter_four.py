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


def test_revised_motion_windows_match_choreography():
    from pipeline.preflight_documentary_chapter import selected_motion_windows,validate_selected_motion_windows
    required=selected_motion_windows(4)
    registered={**required,
                "d16":{"ordinary_trace","prime_bars","echoes","weights","accumulate","trend","return_to_product"},
                "d17":{"one_factor","take_log","chain_rule","substitute_two",
                       "geometric_echoes","repeat_three","all_primes","sum_log_derivative",
                       "recover_weights","define_rho","zero_bridge"}}
    results=[{"scene":scene,"layout":{"motion_checks":[{"name":n} for n in sorted(names)]}}
             for scene,names in registered.items()]
    validate_selected_motion_windows(results,required)
    assert "circle" not in set().union(*(required[s] for s in required if s.startswith("d18")))
    results[1]["layout"]["motion_checks"]=[w for w in results[1]["layout"]["motion_checks"] if w["name"]!="one_factor"]
    with pytest.raises(ValueError,match="missing d17:one_factor"):
        validate_selected_motion_windows(results,required)


def test_chebyshev_accumulation_matches_integer_weights():
    from shared.mathematics.number_theory import prime_power_events
    from shared.mathematics.distributions import chebyshev_values
    events=prime_power_events(60)
    values=chebyshev_values(np.arange(10),events)
    assert np.allclose(np.diff(values),[0,np.log(2),np.log(3),np.log(2),np.log(5),0,np.log(7),np.log(2),np.log(3)])
    assert np.isclose(values[8],np.log(840))
    assert np.isclose(values[9],np.log(2520))


def test_negative_log_derivative_prime_factor():
    """Check signs and geometric expansion independently of animation."""
    p=3.
    s=2.0
    q=p**(-s)
    h=1e-5
    log_factor=lambda z: -np.log(1-p**(-z))
    negative_derivative=-(log_factor(s+h)-log_factor(s-h))/(2*h)
    assert np.isclose(negative_derivative,np.log(p)/(p**s-1),rtol=1e-8)
    assert np.isclose(np.log(p)*q/(1-q),np.log(p)/(p**s-1))
    assert np.isclose(sum(np.log(p)*q**k for k in range(1,30)),np.log(p)/(p**s-1))


def test_continuous_weighted_psi_viewport(monkeypatch):
    """Same physical coordinate map at every range; real jumps only."""
    from shared.mathematics.number_theory import prime_power_events
    from shared.mathematics.distributions import step_vertices
    from shared.core.layout_audit import check_regions
    root=project_dir("001")
    monkeypatch.setenv("MATH_VIDEO_THEME",str(root/"theme.yaml"))
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from chapter_four_layout import weighted_psi_chart,psi_curve_on_axis
    from chapter_one_layout import heading,eq_at
    events=prime_power_events(60)
    arrays={"prime_power_events":events}
    small=weighted_psi_chart(arrays,12)
    full=weighted_psi_chart(arrays,60,trend=True)
    for x in (0,15,30,45,60):
        assert np.allclose(small[0].c2p(x,0),full[0].c2p(x,0))
    check_regions({"title":heading("Weighted Prime Counts"),
                   "formula":eq_at(r"\psi(x)/x\to1",.5,.18,.82,.11),"chart":full})
    for limit in (12,12.5,23,37.75,60):
        v=step_vertices([(q,np.log(p)) for q,p,k in events],start=0,end=limit)
        curve=psi_curve_on_axis(arrays,full[0],limit)
        assert np.allclose(curve.get_start(),full[0].c2p(0,0))
        assert np.allclose(curve.get_end(),full[0].c2p(60,v[-1,1]*60/limit))
        # Every segment is horizontal or vertical, not an interpolated
        # diagonal created by matching unrelated graph path topology.
        d=np.diff(curve.get_anchors(),axis=0)
        assert np.all((np.abs(d[:,0])<1e-8)|(np.abs(d[:,1])<1e-8))


def test_mapped_equation_transform_handles_unequal_glyph_families(monkeypatch):
    """Reproduce the exact d17 take_log transitions through animation.begin.

    A source-only layout test cannot detect FadeTransformPieces. Exercise
    beginning, intermediate interpolation, finish and canonical cleanup.
    """
    from manim import Scene, FadeTransformPieces
    root=project_dir("001")
    monkeypatch.setenv("MATH_VIDEO_THEME",str(root/"theme.yaml"))
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from chapter_four import equation,MappedEquationTransform
    examples=[
        (equation(r"F_p(s)","=",r"(1-p^{-s})^{-1}"),
         equation(r"\ln",r"F_p(s)","=","-",r"\ln",r"(1-p^{-s})"),
         {r"(1-p^{-s})^{-1}":r"(1-p^{-s})"}),
        (equation(r"\zeta(s)","=",r"\prod_p",r"(1-p^{-s})^{-1}"),
         equation(r"\ln",r"\zeta(s)","=",r"\sum_p",r"\ln F_p(s)"),
         {r"\prod_p":r"\sum_p",r"(1-p^{-s})^{-1}":r"\ln F_p(s)"}),
    ]
    for source,target,key_map in examples:
        scene=Scene()
        scene.add(source)
        expected=target.get_all_points().copy()
        anim=MappedEquationTransform(source,target,key_map=key_map)
        assert not any(isinstance(a,FadeTransformPieces) for a in anim.animations)
        anim._setup_scene(scene)
        anim.begin()
        for alpha in (.25,.5,.75,1.):
            anim.interpolate(alpha)
        anim.finish()
        anim.clean_up_from_scene(scene)
        assert scene.mobjects==[target]
        assert np.allclose(target.get_all_points(),expected)


def test_explicit_formula_counting_bridge_examples():
    from shared.mathematics.number_theory import prime_power_events
    from shared.mathematics.distributions import chebyshev_values
    e=prime_power_events(60)
    assert np.isclose(chebyshev_values([6.5],e)[0],np.log(60))
    assert np.isclose(chebyshev_values([5],e,midpoint=True)[0],np.log(12)+np.log(5)/2)
    rho=.5+14.134725141734693j
    x=6.5
    m=2
    assert np.isclose(-m*np.exp(rho*np.log(x))/rho,-m*x**rho/rho)


def test_perron_boundary_residue_and_trivial_sum():
    """Independent numerical checks of the new worked examples."""
    import math
    import mpmath as mp
    for c in (.25,1.,2.):
        T=100000.
        assert math.isclose(math.atan(T/c)/math.pi,.5,abs_tol=1e-5)
    # A double pole's leading coefficient need not be its residue.
    assert 3+5*0==3
    assert (3+5*.01-3)/.01==pytest.approx(5.)
    with mp.workdps(40):
        assert mp.almosteq(mp.zeta(0),-mp.mpf(1)/2)
        assert mp.almosteq(mp.diff(mp.zeta,0),-mp.log(2*mp.pi)/2)
        assert mp.almosteq(-mp.diff(mp.zeta,0)/mp.zeta(0),-mp.log(2*mp.pi))
        for x in (2.,3.,6.5,60.):
            expected=-math.log1p(-x**(-2))/2
            assert sum(x**(-2*k)/(2*k) for k in range(1,100))==pytest.approx(expected)
        for d in (mp.mpf(".1"),mp.mpf(".01"),mp.mpf(".001")):
            s=1+d
            f=lambda z: 1/(z-1)
            assert mp.almosteq(-mp.diff(f,s)/f(s),1/(s-1),rel_eps=mp.mpf('1e-35'))
            assert 1/(s-1) <= mp.zeta(s) <= 1/(s-1)+1


def test_d18_motion_windows_cover_all_spoken_shots():
    from pipeline.preflight_documentary_chapter import selected_motion_windows
    root=project_dir("001")
    beat=json.loads((root/"documentary/chapters/ch04.json").read_text())["beats"][2]
    required=set().union(*(v for k,v in selected_motion_windows(4).items() if k.startswith("d18")))
    assert len(beat["shots"])==len(required)==20
    assert {"kernel_substitution","split_kernel","substitute_kernel","residue_definition","pole_surface",
            "residue_theorem","contour_limit","pole_order_one","pole_at_one",
            "origin_residue","trivial_residues"}<=required


def test_render_only_d18_partition_preserves_all_frames_and_cues():
    from pipeline.documentary_chapter_four import render_schedules,D18_PARTS,D18_WINDOWS
    from pipeline.preflight_documentary_chapter import selected_motion_windows
    root=project_dir("001")
    chapter=json.loads((root/"documentary/chapters/ch04.json").read_text())
    beats={b["id"]:b for b in chapter["beats"]}
    specs,cues,_,_=chapter_config(4)
    for fps in (30,60):
        source={}
        for name,spec in specs.items():
            source[name],_=schedule_for(name,beats,
                revise_sample(name,synthetic_samples(beats,spec,chapter=4),chapter=4),
                fps,specification=spec,extra_cues=cues)
        rendered,plans=render_schedules(4,specs,source)
        assert list(rendered)==["d16","d17","d18a","d18b","d18c","d18d","d18e","d18f","d19","d20","d21"]
        assert sum(p.frames for p in plans.values())==sum(p.frames for p in source.values())
        offset=0
        actual=[]
        for i,(sid,first,last,_) in enumerate(D18_PARTS):
            plan=plans[sid]
            if i:
                assert plan.event(f"d18:shot:{first}").frame==3
            assert set(selected_motion_windows(4)[sid])==set(D18_WINDOWS[first-1:last])
            for event in plan.events:
                actual.append((event.id,offset+event.frame))
            offset+=plan.frames
        assert offset==source["d18"].frames
        assert actual==[(e.id,e.frame) for e in source["d18"].events]
        assert max(plans[sid].frames for sid,_,_,_ in D18_PARTS)<source["d18"].frames/3
        assert all(plans[name] is source[name] for name in ("d16","d17","d19","d20","d21"))


def test_derivative_fraction_row_has_typographic_spacing(monkeypatch):
    from manim import VGroup
    from shared.core.layout import FRAME_WIDTH,normalized_point
    from shared.core.layout_audit import check_regions
    root=project_dir("001")
    monkeypatch.setenv("MATH_VIDEO_THEME",str(root/"theme.yaml"))
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from chapter_four import derivative_fraction_row
    examples=[
        ("p",(r"(1-p^{-s})'",),("1","-",r"p^{-s}")),
        ("p",(r"p^{-s}",r"\cdot",r"\ln p"),("1","-",r"p^{-s}")),
        ("2",(r"2^{-s}",r"\cdot",r"\ln 2"),("1","-",r"2^{-s}")),
    ]
    for prime,top,bottom in examples:
        lhs,frac=derivative_fraction_row(prime,top,bottom)
        gap=(frac.get_left()[0]-lhs.get_right()[0])/FRAME_WIDTH
        assert .008 <= gap <= .02
        assert np.isclose(lhs[-1].get_center()[1],frac[1].get_center()[1])
        assert np.allclose(VGroup(lhs,frac).get_center(),normalized_point(.5,.48))
        check_regions({"operator":lhs,"fraction":frac})


def test_d17_derivative_stops_at_geometric_fraction():
    """No cancelled-power detour in narration, shot schedule or displayed algebra."""
    import re
    from pipeline.preflight_documentary_chapter import selected_motion_windows
    root=project_dir("001")
    beat=json.loads((root/"documentary/chapters/ch04.json").read_text())["beats"][1]
    assert beat["id"]=="d17"
    assert len(beat["shots"])==11
    assert [q["cue"] for q in beat["shots"][2:5]]==[
        "Watch the inner derivative.","Now set p equal to two.","Expand the geometric series."]
    assert "Reverse that simplification" not in beat["narration"]
    assert "Multiply the top and bottom" not in beat["narration"]
    assert "cancel_powers" not in selected_motion_windows(4)["d17"]
    scene=(root/"scenes/documentary/chapter_four.py").read_text().split("class LogDerivative",1)[1].split("def counting_marker",1)[0]
    # Sub-shot animation groups may reference the same cue; only count the
    # actual shot-entry calls, which must remain ordered and unique.
    assert [int(n) for n in re.findall(r'self\.at\(c,"d17:shot:(\d+)"\)',scene)]==list(range(1,12))
    assert r"\frac{\ln p}{p^s-1}" not in scene
    assert r"\frac{p^{-s}\cdot\ln p}{1-p^{-s}}" in scene
    assert "lhs_multiplied" not in scene and "lhs_reduced" not in scene


def test_perron_shortcut_and_spoken_weight_cues():
    from pipeline.documentary_chapter_four import CHAPTER_CUES,D18_WINDOWS
    root=project_dir("001")
    beats={b["id"]:b for b in json.loads((root/"documentary/chapters/ch04.json").read_text())["beats"]}
    b=beats["d18"]
    assert [s["cue"] for s in b["shots"][2:6]]==[
        "Perron's formula gives us this switch as a complex integral.",
        "Now substitute this integral for K of x over n.",
        "Split the ratio raised to s into x to the s divided by n to the s.",
        "Look at the series that remains.",
    ]
    assert "Why exactly one half?" not in b["narration"]
    assert "inverse tangent" not in b["narration"]
    assert "kernel_half" not in D18_WINDOWS and "midpoint" not in D18_WINDOWS
    for name,prefix in (("d16","step_"),("d17","coefficient_")):
        positions=[beats[name]["narration"].index(CHAPTER_CUES[name][f"{prefix}{n}"]) for n in range(2,10)]
        assert positions==sorted(positions) and len(set(positions))==8
    scene=(root/"scenes/documentary/chapter_four.py").read_text()
    assert "kernel_half" not in scene and "mid_example" not in scene
    assert "def spoken_sequence" in scene


def test_spoken_sequence_starts_each_group_at_measured_cue(monkeypatch):
    from types import SimpleNamespace
    root=project_dir("001")
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from chapter_four import RhythmBeat
    calls=[]
    clock=SimpleNamespace(cursor=10)
    class Harness:
        def at(self,c,key):
            c.cursor={"a":10,"b":42,"c":97}[key]
        def sequence(self,c,phases,*,window,seconds):
            calls.append((c.cursor,phases,window,seconds))
            c.cursor+=2
        def review_motion(self,c,window,start):
            calls.append((window,start,c.cursor))
    RhythmBeat.spoken_sequence(Harness(),clock,
        [("a",[1],1.),("b",[2],1.5),("c",[3],2.)],window="weights")
    assert calls==[(10,[1],None,1.),(42,[2],None,1.5),(97,[3],None,2.),("weights",10,99)]



def test_log_derivative_surface_uses_actual_values_and_correct_poles():
    from shared.mathematics.log_derivative_surface import (
        HEIGHT_CAP,log_derivative_modulus,pole_locations,sample_surface,
    )
    rho=.5+14.134725141734693j
    poles=pole_locations(rho)
    assert len(poles)==8 and 0 not in poles and -1 not in poles and -3 not in poles
    assert np.isclose(log_derivative_modulus(0),np.log(2*np.pi),rtol=1e-12)
    assert log_derivative_modulus(-1)<HEIGHT_CAP
    for p in poles:
        assert log_derivative_modulus(p+.001)>900
    xs,ts,h=sample_surface(rho)
    assert np.isfinite(h).all() and np.max(h)==HEIGHT_CAP
    assert np.array_equal(h,h[::-1])
    for p in poles:
        i=np.argmin(abs(xs-p.real));j=np.argmin(abs(ts-p.imag))
        assert xs[i]==p.real and ts[j]==p.imag and h[j,i]==HEIGHT_CAP
    assert np.isclose(h[np.where(ts==0)[0][0],np.where(xs==0)[0][0]],np.log(2*np.pi))


def test_pole_surface_orbit_stays_in_safe_viewport(monkeypatch):
    from shared.core.anchors import state_digest
    from shared.core.layout_audit import check_regions
    root=project_dir("001")
    monkeypatch.setenv("MATH_VIDEO_THEME",str(root/"theme.yaml"))
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from chapter_four_layout import pole_surface_view
    a={"zeros":np.array([.5+14.134725141734693j])}
    anchor=pole_surface_view(a)
    digest=state_digest(anchor)
    surface=anchor.objects["plot"]
    from chapter_four_surface import world
    for obj,points in surface.paths:
        if obj is surface.critical_floor or obj is surface.critical_trace:
            assert np.allclose(points[:,0],world(.5,0,0)[0])
    assert surface.critical_floor in surface.submobjects
    assert surface.critical_trace in surface.submobjects
    for angle in (-34,-29,-24,-19,-14):
        anchor.objects["plot"].pose(angle)
        check_regions(anchor.objects)
    anchor.objects["plot"].pose(-24)
    assert state_digest(anchor)==digest



def test_simple_poles_only_and_surface_follows_definition():
    from pipeline.documentary_chapter_four import CHAPTER_CUES,D18_WINDOWS
    root=project_dir("001")
    beats={b["id"]:b for b in json.loads((root/"documentary/chapters/ch04.json").read_text())["beats"]}
    narration=" ".join(b["narration"] for b in beats.values())
    assert "multiplicity" not in narration and "higher order" not in narration
    assert "fails to be analytic" not in narration
    d18=beats["d18"]
    assert d18["shots"][7]["cue"].startswith("Now look at the magnitude")
    assert d18["shots"][8]["cue"].startswith("Cauchy's residue theorem")
    assert d18["narration"].index("A pole is a point")<d18["narration"].index(d18["shots"][7]["cue"])
    assert "surface_orbit" not in CHAPTER_CUES["d17"]
    assert "pole_surface" in D18_WINDOWS and "higher_poles" not in D18_WINDOWS
    scene=(root/"scenes/documentary/chapter_four.py").read_text()
    assert r"\left(-\frac{\zeta'(s)}{\zeta(s)}\right)" in scene
    assert "higher_poles" not in scene



def test_residue_theorem_precedes_connected_worked_example():
    from pipeline.documentary_chapter_four import CHAPTER_CUES,D18_WINDOWS
    root=project_dir("001")
    beat=json.loads((root/"documentary/chapters/ch04.json").read_text())["beats"][2]
    narration=beat["narration"]
    assert beat["shots"][8]["cue"].startswith("Cauchy's residue theorem")
    assert beat["shots"][9]["cue"]=="Take a concrete example."
    assert "Draw a small counterclockwise circle" not in narration
    assert "Every other integer power integrates" not in narration
    assert D18_WINDOWS[8:10]==("residue_theorem","residue_definition")
    keys=("residue_rule","target_numerators","residue_two","residue_four","enclose_one","enclose_both")
    positions=[narration.index(CHAPTER_CUES["d18"][k]) for k in keys]
    assert positions==sorted(positions)
    scene=(root/"scenes/documentary/chapter_four.py").read_text()
    assert "contour_calc" not in scene and "circle_group" not in scene
    assert r'"\frac5{s-2}","+",r"\frac3{s-4}"' in scene
    assert r"\oint_C f(s)\,ds=5+3=8" in scene
    for epsilon in (.01,.001,.0001):
        f=lambda s:5/(s-2)+3/(s-4)
        assert (2+epsilon-2)*f(2+epsilon)==pytest.approx(5,abs=2*epsilon)
        assert (4+epsilon-4)*f(4+epsilon)==pytest.approx(3,abs=3*epsilon)



def test_pop_science_sequence_keeps_arithmetic_and_removes_detours():
    root=project_dir("001")
    beats={b["id"]:b for b in json.loads((root/"documentary/chapters/ch04.json").read_text())["beats"]}
    assert "s minus rho times" not in beats["d17"]["narration"]
    assert "s minus rho times" in beats["d18"]["narration"]
    assert "counterclockwise" not in beats["d18"]["narration"]
    assert "divided by two pi i" not in beats["d18"]["narration"]
    assert "divergent harmonic series" not in beats["d18"]["narration"]
    scene=(root/"scenes/documentary/chapter_four.py").read_text()
    assert r"\int_{\rm right}" not in scene
    assert "reflected=plane.dot(rho.conjugate(),th[PURPLE],radius=.085)" in scene
    assert "FadeIn(dot,scale=1.5)" not in scene
