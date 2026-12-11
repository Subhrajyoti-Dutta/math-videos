from fractions import Fraction
import pytest
from pipeline.render_profiles import RenderProfile, load_profile, locate_video
from shared.core.layout import FRAME_WIDTH, FRAME_HEIGHT, normalized_point, place_in_box


def test_default_and_override_profiles(tmp_path):
    settings = dict(resolution=2160, fps=60, preview_resolution=540,
                    preview_fps=30, renderer="cairo")
    final = load_profile(settings=settings)
    preview = load_profile(True, settings=settings)
    assert (final.width, final.height, final.fps) == (3840, 2160, 60)
    assert (preview.width, preview.height, preview.fps) == (960, 540, 30)
    for height in (360, 540, 720, 1080, 1440, 2160, 4320):
        p = load_profile(resolution=height, settings=settings)
        assert Fraction(p.width, p.height) == Fraction(16, 9)
        assert p.width % 2 == p.height % 2 == 0
        assert p.manim_args()[p.manim_args().index("-r")+1] == f"{p.width},{height}"
        assert not any(arg.startswith("-q") for arg in p.manim_args())
    p = load_profile(True, 1080, 60, settings=settings)
    assert (p.width, p.height, p.fps) == (1920, 1080, 60)
    assert preview.media_dir(tmp_path, "s00", True) != p.media_dir(tmp_path, "s00", True)
    assert settings["resolution"] == 2160


@pytest.mark.parametrize("height", [0, -2160, 481, 2160.0, True, "2160"])
def test_invalid_resolution(height):
    with pytest.raises(ValueError, match="Resolution"):
        RenderProfile(height, 60)


@pytest.mark.parametrize("fps", [0, -1, 29.97, True])
def test_invalid_fps(fps):
    with pytest.raises(ValueError, match="FPS"):
        RenderProfile(2160, fps)


def test_validate_profile_and_locate(tmp_path):
    profile = RenderProfile(2160, 60)
    stream = {"width": 3840, "height": 2160, "avg_frame_rate": "60/1"}
    profile.validate_stream(stream)
    for change in ({"width": 1920}, {"avg_frame_rate": "30/1"}):
        with pytest.raises(ValueError, match="profile mismatch"):
            profile.validate_stream(stream | change)
    root = profile.media_dir(tmp_path, "s00", False)
    root.mkdir(parents=True)
    (root / "SmokeTest.mp4").touch()
    cache = root / "partial_movie_files"
    cache.mkdir()
    (cache / "SmokeTest.mp4").touch()
    assert locate_video(root, "SmokeTest") == root / "SmokeTest.mp4"
    with pytest.raises(ValueError):
        locate_video(RenderProfile(1080, 60).media_dir(tmp_path, "s00", False), "SmokeTest")


def test_fixed_logical_coordinates():
    assert normalized_point(.5, .5) == (0, 0, 0)
    assert normalized_point(0, 0) == (-FRAME_WIDTH/2, FRAME_HEIGHT/2, 0)
    assert normalized_point(1, 1) == (FRAME_WIDTH/2, -FRAME_HEIGHT/2, 0)
    with pytest.raises(ValueError):
        normalized_point(1.1, .5)
    with pytest.raises(ValueError, match="safe area"):
        place_in_box(None, (0, .5), (.3, .3))


def test_render_command_uses_configured_resolution(monkeypatch, tmp_path):
    import pipeline.render as module
    root = tmp_path
    source = root / "scene.py"
    source.touch()
    monkeypatch.setattr(module, "project_dir", lambda video_id: root)
    monkeypatch.setattr(module, "read_yaml", lambda path: {"scenes": [
        {"id": "s00", "file": "scene.py", "class": "SmokeTest"}]})
    profile = RenderProfile(2160, 60)
    monkeypatch.setattr(module, "load_profile", lambda *args: profile)
    captured = []
    def fake_run(cmd, **kwargs):
        captured.extend(cmd)
        out = profile.media_dir(root, "s00", False)
        assert kwargs["log_path"] == out / "render.log"
        assert kwargs["label"] == "s00"
        (out / "SmokeTest.mp4").touch()
    monkeypatch.setattr(module, "run_logged", fake_run)
    monkeypatch.setattr(module, "normalize_video", lambda *args: False)
    assert module.render("001", "s00").is_file()
    assert captured[captured.index("-r")+1] == "3840,2160"
    assert captured[captured.index("--fps")+1] == "60"
    assert not any(arg.startswith("-q") for arg in captured)
