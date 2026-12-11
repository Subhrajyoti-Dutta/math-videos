"""Build the reusable outro review candidate, independent of the main video's PCM.

The local preview is not a YouTube Studio overlay approval. No main timeline,
script, narration or video is changed.
"""
import argparse
import asyncio
from hashlib import sha256
from importlib.metadata import version
import json
import os
from pathlib import Path
from pipeline.output_versions import new_version, is_version_name
from pipeline.render_retention import family_lock,prune_versions
import subprocess
import sys
import wave
import numpy as np

from pipeline.project import ROOT,project_dir,read_yaml
from pipeline.render_profiles import load_profile,add_profile_arguments,locate_video
from pipeline.render import output_lock
from pipeline.render_progress import run_logged
from pipeline.normalize_render import normalize_video,probe,inspect
from pipeline.generate_paced_narration import latest,inputs
from pipeline.audition_music import LIBRARY,CACHE,acquire,decode_track,write_pcm
from shared.branding.outro_design import FOLDER,settings,guide_svg
from shared.narration.cache import SAMPLE_RATE,cached_segment,frame_count,validate_words,write_json
from shared.narration.edge_provider import synthesize
from shared.narration.pacing import mix_music
from shared.narration.music import load_music_settings

PARENT=ROOT/".cache/outro"


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def padded_voice(path,words,cfg):
    frames=frame_count(path)
    validate_words(words,frames)
    lead=round(cfg["narration_start_seconds"]*SAMPLE_RATE)
    total=round(cfg["duration_seconds"]*SAMPLE_RATE)
    tail=total-lead-frames
    if tail<round(cfg["minimum_tail_seconds"]*SAMPLE_RATE):
        raise ValueError("Outro narration exceeds budget; revise text or timing, never stretch speech")
    with wave.open(str(path),"rb") as f:
        pcm=f.readframes(frames)
    voice=np.frombuffer(b"\0\0"*lead+pcm+b"\0\0"*tail,dtype="<i2").astype(np.float64)/32768.
    group={"words":[dict(w,start=w["start"]+lead/SAMPLE_RATE) for w in words]}
    return voice,group,lead,tail


def render_visual(folder,profile,cfg):
    env=os.environ.copy()
    env["PYTHONPATH"]=str(ROOT)+os.pathsep+env.get("PYTHONPATH","")
    env["MATH_VIDEO_THEME"]=str(FOLDER/"outro_theme.yaml")
    env["MATH_VIDEO_RENDER_DIR"]=str(folder)
    source=FOLDER/"outro_scene.py"
    run_logged([sys.executable,"-m","manim","--config_file",str(ROOT/"manim.cfg"),
        *profile.manim_args(),"--disable_caching","--media_dir",str(folder),str(source),"UniversalOutro"],
        cwd=ROOT,env=env,log_path=folder/"render.log",label="outro")
    clip=locate_video(folder,"UniversalOutro")
    normalize_video(clip,profile)
    data=probe(clip)
    inspect(data,profile,exact=True)
    if len(data["packets"])!=cfg["duration_seconds"]*profile.fps:
        raise ValueError("Outro frame count mismatch")
    return clip


def mux(clip,audio,destination):
    subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(clip),"-i",str(audio),
        "-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","192k",
        "-movflags","+faststart",str(destination)],check=True)


