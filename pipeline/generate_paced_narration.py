"""Generate a separate, validated Andrew narration bundle using editorial thought groups.

No production audio or tracked storyboard is overwritten. No speech stretching.
"""
import argparse
import asyncio
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
from pipeline.output_versions import new_version, is_version_name
import wave

from pipeline.project import ROOT, project_dir, read_yaml, legacy_dir, edition_dir
from pipeline.generate_narration import load_settings
from pipeline.preview_pacing import resolve_voice
from pipeline.render import output_lock
from pipeline.validate_pacing_plan import validate_plan
from shared.narration.cache import SAMPLE_RATE, cached_segment, fingerprint, frame_count, validate_words, write_json
from shared.narration.edge_provider import synthesize
from shared.narration.pacing import pause_plan, gap_frames


def edition_paths(root, edition):
    if edition == "full":
        return legacy_dir(root), root/"audio/andrew"
    if edition == "compact":
        return edition_dir(root,"compact"), root/"audio/andrew_compact"
    raise ValueError(f"Unknown narration edition: {edition}")


def inputs(root, voice, provider_version, *, edition="full"):
    config=read_yaml(ROOT/"config/pacing.yaml")
    folder,_=edition_paths(root,edition)
    plan=json.loads((folder/"pacing_plan.json").read_text())
    if edition == "compact":
        from pipeline.validate_compact_edition import validate_compact
        validate_compact(root)
    else:
        validate_plan(root,plan)
    settings=dict(load_settings(),voice=voice,pitch=config["pitch"],rate=config["rate"],volume=config["volume"])
    identity={"script_hash":fingerprint((folder/"script.md").read_text()),
              "plan_hash":fingerprint(plan),"settings_hash":fingerprint({"settings":settings,"provider_version":provider_version}),
              "config_hash":fingerprint(config),"voice":voice,"provider_version":provider_version}
    if edition == "compact":
        identity["edition"]="compact"
    return plan,config,settings,identity


def group_rows(plan,config):
    rows=[(s,g,i) for s in plan["segments"] for i,g in enumerate(s["groups"],1)]
    targets=pause_plan([g for _,g,_ in rows],config)
    return [(s,g,i,t) for (s,g,i),t in zip(rows,targets)]


def write_assembled(folder, rows, cached, identity, cache_dir):
    """Assemble by sample counts, including gaps exactly once across scene/chapter boundaries."""
    segments=[]; groups=[]; cursor=0; speech_frames=0
    with wave.open(str(folder/"narration_full.wav"),"wb") as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(SAMPLE_RATE)
        for j,((s,g,i,t),(key,path,saved)) in enumerate(zip(rows,cached)):
            frames=frame_count(path)
            if frames!=saved["frames"]:
                raise ValueError("Cache frame count mismatch")
            validate_words(saved["words"],frames)
            pause,natural=(0,0) if j==0 else gap_frames(cached[j-1][2],saved,rows[j-1][3]["target_seconds"])
            out.writeframes(b"\0\0"*pause)
            cursor+=pause
            words=[dict(w,start=w["start"]+cursor/SAMPLE_RATE) for w in saved["words"]]
            entry={"id":f"{s['segment_id']}_g{i:02d}","segment_id":s["segment_id"],"scene_id":s["scene_id"],
                   "text":g["text"],"cache_key":key,"pcm_sha256":pcm_digest(path),"start_frame":cursor,
                   "frames":frames,"gap_before_frames":pause,"estimated_natural_gap_before_frames":natural,
                   "words":words,"editorial":t}
            groups.append(entry)
            if not segments or segments[-1]["id"]!=s["segment_id"]:
                segments.append({"id":s["segment_id"],"text":" ".join(x["text"] for x in s["groups"]),
                                 "start":cursor/SAMPLE_RATE,"duration":0.,"words":[]})
            seg=segments[-1]
            seg["words"].extend(words)
            with wave.open(str(path),"rb") as src:
                while data:=src.readframes(65536):
                    out.writeframes(data)
            cursor+=frames; speech_frames+=frames
            seg["duration"]=cursor/SAMPLE_RATE-seg["start"]
        last=cached[-1][2]
        tail=max(0,last["frames"]-round(max(w["start"]+w["duration"] for w in last["words"])*SAMPLE_RATE))
        extra=max(0,round(rows[-1][3]["target_seconds"]*SAMPLE_RATE)-tail)
        out.writeframes(b"\0\0"*extra);cursor+=extra
    chapters=[]
    for seg in segments:
        cid=seg["id"].split("_")[0]
        if not chapters or chapters[-1]["id"]!=cid:
            chapters.append({"id":cid,"start":seg["start"],"segments":[]})
        chapters[-1]["segments"].append(seg)
    for i,c in enumerate(chapters):
        end=chapters[i+1]["start"] if i+1<len(chapters) else cursor/SAMPLE_RATE
        c["duration"]=end-c["start"]
    result={"schema":2,"status":"generated","scope":identity.get("edition","full"),"identity":identity,
            "script_hash":identity["script_hash"],"settings_hash":identity["settings_hash"],
            "duration_seconds":cursor/SAMPLE_RATE,"frames":cursor,"speech_pcm_frames":speech_frames,
            "inserted_silence_frames":cursor-speech_frames,"trailing_frames":extra,
            "sample_rate":SAMPLE_RATE,"timing_source":"Edge TTS word boundaries plus measured PCM sample counts",
            "chapters":chapters,"segments":segments,"groups":groups,
            "pcm_sha256":pcm_digest(folder/"narration_full.wav")}
    write_json(folder/"timestamps.json",result)
    return result


