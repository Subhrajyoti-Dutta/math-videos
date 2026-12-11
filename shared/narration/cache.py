"""Content-addressed audio cache and sample-accurate PCM assembly."""
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile
import wave

SAMPLE_RATE = 24000
CHANNELS = 1
SAMPLE_WIDTH = 2


def fingerprint(value) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def write_json(path: Path, value) -> None:
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as file:
            tmp = Path(file.name)
            json.dump(value, file, ensure_ascii=False, indent=2)
            file.write("\n")
        os.replace(tmp, path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def decode_mp3(source: Path, destination: Path) -> None:
    subprocess.run([
        "ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(source),
        "-ac", str(CHANNELS), "-ar", str(SAMPLE_RATE), "-c:a", "pcm_s16le", str(destination)
    ], check=True)


def frame_count(path: Path) -> int:
    with wave.open(str(path), "rb") as wav:
        if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) != (SAMPLE_RATE, CHANNELS, SAMPLE_WIDTH):
            raise ValueError(f"Unexpected audio format: {path}")
        frames = wav.getnframes()
        if frames <= 0 or len(wav.readframes(frames)) != frames * SAMPLE_WIDTH * CHANNELS:
            raise ValueError(f"Empty or truncated audio: {path}")
        return frames


def validate_words(words: list[dict], frames: int) -> None:
    if not words:
        raise ValueError("No word boundaries supplied")
    prior = -1.0
    duration = frames / SAMPLE_RATE
    for word in words:
        start, length = word["start"], word["duration"]
        if not (math.isfinite(start) and math.isfinite(length)
                and start >= prior and start >= 0 and length >= 0
                and start + length <= duration + 0.15):
            raise ValueError("Word boundary outside the decoded audio timeline")
        prior = start


async def cached_segment(text, settings, cache_dir, provider_version, synthesize, force=False):
    key = fingerprint({
        "schema": 1, "provider_version": provider_version, "text": text,
        "voice": settings["voice"], "pitch": settings["pitch"],
        "rate": settings["rate"], "volume": settings["volume"],
        "boundary": "WordBoundary", "sample_rate": SAMPLE_RATE,
    })
    folder = cache_dir / key
    folder.mkdir(parents=True, exist_ok=True)
    metadata = folder / "metadata.json"
    wav = folder / "audio.wav"
    mp3 = folder / "audio.mp3"
    if not force and metadata.is_file() and wav.is_file() and mp3.is_file():
        try:
            saved = json.loads(metadata.read_text(encoding="utf-8"))
            frames = frame_count(wav)
            if saved["key"] == key and saved["frames"] == frames and mp3.stat().st_size > 0:
                validate_words(saved["words"], frames)
                return key, wav, mp3, saved, True
        except (OSError, ValueError, KeyError, TypeError, EOFError, wave.Error):
            pass
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        temp = Path(temp)
        words = await synthesize(text, temp / "audio.mp3", settings)
        decode_mp3(temp / "audio.mp3", temp / "audio.wav")
        frames = frame_count(temp / "audio.wav")
        validate_words(words, frames)
        saved = {"key": key, "frames": frames, "words": words}
        os.replace(temp / "audio.mp3", mp3)
        os.replace(temp / "audio.wav", wav)
        write_json(metadata, saved)
    return key, wav, mp3, saved, False


def assemble(parts: list[tuple[Path, int]], destination: Path) -> int:
    """Each tuple is a WAV and a number of silent PCM frames preceding it."""
    fd, filename = tempfile.mkstemp(suffix=".wav", dir=destination.parent)
    os.close(fd)
    temporary = Path(filename)
    total = 0
    try:
        with wave.open(str(temporary), "wb") as out:
            out.setnchannels(CHANNELS)
            out.setsampwidth(SAMPLE_WIDTH)
            out.setframerate(SAMPLE_RATE)
            for path, silence in parts:
                out.writeframes(b"\x00" * silence * SAMPLE_WIDTH * CHANNELS)
                with wave.open(str(path), "rb") as source:
                    if (source.getframerate(), source.getnchannels(), source.getsampwidth()) != (SAMPLE_RATE, CHANNELS, SAMPLE_WIDTH):
                        raise ValueError(f"Unexpected format: {path}")
                    data = source.readframes(source.getnframes())
                    if len(data) != source.getnframes() * SAMPLE_WIDTH * CHANNELS:
                        raise ValueError(f"Truncated audio: {path}")
                    out.writeframes(data)
                    total += silence + source.getnframes()
        os.replace(temporary, destination)
        return total
    finally:
        temporary.unlink(missing_ok=True)
