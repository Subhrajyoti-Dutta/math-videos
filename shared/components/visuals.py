"""Original visual vocabulary for discovery-led mathematical animation.

Use fixed scene-unit typography and normalized layouts, not output pixels.
"""
from manim import MathTex, VGroup, RoundedRectangle, Rectangle, Axes
from shared.components.typography import serif_text,computer_modern_template
from shared.core.theme import load_theme
from shared.core.layout import place_in_box


def label(text, *, role="text", size="body", **kwargs):
    theme = load_theme()
    return serif_text(str(text),color=theme[role],
                      font_size=theme[size + "_font_size"],**kwargs)


def math_label(*parts, roles=None, **kwargs):
    theme = load_theme()
    kwargs.setdefault("color", theme["text"])
    kwargs.setdefault("font_size", theme["equation_font_size"])
    if "tex_template" in kwargs:
        raise ValueError("Equations must use the shared Computer Modern template")
    kwargs["tex_template"]=computer_modern_template()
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
    axes=Axes(x_range=x_range, y_range=y_range, x_length=x_length, y_length=y_length,
              tips=False, axis_config={"color": theme["axes"],
                                       "stroke_width": theme["stroke_width"],
                                       "include_numbers": False})
    if numbers:
        # Axis numbers use the same Computer Modern text template as headings.
        import numpy as np
        for line,rng in ((axes.x_axis,x_range),(axes.y_axis,y_range)):
            lo,hi,step=rng
            values=np.arange(lo,hi+step*1e-8,step)
            line.add_labels({float(n):label(f"{n:g}",size="caption",role="muted")
                             for n in values if abs(n)>1e-10},buff=.13)
    return axes


def panel(content, center, max_size):
    return place_in_box(content, center, max_size, margin=load_theme()["safe_margin_fraction"])


def swatch(role, description):
    theme = load_theme()
    square = Rectangle(width=.34, height=.34, stroke_width=0,
                       fill_color=theme[role], fill_opacity=1)
    return VGroup(square, label(description, size="caption")).arrange(
        direction=(1, 0, 0), buff=.15)


def header_block(*items,center=(.5,.15),max_size=(.88,.18),gap=.15):
    """Fit a coordinated stack as one unit; avoids independent overlay drift."""
    from manim import DOWN
    group=VGroup(*items).arrange(DOWN,buff=gap)
    return panel(group,center,max_size)
