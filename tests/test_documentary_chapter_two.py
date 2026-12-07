"""Offline canonical coverage and numerical checks for the second chapter."""
import json
import numpy as np
from pipeline.project import project_dir
from pipeline.documentary_chapter_two import chapter_config
from pipeline.preflight_documentary_chapter import synthetic_samples
from pipeline.documentary_revision import revise_sample
from pipeline.documentary_timing import schedule_for
from shared.narration.cache import SAMPLE_RATE


def test_chapter_two_schedule_and_reuse():
    root=project_dir("001")
    chapter=json.loads((root/"editions/documentary/chapters/ch02.json").read_text())
    beats={b["id"]:b for b in chapter["beats"]}
    scenes,cues,_,reuse=chapter_config(2)
    assert [b for spec in scenes.values() for b in spec["beats"]]==list(beats)
    assert reuse=={"d07":"02_basel_to_zeta","euler":"03_euler_bridge"}
    assert all(a["exit"]==b["entry"] for a,b in zip(chapter["beats"],chapter["beats"][1:]))
    for name,spec in scenes.items():
        sample=synthetic_samples(beats,spec,chapter=2)
        revised=revise_sample(name,sample,chapter=2)
        for fps in (30,60):
            plan,holds=schedule_for(name,beats,revised,fps,specification=spec,extra_cues=cues)
            assert plan.frames*SAMPLE_RATE//fps>=revised["planned"]["frames"]
            assert len(holds)==sum(bool(shot["hold_after_seconds"]) for b in spec["beats"] for shot in beats[b]["shots"])
            if name=="d06":
                assert plan.event("revision:blank:end").frame==round(.5*fps)
                assert plan.event("revision:card:end").frame==2*fps
        assert max((h["requested_seconds"] for h in holds),default=0)<=2.5
        assert revised["visual_revision"]["max_estimated_inter_group_gap_seconds"]<=3.0+1/SAMPLE_RATE
        if name=="euler":
            assert revised["planned"]["frames"]<sample["planned"]["frames"]


def test_reciprocal_blocks_and_real_zeta(monkeypatch):
    root=project_dir("001")
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from chapter_two_layout import real_data
    x,y=real_data()
    assert x.min()>1 and np.all(np.diff(x)>0)
    assert np.all(np.diff(y)<0)
    assert np.isclose(y[np.flatnonzero(x==2)[0]],np.pi**2/6)
    assert np.isclose(y[np.flatnonzero(x==3)[0]],1.202056903159594)
    assert np.isclose(y[np.flatnonzero(x==4)[0]],np.pi**4/90)
    for lo,hi in ((3,4),(5,8),(9,16)):
        assert sum(1/n for n in range(lo,hi+1))>=.5
        assert (hi-lo+1)/hi==.5



def test_chapter_two_anchor_factories_construct_and_validate(monkeypatch):
    """Exercise all actual handoff compositions before long scene renders."""
    from shared.core.anchors import state_digest
    from shared.core.layout_audit import check_regions
    root=project_dir("001")
    monkeypatch.setenv("MATH_VIDEO_THEME",str(root/"theme.yaml"))
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from chapter_two_layout import harmonic_terms,zeta_real_curve,zeta_terms_and_primes,euler_boundary
    for factory in (harmonic_terms,zeta_real_curve,zeta_terms_and_primes,euler_boundary):
        anchor=factory()
        check_regions(anchor.objects)
        assert state_digest(anchor)==state_digest(factory())
    from chapter_two_layout import real_plot
    for s in (1.2,2.,3.,4.,6.):
        parts=real_plot(s)
        import mpmath as mp
        assert np.allclose(parts["point"].get_center(),
                           parts["axes"].c2p(s,float(mp.zeta(s))),atol=1e-8)



def test_euler_revision_products_and_observation_windows(monkeypatch):
    from pipeline.documentary_chapter_two import scene_file
    root=project_dir("001")
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from euler_revision import INITIAL_CHOICES, chosen_product
    assert [chosen_product(c) for c in INITIAL_CHOICES]==list(range(1,7))
    assert [chosen_product(c) for c in ((2,1,0,0),(1,1,1,0),(2,1,1,0))]==[12,30,60]
    assert len({chosen_product((i,j,0,0)) for i in range(3) for j in range(3)})==9
    assert scene_file(2,"euler")=="euler_revision.py"
    chapter=json.loads((root/"editions/documentary/chapters/ch02.json").read_text())
    beats={b["id"]:b for b in chapter["beats"]}
    scenes,cues,_,_=chapter_config(2)
    sample=synthetic_samples(beats,scenes["euler"],chapter=2)
    revised=revise_sample("euler",sample,chapter=2)
    assert revised["visual_revision"]["removed_inserted_seconds"]>0
    assert [g["text"] for g in revised["planned"]["groups"]]==[g["text"] for g in sample["planned"]["groups"]]
    plan,_=schedule_for("euler",beats,revised,30,specification=scenes["euler"],extra_cues=cues)
    frame=lambda key:plan.event(key).frame
    assert 2*30<=frame("d10:hold:5:end")-frame("d10:hold:5:start")<=int(2.5*30)+1
    assert frame("d10:shot:3")-frame("d10:shot:2")>=4*30
    assert frame("d10:shot:5")-frame("d10:shot:4")>=4*30



