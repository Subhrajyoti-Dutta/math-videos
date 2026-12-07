"""Explicit settled-composition layout checks in normalized canvas coordinates.

Register distinct visual regions, not intentional mathematical intersections
(e.g. curve/axes, a highlight on a number). This is not a full video OCR or
collision detector. Inspect rendered checkpoint frames and moving transitions.
"""
import math
from itertools import combinations
from shared.core.layout import FRAME_WIDTH,FRAME_HEIGHT


def bounds(obj):
    return [float(obj.get_left()[0]/FRAME_WIDTH+.5),
            float(.5-obj.get_top()[1]/FRAME_HEIGHT),
            float(obj.get_right()[0]/FRAME_WIDTH+.5),
            float(.5-obj.get_bottom()[1]/FRAME_HEIGHT)]


def validate_regions(regions,*,margin=.05,gap=.008):
    """Fail on unsafe or insufficiently separated regions using actual bounds."""
    for name,(l,t,r,b) in regions.items():
        if not all(math.isfinite(x) for x in (l,t,r,b)):
            raise ValueError(f"Nonfinite layout: {name}")
        if not margin-1e-8<=l<r<=1-margin+1e-8 or not margin-1e-8<=t<b<=1-margin+1e-8:
            raise ValueError(f"Unsafe layout: {name} {(l,t,r,b)}")
    for (a,A),(b,B) in combinations(regions.items(),2):
        horizontal=max(B[0]-A[2],A[0]-B[2])
        vertical=max(B[1]-A[3],A[1]-B[3])
        if max(horizontal,vertical)<gap-1e-8:
            raise ValueError(f"Layout collision / insufficient spacing: {a} and {b}; "
                             f"actual gap {max(horizontal,vertical):.4f}, required {gap:.4f}; "
                             f"bounds {A} vs {B}")
    return regions


def check_regions(objects,**kwargs):
    return validate_regions({name:bounds(obj) for name,obj in objects.items()},**kwargs)
