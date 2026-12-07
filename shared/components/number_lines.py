from manim import NumberLine, Dot
from shared.core.theme import load_theme
from shared.components.visuals import label
import numpy as np

def marked_number_line(x_range, values, *, length=8):
    theme = load_theme()
    line = NumberLine(x_range=x_range, length=length, include_numbers=False,color=theme["axes"])
    lo,hi,step=x_range
    line.add_labels({float(n):label(f"{n:g}",size="caption",role="muted")
                     for n in np.arange(lo,hi+step*1e-8,step)})
    dots = [Dot(line.n2p(v), color=load_theme()["highlight"]) for v in values]
    return line, dots
