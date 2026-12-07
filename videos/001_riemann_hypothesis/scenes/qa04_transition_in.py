"""Diagnostic incoming clip: same prime markers generate exact counting steps."""
from manim import VMobject, Create, linear, VGroup, FadeIn, Dot
from shared.core.base_scene import MovingMathScene
from shared.core.anchors import install_anchor, record_anchor
from shared.components.visuals import math_label, panel
from shared.mathematics.number_theory import primes_up_to
from qa_transition_anchors import prime_cursor


class PrimeTransitionIn(MovingMathScene):
    def construct(self):
        anchor = install_anchor(self, prime_cursor())
        record_anchor(self, anchor, "entry")
        self.wait(.4)
        axes, cursor = anchor.objects["axes"], anchor.objects["cursor"]
        previous, count = 0, 0
        for n in primes_up_to(13):
            segment = VMobject(color=self.theme["prime_arithmetic"], stroke_width=3.5)
            segment.set_points_as_corners([axes.c2p(previous, count), axes.c2p(n, count),
                                           axes.c2p(n, count+1)])
            self.play(cursor.animate.shift(axes.c2p(n, 0)-axes.c2p(previous, 0)),
                      Create(segment), run_time=.4, rate_func=linear)
            previous, count = n, count+1
        tail = VMobject(color=self.theme["prime_arithmetic"], stroke_width=3.5)
        tail.set_points_as_corners([axes.c2p(previous, count), axes.c2p(14, count)])
        self.play(Create(tail), cursor.animate.shift(axes.c2p(14, 0)-axes.c2p(previous, 0)), run_time=.3)
        result = panel(math_label(r"\pi(13)=6", roles={r"\pi(13)=6": "prime_arithmetic"}),
                       (.5, .88), (.60, .08))
        self.play(FadeIn(result), run_time=.4)
        self.wait(.5)
