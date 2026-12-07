"""Semantic object transitions with explicit entry/exit ownership."""
from manim import FadeIn, FadeOut, ReplacementTransform, TransformMatchingTex, TransformFromCopy, VGroup, smooth
from shared.core.anchors import install_anchor, assert_canonical


def replace_view(scene, old, new, *, duration=0.6):
    """Explicit topic change, not the default mathematical transition."""
    scene.play(FadeOut(old), FadeIn(new), run_time=duration)


def plan_mapping(source_ids, target_ids, *, matches=None, splits=None, merges=None,
                 fade_in=(), fade_out=()):
    """Validate identities before building animations.

    matches: source -> target (same-ID matches are inferred if unused).
    splits: source -> multiple targets; use explicit copies.
    merges: target -> multiple sources.
    Fade sets must be explicit, so accidental missing objects fail.
    """
    sources, targets = set(source_ids), set(target_ids)
    matches, splits, merges = dict(matches or {}), dict(splits or {}), dict(merges or {})
    ins, outs = list(fade_in), list(fade_out)
    if any(len(v) < 2 for v in (*splits.values(), *merges.values())):
        raise ValueError("Split/merge needs at least two objects")
    used_s = list(matches) + list(splits) + [s for ss in merges.values() for s in ss] + outs
    used_t = list(matches.values()) + [t for ts in splits.values() for t in ts] + list(merges) + ins
    if len(used_s) != len(set(used_s)) or len(used_t) != len(set(used_t)):
        raise ValueError("Duplicate object in transition mapping")
    if not set(used_s) <= sources or not set(used_t) <= targets:
        raise ValueError("Unknown semantic object ID")
    for key in source_ids:
        if key in targets and key not in used_s and key not in used_t:
            matches[key] = key
            used_s.append(key)
            used_t.append(key)
    if set(used_s) != sources or set(used_t) != targets:
        raise ValueError("Unmapped objects; specify a semantic match, split, merge or explicit fade")
    return matches, splits, merges, ins, outs


def morph_to_anchor(scene, source, target, *, duration, matches=None, splits=None,
                    merges=None, fade_in=(), fade_out=(), tex_matches=(), rate_func=smooth):
    """Transform actual objects, then land on a fresh deterministic anchor.

    Use a separately budgeted static wait after this call for the boundary.
    MathTex matches apply only to explicit one-to-one source IDs.
    """
    if duration <= 0:
        raise ValueError("Transition duration must be positive")
    assert_canonical(scene, source)
    mapping, splits, merges, ins, outs = plan_mapping(
        list(source.objects), list(target.objects), matches=matches,
        splits=splits, merges=merges, fade_in=fade_in, fade_out=fade_out)
    if not set(tex_matches) <= set(mapping):
        raise ValueError("MathTex matches must be one-to-one mappings")
    a, b = source.objects, target.objects
    animations = []
    for sid, tid in mapping.items():
        cls = TransformMatchingTex if sid in tex_matches else ReplacementTransform
        animations.append(cls(a[sid], b[tid]))
    for sid, tids in splits.items():
        # Copies start at the actual source geometry; source fades only as the copies leave.
        animations.extend(TransformFromCopy(a[sid], b[tid]) for tid in tids)
        animations.append(FadeOut(a[sid]))
    for tid, sids in merges.items():
        animations.append(ReplacementTransform(VGroup(*(a[s] for s in sids)), b[tid]))
    animations.extend(FadeIn(b[t]) for t in ins)
    animations.extend(FadeOut(a[s]) for s in outs)
    if source.camera != target.camera:
        frame = getattr(scene.camera, "frame", None)
        if frame is None:
            raise ValueError("Camera transition requires MovingMathScene")
        from shared.core.layout import FRAME_WIDTH, normalized_point
        animations.append(frame.animate.set_width(FRAME_WIDTH/target.camera.zoom)
                          .move_to(normalized_point(*target.camera.center)))
    scene.play(*animations, run_time=duration, rate_func=rate_func)
    return install_anchor(scene, target)
