from manim import Scene, MovingCameraScene
from shared.core.theme import load_theme
from shared.components.visuals import label, panel


class ThemeSceneMixin:
    """Shared semantic styles for both fixed and moving cameras."""
    def setup(self):
        super().setup()
        self.theme = load_theme()
        self.camera.background_color = self.theme["background"]

    def heading(self, text):
        return panel(label(text, size="title"), (.5, .12), (.88, .14))

    def subtitle(self, text):
        return panel(label(text, role="muted", size="caption"), (.5, .89), (.88, .08))


class MathScene(ThemeSceneMixin, Scene):
    """Theme-aware independently renderable scene."""


class MovingMathScene(ThemeSceneMixin, MovingCameraScene):
    """Same theme with a movable camera for mathematical tracking and zooms."""
