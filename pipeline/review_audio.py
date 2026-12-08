"""Review the new music envelope and natural speech without replacing narration.

Uses the validated compact bundle and short, separately cached Edge auditions.
No ElevenLabs credits are spent. Existing silent prototype may be remuxed only
if its identity, alignment and file checksums match.
"""
import argparse
import asyncio
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import shutil
import tempfile
import wave
import numpy as np
from pipeline.project import ROOT,project_dir,read_yaml, project_input, edition_dir
from pipeline.generate_paced_narration import latest,validate_bundle,inputs
from pipeline.align_compact import build
from pipeline.audition_music import LIBRARY,CACHE,acquire,decode_track,excerpt,write_pcm
from pipeline.render import output_lock
from pipeline.preview_compact import mux
from shared.narration.cache import SAMPLE_RATE,cached_segment,write_json
from shared.narration.edge_provider import synthesize
from shared.narration.pacing import mix_music
from shared.narration.music import load_music_settings

ORIGINAL="Two, three and five are prime: greater than one, divisible only by one and themselves."
REVISED="Two and three are prime and so is five. Each is greater than one and divisible only by one and itself."
VARIANTS={
    "02_andrew_rephrased_list":"The numbers two, three, and five are prime numbers. They are greater than one and divisible only by one and themselves.",
    "03_andrew_conversational":"The numbers two and three are prime, and so is five. Each is greater than one and divisible only by one and itself.",
}


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def alternatives(original):
    prefix=next((p for p in (ORIGINAL,REVISED) if original.startswith(p)),None)
    if prefix is None:
        raise ValueError("The reviewed narration sentence has changed; update auditions explicitly")
    return {name:replacement+original[len(prefix):] for name,replacement in VARIANTS.items()}


def original_group(bundle,group,destination):
    with wave.open(str(bundle/"narration_full.wav"),"rb") as src:
        src.setpos(group["start_frame"])
        pcm=src.readframes(group["frames"])
        if len(pcm)!=2*group["frames"]:
            raise ValueError("Truncated original thought group")
    with wave.open(str(destination),"wb") as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(SAMPLE_RATE)
        out.writeframes(pcm)


def existing_video(root,data,board,trans,alignment):
    parent=root/"previews/compact_prototypes"
    pointer=parent/"latest.json"
    if not pointer.is_file():
        return None
    locator=json.loads(pointer.read_text())
    out=parent/locator["folder"]
    if out.parent!=parent or not out.name.startswith("review-"):
        raise ValueError("Invalid prototype locator")
    if sha(out/"report.json")!=locator["report_sha256"]:
        raise ValueError("Prototype report checksum mismatch")
    report=json.loads((out/"report.json").read_text())
    if report["identity"]!=data["identity"]:
        return None
    # This audition deliberately covers only s01/s02. Do not remux a longer preview.
    if [s["scene"] for s in report["scenes"]]!=["s01","s02"]:
        return None
    plan_path=out/"compact_plan.json"
    if sha(plan_path)!=report["alignment_sha256"]:
        raise ValueError("Prototype plan checksum mismatch")
    saved=json.loads(plan_path.read_text())
    if saved!={"board":board,"transitions":trans,"alignment":alignment}:
        return None
    clip=out/"connected_silent.mp4"
    if sha(clip)!=report["files"][clip.name]:
        raise ValueError("Prototype video checksum mismatch")
    return clip,report


