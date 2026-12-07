from manim import NumberLine, Dot
from shared.core.theme import load_theme

def marked_number_line(x_range, values, *, length=8):
    theme = load_theme()
    line = NumberLine(x_range=x_range, length=length, include_numbers=True,
                      color=theme["axes"], font_size=theme["caption_font_size"])
    dots = [Dot(line.n2p(v), color=load_theme()["highlight"]) for v in values]
    return line, dots
