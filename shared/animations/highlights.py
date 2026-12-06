from manim import Indicate
from shared.core.theme import load_theme

def highlight(mobject, **kwargs):
    kwargs.setdefault("color", load_theme()["highlight"])
    return Indicate(mobject, **kwargs)
