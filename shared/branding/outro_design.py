"""Independent, testable geometry and timing for the reusable end screen."""
import math
from pathlib import Path
import numpy as np
from pipeline.project import read_yaml

FOLDER=Path(__file__).resolve().parent


def settings():
    cfg=read_yaml(FOLDER/"outro.yaml")
    if cfg["status"]!="preview_candidate" or cfg["studio_layout_status"]!="unverified":
        raise ValueError("This revision is a candidate, not an approved Studio layout")
    if not 5<=cfg["duration_seconds"]<=20:
        raise ValueError("End-screen duration must fit YouTube's last 5–20 seconds")
    if not 0<cfg["trace_end_seconds"]<cfg["layout_end_seconds"]<=cfg["overlay_earliest_seconds"]<=cfg["narration_start_seconds"]<cfg["duration_seconds"]-cfg["minimum_tail_seconds"]:
        raise ValueError("Invalid outro timing")
    a,b=cfg["header_box"],cfg["overlay_clear_box"]
    for x0,y0,x1,y1 in (a,b):
        if not .05<=x0<x1<=.95 or not .05<=y0<y1<=.95:
            raise ValueError("Invalid reserved box")
    if a[3]>=b[1]:
        raise ValueError("Header and overlay reserve overlap")
    c=cfg["curve"]
    if not 0<c["secondary_ratio"]<1 or c["radius"]<=0 or type(c["secondary_frequency"]) is not int or c["sample_count"]<100:
        raise ValueError("Invalid curve parameters")
    return cfg


def phasors(t,cfg):
    """The endpoint is exactly z(t)=R(e^(it)+r e^(ikt)); no invented data."""
    c=cfg["curve"]
    first=c["radius"]*np.exp(1j*t)
    return first, first+c["radius"]*c["secondary_ratio"]*np.exp(1j*c["secondary_frequency"]*t)


def curve_points(cfg):
    _,z=phasors(np.linspace(0,2*math.pi,cfg["curve"]["sample_count"]),cfg)
    return np.column_stack((z.real,z.imag,np.zeros(len(z))))
