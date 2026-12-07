from manim import VGroup
from shared.components.typography import serif_text
from shared.core.theme import load_theme

def number_grid(numbers, *, columns=10, highlighted=(), font_size=26):
    theme = load_theme()
    selected = set(highlighted)
    labels = VGroup(*(serif_text(str(n), font_size=font_size,
                           color=theme["highlight"] if n in selected else theme["text"])
                      for n in numbers))
    return labels.arrange_in_grid(cols=columns, buff=0.25)
