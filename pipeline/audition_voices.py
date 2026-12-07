"""Generate comparable voice auditions without modifying production narration."""
import argparse
import asyncio
from importlib.metadata import version
from pathlib import Path
import re
import shutil

from pipeline.project import ROOT, project_dir, read_yaml
from pipeline.generate_narration import load_settings
from pipeline.render import output_lock
from shared.narration.cache import cached_segment, SAMPLE_RATE, write_json
from shared.narration.edge_provider import synthesize


def select_candidates(config, available, requested=None):
    rows = config["candidates"]
    ids = [r["id"] for r in rows]
    if len(set(ids)) != len(ids) or any(not re.fullmatch(r"[a-z0-9_]+", v) for v in ids):
        raise ValueError("Invalid or duplicate candidate IDs")
    if requested and (len(set(requested)) != len(requested) or set(requested)-set(ids)):
        raise ValueError("Unknown or duplicate candidate ID")
    chosen = set(requested or ids)
    result = []
    for row in rows:
        if row["id"] not in chosen:
            continue
        for key, pattern in (("pitch", r"[+-]\d+Hz"), ("rate", r"[+-]\d+%")):
            if not re.fullmatch(pattern, row[key]):
                raise ValueError(f"Invalid candidate {key}")
        voice = next((v for v in row["voices"] if v in available), None)
        result.append((row, voice))
    return result


async def audition(root, config, settings, provider_version, available, *,
                   requested=None, force=False, provider=synthesize):
    sample = config["sample"].strip()
    if not sample:
        raise ValueError("Empty audition sample")
    selected = select_candidates(config, available, requested)
    folder = root / "audio" / "auditions"
    folder.mkdir(parents=True, exist_ok=True)
    results, playlist = [], ["#EXTM3U"]
    with output_lock(folder):
        # Do not let a previous successful file represent an unsuccessful new attempt.
        for row, voice in selected:
            name = row["id"]
            mp3 = folder / (name + ".mp3")
            mp3.unlink(missing_ok=True)
            result = {"id": name, "voice": voice, "pitch": row["pitch"], "rate": row["rate"]}
            try:
                if voice is None:
                    raise ValueError("No candidate voice is present in the live Edge TTS catalogue")
                chosen = dict(settings, voice=voice, pitch=row["pitch"], rate=row["rate"], volume="+0%")
                key, _, cached_mp3, saved, hit = await cached_segment(
                    sample, chosen, folder / ".cache", provider_version, provider, force)
                shutil.copyfile(cached_mp3, mp3)
                result.update(ok=True, file=mp3.name, seconds=saved["frames"]/SAMPLE_RATE,
                              cache_key=key, cached=hit)
                playlist.append(mp3.name)
                print(f"{name}: {voice}, {row['pitch']}, {row['rate']} -> {mp3.name}")
            except Exception as exc:
                result.update(ok=False, error=str(exc))
                print(f"{name}: SKIPPED/FAILED: {exc}")
            results.append(result)
        (folder / "sample.txt").write_text(sample+"\n", encoding="utf-8")
        (folder / "playlist.m3u").write_text("\n".join(playlist)+"\n", encoding="utf-8")
        write_json(folder / "report.json", {"provider_version": provider_version,
                   "sample": sample, "results": results})
    print(f"Audition playlist: {folder / 'playlist.m3u'}")
    return results


async def run(args):
    import edge_tts
    available = {v["ShortName"] for v in await edge_tts.list_voices()}
    config = read_yaml(ROOT / "config/voice_auditions.yaml")
    results = await audition(project_dir(args.video_id), config, load_settings(),
                             version("edge-tts"), available,
                             requested=args.candidates, force=args.force)
    if not any(r["ok"] for r in results):
        raise RuntimeError("No playable audition samples were generated")
    if not all(r["ok"] for r in results):
        print("Some candidates unavailable or failed; check report.json.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--candidates", nargs="+", help="Generate only selected candidate IDs")
    parser.add_argument("--force", action="store_true", help="Bypass matching audio cache")
    args = parser.parse_args()
    if not shutil.which("ffmpeg"):
        parser.error("FFmpeg is required")
    return asyncio.run(run(args))


if __name__ == "__main__":
    raise SystemExit(main())