async def generate(root,profile):
    cfg=settings()
    # Read the actual approved compact bundle identity, not a possibly
    # overwritten audition selection; verify against current narration settings.
    compact=latest(root,edition="compact")
    ident=json.loads((compact/"timestamps.json").read_text())["identity"]
    _,_,voice_settings,expected=inputs(root,ident["voice"],ident["provider_version"],edition="compact")
    if ident!=expected:
        raise ValueError("Stale compact voice identity")
    text=(FOLDER/"outro_script.txt").read_text().strip()
    if not text:
        raise ValueError("Empty outro script")
    PARENT.mkdir(parents=True,exist_ok=True)
    library=json.loads(LIBRARY.read_text())
    track=next(t for t in library["tracks"] if t["id"]==cfg["music_track"])
    CACHE.mkdir(parents=True,exist_ok=True)
    with output_lock(CACHE):
        music_path,rights=acquire(track)
    with family_lock(PARENT), output_lock(PARENT):
        key,path,_,saved,hit=await cached_segment(text,voice_settings,PARENT/".cache",version("edge-tts"),synthesize)
        voice,group,lead,tail=padded_voice(path,saved["words"],cfg)
        out=new_version(PARENT)
        clip=render_visual(out,profile,cfg)
        write_pcm(out/"Narration.wav",voice)
        music=decode_track(music_path,len(voice))
        mixed,metrics=mix_music(voice,music,[group],load_music_settings())
        write_pcm(out/"Narration_and_Music.wav",mixed)
        mux(clip,out/"Narration.wav",out/"Narration_Only.mp4")
        mux(clip,out/"Narration_and_Music.wav",out/"Narration_and_Music.mp4")
        # A standalone 18s clip is not eligible for end screens. The longer
        # calibration clip is for an unlisted test only, never for final assembly.
        prefix=cfg["studio_test_duration_seconds"]-cfg["duration_seconds"]
        subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(out/"Narration_and_Music.mp4"),
            "-vf",f"tpad=start_duration={prefix}:start_mode=clone",
            "-af",f"adelay={round(prefix*1000)}:all=1","-c:v","libx264","-pix_fmt","yuv420p",
            "-c:a","aac","-movflags","+faststart",str(out/"Studio_Calibration.mp4")],check=True)
        (out/"studio_layout_guide.svg").write_text(guide_svg(cfg))
        credits=f"Music: {track['title']} by {library['artist']}, {library['copyright']}. Source: {library['artist_source']}. {library['license']} ({library['license_url']}). Edited excerpt, fades and volume adjustments.\n"
        (out/"credits.txt").write_text(credits)
        report={"status":"preview_candidate","revision":cfg["revision"],"config":cfg,
            "source_files":{name:sha(FOLDER/name) for name in ("outro.yaml","outro_script.txt","outro_theme.yaml","outro_scene.py","outro_design.py")},
            "profile":{"width":profile.width,"height":profile.height,"fps":profile.fps,"renderer":profile.renderer},
            "frames":cfg["duration_seconds"]*profile.fps,"sample_rate":SAMPLE_RATE,"audio_frames":len(voice),
            "voice":ident["voice"],"pitch":voice_settings["pitch"],"rate":voice_settings["rate"],
            "tts_cache_key":key,"tts_cache_hit":hit,"speech_pcm_frames":saved["frames"],
            "lead_samples":lead,"tail_samples":tail,"words":group["words"],
            "music":rights,"mix":metrics,"silent_video":str(clip.relative_to(out)),
            "entry_anchor":json.loads((out/"entry_anchor.json").read_text()),
            "exit_anchor":json.loads((out/"exit_anchor.json").read_text()),
            "files":{name:sha(out/name) for name in ("Narration.wav","Narration_and_Music.wav","Narration_Only.mp4","Narration_and_Music.mp4","Studio_Calibration.mp4","studio_layout_guide.svg","credits.txt")},
            "limitations":"Preview only. Studio overlay placement unverified. First video may require subscribe-only end screen until other videos exist; fixed narration/CTA requires review. Topic-specific bridge still requires rendered paired clips. Music excerpt not approved."}
        write_json(out/"report.json",report)
        write_json(PARENT/"latest.json",{"folder":out.name,"report_sha256":sha(out/"report.json")})
        prune_versions(PARENT,"outro")
    print(f"Outro preview: {out/'Narration_and_Music.mp4'}")
    print(f"Voice-only comparison: {out/'Narration_Only.mp4'}")
    print(f"Studio test clip (unlisted upload only): {out/'Studio_Calibration.mp4'}")
    print(f"Provisional placement guide: {out/'studio_layout_guide.svg'}")
    print(f"Report: {out/'report.json'}")
    print("18s candidate; actual Studio layout, narration, music and topic bridge not yet approved.")
    return out


def validate_latest():
    pointer=json.loads((PARENT/"latest.json").read_text())
    out=PARENT/pointer["folder"]
    if out.parent!=PARENT or not is_version_name(out.name) or sha(out/"report.json")!=pointer["report_sha256"]:
        raise ValueError("Invalid outro preview locator")
    report=json.loads((out/"report.json").read_text())
    for name,digest in report["source_files"].items():
        if sha(FOLDER/name)!=digest:
            raise ValueError("Stale outro source")
    for name,digest in report["files"].items():
        if sha(out/name)!=digest:
            raise ValueError("Outro preview file mismatch")
    profile=load_profile(True,report["profile"]["height"],report["profile"]["fps"],settings={
        "renderer":report["profile"]["renderer"]})
    data=probe(out/report["silent_video"])
    inspect(data,profile,exact=True)
    if len(data["packets"])!=report["frames"] or report["frames"]!=report["config"]["duration_seconds"]*profile.fps:
        raise ValueError("Incorrect frame count")
    def media(new,old):
        return new if new in report["files"] else old
    for name,channels in ((media("Narration.wav","voice_only.wav"),1),(media("Narration_and_Music.wav","music_mix.wav"),2)):
        with wave.open(str(out/name),"rb") as f:
            if (f.getframerate(),f.getsampwidth(),f.getnchannels(),f.getnframes())!=(SAMPLE_RATE,2,channels,report["audio_frames"]):
                raise ValueError("Incorrect outro PCM length")
    test=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_format","-of","json",str(out/media("Studio_Calibration.mp4","03_studio_test_ONLY.mp4"))]))
    if abs(float(test["format"]["duration"])-report["config"]["studio_test_duration_seconds"])>max(.1,1/profile.fps):
        raise ValueError("Incorrect Studio test clip duration")
    print(f"Outro candidate PASS: {report['frames']} frames at {profile.fps}fps, {report['audio_frames']} PCM frames")
    review=out/media("Narration_and_Music.mp4","02_with_music.mp4")
    print(f"Review: {review}")
    print(report["limitations"])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--final",action="store_true",help="Render using configured final profile; still a candidate")
    parser.add_argument("--validate",action="store_true")
    add_profile_arguments(parser)
    args=parser.parse_args()
    if args.validate:
        validate_latest()
    else:
        asyncio.run(generate(project_dir(args.video_id),load_profile(not args.final,args.resolution,args.fps)))


if __name__=="__main__":
    main()
