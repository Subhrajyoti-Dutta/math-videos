# Reusable components

Use shared.core.MathScene (import from shared.core.base_scene) for theme-aware scenes. The shared component functions are small wrappers around Manim and return ordinary Manim objects. Functions in shared.mathematics are independent of Manim. Use the existing Manim primitives directly when wrappers add no value.

Current starter components: equations and matching transforms, continuous function graphs, number grids, number lines, complex planes and points, sine waves, polygons, probability dots, highlights and transitions. Add tests for numerical helpers and manually review rendered examples for visual helpers. These wrappers have not yet been rendered or tested in a Manim environment.

## Visual system

Use `shared.components.visuals.label`, `math_label`, `tile`, `plot_axes`, and `panel` to share semantic colors and normalized sizing. Use `MovingMathScene` for camera choreography. Each project may override known theme keys using `theme_file` in its manifest. The render subprocess receives the correct project theme, never a global in-process theme mutation. Calibration scenes QA01 and QA02 demonstrate the design primitives; inspect their actual renders before approving the style.
