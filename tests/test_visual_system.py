import pytest
from pipeline.project import project_dir, read_yaml, project_input
from shared.core.theme import load_theme, project_theme_path, validate_theme
from shared.core.layout import FRAME_WIDTH, FRAME_HEIGHT


def test_project_theme_matches_storyboard(monkeypatch):
    root = project_dir("001")
    path = project_theme_path(root, read_yaml(root / "video.yaml"))
    monkeypatch.setenv("MATH_VIDEO_THEME", str(path))
    theme = load_theme()
    palette = read_yaml(project_input(root,"storyboard.yaml"))["visual_style"]["palette"]
    assert all(theme[k] == v for k, v in palette.items())
    assert theme["highlight"] == theme["prime_arithmetic"]
    assert theme["function"] == theme["analytic_trend_real"]
    assert FRAME_WIDTH / FRAME_HEIGHT == pytest.approx(16/9)
    monkeypatch.delenv("MATH_VIDEO_THEME")
    assert load_theme()["background"] != theme["background"]


def test_invalid_theme(tmp_path):
    with pytest.raises(ValueError, match="Invalid theme color"):
        validate_theme(dict(load_theme(), background="red"))
    with pytest.raises(ValueError, match="Invalid project theme"):
        project_theme_path(tmp_path, {"theme_file": "../outside.yaml"})
    invalid = tmp_path / "theme.yaml"
    invalid.write_text("nonexistent_role: 1")
    with pytest.raises(ValueError, match="Unknown"):
        load_theme(invalid)
