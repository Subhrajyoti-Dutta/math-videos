from manim import MathTex, TransformMatchingTex
from shared.core.theme import load_theme

def equation(*parts, **kwargs):
    kwargs.setdefault("color", load_theme()["text"])
    return MathTex(*parts, **kwargs)

def transform_equation(source, target, **kwargs):
    return TransformMatchingTex(source, target, **kwargs)
