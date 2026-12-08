"""Validate generated audio and timing without contacting Edge TTS or regenerating files."""
import argparse
import hashlib
from importlib.metadata import version
import json
import math
import subprocess
import wave

from pipeline.generate_narration import load_settings
from pipeline.project import project_dir, read_yaml, project_input
from shared.narration.cache import SAMPLE_RATE, frame_count, fingerprint
from shared.narration.script_parser import parse_script

TOLERANCE = 1 / SAMPLE_RATE
WORD_TOLERANCE = 0.15  # same service tolerance as narration generation


def require(condition, message):
    if not condition:
        raise ValueError(message)


def close(a, b):
    return math.isfinite(a) and math.isfinite(b) and abs(a - b) <= TOLERANCE


def pcm_hash(path):
    digest = hashlib.sha256()
    with wave.open(str(path), "rb") as wav:
        while data := wav.readframes(65536):
            digest.update(data)
    return digest.digest()


def validate_timeline(data, chapters, script_hash, settings_hash, audio, settings):
    require(data["status"] == "generated" and data["scope"] == "full", "Full narration not generated")
    require(data["script_hash"] == script_hash, "Stale narration: script changed")
    require(data["settings_hash"] == settings_hash, "Stale narration: settings or Edge TTS version changed")
    require([c["id"] for c in data["chapters"]] == [c.id for c in chapters], "Chapter list/order mismatch")
    require(data["segments"] == [s for c in data["chapters"] for s in c["segments"]], "Global flattened segments differ")
    total_frames = 0
    count = 0
    expected_full = hashlib.sha256()
    chapter_gap = round(settings["chapter_pause_seconds"] * SAMPLE_RATE)
    paragraph_gap = round(settings["paragraph_pause_seconds"] * SAMPLE_RATE)
    for i, (chapter, global_c) in enumerate(zip(chapters, data["chapters"])):
        folder = audio / chapter.id
        wav = folder / "narration.wav"
        local = json.loads((folder / "timestamps.json").read_text(encoding="utf-8"))
        frames = frame_count(wav)
        duration = frames / SAMPLE_RATE
        require(local["status"] == "generated" and local["scope"] == chapter.id, f"{chapter.id}: wrong scope/status")
        require(local["script_hash"] == script_hash and local["settings_hash"] == settings_hash, f"{chapter.id}: stale metadata")
        require(close(duration, local["duration_seconds"]) and close(duration, global_c["duration"]), f"{chapter.id}: duration mismatch")
        if i:
            total_frames += chapter_gap
            expected_full.update(b"\0\0" * chapter_gap)
        offset = total_frames / SAMPLE_RATE
        require(close(global_c["start"], offset), f"{chapter.id}: invalid global offset")
        require(global_c["audio"] == f"{chapter.id}/narration.wav", f"{chapter.id}: invalid audio path")
        segments = local["segments"]
        require([s["text"] for s in segments] == list(chapter.paragraphs), f"{chapter.id}: narration text mismatch")
        require(len(segments) == len(global_c["segments"]), f"{chapter.id}: segment count mismatch")
        cursor = 0
        chapter_words = 0
        expected_chapter = hashlib.sha256()
        for j, (seg, glob) in enumerate(zip(segments, global_c["segments"]), 1):
            if j > 1:
                cursor += paragraph_gap
                expected_chapter.update(b"\0\0" * paragraph_gap)
            key = seg["cache_key"]
            require(len(key) == 64 and all(c in "0123456789abcdef" for c in key), "Invalid cache key")
            path = audio / ".cache" / key / "audio.wav"
            require(seg["audio"] == str(path.relative_to(audio)), "Invalid segment audio path")
            segment_frames = frame_count(path)
            require(seg["id"] == f"{chapter.id}_p{j:03d}", "Invalid segment ID")
            require(close(seg["start"], cursor / SAMPLE_RATE) and close(seg["duration"], segment_frames / SAMPLE_RATE), f"{seg['id']}: segment timing mismatch")
            require(close(glob["start"], seg["start"] + offset) and close(glob["duration"], seg["duration"]), "Global segment timing mismatch")
            require(all(glob[k] == seg[k] for k in ("id", "text", "audio", "cache_key")), "Global segment content mismatch")
            require(bool(seg["words"]) and len(seg["words"]) == len(glob["words"]), "Missing or inconsistent word boundaries")
            prior = seg["start"]
            for w, g in zip(seg["words"], glob["words"]):
                start, length = w["start"], w["duration"]
                require(math.isfinite(start) and math.isfinite(length) and start >= prior - TOLERANCE and length >= 0 and start + length <= seg["start"] + seg["duration"] + WORD_TOLERANCE, f"{seg['id']}: invalid word boundary")
                require(g["word"] == w["word"] and close(g["start"], start + offset) and close(g["duration"], length), "Global word boundary mismatch")
                prior = start
            chapter_words += len(seg["words"])
            cursor += segment_frames
            with wave.open(str(path), "rb") as chunk:
                while pcm := chunk.readframes(65536):
                    expected_chapter.update(pcm)
        require(cursor == frames, f"{chapter.id}: chapter sample count mismatch")
        require(expected_chapter.digest() == pcm_hash(wav), f"{chapter.id}: chapter audio differs from cached segments")
        with wave.open(str(wav), "rb") as chunk:
            while pcm := chunk.readframes(65536):
                expected_full.update(pcm)
        total_frames += frames
        count += chapter_words
        print(f"{chapter.id}: {duration / 60:.2f} min | {chapter_words} word boundaries | Timing difference: {abs(duration-local['duration_seconds']):.6f}s")
    full = audio / "narration_full.wav"
    actual = frame_count(full)
    require(actual == total_frames and close(data["duration_seconds"], actual / SAMPLE_RATE), "Full audio duration mismatch")
    require(expected_full.digest() == pcm_hash(full), "Full audio differs from assembled chapters")
    return actual / SAMPLE_RATE, count


def validate_narration(root):
    script = (project_input(root,"script.md")).read_text(encoding="utf-8")
    chapters = parse_script(script)
    settings = load_settings()
    audio = root / "audio"
    data = json.loads((audio / "timestamps.json").read_text(encoding="utf-8"))
    duration, words = validate_timeline(data, chapters, fingerprint(script),
        fingerprint({"settings": settings, "provider_version": version("edge-tts")}), audio, settings)
    preview = audio / "preview.mp3"
    if preview.exists():
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(preview), "-f", "null", "-"], check=True)
        print("Preview MP3 decoding: PASS")
    target = read_yaml(root / "video.yaml").get("target_duration_seconds")
    print(f"Total duration: {duration / 60:.2f} minutes | {words} word boundaries")
    print(f"Global timing difference: {abs(duration-data['duration_seconds']):.6f}s")
    if target is not None:
        print(f"Available visual pause time: {(target-duration)/60:.2f} min")
        if duration > target:
            print("WARNING: narration exceeds target duration")
    print("PCM assembly, script freshness and timing consistency: PASS. Pronunciation and service word alignment still require listening.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    validate_narration(project_dir(parser.parse_args().video_id))
