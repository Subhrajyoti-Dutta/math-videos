"""Chapter 3 mathematical, timing, and real-layout regression tests."""
import json
import numpy as np
from pipeline.project import project_dir
from pipeline.documentary_chapter_two import chapter_config,scene_file
from pipeline.preflight_documentary_chapter import synthetic_samples
from pipeline.documentary_revision import revise_sample
from pipeline.documentary_timing import schedule_for
from shared.narration.cache import SAMPLE_RATE


def test_chapter_three_timing_and_canonical_coverage():
    root=project_dir("001")
    chapter=json.loads((root/"documentary/chapters/ch03.json").read_text())
    beats={b["id"]:b for b in chapter["beats"]}
    scenes,cues,_,reuse=chapter_config(3)
    assert not reuse
    assert [b for spec in scenes.values() for b in spec["beats"]]==list(beats)
    assert all(a["exit"]==b["entry"] for a,b in zip(chapter["beats"],chapter["beats"][1:]))
    for name,spec in scenes.items():
        assert scene_file(3,name)=="chapter_three.py"
        sample=synthetic_samples(beats,spec,chapter=3)
        revised=revise_sample(name,sample,chapter=3)
        extension=revised["visual_revision"]["animated_extension_seconds"]
        assert extension==(7.0 if name=="d15" else 0.)
        assert revised["visual_revision"]["max_estimated_inter_group_gap_seconds"]<=3.0+extension+1/SAMPLE_RATE
        for fps in (30,60):
            plan,holds=schedule_for(name,beats,revised,fps,specification=spec,extra_cues=cues)
            assert plan.frames*SAMPLE_RATE//fps>=revised["planned"]["frames"]
            assert len(holds)==sum(bool(shot["hold_after_seconds"]) for b in spec["beats"] for shot in beats[b]["shots"])
            if name=="d15":
                h=next(h for h in holds if h["shot"]==3)
                assert 7.0<=h["requested_seconds"]<=9.5
                assert plan.event("d15:hold:3:end").frame-plan.event("d15:hold:3:start").frame>=7*fps
            if name=="d11":
                assert plan.event("revision:blank:end").frame==round(.5*fps)
                assert plan.event("revision:card:end").frame==2*fps


def test_turning_arrows_and_tail_bound():
    from shared.mathematics.complex_analysis import partial_sum_path,continued_zeta
    for t in np.linspace(0,4,41):
        s=2+1j*t
        p=partial_sum_path(s,32)
        assert np.allclose(np.abs(np.diff(p)),np.arange(1,33,dtype=float)**-2)
        assert abs(continued_zeta(s)-p[-1])<=1/32
        assert p.real.min()>=-.2 and p.real.max()<=1.85
        assert p.imag.min()>=-.9 and p.imag.max()<=.9
    assert np.isclose(continued_zeta(-1),-1/12)
    assert abs(continued_zeta(-2))<1e-12
    assert abs(continued_zeta(-4))<1e-12


def test_grid_values_and_pole_segments(monkeypatch):
    root=project_dir("001")
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from chapter_three_layout import map_data,split_visible
    from shared.mathematics.complex_analysis import continued_zeta
    for z,w,_ in map_data("square"):
        assert np.allclose(w,z*z)
    for kind in ("partial","continued"):
        for z,w,_ in map_data(kind):
            good=np.abs(z-1)>.17
            assert np.all(np.isfinite(w[good]))
            assert np.all(~np.isfinite(w[~good]))
            for i in np.flatnonzero(good)[::13]:
                assert abs(w[i]-continued_zeta(z[i]))<1e-10
    class View:
        def contains(self,z):
            return abs(z)<10
    # Even when both endpoints are outside the excluded disk, reject a
    # segment that passes through it. Keep separated valid pieces only.
    z=np.array([.5,.7,1.3,1.5],dtype=complex)
    pieces=split_visible(z,z,View(),.17)
    assert len(pieces)==2
    assert all(len(p)==2 for p in pieces)


