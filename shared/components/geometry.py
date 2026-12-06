from manim import Polygon
from shared.core.theme import load_theme

def outlined_polygon(*vertices, **kwargs):
    kwargs.setdefault("color", load_theme()["function"])
    return Polygon(*vertices, **kwargs)
