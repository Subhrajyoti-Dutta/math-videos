from manim import MathTex, TransformMatchingTex
from shared.core.theme import load_theme

def equation(*parts, **kwargs):
    kwargs.setdefault("color", load_theme()["text"])
    kwargs.setdefault("font_size", load_theme()["equation_font_size"])
    return MathTex(*parts, **kwargs)

def transform_equation(source, target, **kwargs):
    return TransformMatchingTex(source, target, **kwargs)