def test_chapter_three_anchor_factories(monkeypatch):
    from shared.core.anchors import state_digest
    from shared.core.layout_audit import check_regions
    root=project_dir("001")
    monkeypatch.setenv("MATH_VIDEO_THEME",str(root/"theme.yaml"))
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from chapter_three_layout import (complex_plane,zeta_input_output,zeta_map,
                                      critical_line_and_pair,arrow_planes,map_planes)
    from shared.mathematics.complex_analysis import zeta_zero
    zeros=np.asarray([complex(zeta_zero(i)) for i in (1,2,3)])
    x=np.linspace(2,60,200)
    wave=-2*np.real(np.exp(zeros[0]*np.log(x))/zeros[0])
    arrays={"zeros":zeros,"reconstruction_x":x,"pair_waves":np.array([wave])}
    for factory in (complex_plane,zeta_input_output,zeta_map,lambda:zeta_map(True),
                    lambda:critical_line_and_pair(arrays)):
        a=factory()
        check_regions(a.objects)
        assert state_digest(a)==state_digest(factory())
    for p in (*arrow_planes(),*map_planes("square"),*map_planes("zeta")):
        assert np.isclose(np.linalg.norm(p.project(1)-p.project(0)),
                          np.linalg.norm(p.project(1j)-p.project(0)))



def test_argand_plane_uses_wide_equal_unit_grid_and_integrated_labels(monkeypatch):
    from shared.core.layout import FRAME_WIDTH
    root=project_dir("001")
    monkeypatch.setenv("MATH_VIDEO_THEME",str(root/"theme.yaml"))
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from chapter_three_layout import rotation_plane,single_plane,Plane,GRID_OPACITY
    p=rotation_plane()
    assert p.real_axis[0].get_length()>=.60*FRAME_WIDTH
    assert np.isclose(p.units[0],p.units[1])
    assert set(p.y_labels)=={-4,-3,-2,-1,1,2,3,4}
    assert p.ylim[0]==-p.ylim[1] and p.xlim[0]==-p.xlim[1]
    for y,m in p.y_labels.items():
        assert m.tex_string==f"{y:g}i"
        anchor=p.project(1j*y)
        assert np.isclose(m.get_center()[1],anchor[1])
        assert m.get_right()[0]<anchor[0]
    assert len(p.grid)==24
    assert np.isclose(p.grid[0].get_stroke_opacity(),GRID_OPACITY)
    for line in p.grid:
        a,b=line.get_start(),line.get_end()
        if np.isclose(a[0],b[0]):
            assert np.isclose((a[0]-p.project(0)[0])/p.units[0],
                              round((a[0]-p.project(0)[0])/p.units[0]))
            assert np.isclose(a[1],p.project(p.ylim[0]*1j)[1])
            assert np.isclose(b[1],p.project(p.ylim[1]*1j)[1])
        else:
            assert np.isclose(a[1],b[1])
            assert np.isclose((a[1]-p.project(0)[1])/p.units[1],
                              round((a[1]-p.project(0)[1])/p.units[1]))
    assert single_plane().real_axis[0].get_length()>.5*FRAME_WIDTH
    real=Plane((.5,.55),(-2,2),(-2,2),complex_ticks=False)
    assert real.y_labels[1].tex_string=="1"


def test_argand_arrowheads_are_small_without_changing_endpoints(monkeypatch):
    root=project_dir("001")
    monkeypatch.setenv("MATH_VIDEO_THEME",str(root/"theme.yaml"))
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from chapter_three_layout import rotation_plane,arrow_planes,ARROW_TIP_LENGTH,ARROW_TIP_RATIO
    for p,start,end in ((rotation_plane(),0,1),(rotation_plane(),0,-2j),
                        (rotation_plane(),0,2+1j),(arrow_planes()[1],1,1+1/64)):
        arrow=p.arrow(end,start)
        a,b=p.project(start),p.project(end)
        assert np.allclose(arrow.get_start(),a,atol=1e-8)
        assert np.allclose(arrow.get_end(),b,atol=1e-8)
        length=np.linalg.norm(b-a)
        direction=(b-a)/length
        tip_length=np.ptp(arrow.get_tip().get_all_points()@direction)
        assert 0<tip_length<=min(ARROW_TIP_LENGTH,ARROW_TIP_RATIO*length)+1e-7



