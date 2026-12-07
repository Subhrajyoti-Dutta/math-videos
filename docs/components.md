# Reusable components

Use shared.core.MathScene (import from shared.core.base_scene) for theme-aware scenes. The shared component functions are small wrappers around Manim and return ordinary Manim objects. Functions in shared.mathematics are independent of Manim. Use the existing Manim primitives directly when wrappers add no value.

Current starter components: equations and matching transforms, continuous function graphs, number grids, number lines, complex planes and points, sine waves, polygons, probability dots, highlights and transitions. Add tests for numerical helpers and manually review rendered examples for visual helpers. These wrappers have not yet been rendered or tested in a Manim environment.

## Visual system

Use `shared.components.visuals.label`, `math_label`, `tile`, `plot_axes`, and `panel` to share semantic colors and normalized sizing. Use `MovingMathScene` for camera choreography. Each project may override known theme keys using `theme_file` in its manifest. The render subprocess receives the correct project theme, never a global in-process theme mutation. Calibration scenes QA01 and QA02 demonstrate the design primitives; inspect their actual renders before approving the style.

## Deterministic transition engine

`shared.core.anchors` defines fresh ordered semantic object compositions, camera poses, state digests and recorded entry/exit metadata. Use the same factory on both sides of a boundary, and `shared.animations.transitions.morph_to_anchor` to transform matching IDs (or explicitly split, merge, or fade objects). Unmapped or duplicate object identities are rejected. Install the canonical state after motion; record the actual settled entry/exit state, then wait using the storyboard budget. Diagnostic QA03→QA04 uses prime tiles moving to their true number-line locations, then builds an exact staircase. It is not production s05→s06. No live object or shared mutable state crosses subprocesses.

```sh
python -m pipeline.render_batch 001 --scenes qa03 qa04 --preview
python -m pipeline.validate_transition 001 --from qa03 --to qa04
```

The validator compares saved state digests, exact profile and the last/first three decoded frames, using conservative pixel difference thresholds for codec noise. It saves six boundary PNGs and a JSON report locally. Add `--final` for final-profile comparison; use matching overrides. It tests a **settled** handoff, not arbitrary moving cuts, and cannot certify aesthetic quality. Review both clips in sequence. Production anchors still need explicit factories and rendered QA; all 40 plans remain plans.

Manim container-duration metadata can differ from a valid packet grid by up to one frame. Repair permits that discrepancy only if all actual packet indices are contiguous and near the exact grid; after lossless remux every packet timestamp, payload and stream duration must be exact. QA02 uses frame-grid-friendly calibration durations. Failed batch jobs now print their actual error.
