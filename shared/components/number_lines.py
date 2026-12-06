from manim import NumberLine, Dot
from shared.core.theme import load_theme

def marked_number_line(x_range, values, *, length=8):
    line = NumberLine(x_range=x_range, length=length, include_numbers=True)
    dots = [Dot(line.n2p(v), color=load_theme()["highlight"]) for v in values]
    return line, dots
