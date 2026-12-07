from copy import deepcopy
import numpy as np
import pytest
from pipeline.render_profiles import RenderProfile
from pipeline.validate_transition import compare_states, difference, verify_metrics
from shared.animations.transitions import plan_mapping
from shared.core.anchors import Anchor, CameraPose, state_digest
from manim import Dot


def test_semantic_mapping():
    assert plan_mapping(["a", "b"], ["b", "c"], matches={"a": "c"})[0] == {"a": "c", "b": "b"}
    assert plan_mapping(["a"], ["b", "c"], splits={"a": ("b", "c")})[1] == {"a": ("b", "c")}
    assert plan_mapping(["a", "b"], ["c"], merges={"c": ("a", "b")})[2] == {"c": ("a", "b")}
    with pytest.raises(ValueError, match="Unmapped"):
        plan_mapping(["a"], ["b"])
    with pytest.raises(ValueError, match="Duplicate"):
        plan_mapping(["a", "b"], ["c"], matches={"a": "c", "b": "c"})


def test_deterministic_anchor_state():
    a = Anchor("test", {"dot": Dot()})
    b = Anchor("test", {"dot": Dot()})
    assert state_digest(a) == state_digest(b)
    b.objects["dot"].shift((.5, 0, 0))
    assert state_digest(a) != state_digest(b)
    c = Anchor("test", {"dot": Dot()}, CameraPose(zoom=1.1))
    assert state_digest(a) != state_digest(c)
    with pytest.raises(ValueError, match="disjoint"):
        Anchor("bad", {"a": a.objects["dot"], "b": a.objects["dot"]})


def test_boundary_validation_rejects_mismatch():
    profile = RenderProfile(540, 30)
    a = dict(anchor="test", digest="digest", object_ids=["a"], edge="exit",
             resolution=[960, 540], fps=30)
    b = dict(a, edge="entry")
    compare_states(a, b, profile)
    for key, value in (("digest", "different"), ("resolution", [1920,1080]), ("fps", 60)):
        with pytest.raises(ValueError, match="mismatch"):
            compare_states(a, dict(b, **{key: value}), profile)
    frame = np.zeros((20, 20, 3), dtype=np.uint8)
    verify_metrics(difference(frame, frame.copy()))
    changed = frame.copy()
    changed[5:10, 5:10] = 255
    with pytest.raises(ValueError, match="discontinuity"):
        verify_metrics(difference(frame, changed))


def test_wait_placeholder_not_visible():
    from types import SimpleNamespace
    from manim import Mobject, Dot
    from shared.core.anchors import _visible_objects, assert_canonical
    dot = Dot()
    scene = SimpleNamespace(camera=SimpleNamespace(), mobjects=[dot, Mobject()])
    anchor = Anchor("test", {"dot": dot})
    assert _visible_objects(scene) == [dot]
    assert_canonical(scene, anchor)
    scene.mobjects.append(Dot())
    with pytest.raises(ValueError, match="extra"):
        assert_canonical(scene, anchor)
