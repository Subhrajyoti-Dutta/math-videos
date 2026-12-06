from manim import VGroup, Dot
from shared.core.theme import load_theme

def outcome_dots(count, *, selected=(), columns=10):
    if count < 0:
        raise ValueError("Count must be nonnegative")
    chosen = set(selected)
    theme = load_theme()
    return VGroup(*(Dot(color=theme["highlight"] if i in chosen else theme["text"])
                    for i in range(count))).arrange_in_grid(cols=columns, buff=0.15)
