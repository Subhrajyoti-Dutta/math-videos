from manim import Scene, Text, UP
from shared.core.theme import load_theme

class MathScene(Scene):
    """Common styling for independently rendered scenes."""
    def setup(self):
        super().setup()
        self.theme = load_theme()
        self.camera.background_color = self.theme["background"]

    def heading(self, text):
        return Text(text, font=self.theme["font"],
                    color=self.theme["text"],
                    font_size=self.theme["title_font_size"]).to_edge(
                        UP, buff=self.theme["safe_margin"])
