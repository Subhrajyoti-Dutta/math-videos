from manim import FadeIn, Write
from shared.core.base_scene import MathScene
from shared.core.layout import fit_inside
from shared.components.number_grids import number_grid
from shared.mathematics.number_theory import primes_up_to

class SmokeTest(MathScene):
    """Infrastructure preview only; not a finished scene."""
    def construct(self):
        title = self.heading("Prime numbers")
        grid = number_grid(range(1, 61), columns=10, highlighted=primes_up_to(60))
        fit_inside(grid, width=11, height=4.5)
        self.play(Write(title))
        self.play(FadeIn(grid))
        self.wait(1)
