"""Deterministic, freshly constructed scene-boundary compositions.

No live objects or mutable animation state are shared between processes.
Factories must be pure with respect to the active theme and fixed math data.
"""
from dataclasses import dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import tempfile

import numpy as np
from manim import Mobject, VGroup, config

from shared.core.layout import FRAME_WIDTH, FRAME_HEIGHT, normalized_point
from shared.core.theme import load_theme


@dataclass(frozen=True)
class CameraPose:
    center: tuple = (.5, .5)
    zoom: float = 1.0

    def __post_init__(self):
        if len(self.center) != 2 or not all(0 <= v <= 1 for v in self.center):
            raise ValueError("Invalid camera center")
        if not np.isfinite(self.zoom) or self.zoom <= 0:
            raise ValueError("Invalid camera zoom")

    def apply(self, scene):
        frame = getattr(scene.camera, "frame", None)
        if frame is None:
            if self != CameraPose():
                raise ValueError("Non-default camera pose requires MovingMathScene")
        else:
            frame.set_width(FRAME_WIDTH / self.zoom)
            frame.move_to(normalized_point(*self.center))


@dataclass
class Anchor:
    name: str
    objects: dict
    camera: CameraPose = CameraPose()

    def __post_init__(self):
        if not self.name or not self.objects:
            raise ValueError("Anchor needs a name and ordered objects")
        if any(not isinstance(key, str) or not key.strip() for key in self.objects):
            raise ValueError("Invalid semantic object ID")
        identities = [id(member) for obj in self.objects.values() for member in obj.get_family()]
        if len(identities) != len(set(identities)):
            raise ValueError("Anchor objects must have disjoint families")

    def group(self):
        return VGroup(*self.objects.values())


def _array(value):
    # Round numerical construction noise, not meaningful geometry.
    data = np.asarray(value, dtype=float)
    if not np.isfinite(data).all():
        raise ValueError("Non-finite anchor geometry/style")
    return np.round(data, 9).tolist()


def _describe(obj):
    record = {"class": type(obj).__name__, "points": _array(obj.points),
              "z_index": obj.z_index, "children": [_describe(c) for c in obj.submobjects]}
    for key in ("fill_rgbas", "stroke_rgbas", "background_stroke_rgbas",
                "stroke_width", "background_stroke_width"):
        if hasattr(obj, key):
            record[key] = _array(getattr(obj, key))
    if hasattr(obj, "text"):
        record["text"] = str(obj.text)
    if hasattr(obj, "tex_string"):
        record["tex"] = str(obj.tex_string)
    return record


def state_digest(anchor):
    state = {"name": anchor.name, "camera": {"center": anchor.camera.center, "zoom": anchor.camera.zoom},
             "frame": [FRAME_WIDTH, FRAME_HEIGHT],
             "theme": dict(load_theme()),
             "objects": [[key, _describe(obj)] for key, obj in anchor.objects.items()]}
    return sha256(json.dumps(state, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def _visible_objects(scene):
    frame = getattr(scene.camera, "frame", None)
    # Wait animations insert a bare, empty Mobject as an internal placeholder.
    # Exclude only that inert base class, never a visible VMobject or updater.
    return [obj for obj in scene.mobjects if obj is not frame and not (
        type(obj) is Mobject and not len(obj.points) and not obj.submobjects and not obj.updaters)]


def assert_canonical(scene, anchor):
    # Camera frame is infrastructure, not scene content.
    frame = getattr(scene.camera, "frame", None)
    visible = _visible_objects(scene)
    if [id(obj) for obj in visible] != [id(obj) for obj in anchor.objects.values()]:
        raise ValueError("Scene contains extra, missing or reordered anchor objects")
    if frame is not None:
        if not np.allclose(frame.get_center(), normalized_point(*anchor.camera.center), atol=1e-8, rtol=0):
            raise ValueError("Anchor camera center mismatch")
        if abs(frame.width - FRAME_WIDTH/anchor.camera.zoom) > 1e-8:
            raise ValueError("Anchor camera width mismatch")
    for obj in visible:
        if any(m.updaters for m in obj.get_family()):
            raise ValueError("Anchor must be settled: clear dynamic updaters before recording")


def install_anchor(scene, anchor):
    """Replace the settled scene with the canonical factory result, without a fade."""
    frame = getattr(scene.camera, "frame", None)
    scene.remove(*(m for m in scene.mobjects if m is not frame))
    anchor.camera.apply(scene)
    scene.add(*anchor.objects.values())
    assert_canonical(scene, anchor)
    return anchor


def record_anchor(scene, anchor, edge):
    """Record the actual canonical object state, independently in each render process."""
    if edge not in ("entry", "exit"):
        raise ValueError("Unknown anchor edge")
    assert_canonical(scene, anchor)
    folder = os.environ.get("MATH_VIDEO_RENDER_DIR")
    if not folder:
        raise RuntimeError("Run anchor-enabled scenes through pipeline.render")
    path = Path(folder) / (edge + "_anchor.json")
    value = {"anchor": anchor.name, "digest": state_digest(anchor), "edge": edge,
             "fps": float(config.frame_rate), "resolution": [config.pixel_width, config.pixel_height],
             "object_ids": list(anchor.objects)}
    fd, filename = tempfile.mkstemp(prefix=".anchor-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(value, file, indent=2)
            file.write("\n")
        os.replace(filename, path)
    finally:
        Path(filename).unlink(missing_ok=True)
    return value
