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


def ulam_display(xy,mask,center):
    """Build and preflight the complete labelled square spiral composition.

    Reserve separate header, field and legend bands. Use the same cell spacing
    for the numbered-tile zoom, the prime field and extracted integer positions.
    """
    from shared.components.visuals import label
    from shared.core.theme import load_theme
    from shared.core.layout import FRAME_HEIGHT,place_in_box
    from shared.core.layout_audit import check_regions
    theme=load_theme()
    side=int(round(len(xy)**.5))
    if side<3 or side%2!=1 or side*side!=len(xy):
        raise ValueError("Expected complete odd square Ulam field")
    center=np.asarray(center,dtype=float)
    # Reserve y=.20–.86 for the diagram. A square must fit both halves
    # about the actual spiral origin, with a small additional inset.
    cy=.5-center[1]/FRAME_HEIGHT
    span=min(5.2,2*FRAME_HEIGHT*min(cy-.20,.86-cy))
    if span<=0:
        raise ValueError("Spiral center outside field band")
    spacing=span/side
    field=prime_field(xy,mask,center,spacing,theme["prime_arithmetic"])
    heading=place_in_box(label("The Ulam spiral",size="title"),(.5,.105),(.70,.10))
    legend=place_in_box(label(f"Gold = prime   •   1 to {len(xy):,}",role="muted",size="caption"),(.5,.91),(.66,.06))
    check_regions({"heading":heading,"field":field,"legend":legend},
                  margin=theme["safe_margin_fraction"],gap=.018)
    return field,heading,legend,spacing



def split_prime_field(xy,mask,center,spacing,color,selected):
    """Keep selected real cells independently movable, with no duplicate dots."""
    xy=np.asarray(xy)
    mask=np.asarray(mask,dtype=bool)
    ids=tuple(selected)
    if len(set(ids))!=len(ids) or any(type(n) is not int or not 1<=n<=len(xy) or not mask[n-1] for n in ids):
        raise ValueError("Selected cells must be distinct actual primes")
    remaining=mask.copy()
    cells={}
    for n in ids:
        only=np.zeros(len(xy),dtype=bool)
        only[n-1]=True
        cells[n]=prime_field(xy,only,center,spacing,color)
        remaining[n-1]=False
    return prime_field(xy,remaining,center,spacing,color),cells


def neutral_cell(xy,n,center,spacing,color):
    """A deliberately neutral marker for a non-prime location, not a prime dot."""
    xy=np.asarray(xy)
    if type(n) is not int or not 1<=n<=len(xy):
        raise ValueError("Integer marker outside field")
    return prime_field(xy[n-1:n],np.array([True]),center,spacing,color)
