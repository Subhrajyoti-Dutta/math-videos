"""Edge TTS streaming adapter; the service supplies 100 ns word offsets."""
import asyncio
from pathlib import Path


async def synthesize(text: str, output: Path, settings: dict) -> list[dict]:
    import edge_tts

    last_error = None
    for attempt in range(settings["max_retries"]):
        try:
            words = []
            communicator = edge_tts.Communicate(
                text=text,
                voice=settings["voice"],
                pitch=settings["pitch"],
                rate=settings["rate"],
                volume=settings["volume"],
                boundary="WordBoundary",
            )
            with output.open("wb") as stream:
                async for event in communicator.stream():
                    if event["type"] == "audio":
                        stream.write(event["data"])
                    elif event["type"] == "WordBoundary":
                        words.append({
                            "word": event["text"],
                            "start": event["offset"] / 10_000_000,
                            "duration": event["duration"] / 10_000_000,
                        })
            if not output.stat().st_size or not words:
                raise RuntimeError("Service returned empty audio or no word boundaries")
            return words
        except Exception as exc:
            last_error = exc
            output.unlink(missing_ok=True)
            if attempt + 1 < settings["max_retries"]:
                await asyncio.sleep(2 ** attempt)
    raise RuntimeError(f"Edge TTS failed after {settings['max_retries']} attempts: {last_error}") from last_error
