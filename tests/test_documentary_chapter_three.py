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
    chapter=json.loads((root/"editions/documentary/chapters/ch03.json").read_text())
    beats={b["id"]:b for b in chapter["beats"]}
    scenes,cues,_,reuse=chapter_config(3)
    assert not reuse
    assert [b for spec in scenes.values() for b in spec["beats"]]==list(beats)
    assert all(a["exit"]==b["entry"] for a,b in zip(chapter["beats"],chapter["beats"][1:]))
    for name,spec in scenes.items():
        assert scene_file(3,name)=="chapter_three.py"
        sample=synthetic_samples(beats,spec,chapter=3)
        revised=revise_sample(name,sample,chapter=3)
        assert revised["planned"]["frames"]-sample["planned"]["frames"]==(4*SAMPLE_RATE if name=="d11" else 0)
        for fps in (30,60):
            plan,holds=schedule_for(name,beats,revised,fps,specification=spec,extra_cues=cues)
            assert plan.frames*SAMPLE_RATE//fps>=revised["planned"]["frames"]
            assert len(holds)==sum(bool(shot["hold_after_seconds"]) for b in spec["beats"] for shot in beats[b]["shots"])
            if name=="d11":
                assert plan.event("revision:blank:end").frame==round(.5*fps)
                assert plan.event("revision:card:end").frame==4*fps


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
