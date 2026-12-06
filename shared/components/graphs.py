from manim import Axes
from shared.core.theme import load_theme

def function_graph(function, *, x_range, y_range, x_length=7, y_length=4, color=None):
    """Return axes and a continuous function plot; caller supplies valid domain."""
    axes = Axes(x_range=x_range, y_range=y_range, x_length=x_length, y_length=y_length,
                tips=False)
    curve = axes.plot(function, x_range=x_range[:2],
                      color=color or load_theme()["function"])
    return axes, curve
