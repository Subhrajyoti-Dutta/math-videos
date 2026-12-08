"""Download preferred CC BY recordings and create matched compact narration auditions.

No new TTS, no timeline changes, no audio committed. Downloads are local.
"""
import argparse
from hashlib import sha1,sha256,md5
import json
from pathlib import Path
from pipeline.output_versions import new_version, is_version_name
import subprocess
import tempfile
from urllib.parse import quote
from urllib.request import Request,urlopen
import wave
import numpy as np
from pipeline.project import ROOT,project_dir,read_yaml, project_input, edition_dir
from pipeline.generate_paced_narration import latest,validate_bundle
from pipeline.align_compact import build
from pipeline.render import output_lock
from shared.narration.cache import SAMPLE_RATE,write_json
from shared.narration.pacing import mix_music
from shared.narration.music import load_music_settings

LIBRARY=ROOT/"config/music_library.json"
CACHE=ROOT/".cache/music/cylinders"


def digest(path,method=sha256):
    return method(path.read_bytes()).hexdigest()


def media_url(filename):
    # Wikimedia original media path uses the MD5 of its underscore-normalized name.
    name=filename.replace(" ","_")
    key=md5(name.encode("utf-8")).hexdigest()
    return f"https://upload.wikimedia.org/wikipedia/commons/{key[0]}/{key[:2]}/{quote(name)}"


def verify_track(path,track):
    if path.stat().st_size>30_000_000 or path.stat().st_size<10000:
        raise ValueError(f"Invalid file size: {track['title']}")
    if track["sha1"] and digest(path,sha1)!=track["sha1"]:
        raise ValueError(f"Archive checksum mismatch: {track['title']}")
    info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)]))
    streams=info["streams"]
    if len(streams)!=1 or streams[0]["codec_type"]!="audio" or streams[0]["codec_name"]!="vorbis":
        raise ValueError(f"Expected original Ogg Vorbis: {track['title']}")
    duration=float(info["format"]["duration"])
    if abs(duration-track["duration_seconds_approx"])>2:
        raise ValueError(f"Track duration mismatch: {track['title']}")
    return {"duration_seconds":duration,"sha256":digest(path),"bytes":path.stat().st_size}


def acquire(track,cache=CACHE):
    cache.mkdir(parents=True,exist_ok=True)
    target=cache/(track["id"]+".ogg")
    url=media_url(track["file"])
    if target.is_file():
        record=verify_track(target,track)
        print(f"{track['title']}: cached")
    else:
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            candidate=Path(tmp)/"download.ogg"
            request=Request(url,headers={"User-Agent":"math-videos/1.0 (educational video soundtrack; CC BY music)"})
            with urlopen(request,timeout=60) as source,candidate.open("wb") as out:
                total=0
                while chunk:=source.read(65536):
                    total+=len(chunk)
                    if total>30_000_000:
                        raise ValueError("Unexpected download size")
                    out.write(chunk)
            record=verify_track(candidate,track)
            candidate.replace(target)
        print(f"{track['title']}: downloaded and validated")
    return target,dict(record,track_id=track["id"],title=track["title"],source_page=track["source_page"],download_url=url,
                       archive_checksum_verified=bool(track["sha1"]))


def excerpt(source,scene,*,word_groups=None):
    # Exactly the aligned scene PCM, followed by its scheduled silent padding.
    a,b=scene["audio_start_frame"],scene["audio_end_frame"]
    with wave.open(str(source),"rb") as f:
        if (f.getframerate(),f.getsampwidth(),f.getnchannels())!=(SAMPLE_RATE,2,1):
            raise ValueError("Unexpected narrator PCM")
        f.setpos(a)
        payload=f.readframes(b-a)
    if len(payload)!=2*(b-a):
        raise ValueError("Truncated source narration")
    voice=np.frombuffer(payload+b"\0\0"*scene["pad_samples"],dtype="<i2").astype(np.float64)/32768.
    offset=scene["video_start"]
    groups=[{"words":[{"start":g["speech_start"]-offset,"duration":g["speech_end"]-g["speech_start"]}]} for g in scene["editorial_groups"]]
    if word_groups is not None:
        groups = [
            {"words": [
                dict(w, start=w["start"] - a / SAMPLE_RATE)
                for w in g["words"]
            ]}
            for g in word_groups
            if g["scene_id"] == scene["id"]
        ]
        if not groups:
            raise ValueError("Missing measured scene word boundaries")
    return voice,groups


