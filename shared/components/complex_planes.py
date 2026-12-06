from manim import ComplexPlane, Dot
from shared.core.theme import load_theme

def complex_plane(*, x_range, y_range, x_length=6, y_length=5):
    return ComplexPlane(x_range=x_range, y_range=y_range,
                        x_length=x_length, y_length=y_length)

def complex_point(plane, z, *, color=None, radius=0.06):
    return Dot(plane.n2p(complex(z)), radius=radius,
               color=color or load_theme()["highlight"])
