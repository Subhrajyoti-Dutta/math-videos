"""Shared factories for the diagnostic prime-row-to-staircase transition.

Not production s05/s06: use short, independently rendered clips to test handoff.
"""
from manim import Dot, VGroup, RIGHT, Line
from shared.core.anchors import Anchor
from shared.core.layout import normalized_point
from shared.components.visuals import tile, label, plot_axes, panel
from shared.core.theme import load_theme
from shared.mathematics.number_theory import primes_up_to


def tile_row():
    t = load_theme()
    values = range(1, 14)
    primes = set(primes_up_to(13))
    row = VGroup(*(tile(n, role="prime_arithmetic" if n in primes else "muted")
                   for n in values)).arrange(RIGHT, buff=.11)
    panel(row, (.5, .50), (.86, .15))
    objects = {"heading": panel(label("Count the primes", size="title"), (.5, .12), (.88, .14))}
    objects.update((f"integer_{n}", m) for n, m in zip(values, row))
    return Anchor("qa_integer_row", objects)


def prime_cursor():
    """Exact common boundary state, reused independently by both clips."""
    t = load_theme()
    axes = plot_axes(x_range=[0, 14, 2], y_range=[0, 7, 1],
                     x_length=9.6, y_length=3.6, numbers=True)
    panel(axes, (.5, .55), (.82, .55))
    heading = panel(label("Count the primes", size="title"), (.5, .12), (.88, .14))
    objects = {"heading": heading, "axes": axes}
    for n in primes_up_to(13):
        objects[f"integer_{n}"] = Dot(axes.c2p(n, 0), radius=.065, color=t["prime_arithmetic"])
    objects["cursor"] = Line(axes.c2p(0, 0), axes.c2p(0, 7),
                             color=t["analytic_trend_real"], stroke_width=2.5)
    return Anchor("qa_prime_cursor", objects)
