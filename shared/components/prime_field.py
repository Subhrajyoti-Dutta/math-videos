"""Compact Cairo vector geometry for an actual Ulam prime field."""
import numpy as np


def square_paths(xy,center,spacing,fill_fraction=.72):
    """Four straight cubic Beziers per disjoint square, one merged VMobject.

    Empty (non-prime) cells are intentionally left unpainted. Coordinates and
    values are provided by the verified mathematical dataset.
    """
    xy=np.asarray(xy,dtype=float)
    center=np.asarray(center,dtype=float)
    if xy.ndim!=2 or xy.shape[1]!=2 or center.shape!=(3,) or not np.isfinite(xy).all() or not np.isfinite(center).all() or not spacing>0 or not 0<fill_fraction<1:
        raise ValueError("Invalid prime field geometry")
    half=spacing*fill_fraction/2
    corners=np.array([[-half,-half,0],[half,-half,0],[half,half,0],[-half,half,0],[-half,-half,0]])
    a,b=corners[:-1],corners[1:]
    bezier=np.stack((a,a+(b-a)/3,a+2*(b-a)/3,b),axis=1).reshape(16,3)
    locations=np.column_stack((xy*spacing,np.zeros(len(xy))))+center
    return (locations[:,None,:]+bezier[None,:,:]).reshape(-1,3)


def prime_field(xy,mask,center,spacing,color):
    from manim import VMobject
    mask=np.asarray(mask,dtype=bool)
    xy=np.asarray(xy)
    if mask.shape!=(len(xy),):
        raise ValueError("Prime mask and coordinates disagree")
    field=VMobject(fill_color=color,fill_opacity=1,stroke_width=0)
    field.set_points(square_paths(xy[mask],center,spacing))
    return field
