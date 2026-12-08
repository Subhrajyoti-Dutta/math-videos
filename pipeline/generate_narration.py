"""Generate preview, a chapter or all narration using the shared Edge TTS settings."""
import argparse
import asyncio
from importlib.metadata import version
import math
from pathlib import Path
import re
import shutil
import sys

from pipeline.project import ROOT, project_dir, read_yaml, project_input
from shared.narration.cache import SAMPLE_RATE, assemble, cached_segment, fingerprint, write_json
from shared.narration.edge_provider import synthesize
from shared.narration.script_parser import parse_script


def load_settings():
    settings = read_yaml(ROOT / "config/narration.yaml")
    if settings.get("provider") != "edge_tts" or settings.get("boundary") != "WordBoundary":
        raise ValueError("Expected edge_tts provider and WordBoundary metadata")
    if not isinstance(settings.get("voice"), str) or not settings["voice"]:
        raise ValueError("A voice is required")
    for field, pattern in [("pitch", r"[+-]\d+Hz"), ("rate", r"[+-]\d+%"), ("volume", r"[+-]\d+%")]:
        if not re.fullmatch(pattern, str(settings.get(field, ""))):
            raise ValueError(f"Invalid narration setting: {field}")
    if not isinstance(settings.get("max_retries"), int) or not 1 <= settings["max_retries"] <= 10:
        raise ValueError("max_retries must be between 1 and 10")
    for field in ("paragraph_pause_seconds", "chapter_pause_seconds"):
        value = settings[field]
        if not isinstance(value, (int, float)) or not math.isfinite(value) or not 0 <= value <= 30:
            raise ValueError(f"{field} must be between 0 and 30 seconds")
    return settings


async def generate(root: Path, settings: dict, provider_version: str,
                   chapter=None, preview=False, force=False, provider=synthesize):
    script = (project_input(root,"script.md")).read_text(encoding="utf-8")
    chapters = parse_script(script)
    if chapter:
        chapters = [c for c in chapters if c.id == chapter]
        if not chapters:
            raise ValueError(f"Unknown chapter: {chapter}")
    audio = root / "audio"
    cache_dir = audio / ".cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    settings_hash = fingerprint({"settings": settings, "provider_version": provider_version})
    script_hash = fingerprint(script)
    paragraph_pause = round(settings["paragraph_pause_seconds"] * SAMPLE_RATE)
    chapter_pause = round(settings["chapter_pause_seconds"] * SAMPLE_RATE)

    if preview:
        text = " ".join(chapters[0].paragraphs[:3])
        key, wav, mp3, saved, hit = await cached_segment(text, settings, cache_dir, provider_version, provider, force)
        shutil.copyfile(mp3, audio / "preview.mp3")
        write_json(audio / "preview.json", {"status": "generated", "cache_key": key,
                   "duration_seconds": saved["frames"] / SAMPLE_RATE, "words": saved["words"]})
        print(f"Preview {'cached' if hit else 'generated'}: {audio / 'preview.mp3'}")
        return

    chapter_entries = []
    full_parts = []
    full_cursor = 0
    for c in chapters:
        folder = audio / c.id
        folder.mkdir(exist_ok=True)
        parts = []
        entries = []
        cursor = 0
        for index, text in enumerate(c.paragraphs, 1):
            key, wav, mp3, saved, hit = await cached_segment(text, settings, cache_dir, provider_version, provider, force)
            pause = paragraph_pause if index > 1 else 0
            cursor += pause
            words = [{
                **w, "start": w["start"] + cursor / SAMPLE_RATE
            } for w in saved["words"]]
            entries.append({
                "id": f"{c.id}_p{index:03d}", "cache_key": key, "text": text,
                "audio": str(wav.relative_to(audio)),
                "start": cursor / SAMPLE_RATE, "duration": saved["frames"] / SAMPLE_RATE,
                "words": words,
            })
            parts.append((wav, pause))
            cursor += saved["frames"]
            print(f"{c.id} paragraph {index}/{len(c.paragraphs)}: {'cached' if hit else 'generated'}")
        chapter_wav = folder / "narration.wav"
        frames = assemble(parts, chapter_wav)
        if frames != cursor:
            raise RuntimeError("Chapter assembly frame count mismatch")
        write_json(folder / "timestamps.json", {
            "status": "generated", "scope": c.id, "script_hash": script_hash,
            "settings_hash": settings_hash, "duration_seconds": frames / SAMPLE_RATE,
            "timing_source": "Edge TTS word boundaries plus decoded PCM sample counts",
            "segments": entries,
        })
        print(f"{c.id}: {frames / SAMPLE_RATE:.2f} seconds -> {chapter_wav}")
        gap = chapter_pause if chapter_entries else 0
        full_cursor += gap
        offset = full_cursor / SAMPLE_RATE
        chapter_entries.append({
            "id": c.id, "start": offset, "duration": frames / SAMPLE_RATE,
            "audio": str(chapter_wav.relative_to(audio)),
            "segments": [{**e, "start": e["start"] + offset,
                          "words": [{**w, "start": w["start"] + offset} for w in e["words"]]}
                         for e in entries],
        })
        full_parts.append((chapter_wav, gap))
        full_cursor += frames

    if chapter is None:
        frames = assemble(full_parts, audio / "narration_full.wav")
        if frames != full_cursor:
            raise RuntimeError("Full assembly frame count mismatch")
        write_json(audio / "timestamps.json", {
            "status": "generated", "scope": "full", "script_hash": script_hash,
            "settings_hash": settings_hash, "duration_seconds": frames / SAMPLE_RATE,
            "timing_source": "Edge TTS word boundaries plus decoded PCM sample counts",
            "chapters": chapter_entries,
            "segments": [s for c in chapter_entries for s in c["segments"]],
        })
        print(f"Full narration: {frames / SAMPLE_RATE:.2f} seconds -> {audio / 'narration_full.wav'}")
        print(f"Global timestamps: {audio / 'timestamps.json'}")
    else:
        print("Chapter generated only. Run the full command to rebuild the global audio and timeline.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--preview", action="store_true")
    group.add_argument("--chapter", metavar="CHAPTER_ID")
    parser.add_argument("--force", action="store_true", help="Bypass matching audio cache")
    args = parser.parse_args()
    try:
        if shutil.which("ffmpeg") is None:
            raise RuntimeError("FFmpeg is missing; install it with your OS package manager")
        root = project_dir(args.video_id)
        if read_yaml(root / "video.yaml").get("narration_migration") == "pending":
            raise RuntimeError("Revised script awaits Andrew pacing migration. Use pipeline.preview_pacing for auditions; legacy generator must not overwrite original narration.")
        settings = load_settings()
        asyncio.run(generate(root, settings, version("edge-tts"),
                             chapter=args.chapter, preview=args.preview, force=args.force))
    except Exception as exc:
        print(f"Narration failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