async def generate(root,music_only=False):
    bundle=latest(root,edition="compact")
    data=validate_bundle(root,bundle,edition="compact")
    edition=edition_dir(root,"compact")
    board,trans,_,alignment=build(read_yaml(project_input(root,"storyboard.yaml")),json.loads((project_input(root,"transitions.json")).read_text()),
        json.loads((edition/"pacing_plan.json").read_text()),json.loads((edition/"word_cues.json").read_text()),
        data,sha(bundle/"timestamps.json"))
    parent=root/"audio"/"delivery_review"
    parent.mkdir(parents=True,exist_ok=True)
    lib=json.loads(LIBRARY.read_text())
    track=next(t for t in lib["tracks"] if t["id"]=="cylinder_01")
    CACHE.mkdir(parents=True,exist_ok=True)
    with output_lock(CACHE):
        music_path,rights=acquire(track)
    with output_lock(parent):
        out=Path(tempfile.mkdtemp(prefix="review-",dir=parent))
        voices=[];old_groups=[];new_groups=[];cursor=0
        for scene in board["scenes"][:2]:
            voice,groups=excerpt(bundle/"narration_full.wav",scene)
            _,words=excerpt(bundle/"narration_full.wav",scene,word_groups=data["groups"])
            voices.append(voice)
            for target,source in ((old_groups,groups),(new_groups,words)):
                target.extend({"words":[dict(w,start=w["start"]+cursor/SAMPLE_RATE) for w in g["words"]]} for g in source)
            cursor+=len(voice)
        voice=np.concatenate(voices)
        music=decode_track(music_path,len(voice))
        old_settings=read_yaml(ROOT/"config/pacing.yaml")["music"]
        new_settings=load_music_settings()
        before,before_metrics=mix_music(voice,music,old_groups,old_settings)
        after,after_metrics=mix_music(voice,music,new_groups,new_settings)
        write_pcm(out/"01_previous_music.wav",before)
        write_pcm(out/"02_gentle_music.wav",after)
        existing=existing_video(root,data,board,trans,alignment)
        video_name=None
        if existing:
            clip,report=existing
            if len(voice)!=report["audio_samples"]:
                raise ValueError("Existing video/audio grid mismatch")
            video_name="03_gentle_music_preview.mp4"
            mux(clip,out/"02_gentle_music.wav",out/video_name)
        group=next(g for g in data["groups"] if g["id"]=="ch01_p002_g01")
        original=group["text"]
        versions=alternatives(original)
        (out/"elevenlabs_original.txt").write_text(original+"\n")
        (out/"elevenlabs_conversational.txt").write_text(versions["03_andrew_conversational"]+"\n")
        original_group(bundle,group,out/"voice_01_original.wav")
        entries=[{"file":"voice_01_original.wav","text":original,"frames":group["frames"],
                  "words":[dict(w,start=w["start"]-group["start_frame"]/SAMPLE_RATE) for w in group["words"]]}]
        if not music_only:
            ident=data["identity"]
            _,_,settings,_=inputs(root,ident["voice"],ident["provider_version"],edition="compact")
            for name,text in versions.items():
                key,path,_,saved,hit=await cached_segment(text,settings,parent/".cache",version("edge-tts"),synthesize)
                dest=out/(name.replace("02_","voice_02_",1).replace("03_","voice_03_",1)+".wav")
                shutil.copyfile(path,dest)
                entries.append({"file":dest.name,"text":text,"frames":saved["frames"],"words":saved["words"],"cache_key":key,"cached":hit})
                print(f"{dest.name}: {'cached' if hit else 'generated'}",flush=True)
        playlist=["01_previous_music.wav","02_gentle_music.wav",*[e["file"] for e in entries]]
        report={"status":"audition_only","identity":data["identity"],"music":rights,"previous_mix":before_metrics,
                "gentle_mix":after_metrics,"settings":new_settings,"voice_samples":entries,"remuxed_video":video_name,
                "files":{path.name:sha(path) for path in out.iterdir() if path.is_file()},
                "limitations":"Provider timings are estimates; human listening is necessary. No script, production audio, timing locator or existing video changed. ElevenLabs samples are text only; no paid synthesis performed."}
        write_json(out/"report.json",report)
        (parent/"latest.m3u").write_text("#EXTM3U\n"+"\n".join(f"{out.name}/{name}" for name in playlist)+"\n")
        write_json(parent/"latest.json",{"folder":out.name,"report_sha256":sha(out/"report.json")})
    print(f"Audio comparisons: {parent/'latest.m3u'}")
    if video_name:
        print(f"Music-only updated video: {out/video_name}")
    print(f"Review folder: {out}")
    print("Upload the voice WAVs and report.json for review; do not regenerate full narration yet.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--music-only",action="store_true",help="Skip new TTS calls")
    args=parser.parse_args()
    asyncio.run(generate(project_dir(args.video_id),args.music_only))


if __name__=="__main__":
    main()
