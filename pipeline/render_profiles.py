"""Canonical render settings; no Manim import required for configuration or tests."""
from dataclasses import dataclass
from fractions import Fraction

from pipeline.project import ROOT, read_yaml
from pipeline.preview_paths import scene_previews,scene_renders


@dataclass(frozen=True)
class RenderProfile:
    height: int
    fps: int
    renderer: str = "cairo"

    def __post_init__(self):
        # Multiples of 18 give exact 16:9 with even width and height for MP4.
        if type(self.height) is not int or self.height <= 0 or self.height % 18:
            raise ValueError("Resolution must be a positive multiple of 18 vertical pixels for exact even 16:9 (e.g. 540, 720, 1080, 1440, 2160)")
        if type(self.fps) is not int or self.fps <= 0:
            raise ValueError("FPS must be a positive integer")
        if self.renderer not in ("cairo", "opengl"):
            raise ValueError("Renderer must be cairo or opengl")

    @property
    def width(self):
        return self.height * 16 // 9

    @property
    def tag(self):
        return f"{self.width}x{self.height}_{self.fps}fps_{self.renderer}"

    def media_dir(self, root, scene_id, preview):
        return (scene_previews(root,scene_id) if preview else scene_renders(root,scene_id))/self.tag

    def manim_args(self):
        # No quality presets: those also modify dimensions and fps.
        return ["--renderer", self.renderer, "-r", f"{self.width},{self.height}",
                "--fps", str(self.fps), "--format", "mp4"]

    def validate_stream(self, stream):
        actual = (stream["width"], stream["height"], Fraction(stream["avg_frame_rate"]))
        expected = (self.width, self.height, Fraction(self.fps))
        if actual != expected:
            raise ValueError(f"Render profile mismatch: expected {expected}, got {actual}")


def load_profile(preview=False, resolution=None, fps=None, *, settings=None):
    if settings is None:
        settings = read_yaml(ROOT / "config/rendering.yaml")
    prefix = "preview_" if preview else ""
    return RenderProfile(
        settings[prefix + "resolution"] if resolution is None else resolution,
        settings[prefix + "fps"] if fps is None else fps,
        settings["renderer"],
    )


def add_profile_arguments(parser):
    parser.add_argument("--resolution", type=int, help="Override vertical resolution for this invocation only (e.g. 1080)")
    parser.add_argument("--fps", type=int, help="Override frame rate for this invocation only")


def locate_video(folder, scene_class):
    candidates = [p for p in folder.rglob(scene_class + ".mp4")
                  if "partial_movie_files" not in p.parts and "sections" not in p.parts]
    if len(candidates) != 1:
        raise ValueError(f"Expected one complete video in {folder}, found {len(candidates)}. Render the selected profile first.")
    return candidates[0]