def test_capped_revision_preserves_provider_pcm_and_limits_gaps(tmp_path):
    import wave
    from pipeline.documentary_revision import cap_sample
    rate=SAMPLE_RATE
    # 1-second speech segments with a 5-second inserted pause and a
    # 4-second inserted tail; nonzero sentinels must survive unchanged.
    chunks=[np.full(rate,i,dtype="<i2") for i in (123,456)]
    raw=np.concatenate([chunks[0],np.zeros(5*rate,dtype="<i2"),chunks[1],np.zeros(4*rate,dtype="<i2")])
    source=tmp_path/"original.wav";dest=tmp_path/"capped.wav"
    with wave.open(str(source),"wb") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(raw.tobytes())
    sample={"planned":{"frames":len(raw),"inserted_silence_seconds":9.,
        "trailing_inserted_seconds":4.,"groups":[
            {"text":"First.","start":0.,"duration":1.,"inserted_before_seconds":0.,
             "words":[{"word":"First.","start":.1,"duration":.8}]},
            {"text":"Second.","start":6.,"duration":1.,"inserted_before_seconds":5.,
             "words":[{"word":"Second.","start":6.1,"duration":.8}]}]}}
    revised=cap_sample("euler",sample,source,dest,chapter=2)
    with wave.open(str(dest),"rb") as w:
        decoded=np.frombuffer(w.readframes(w.getnframes()),dtype="<i2")
    assert np.array_equal(decoded[decoded!=0],np.concatenate(chunks))
    assert len(decoded)==revised["planned"]["frames"]
    assert revised["visual_revision"]["max_estimated_inter_group_gap_seconds"]<=2.5+1/rate
    assert revised["planned"]["frames"]<len(raw)
    assert sample["planned"]["frames"]==len(raw)
    with wave.open(str(source),"rb") as w:
        assert w.readframes(w.getnframes())==raw.tobytes()



def test_operator_spacing_uses_neighbor_glyph_bounds(monkeypatch):
    root=project_dir("001")
    monkeypatch.setenv("MATH_VIDEO_THEME",str(root/"theme.yaml"))
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from euler_revision import compact_expression,eq_at
    for tex in ((r"4",r"\times",r"3",r"\times",r"5",r"\times",r"1",r"=60"),
                (r"=",r"1",r"+",r"2^{-s}",r"+",r"6^{-s}",r"+\cdots")):
        tokens=[eq_at(t,.5,.5,.2,.11) for t in tex]
        compact_expression(tokens,y=.8)
        gaps=[b.get_left()[0]-a.get_right()[0] for a,b in zip(tokens,tokens[1:])]
        assert min(gaps)>0 and np.allclose(gaps,gaps[0],atol=1e-8)



def test_enlarged_basel_plot_header_clearance(monkeypatch):
    import math
    from manim import VGroup,DashedLine,Dot
    from shared.core.layout import normalized_point
    from shared.core.layout_audit import check_regions
    from shared.core.theme import load_theme
    from shared.components.visuals import plot_axes
    root=project_dir("001")
    monkeypatch.setenv("MATH_VIDEO_THEME",str(root/"theme.yaml"))
    monkeypatch.syspath_prepend(str(root/"scenes/documentary"))
    from chapter_one_layout import graph,plot_formula,heading,caption
    th=load_theme()
    ax=plot_axes(x_range=[0,30,10],y_range=[0,1.8,.5],x_length=10.4,y_length=4.25,numbers=True)
    ax.move_to(normalized_point(.52,.56))
    n=np.arange(1,31);vals=np.cumsum(1/n.astype(float)**2)
    limit=math.pi**2/6
    line=DashedLine(ax.c2p(0,limit),ax.c2p(30,limit),color=th["prime_arithmetic"])
    trace=graph(ax,n,vals,th["analytic_trend_real"],3)
    dots=VGroup(*[Dot(ax.c2p(i,val),radius=.045) for i,val in zip(n,vals)])
    check_regions({"title":heading("Square each denominator"),
                   "formula":plot_formula(r"\frac{\pi^2}{6}\approx1.644934",w=.8),
                   "plot":VGroup(ax,line,trace,dots),
                   "caption":caption("Actual finite partial sums; the Basel result is not proved here.")})
