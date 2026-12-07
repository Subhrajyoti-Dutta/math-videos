import asyncio
from pathlib import Path
import pytest
from pipeline.audition_voices import select_candidates, audition


CONFIG = {"sample": "The same test text.", "candidates": [
    {"id": "01_test", "voices": ["Missing", "Available"], "pitch": "+0Hz", "rate": "+0%"},
    {"id": "02_missing", "voices": ["Missing"], "pitch": "-5Hz", "rate": "-5%"}]}


def test_select_live_voices():
    result = select_candidates(CONFIG, {"Available"})
    assert [v for _, v in result] == ["Available", None]
    with pytest.raises(ValueError, match="Unknown"):
        select_candidates(CONFIG, {"Available"}, ["unknown"])


def test_audition_does_not_change_production(tmp_path, monkeypatch):
    import pipeline.audition_voices as module
    production = tmp_path / "audio" / "narration_full.wav"
    production.parent.mkdir()
    production.write_bytes(b"unchanged")
    source = tmp_path / "mock.mp3"
    source.write_bytes(b"sample")
    async def fake_cache(text, settings, folder, version, provider, force):
        assert text == CONFIG["sample"]
        assert settings["voice"] == "Available"
        return "key", None, source, {"frames": 24000}, False
    monkeypatch.setattr(module, "cached_segment", fake_cache)
    results = asyncio.run(audition(tmp_path, CONFIG, {}, "test", {"Available"}))
    assert [r["ok"] for r in results] == [True, False]
    assert production.read_bytes() == b"unchanged"
    assert (production.parent / "auditions" / "playlist.m3u").read_text() == "#EXTM3U\n01_test.mp3\n"