def test_persistent_argand_and_uniform_zeta_grid(monkeypatch):
    root=project_dir("001")
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from chapter_three_layout import rotation_plane,single_plane,map_data,map_planes,mapping_pairs
    p,q=rotation_plane(),single_plane()
    assert p.xlim==q.xlim and p.ylim==q.ylim and p.units==q.units
    for z in (0,1,-2j,3+4j):
        assert np.allclose(p.project(z),q.project(z))
    lines=map_data("partial")
    hs=[z for z,w,h in lines if h];vs=[z for z,w,h in lines if not h]
    assert np.allclose(np.diff([z[0].imag for z in hs]),.25)
    assert np.allclose(np.diff([z[0].real for z in vs]),.25)
    assert all(np.isclose(z[0].imag,-4.2) and np.isclose(z[-1].imag,4.2) for z in vs)
    assert all(z.real.min()>1 for z,w,h in lines)
    assert all(np.isclose(z[0].real,1.001) for z in hs)
    p,q=map_planes("zeta")
    pairs=mapping_pairs("partial",p,q)
    assert pairs and any(h for a,b,h in pairs) and any(not h for a,b,h in pairs)
    for a,b,h in pairs:
        assert len(a.get_points())==len(b.get_points())



def test_expanded_critical_strip_formula_clearance(monkeypatch):
    from manim import VGroup
    from shared.core.layout_audit import check_regions
    from shared.mathematics.complex_analysis import zeta_zero
    root=project_dir("001")
    monkeypatch.setenv("MATH_VIDEO_THEME",str(root/"theme.yaml"))
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from chapter_one_layout import heading,caption,plot_formula
    from chapter_three_layout import zero_overview
    arrays={"zeros":np.asarray([complex(zeta_zero(i)) for i in (1,2,3)])}
    p,strip,edges,line,marks,heights=zero_overview(arrays)
    for tex in (r"0<\operatorname{Re}(s)<1",r"\operatorname{Re}(s)=\frac12",
                r"\zeta(\rho)=0,\quad 0<\operatorname{Re}(\rho)<1\quad\Longrightarrow\quad\operatorname{Re}(\rho)=\frac12"):
        check_regions({"title":heading("The critical strip"),
                       "formula":plot_formula(tex,w=.89),
                       "plot":VGroup(p.axes,strip,edges,line,marks,heights),
                       "caption":caption("Different real and imaginary axis scales.")})



def test_functional_equation_and_negative_even_zeros():
    import mpmath as mp
    with mp.workdps(40):
        for s in (mp.mpf("-1"),mp.mpc("-2.5","3"),mp.mpc("-.2","-4")):
            rhs=2**s*mp.pi**(s-1)*mp.sin(mp.pi*s/2)*mp.gamma(1-s)*mp.zeta(1-s)
            assert abs(rhs-mp.zeta(s))<mp.mpf("1e-35")
        for n in (1,2,3,4):
            s=-2*n
            assert mp.zeta(s)==0
            assert mp.isfinite(mp.gamma(1-s)*mp.zeta(1-s))
            assert mp.gamma(1-s)*mp.zeta(1-s)!=0



def test_critical_line_trace_and_crossing_detection():
    from shared.mathematics.complex_analysis import critical_line_samples,polyline_crossings,zeta_zero,continued_zeta
    zeros=np.array([complex(zeta_zero(i)) for i in (1,2,3)])
    ts,ws,indices=critical_line_samples(zeros,step=.05)
    assert np.all(np.diff(ts)>0)
    assert np.allclose(ts[indices],zeros.imag,atol=1e-12)
    assert np.max(np.abs(ws[indices]))<1e-9
    for j in (0,10,100,len(ts)-1):
        assert abs(ws[j]-continued_zeta(.5+1j*ts[j],digits=25))<1e-12
    # A true transverse crossing in a simple polyline, not at origin.
    events=polyline_crossings(np.arange(4),np.array([1+1j,3+3j,1+3j,3+1j]))
    assert len(events)==1
    assert abs(events[0][0]-2.5)<1e-12
    assert abs(events[0][1]-(2+2j))<1e-12


