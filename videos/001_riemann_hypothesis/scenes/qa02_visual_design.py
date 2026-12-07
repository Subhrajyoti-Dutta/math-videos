"""Visual calibration only: semantic colors, a tracked phasor and equation."""
import numpy as np
from manim import VGroup, Circle, Arrow, Dot, Line, ValueTracker, always_redraw, linear, FadeIn
from shared.core.base_scene import MathScene
from shared.components.visuals import label, math_label, panel, plot_axes


class GeometryDesign(MathScene):
    def construct(self):
        t = self.theme
        heading = self.heading("An exponential becomes a rotation")
        axes = plot_axes(x_range=[-1.5, 1.5, 1], y_range=[-1.5, 1.5, 1],
                         x_length=4.2, y_length=4.2)
        panel(axes, (.30, .52), (.43, .60))
        center = axes.c2p(0, 0)
        radius = np.linalg.norm(axes.c2p(1, 0) - center)
        circle = Circle(radius=radius, color=t["axes"], stroke_width=2).move_to(center)
        theta = ValueTracker(.35)
        def endpoint():
            return axes.c2p(np.cos(theta.get_value()), np.sin(theta.get_value()))
        arrow = always_redraw(lambda: Arrow(center, endpoint(), buff=0,
                               color=t["zeros_imaginary"], stroke_width=4))
        dot = always_redraw(lambda: Dot(endpoint(), color=t["zeros_imaginary"], radius=.065))
        horizontal = always_redraw(lambda: Line(center, axes.c2p(np.cos(theta.get_value()), 0),
                                         color=t["analytic_trend_real"], stroke_width=4))
        vertical = always_redraw(lambda: Line(axes.c2p(np.cos(theta.get_value()), 0), endpoint(),
                                       color=t["zeros_imaginary"], stroke_width=3))
        formula = panel(math_label(r"e^{i\theta}", "=", r"\cos\theta", "+", r"i\sin\theta",
                                   roles={r"\cos\theta": "analytic_trend_real", r"i\sin\theta": "zeros_imaginary"}),
                        (.72, .43), (.44, .14))
        real = panel(label("Horizontal projection", role="analytic_trend_real", size="label"),
                     (.72, .57), (.44, .10))
        imag = panel(label("Vertical projection", role="zeros_imaginary", size="label"),
                     (.72, .67), (.44, .10))
        note = self.subtitle("One parameter. Two coordinates. A single moving point.")
        self.play(FadeIn(heading), FadeIn(axes), FadeIn(circle), run_time=.75)
        self.add(horizontal, vertical, arrow, dot)
        self.play(FadeIn(formula), FadeIn(real), FadeIn(imag), FadeIn(note), run_time=.75)
        self.play(theta.animate.set_value(2*np.pi + .35), run_time=3, rate_func=linear)
        self.wait(.75)
