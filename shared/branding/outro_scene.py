"""The fixed mathematical outro candidate, rendered independently of any topic."""
import numpy as np
from manim import Circle, Dot, Line, VGroup, VMobject, Create, FadeIn, FadeOut, Transform, ValueTracker, linear
from shared.core.base_scene import MathScene
from shared.core.anchors import Anchor,install_anchor,record_anchor
from shared.core.layout import normalized_point,place_in_box
from shared.core.theme import load_theme
from shared.components.typography import serif_text
from shared.branding.outro_design import settings,phasors,curve_points,FOLDER


def point(z):
    return np.array([z.real,z.imag,0.])


def entry_anchor():
    """Fresh shared entrance. Topic-specific bridge must land here, not fade to black."""
    cfg=settings()
    theme=load_theme(FOLDER/"outro_theme.yaml")
    a,b=phasors(0,cfg)
    return Anchor(cfg["bridge_anchor"],{
        "guide":Circle(radius=cfg["curve"]["radius"],stroke_color=theme["axes"],stroke_width=1.5),
        "primary":Line(np.zeros(3),point(a),color=theme["prime_arithmetic"],stroke_width=3),
        "secondary":Line(point(a),point(b),color=theme["analytic_trend_real"],stroke_width=3),
        "endpoint":Dot(point(b),radius=.055,color=theme["text"]),
    })


def header_mark(cfg,theme):
    trace=VMobject(stroke_color=theme["analytic_trend_real"],stroke_width=3)
    trace.set_points_as_corners(curve_points(cfg))
    place_in_box(trace,(.105,.125),(.085,.12))
    title=serif_text(cfg["tagline"],font_size=theme["title_font_size"],color=theme["text"])
    place_in_box(title,(.29,.125),(.28,.10))
    # Check actual vector and text bounds, not only intended positions.
    from shared.core.layout import FRAME_WIDTH,FRAME_HEIGHT
    from shared.branding.outro_design import contains
    for obj in (trace,title):
        left,right=obj.get_left()[0],obj.get_right()[0]
        top,bottom=obj.get_top()[1],obj.get_bottom()[1]
        bounds=[left/FRAME_WIDTH+.5,.5-top/FRAME_HEIGHT,right/FRAME_WIDTH+.5,.5-bottom/FRAME_HEIGHT]
        if not contains(cfg["header_box"],bounds):
            raise ValueError("Outro mark/text outside header reserve")
    return trace,title


class UniversalOutro(MathScene):
    def construct(self):
        cfg=settings()
        theme=load_theme(FOLDER/"outro_theme.yaml")
        self.camera.background_color=theme["background"]
        anchor=install_anchor(self,entry_anchor())
        record_anchor(self,anchor,"entry")
        guide,a,b,d=[anchor.objects[k] for k in ("guide","primary","secondary","endpoint")]
        tracker=ValueTracker(0.)
        # Parametric geometry is deterministic; a trace is drawn in tandem with
        # the two actual rotating complex vectors, rather than a decorative morph.
        def update_a(m):
            z,_=phasors(tracker.get_value(),cfg)
            m.put_start_and_end_on(np.zeros(3),point(z))
        def update_b(m):
            z,w=phasors(tracker.get_value(),cfg)
            m.put_start_and_end_on(point(z),point(w))
        def update_d(m):
            _,w=phasors(tracker.get_value(),cfg)
            m.move_to(point(w))
        a.add_updater(update_a);b.add_updater(update_b);d.add_updater(update_d)
        trace=VMobject(stroke_color=theme["zeros_imaginary"],stroke_width=3)
        trace.set_points_as_corners(curve_points(cfg))
        # Create's subcurve fraction is synchronized with uniform parameter
        # samples (set_points_as_corners, one segment per parameter interval).
        self.play(tracker.animate.set_value(2*np.pi),Create(trace,rate_func=linear),
                  run_time=cfg["trace_end_seconds"],rate_func=linear)
        for obj in (a,b,d):
            obj.clear_updaters()
        self.remove(tracker)
        mark,title=header_mark(cfg,theme)
        self.play(Transform(trace,mark),FadeOut(guide),FadeOut(a),FadeOut(b),FadeOut(d),
                  FadeIn(title),run_time=cfg["layout_end_seconds"]-cfg["trace_end_seconds"])
        # Canonical settled layout, with no imitation clickable cards or buttons.
        final=install_anchor(self,Anchor("outro_header_v2",{"mark":mark,"tagline":title}))
        record_anchor(self,final,"exit")
        self.wait(cfg["duration_seconds"]-cfg["layout_end_seconds"])
