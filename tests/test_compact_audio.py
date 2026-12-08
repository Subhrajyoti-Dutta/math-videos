import asyncio
import json
import shutil
import wave
import pytest
from pipeline.project import project_dir, project_input
from pipeline import generate_paced_narration as gen
from pipeline.compact_audio_review import review
from shared.narration.cache import SAMPLE_RATE, fingerprint, write_json


def test_compact_generation_and_review(tmp_path, monkeypatch):
    source=project_dir("001")
    root=tmp_path/"project"
    root.mkdir()
    for name in ("script.md","storyboard.yaml","transitions.json"):
        shutil.copyfile(project_input(source,name),root/name)
    shutil.copytree(source/"archive/Compact_Edition",root/"archive/Compact_Edition")
    legacy=root/"audio/andrew"
    legacy.mkdir(parents=True)
    (legacy/"latest.json").write_text("legacy untouched")
    # Mock provider/cache only; use actual assembly, hash validation and measured review.
    async def fake_cache(text,settings,cache_dir,provider_version,provider,force):
        key=fingerprint({"schema":1,"provider_version":provider_version,"text":text,
            "voice":settings["voice"],"pitch":settings["pitch"],"rate":settings["rate"],
            "volume":settings["volume"],"boundary":"WordBoundary","sample_rate":SAMPLE_RATE})
        folder=cache_dir/key
        folder.mkdir(parents=True,exist_ok=True)
        wav=folder/"audio.wav"
        words=[{"word":w,"start":.1+i*.1,"duration":.08} for i,w in enumerate(text.split())]
        frames=round((len(words)*.1+.3)*SAMPLE_RATE)
        with wave.open(str(wav),"wb") as out:
            out.setnchannels(1);out.setsampwidth(2);out.setframerate(SAMPLE_RATE)
            out.writeframes(b"\x01\x00"*frames)
        saved={"key":key,"frames":frames,"words":words}
        write_json(folder/"metadata.json",saved)
        return key,wav,folder/"audio.mp3",saved,False
    monkeypatch.setattr(gen,"cached_segment",fake_cache)
    folder=asyncio.run(gen.generate(root,"en-US-AndrewNeural","synthetic",edition="compact"))
    assert folder.parent==root/"audio/andrew_compact"
    assert (legacy/"latest.json").read_text()=="legacy untouched"
    assert gen.latest(root,edition="compact")==folder
    data=gen.validate_bundle(root,folder,edition="compact")
    assert data["scope"]=="compact"
    report=review(root,folder,data)
    assert report["scene_count"]==41
    assert report["hold_count"]==44
    assert report["scenes"][0]["audio_start_frame"]==0
    assert report["scenes"][-1]["audio_end_frame"]==data["frames"]
    assert report["scenes"][-1]["end_frame_60"]>0
    with pytest.raises(ValueError):
        gen.validate_bundle(root,folder,edition="full")
    tampered=dict(data,scope="full")
    write_json(folder/"timestamps.json",tampered)
    with pytest.raises(ValueError,match="edition mismatch"):
        gen.validate_bundle(root,folder,edition="compact")
