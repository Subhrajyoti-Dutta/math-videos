"""Shared visual roles, with an isolated per-video override."""
from pathlib import Path
from functools import lru_cache
import os
import re
from types import MappingProxyType

import yaml

ROOT = Path(__file__).resolve().parents[2]
COLOR_KEYS = ("background", "text", "muted", "axes", "prime_arithmetic",
              "analytic_trend_real", "zeros_imaginary", "hypothetical_warning",
              "function", "highlight", "relationship", "error", "panel")
SIZE_KEYS = ("title_font_size", "body_font_size", "caption_font_size",
             "equation_font_size", "label_font_size", "stroke_width", "safe_margin")


def validate_theme(theme):
    for key in COLOR_KEYS:
        if not isinstance(theme.get(key), str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}", theme[key]):
            raise ValueError(f"Invalid theme color: {key}")
    for key in SIZE_KEYS:
        if type(theme.get(key)) not in (int, float) or not 0 < theme[key] < 1000:
            raise ValueError(f"Invalid theme size: {key}")
    if not isinstance(theme.get("font"), str) or not theme["font"].strip():
        raise ValueError("Invalid theme font")
    if not isinstance(theme.get("font_fallback"),str) or not theme["font_fallback"].strip():
        raise ValueError("Invalid fallback font")
    if theme.get("math_template")!="standard_ams":
        raise ValueError("Unsupported math template")
    if type(theme.get("safe_margin_fraction")) not in (int, float) or not 0 < theme["safe_margin_fraction"] < .5:
        raise ValueError("Invalid theme safe margin")


def project_theme_path(root, manifest):
    name = manifest.get("theme_file")
    if name is None:
        return None
    if not isinstance(name, str) or not name or Path(name).is_absolute():
        raise ValueError("Theme file must be a relative project path")
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError("Invalid project theme file")
    return path


@lru_cache(maxsize=32)
def _load(override):
    base = yaml.safe_load((ROOT / "config/theme.yaml").read_text(encoding="utf-8"))
    if override is not None:
        extra = yaml.safe_load(Path(override).read_text(encoding="utf-8"))
        if not isinstance(extra, dict) or set(extra) - set(base):
            raise ValueError("Unknown or invalid project theme keys")
        base.update(extra)
    validate_theme(base)
    return MappingProxyType(base)


def load_theme(override=None):
    """Theme is read once per path per process; subprocess gets its own project path."""
    value = override if override is not None else os.environ.get("MATH_VIDEO_THEME")
    return _load(str(Path(value).resolve()) if value else None)


def choose_font(theme,available):
    """Select a whole-render family, not a per-object substitute."""
    for name in (theme["font"],theme["font_fallback"]):
        if name in available:
            return name
    raise RuntimeError(f"No supported text font: install {theme['font']!r} or {theme['font_fallback']!r}")


@lru_cache(maxsize=1)
def available_fonts():
    import manimpango
    return frozenset(manimpango.list_fonts())


def resolve_font(theme=None):
    theme=load_theme() if theme is None else theme
    chosen=choose_font(theme,available_fonts())
    pinned=os.environ.get("MATH_VIDEO_TEXT_FONT")
    if pinned and pinned!=chosen:
        raise ValueError(f"Worker font mismatch: {chosen!r} != {pinned!r}")
    return chosen


def typography_identity(theme=None):
    theme=load_theme() if theme is None else theme
    actual=resolve_font(theme)
    return {"preferred_font":theme["font"],"selected_font":actual,
            "fallback_used":actual!=theme["font"],"math_template":theme["math_template"]}
