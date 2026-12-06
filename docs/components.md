# Reusable components

Use shared.core.MathScene (import from shared.core.base_scene) for theme-aware scenes. The shared component functions are small wrappers around Manim and return ordinary Manim objects. Functions in shared.mathematics are independent of Manim. Use the existing Manim primitives directly when wrappers add no value.

Current starter components: equations and matching transforms, continuous function graphs, number grids, number lines, complex planes and points, sine waves, polygons, probability dots, highlights and transitions. Add tests for numerical helpers and manually review rendered examples for visual helpers. These wrappers have not yet been rendered or tested in a Manim environment.