def pcm_digest(path):
    h=sha256()
    with wave.open(str(path),"rb") as w:
        while data:=w.readframes(65536):h.update(data)
    return h.hexdigest()


def validate_bundle(root,folder,cache_dir=None,*,edition="full"):
    data=json.loads((folder/"timestamps.json").read_text())
    ident=data["identity"]
    if data["scope"]!=edition:
        raise ValueError("Narration edition mismatch")
    plan,config,settings,expected=inputs(root,ident["voice"],ident["provider_version"],edition=edition)
    if ident!=expected or ident["voice"] not in config["allowed_voices"]:
        raise ValueError("Stale paced narration identity")
    rows=group_rows(plan,config)
    cache_dir=cache_dir or edition_paths(root,edition)[1]/".cache"
    if len(rows)!=len(data["groups"]) or data["schema"]!=2:
        raise ValueError("Thought group coverage mismatch")
    digest=sha256();cursor=0;speech=0;previous=None;segmap={}
    for j,((s,g,i,t),entry) in enumerate(zip(rows,data["groups"])):
        key=fingerprint({"schema":1,"provider_version":ident["provider_version"],"text":g["text"],
            "voice":settings["voice"],"pitch":settings["pitch"],"rate":settings["rate"],"volume":settings["volume"],
            "boundary":"WordBoundary","sample_rate":SAMPLE_RATE})
        path=cache_dir/key/"audio.wav"
        saved=json.loads((path.parent/"metadata.json").read_text())
        frames=frame_count(path);validate_words(saved["words"],frames)
        pause,natural=(0,0) if j==0 else gap_frames(previous,saved,rows[j-1][3]["target_seconds"])
        cursor+=pause
        words=[dict(w,start=w["start"]+cursor/SAMPLE_RATE) for w in saved["words"]]
        if (entry["id"]!=f"{s['segment_id']}_g{i:02d}" or entry["segment_id"]!=s["segment_id"] or entry["scene_id"]!=s["scene_id"]
            or entry["text"]!=g["text"] or entry["cache_key"]!=key or saved["key"]!=key or saved["frames"]!=frames
            or entry["pcm_sha256"]!=pcm_digest(path) or entry["frames"]!=frames or entry["start_frame"]!=cursor
            or entry["gap_before_frames"]!=pause or entry["estimated_natural_gap_before_frames"]!=natural
            or entry["editorial"]!=t or entry["words"]!=words):
            raise ValueError(f"Incorrect group timing or cached data: {entry['id']}")
        digest.update(b"\0\0"*pause)
        with wave.open(str(path),"rb") as w:
            while chunk:=w.readframes(65536):digest.update(chunk)
        seg=segmap.setdefault(s["segment_id"],{"id":s["segment_id"],"text":" ".join(x["text"] for x in s["groups"]),
                                                 "start":cursor/SAMPLE_RATE,"duration":0.,"words":[]})
        seg["words"].extend(words)
        cursor+=frames;speech+=frames;seg["duration"]=cursor/SAMPLE_RATE-seg["start"];previous=saved
    tail=max(0,previous["frames"]-round(max(w["start"]+w["duration"] for w in previous["words"])*SAMPLE_RATE))
    extra=max(0,round(rows[-1][3]["target_seconds"]*SAMPLE_RATE)-tail)
    digest.update(b"\0\0"*extra);cursor+=extra
    if (data["segments"]!=list(segmap.values()) or data["segments"]!=[s for c in data["chapters"] for s in c["segments"]]
        or data["frames"]!=cursor or data["speech_pcm_frames"]!=speech or data["inserted_silence_frames"]!=cursor-speech
        or data["trailing_frames"]!=extra or data["duration_seconds"]!=cursor/SAMPLE_RATE
        or frame_count(folder/"narration_full.wav")!=cursor or digest.hexdigest()!=data["pcm_sha256"]
        or pcm_digest(folder/"narration_full.wav")!=data["pcm_sha256"]):
        raise ValueError("Paced narration assembly or timestamp mismatch")
    print(f"Andrew narration PASS: {len(rows)} groups, {cursor/SAMPLE_RATE:.3f}s including {(cursor-speech)/SAMPLE_RATE:.3f}s inserted silence")
    return data