def test_critical_line_output_viewports(monkeypatch):
    from shared.core.layout_audit import check_regions
    root=project_dir("001")
    monkeypatch.setenv("MATH_VIDEO_THEME",str(root/"theme.yaml"))
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from chapter_three_layout import critical_output_plane,zero_overview
    from shared.mathematics.complex_analysis import zeta_zero
    zeros=np.array([complex(zeta_zero(i)) for i in (1,2,3)])
    p,*_=zero_overview({"zeros":zeros})
    assert p.xlim==(-1,2)
    a,b=critical_output_plane(),critical_output_plane(dominant=True)
    assert b.units[0]>a.units[0]
    assert b.units[0]==b.units[1]
    assert all(b.contains(z) for z in (-1.46,2.35+1.57j,-1.3j))
    check_regions({"output":b.axes})



def test_extended_critical_line_contains_ten_numerical_zeros(monkeypatch):
    from shared.mathematics.complex_analysis import critical_line_samples,zeta_zero
    root=project_dir("001")
    monkeypatch.setenv("MATH_VIDEO_THEME",str(root/"theme.yaml"))
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from chapter_three_layout import critical_output_plane
    from shared.core.layout_audit import check_regions
    zeros=np.array([complex(zeta_zero(i)) for i in range(1,11)])
    ts,ws,indices=critical_line_samples(zeros,step=.025,stop=50.)
    assert ts[-1]==50 and len(indices)==10
    assert np.max(np.abs(ws[indices]))<1e-9
    p=critical_output_plane(dominant=True,extended=True)
    assert p.units[0]==p.units[1]
    assert all(p.contains(z) for z in ws)
    check_regions({"output":p.axes})



def test_extended_d15_motion_preserves_original_pcm(tmp_path):
    import wave
    root=project_dir("001")
    chapter=json.loads((root/"documentary/chapters/ch03.json").read_text())
    beats={b["id"]:b for b in chapter["beats"]}
    scenes,_,_,_=chapter_config(3)
    sample=synthetic_samples(beats,scenes["d15"],chapter=3)
    old=sample["planned"]
    pcm=np.zeros(old["frames"],dtype="<i2")
    for g in old["groups"]:
        start=round(g["start"]*SAMPLE_RATE)
        end=round((g["start"]+g["duration"])*SAMPLE_RATE)
        pcm[start:end]=1234
    source=tmp_path/"original.wav"
    dest=tmp_path/"timed.wav"
    with wave.open(str(source),"wb") as w:
        w.setparams((1,2,SAMPLE_RATE,0,"NONE","not compressed"))
        w.writeframes(pcm.tobytes())
    original_bytes=source.read_bytes()
    revised=revise_sample("d15",sample,source,dest,chapter=3)
    with wave.open(str(dest),"rb") as w:
        actual=np.frombuffer(w.readframes(w.getnframes()),dtype="<i2")
    assert source.read_bytes()==original_bytes
    assert len(actual)==revised["planned"]["frames"]
    assert np.array_equal(actual[actual!=0],pcm[pcm!=0])
    edits=revised["visual_revision"]["pcm_edits"]
    assert sum(add for _,_,add in edits)==7*SAMPLE_RATE
    for before,after in zip(old["groups"],revised["planned"]["groups"]):
        start=round(before["start"]*SAMPLE_RATE)
        shifted=round(after["start"]*SAMPLE_RATE)
        end=round((before["start"]+before["duration"])*SAMPLE_RATE)
        assert np.array_equal(pcm[start:end],actual[shifted:shifted+end-start])


def test_extended_zero_labels_clear_title_and_output(monkeypatch):
    from shared.core.layout_audit import check_regions
    from shared.mathematics.complex_analysis import zeta_zero
    root=project_dir("001")
    monkeypatch.setenv("MATH_VIDEO_THEME",str(root/"theme.yaml"))
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from chapter_three_layout import critical_output_plane,extended_zero_label
    from chapter_one_layout import heading
    plane=critical_output_plane(dominant=True,extended=True)
    title=heading("The Critical Strip")
    for number in range(4,11):
        ordinate=float(zeta_zero(number).imag)
        formula=extended_zero_label(number,ordinate)
        check_regions({"title":title,"formula":formula,"plot":plane.axes})

