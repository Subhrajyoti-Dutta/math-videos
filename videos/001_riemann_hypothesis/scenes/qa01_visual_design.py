"""Visual calibration only: typography, integer tiles, exact counting staircase."""
from manim import VGroup, VMobject, Dot, Create, FadeIn, Write, LaggedStart, RIGHT
from shared.core.base_scene import MathScene
from shared.components.visuals import label, math_label, tile, panel, plot_axes
from shared.mathematics.number_theory import primes_up_to


class ArithmeticDesign(MathScene):
    def construct(self):
        t = self.theme
        primes = set(primes_up_to(13))
        heading = self.heading("From numbers to a pattern")
        tiles = VGroup(*(tile(n, role="prime_arithmetic" if n in primes else "muted")
                         for n in range(1, 14))).arrange(RIGHT, buff=.11)
        panel(tiles, (.5, .30), (.88, .13))
        axes = plot_axes(x_range=[0, 14, 2], y_range=[0, 7, 1],
                         x_length=9, y_length=3, numbers=True)
        points = [(0, 0)]
        count = 0
        for n in sorted(primes):
            points += [(n, count), (n, count + 1)]
            count += 1
        points.append((14, count))
        stairs = VMobject(color=t["prime_arithmetic"], stroke_width=3.8)
        stairs.set_points_as_corners([axes.c2p(x, y) for x, y in points])
        dots = VGroup(*(Dot(axes.c2p(n, i + 1), radius=.05, color=t["prime_arithmetic"])
                        for i, n in enumerate(sorted(primes))))
        plot = VGroup(axes, stairs, dots)
        panel(plot, (.5, .60), (.78, .43))
        caption = panel(math_label(r"\pi(13)=6", roles={r"\pi(13)=6": "prime_arithmetic"}),
                        (.5, .88), (.60, .08))
        self.play(FadeIn(heading), LaggedStart(*(FadeIn(x) for x in tiles), lag_ratio=.045), run_time=1.5)
        self.play(FadeIn(axes), run_time=.5)
        self.play(Create(stairs), run_time=1.5)
        self.play(FadeIn(dots), Write(caption), run_time=.75)
        self.wait(1.0)