async def generate(root,voice,provider_version,*,force=False,provider=synthesize,edition="full"):
    plan,config,settings,identity=inputs(root,voice,provider_version,edition=edition)
    rows=group_rows(plan,config)
    parent=edition_paths(root,edition)[1];parent.mkdir(parents=True,exist_ok=True)
    cache_dir=parent/".cache"
    with output_lock(parent):
        folder=new_version(parent)
        cached=[]
        for j,(s,g,i,t) in enumerate(rows,1):
            # Reuse the identical preview cache if available; copy to this bundle's own cache.
            import shutil
            key=fingerprint({"schema":1,"provider_version":provider_version,"text":g["text"],
                             "voice":voice,"pitch":settings["pitch"],"rate":settings["rate"],"volume":settings["volume"],
                             "boundary":"WordBoundary","sample_rate":SAMPLE_RATE})
            sources=[root/"audio/pacing_preview/.cache"/key]
            if edition=="compact":
                sources.insert(0,root/"audio/andrew/.cache"/key)
            for source in sources:
                if source.is_dir() and not (cache_dir/key).exists() and not force:
                    shutil.copytree(source,cache_dir/key)
                    break
            key,path,_,saved,hit=await cached_segment(g["text"],settings,cache_dir,provider_version,provider,force)
            cached.append((key,path,saved))
            print(f"{j}/{len(rows)} {s['segment_id']}_g{i:02d}: {'cached' if hit else 'generated'}",flush=True)
        write_assembled(folder,rows,cached,identity,cache_dir)
        validate_bundle(root,folder,cache_dir,edition=edition)
        # Promote a locator only after independent validation.
        write_json(parent/"latest.json",{"folder":folder.name,"identity":identity})
    print(f"New audio: {folder/'narration_full.wav'}")
    return folder


def latest(root,*,edition="full"):
    parent=edition_paths(root,edition)[1]
    name=json.loads((parent/"latest.json").read_text())["folder"]
    path=parent/name
    if path.parent!=parent or not is_version_name(name) or not path.is_dir():
        raise ValueError("Invalid Andrew bundle locator")
    return path


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--voice",help="Exact approved Andrew ShortName if audition report unavailable")
    parser.add_argument("--edition",choices=("full","compact"),default="full")
    parser.add_argument("--force",action="store_true")
    parser.add_argument("--validate",action="store_true")
    parser.add_argument("--acknowledge-source-review",action="store_true",
                        help="Acknowledge dated-claim review and remaining direct-source access limitations")
    args=parser.parse_args();root=project_dir(args.video_id)
    if args.validate:
        data=validate_bundle(root,latest(root,edition=args.edition),edition=args.edition)
        if args.edition=="compact":
            from pipeline.compact_audio_review import review
            review(root,latest(root,edition=args.edition),data)
        return
    if not args.acknowledge_source_review:
        parser.error("Read the dated source review first; pass --acknowledge-source-review to generate")
    voice=resolve_voice(root,read_yaml(ROOT/"config/pacing.yaml"),args.voice)
    folder=asyncio.run(generate(root,voice,version("edge-tts"),force=args.force,edition=args.edition))
    if args.edition=="compact":
        from pipeline.compact_audio_review import review
        review(root,folder,validate_bundle(root,folder,edition="compact"))


if __name__=="__main__":
    main()
