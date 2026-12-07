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
    validate_layout(cfg)
    if cfg["studio_test_duration_seconds"] < max(25,cfg["duration_seconds"]):
        raise ValueError("Studio test must be at least 25 seconds long")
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


def overlaps(a,b):
    return min(a[2],b[2])>max(a[0],b[0]) and min(a[3],b[3])>max(a[1],b[1])


def contains(a,b,tol=1e-8):
    return a[0]-tol<=b[0] and a[1]-tol<=b[1] and a[2]+tol>=b[2] and a[3]+tol>=b[3]


def validate_layout(cfg,targets=None):
    """Check our own clear zones; never infer that Studio accepts a target."""
    if cfg["layout"]!="stacked_right":
        raise ValueError("Expected stacked-right layout")
    header,sub,videos=(cfg[k] for k in ("header_box","subscribe_clear_box","video_clear_box"))
    for x0,y0,x1,y1 in (header,sub,videos):
        if not .05<=x0<x1<=.95 or not .05<=y0<y1<=.95:
            raise ValueError("Invalid reserved box")
    if any(overlaps(a,b) for a,b in ((header,sub),(header,videos),(sub,videos))):
        raise ValueError("Header and overlay clear zones overlap")
    proposed=targets is None
    targets=cfg["overlay_targets"] if proposed else targets
    if set(targets)!={"subscribe","video_1","video_2"}:
        raise ValueError("Require two videos and one Subscribe element")
    for name,b in targets.items():
        if len(b)!=4 or not all(math.isfinite(x) for x in b) or not (b[0]<b[2] and b[1]<b[3]):
            raise ValueError("Invalid element rectangle")
        if not contains(sub if name=="subscribe" else videos,b):
            raise ValueError(f"{name} outside reserved space")
        if overlaps(header,b):
            raise ValueError(f"{name} overlaps header")
        if proposed:
            # 16:9 on 16:9 canvas => equal normalized dimensions.
            # Subscribe circle's bounding box must be square in pixel space.
            expected=16/9 if name=="subscribe" else 1
            if abs((b[3]-b[1])/(b[2]-b[0])-expected)>1e-7:
                raise ValueError("Incorrect proposed element aspect ratio")
    a,b=targets["video_1"],targets["video_2"]
    if a[3]>b[1] or any(overlaps(x,y) for x,y in ((a,b),(a,targets["subscribe"]),(b,targets["subscribe"]))):
        raise ValueError("End-screen elements overlap or are out of order")
    if proposed and (abs(a[0]-b[0])>1e-8 or abs(a[2]-b[2])>1e-8):
        raise ValueError("Proposed video slots must be aligned")
    return targets


def guide_svg(cfg):
    """Local reference diagram only, not a production overlay."""
    w,h=960,540
    body=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 540">',
          '<rect width="960" height="540" fill="#101722"/>']
    def rect(b,stroke,dash):
        x,y,X,Y=b
        return f'<rect x="{x*w:.3f}" y="{y*h:.3f}" width="{(X-x)*w:.3f}" height="{(Y-y)*h:.3f}" fill="none" stroke="{stroke}" stroke-width="1.5" stroke-dasharray="{dash}"/>'
    for k in ("header_box","subscribe_clear_box","video_clear_box"):
        body.append(rect(cfg[k],"#536579","8 6"))
    body.append('<text x="252" y="67.5" text-anchor="middle" font-family="sans-serif" font-size="26" fill="#F3F4F6">Stay curious.</text>')
    for name,b in validate_layout(cfg).items():
        x,y,X,Y=b
        cx,cy=(x+X)*w/2,(y+Y)*h/2
        if name=="subscribe":
            body.append(f'<circle cx="{cx:.3f}" cy="{cy:.3f}" r="{(X-x)*w/2:.3f}" fill="#182331" stroke="#6DD3E7" stroke-dasharray="4 4"/>')
        else:
            body.append(rect(b,"#6DD3E7","4 4"))
        label={"subscribe":"Subscribe / channel avatar","video_1":"Video 1","video_2":"Video 2"}[name]
        body.append(f'<text x="{cx:.3f}" y="{cy+5:.3f}" text-anchor="middle" font-family="sans-serif" font-size="16" fill="#F3F4F6">{label}</text>')
    body.append('<text x="480" y="518" text-anchor="middle" font-family="sans-serif" font-size="15" fill="#9CA9B8">Proposed positions only — calibrate against the real Studio editor</text></svg>')
    return "\n".join(body)+"\n"
