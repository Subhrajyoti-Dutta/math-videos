from manim import FadeIn, FadeOut

def replace_view(scene, old, new, *, duration=0.6):
    scene.play(FadeOut(old), FadeIn(new), run_time=duration)
