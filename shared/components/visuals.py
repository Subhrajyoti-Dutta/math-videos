"""Original visual vocabulary for discovery-led mathematical animation.

Use fixed scene-unit typography and normalized layouts, not output pixels.
"""
from manim import Text, MathTex, VGroup, RoundedRectangle, Rectangle, Axes
from shared.core.theme import load_theme
from shared.core.layout import place_in_box


def label(text, *, role="text", size="body", **kwargs):
    theme = load_theme()
    return Text(str(text), font=theme["font"], color=theme[role],
                font_size=theme[size + "_font_size"], **kwargs)


def math_label(*parts, roles=None, **kwargs):
    theme = load_theme()
    kwargs.setdefault("color", theme["text"])
    kwargs.setdefault("font_size", theme["equation_font_size"])
    result = MathTex(*parts, **kwargs)
    for token, role in (roles or {}).items():
        result.set_color_by_tex(token, theme[role], substring=False)
    return result


def tile(value, *, role="text", width=.72, height=.72):
    theme = load_theme()
    outline = RoundedRectangle(width=width, height=height, corner_radius=.09,
                               color=theme[role], stroke_width=theme["stroke_width"],
                               fill_color=theme["panel"], fill_opacity=1)
    number = label(value, role=role, size="label")
    place_width = width * .78
    if number.width > place_width:
        number.scale_to_fit_width(place_width)
    if number.height > height * .7:
        number.scale_to_fit_height(height * .7)
    number.move_to(outline)
    return VGroup(outline, number)


def plot_axes(*, x_range, y_range, x_length=7, y_length=4, numbers=False):
    theme = load_theme()
    return Axes(x_range=x_range, y_range=y_range, x_length=x_length, y_length=y_length,
                tips=False, axis_config={"color": theme["axes"],
                                         "stroke_width": theme["stroke_width"],
                                         "include_numbers": numbers,
                                         "font_size": theme["caption_font_size"]})


def panel(content, center, max_size):
    return place_in_box(content, center, max_size, margin=load_theme()["safe_margin_fraction"])


def swatch(role, description):
    theme = load_theme()
    square = Rectangle(width=.34, height=.34, stroke_width=0,
                       fill_color=theme[role], fill_opacity=1)
    return VGroup(square, label(description, size="caption")).arrange(
        direction=(1, 0, 0), buff=.15)
