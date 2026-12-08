"""Audition the selected narrator's editorial rhythm without touching production audio."""
import argparse
import asyncio
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
from pipeline.output_versions import new_version, is_version_name
import subprocess
import tempfile
import wave

import numpy as np
from pipeline.project import ROOT, project_dir, read_yaml, project_input
from pipeline.generate_narration import load_settings
from pipeline.render import output_lock
from shared.narration.cache import SAMPLE_RATE, cached_segment, write_json
from shared.narration.edge_provider import synthesize
from shared.narration.script_parser import parse_script
from shared.narration.pacing import build_version, mix_music, pause_plan
from shared.narration.music import load_music_settings


def resolve_voice(root, config, override=None):
    if override is not None:
        if override not in config["allowed_voices"]:
            raise ValueError("Use the exact Andrew ShortName from the approved audition")
        return override
    report=root/"audio/auditions/report.json"
    if not report.is_file():
        raise ValueError("Audition report missing; pass --voice with the exact ShortName you heard in sample 08")
    rows=json.loads(report.read_text())["results"]
    matches=[r for r in rows if r["id"]==config["voice_candidate"] and r.get("ok")
             and r.get("pitch")==config["pitch"] and r.get("rate")==config["rate"]
             and r.get("voice") in config["allowed_voices"]]
    if len(matches)!=1:
        raise ValueError("Approved audition is not present in report; pass --voice with the exact ShortName heard")
    return matches[0]["voice"]


def load_groups(root):
    plan=read_yaml(project_input(root,"pacing_preview.yaml"))
    chapter=next(c for c in parse_script((project_input(root,"script.md")).read_text()) if c.id==plan["chapter"])
    wanted=" ".join(chapter.paragraphs[i-1] for i in plan["paragraphs"])
    groups=plan["groups"]
    if " ".join(g["text"] for g in groups)!=wanted:
        raise ValueError("Pacing groups must preserve original spoken text exactly")
    return groups


def read_pcm(path,channels):
    with wave.open(str(path),"rb") as f:
        if (f.getframerate(),f.getsampwidth(),f.getnchannels())!=(SAMPLE_RATE,2,channels):
            raise ValueError("Unexpected preview PCM format")
        return np.frombuffer(f.readframes(f.getnframes()),dtype="<i2").astype(float).reshape(-1,channels)/32768.


def add_music(folder,voice_path,music_path,rights,metadata,settings):
    if not rights or not rights.strip():
        raise ValueError("Record the music source and permission with --music-rights")
    voice=read_pcm(voice_path,1)[:,0]
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        decoded=Path(temp)/"music.wav"
        subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-i",str(music_path),
                        "-t",f"{len(voice)/SAMPLE_RATE:.9f}","-ar",str(SAMPLE_RATE),"-ac","2",
                        "-c:a","pcm_s16le",str(decoded)],check=True)
        music=read_pcm(decoded,2)
    if len(music)<len(voice):
        raise ValueError("Choose music at least as long as the paced preview; no automatic looping")
    mixed,metrics=mix_music(voice,music[:len(voice)],metadata["groups"],settings)
    target=folder/"03_paced_with_music.wav"
    with wave.open(str(target),"wb") as f:
        f.setnchannels(2);f.setsampwidth(2);f.setframerate(SAMPLE_RATE)
        f.writeframes(np.rint(mixed*32767).astype("<i2").tobytes())
    return {"file":target.name,"source_file":music_path.name,
            "source_sha256":sha256(music_path.read_bytes()).hexdigest(),"rights_note":rights,**metrics}


async def generate_preview(root, config, settings, provider_version, *, voice=None,
                           music=None, rights=None, force=False, provider=synthesize):
    groups=load_groups(root)
    editorial=pause_plan(groups,config)
    voice=resolve_voice(root,config,voice)
    chosen=dict(settings,voice=voice,pitch=config["pitch"],rate=config["rate"],volume=config["volume"])
    parent=root/"audio/pacing_preview"
    parent.mkdir(parents=True,exist_ok=True)
    with output_lock(parent):
        folder=new_version(parent)
        cached=[]
        for g in groups:
            key,wav,_,saved,hit=await cached_segment(g["text"],chosen,parent/".cache",provider_version,provider,force)
            cached.append((wav,saved))
            print(f"Thought group {len(cached)}/{len(groups)}: {'cached' if hit else 'generated'}",flush=True)
        plain=build_version(groups,cached,[config["comparison_gap_seconds"]]*len(groups),folder/"01_comparison.wav")
        paced=build_version(groups,cached,[p["target_seconds"] for p in editorial],
                            folder/"02_paced.wav")
        report={"status":"diagnostic_only","voice":voice,"pitch":chosen["pitch"],"rate":chosen["rate"],
                "provider_version":provider_version,"sample_rate":SAMPLE_RATE,
                "timing_source":"Edge TTS word boundaries plus PCM sample counts; not forced alignment",
                "comparison":plain,"paced":paced,"editorial_pause_plan":editorial,"music":None}
        playlist=["01_comparison.wav","02_paced.wav"]
        if music is not None:
            report["music"]=add_music(folder,folder/"02_paced.wav",Path(music),rights,paced,load_music_settings())
            playlist.append(report["music"]["file"])
        write_json(folder/"report.json",report)
        (folder/"playlist.m3u").write_text("#EXTM3U\n"+"\n".join(playlist)+"\n")
        # Stable locator for this review, not a production asset.
        (parent/"latest.m3u").write_text("#EXTM3U\n"+"\n".join(f"{folder.name}/{name}" for name in playlist)+"\n")
    for pause in editorial:
        if pause["visual_budget_seconds"]:
            print(f"Group {pause['group_id']}: {pause['target_seconds']:.2f}s planned visual gap | {pause['reason']}")
        if pause["review_required"]:
            print("  Long hold: review actual animated playback before approval.")
    print(f"Comparison {plain['duration_seconds']:.2f}s; paced {paced['duration_seconds']:.2f}s")
    print(f"Voice {voice} | {chosen['pitch']} | {chosen['rate']}")
    print(f"Review: {parent/'latest.m3u'}")
    print("Production audio and storyboard unchanged. Music is optional; listen before approving.")
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--voice",help="Exact approved Andrew ShortName if local audition report is missing")
    parser.add_argument("--music",type=Path,help="Local licensed/original instrumental track")
    parser.add_argument("--music-rights",help="Track source and usage permission note")
    parser.add_argument("--force",action="store_true")
    args=parser.parse_args()
    if args.music is not None and (not args.music.is_file() or not args.music_rights):
        parser.error("--music requires an existing file and --music-rights")
    asyncio.run(generate_preview(project_dir(args.video_id),read_yaml(ROOT/"config/pacing.yaml"),
                load_settings(),version("edge-tts"),voice=args.voice,music=args.music,
                rights=args.music_rights,force=args.force))


if __name__=="__main__":
    main()