def decode_track(path,count):
    raw=subprocess.check_output(["ffmpeg","-nostdin","-v","error","-i",str(path),"-t",f"{count/SAMPLE_RATE:.9f}",
                                 "-ar",str(SAMPLE_RATE),"-ac","2","-f","s16le","-"])
    music=np.frombuffer(raw,dtype="<i2").reshape(-1,2).astype(np.float64)/32768.
    if len(music)<count:
        raise ValueError("Audition exceeds track; choose a shorter excerpt, no automatic loop")
    return music[:count]


def write_pcm(path,values):
    values=np.asarray(values)
    with wave.open(str(path),"wb") as f:
        f.setnchannels(1 if values.ndim==1 else values.shape[1])
        f.setsampwidth(2);f.setframerate(SAMPLE_RATE)
        f.writeframes(np.rint(np.clip(values,-1,1)*32767).astype("<i2").tobytes())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--download-only",action="store_true")
    args=parser.parse_args()
    library=json.loads(LIBRARY.read_text())
    CACHE.mkdir(parents=True,exist_ok=True)
    with output_lock(CACHE):
        assets=[acquire(t) for t in library["tracks"]]
        write_json(CACHE/"manifest.json",{"library":library,"assets":[r for _,r in assets]})
    if args.download_only:
        print(f"Music cache: {CACHE}")
        return
    root=project_dir(args.video_id)
    folder=latest(root,edition="compact")
    data=validate_bundle(root,folder,edition="compact")
    edition=edition_dir(root,"compact")
    board,_,_,alignment=build(read_yaml(project_input(root,"storyboard.yaml")),json.loads((project_input(root,"transitions.json")).read_text()),
        json.loads((edition/"pacing_plan.json").read_text()),json.loads((edition/"word_cues.json").read_text()),
        data,digest(folder/"timestamps.json"))
    parent=root/"audio/music_auditions"
    parent.mkdir(parents=True,exist_ok=True)
    settings=load_music_settings()
    with output_lock(parent):
        out=new_version(parent)
        entries=[];playlist=[]
        for scene_id in ("s01","s29"):
            scene=next(s for s in board["scenes"] if s["id"]==scene_id)
            voice,groups=excerpt(folder/"narration_full.wav",scene,word_groups=data["groups"])
            baseline=f"{scene_id}_00_voice_only.wav"
            write_pcm(out/baseline,voice)
            playlist.append(baseline)
            for rank,(path,record) in enumerate(assets,1):
                music=decode_track(path,len(voice))
                mixed,metrics=mix_music(voice,music,groups,settings)
                name=f"{scene_id}_{rank:02d}_{record['track_id']}.wav"
                write_pcm(out/name,mixed)
                playlist.append(name)
                entries.append({"scene_id":scene_id,"file":name,"track_id":record["track_id"],
                    "source_sha256":record["sha256"],"music_source_start_seconds":0,
                    "frames":len(voice),"duration_seconds":len(voice)/SAMPLE_RATE,**metrics})
        titles=", ".join(t["title"] for t in library["tracks"])
        credits=f"Audition music: {titles}, by {library['artist']}, {library['copyright']}. Source: {library['artist_source']}. Licensed under {library['license']} ({library['license_url']}). Edited excerpts, fades and volume adjustments; mixed with narration.\n"
        (out/"credits.txt").write_text(credits)
        (out/"playlist.m3u").write_text("#EXTM3U\n"+"\n".join(playlist)+"\n")
        write_json(out/"report.json",{"status":"audition_only","identity":data["identity"],"alignment":alignment,
              "tracks":[r for _,r in assets],"settings":settings,"mixes":entries,
              "limitations":"Same opening of each track; no final soundtrack placements or listening approval. Final credits must list only tracks actually used."})
        (parent/"latest.m3u").write_text("#EXTM3U\n"+"\n".join(f"{out.name}/{name}" for name in playlist)+"\n")
    print(f"Music audition: {parent/'latest.m3u'}")
    print("Listen to the opening and reconstruction comparisons. No narration regeneration, timing changes or final soundtrack approval.")


if __name__=="__main__":
    main()
