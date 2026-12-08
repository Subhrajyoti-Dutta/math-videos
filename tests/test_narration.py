import asyncio
import json
from pathlib import Path
import wave

import pytest

from pipeline.generate_narration import generate, load_settings
from pipeline.project import project_dir, project_input
from shared.narration import cache
from shared.narration.script_parser import parse_script


def test_project_script():
    chapters = parse_script((project_input(project_dir("001"),"script.md")).read_text(encoding="utf-8"))
    assert [c.id for c in chapters] == [f"ch{i:02d}" for i in range(1, 7)]
    assert chapters[0].paragraphs[0].startswith("Look at these waves.")
    assert all("Claim sources" not in p for c in chapters for p in c.paragraphs)


def test_invalid_markers():
    with pytest.raises(ValueError):
        parse_script("<!-- narration:start -->\nhello\n<!-- narration:end -->")
    with pytest.raises(ValueError):
        parse_script("Chapter ID: \x60ch01\x60\n<!-- narration:start -->\nhello")


def test_offline_generation_cache_and_alignment(tmp_path, monkeypatch):
    (tmp_path / "script.md").write_text(
        "Chapter ID: \x60ch01\x60\n<!-- narration:start -->\nFirst.\n\nSecond.\n<!-- narration:end -->\n"
        "Chapter ID: \x60ch02\x60\n<!-- narration:start -->\nThird.\n<!-- narration:end -->\n",
        encoding="utf-8",
    )
    calls = []

    async def fake(text, path, settings):
        calls.append(text)
        path.write_bytes(b"fake audio")
        return [{"word": text, "start": 0.1, "duration": 0.2}]

    def fake_decode(source, destination):
        with wave.open(str(destination), "wb") as out:
            out.setnchannels(1)
            out.setsampwidth(2)
            out.setframerate(cache.SAMPLE_RATE)
            out.writeframes(b"\x00\x00" * cache.SAMPLE_RATE)

    monkeypatch.setattr(cache, "decode_mp3", fake_decode)
    settings = load_settings()
    asyncio.run(generate(tmp_path, settings, "test", provider=fake))
    audio = tmp_path / "audio"
    result = json.loads((audio / "timestamps.json").read_text())
    assert len(calls) == 3
    assert result["duration_seconds"] == pytest.approx(4.25)
    assert [s["start"] for s in result["segments"]] == pytest.approx([0, 1.25, 3.25])
    assert [s["words"][0]["start"] for s in result["segments"]] == pytest.approx([0.1, 1.35, 3.35])
    assert cache.frame_count(audio / "narration_full.wav") == 102000
    asyncio.run(generate(tmp_path, settings, "test", provider=fake))
    assert len(calls) == 3
    changed = {**settings, "pitch": "+11Hz"}
    asyncio.run(generate(tmp_path, changed, "test", chapter="ch01", provider=fake))
    assert len(calls) == 5
    assert json.loads((audio / "timestamps.json").read_text()) == result


def test_settings():
    settings = load_settings()
    assert settings["voice"] == "en-US-AvaNeural"
    assert settings["pitch"] == "+10Hz"
