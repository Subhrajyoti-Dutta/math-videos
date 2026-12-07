import asyncio
import json
import wave
import pytest
from pipeline.generate_narration import generate, load_settings
from pipeline.validate_narration import validate_timeline
from pipeline.validate_content import validate_content
from pipeline.project import project_dir
from shared.narration import cache
from shared.narration.script_parser import parse_script


def test_content():
    validate_content(project_dir("001"))


def test_validate_generated_audio(tmp_path, monkeypatch):
    script = "Chapter ID: \x60ch01\x60\n<!-- narration:start -->\nFirst.\n\nSecond.\n<!-- narration:end -->\nChapter ID: \x60ch02\x60\n<!-- narration:start -->\nThird.\n<!-- narration:end -->\n"
    (tmp_path / "script.md").write_text(script)
    async def fake(text, path, settings):
        path.write_bytes(b"fake")
        return [{"word": text, "start": .1, "duration": .2}]
    def fake_decode(source, dest):
        with wave.open(str(dest), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(cache.SAMPLE_RATE)
            w.writeframes(b"\x01\x00" * cache.SAMPLE_RATE)
    monkeypatch.setattr(cache, "decode_mp3", fake_decode)
    settings = load_settings()
    asyncio.run(generate(tmp_path, settings, "test", provider=fake))
    audio = tmp_path / "audio"
    data = json.loads((audio / "timestamps.json").read_text())
    args = (parse_script(script), cache.fingerprint(script),
            cache.fingerprint({"settings": settings, "provider_version": "test"}), audio, settings)
    assert validate_timeline(data, *args) == (4.25, 3)
    data["script_hash"] = "stale"
    with pytest.raises(ValueError, match="Stale narration"):
        validate_timeline(data, *args)
    data["script_hash"] = args[1]
    full = audio / "narration_full.wav"
    with full.open("r+b") as f:
        f.seek(-2, 2)
        f.write(b"\x02\x00")
    with pytest.raises(ValueError, match="Full audio differs"):
        validate_timeline(data, *args)
