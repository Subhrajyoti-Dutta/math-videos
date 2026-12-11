"""Prepare documentary chapter narration, preserving approved audition audio byte for byte."""
import argparse
import asyncio
from importlib.metadata import version
import json
from pathlib import Path
from pipeline.output_versions import new_version, is_version_name
import shutil
import sys
from tqdm import tqdm

from pipeline.project import project_dir
from pipeline.preview_documentary import approved_audition
from pipeline.audition_documentary import groups_for,file_hash,PAUSE_POLICY
from pipeline.documentary_chapter_two import chapter_config
from pipeline.generate_narration import load_settings
from pipeline.render import output_lock
from pipeline.render_progress import interactive
from shared.narration.cache import SAMPLE_RATE,cached_segment,frame_count,fingerprint,write_json
from shared.narration.edge_provider import synthesize
from shared.narration.pacing import build_version


async def generate(root,*,provider=synthesize,chapter=1):
    SCENES,_,CHAPTER_CONCEPT_ENDINGS,reuse=chapter_config(chapter)
    audition,identity,beats,samples=approved_audition(root,allow_unsampled_revision=True)
    provider_version=version("edge-tts")
    if provider_version!=identity["provider_version"]:
        raise ValueError("Edge TTS version differs from the approved audition; retain the approved provider version")
    settings=dict(load_settings(),**{k:identity[k] for k in ("voice","rate","pitch","volume")})
    parent=root/"audio"/f"documentary_ch{chapter:02d}"
    parent.mkdir(parents=True,exist_ok=True)
    # Compute the exact segment total from the same groups used for synthesis.
    # Whole approved WAV copies are tracked separately, never counted as TTS.
    plans={name:groups_for([beats[i] for i in spec["beats"]],concept_endings=CHAPTER_CONCEPT_ENDINGS)
           for name,spec in SCENES.items() if name not in reuse}
    total=sum(len(groups) for groups,_ in plans.values())
    records={}
    hits=generated=approved=0
    tty=interactive()
    with output_lock(parent):
        folder=new_version(parent)
        with tqdm(total=total,desc=f"Ch{chapter:02d} narration",unit="segment",
                  file=sys.stdout,disable=not tty,leave=True,dynamic_ncols=True,
                  mininterval=.1,miniters=1,
                  bar_format="{desc}: {percentage:3.0f}%|{bar:24}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]{postfix}") as progress:
            def status(message):
                progress.set_postfix_str(
                    f"{message} | cached {hits} | generated {generated} | approved WAVs {approved}")
            def log(message):
                if not tty:
                    print(message,flush=True)
            log(f"Chapter {chapter}: processing {total} narration segments; {len(reuse)} approved WAV copies")
            for name,spec in SCENES.items():
                if name in reuse:
                    status(f"{name}: copying approved WAV")
                    sample=samples[reuse[name]]
                    source=audition/sample["planned_file"]
                    dest=folder/f"{name.upper()}_Narration.wav"
                    shutil.copyfile(source,dest)
                    if file_hash(dest)!=sample["planned_sha256"]:
                        raise ValueError("Approved audition copy mismatch")
                    records[name]={"beats":list(spec["beats"]),"planned":sample["planned"],
                                   "file":dest.name,"sha256":file_hash(dest),"reused":True}
                    approved+=1
                    status(f"{name}: approved WAV copied")
                    log(f"{name}: approved audition audio reused byte for byte")
                    continue
                groups,targets=plans[name]
                cached=[]
                for j,g in enumerate(groups,1):
                    # Display the pending segment before awaiting Edge TTS or
                    # cache validation. Advance only after successful completion.
                    status(f"{name} {j}/{len(groups)}: processing")
                    _,path,_,meta,hit=await cached_segment(g["text"],settings,parent/".cache",provider_version,provider)
                    cached.append((path,meta))
                    hits+=int(hit)
                    generated+=int(not hit)
                    progress.set_postfix_str(
                        f"{name} {j}/{len(groups)}: {'cached' if hit else 'generated'} | cached {hits} | generated {generated} | approved WAVs {approved}",
                        refresh=False)
                    progress.update(1)
                    log(f"{name} {j}/{len(groups)}: {'cached' if hit else 'generated'}")
                status(f"{name}: assembling WAV")
                dest=folder/f"{name.upper()}_Narration.wav"
                result=build_version(groups,cached,targets,dest)
                for entry,g,target in zip(result["groups"],groups,targets):
                    entry.update(beat_id=g["beat_id"],pause_kind=g["pause_kind"],
                                 target_gap_after_seconds=target,planned_gap_after_seconds=target)
                records[name]={"beats":list(spec["beats"]),"planned":result,
                               "file":dest.name,"sha256":file_hash(dest),"reused":False}
                log(f"{name}: {result['duration_seconds']:.3f}s audio")
            status("segments ready; validating WAVs")
            log("Narration segments ready; validating WAVs")
            report={"edition":"documentary","chapter":f"ch{chapter:02d}","status":"chapter_candidate",
                    "audition_identity":identity,"audition_folder":audition.name,
                    "pause_policy":PAUSE_POLICY,"chapter_concept_hash":fingerprint(CHAPTER_CONCEPT_ENDINGS),
                    "samples":records}
            write_json(folder/"report.json",report)
            validate_bundle(root,folder,chapter=chapter)
            write_json(parent/"latest.json",{"folder":folder.name,"report_sha256":file_hash(folder/"report.json")})
            (folder/"Narration_Playlist.m3u").write_text("#EXTM3U\n"+"\n".join(r["file"] for r in records.values())+"\n",encoding="utf-8")
            status("validated")
    print(f"Narration segments: {total} | cached {hits} | generated {generated} | approved WAVs {approved}",flush=True)
    print(f"Chapter {chapter} narration: {folder}",flush=True)
    print(f"Additional measured narration: {sum(r['planned']['frames'] for k,r in records.items() if k not in reuse)/SAMPLE_RATE:.3f}s",flush=True)
    return folder


def validate_bundle(root,folder,*,chapter=1):
    SCENES,_,CHAPTER_CONCEPT_ENDINGS,reuse=chapter_config(chapter)
    _,identity,beats,samples=approved_audition(root,allow_unsampled_revision=True)
    report=json.loads((folder/"report.json").read_text())
    if (report["edition"]!="documentary" or report["chapter"]!=f"ch{chapter:02d}" or
        report["audition_identity"]!=identity or report["pause_policy"]!=PAUSE_POLICY or
        report["chapter_concept_hash"]!=fingerprint(CHAPTER_CONCEPT_ENDINGS) or
        list(report["samples"])!=list(SCENES)):
        raise ValueError("Stale chapter narration")
    for name,r in report["samples"].items():
        dest=folder/r["file"]
        if dest.parent!=folder or file_hash(dest)!=r["sha256"] or frame_count(dest)!=r["planned"]["frames"]:
            raise ValueError(f"Chapter PCM checksum or length mismatch: {name}")
        spec=SCENES[name]
        if tuple(r["beats"])!=spec["beats"]:
            raise ValueError("Beat mismatch")
        if name in reuse:
            sample=samples[reuse[name]]
            if r["sha256"]!=sample["planned_sha256"] or r["planned"]!=sample["planned"]:
                raise ValueError("Approved audition changed")
            continue
        expected,targets=groups_for([beats[i] for i in spec["beats"]],concept_endings=CHAPTER_CONCEPT_ENDINGS)
        actual=r["planned"]["groups"]
        if len(actual)!=len(expected) or any(
            g["text"]!=e["text"] or g["beat_id"]!=e["beat_id"] or
            g["pause_kind"]!=e["pause_kind"] or g["target_gap_after_seconds"]!=t
            for g,e,t in zip(actual,expected,targets)):
            raise ValueError(f"Stale chapter groups: {name}")
    return report,beats


def latest(root,*,chapter=1):
    parent=root/"audio"/f"documentary_ch{chapter:02d}"
    locator=json.loads((parent/"latest.json").read_text())
    folder=parent/locator["folder"]
    if folder.parent!=parent or not is_version_name(folder.name) or file_hash(folder/"report.json")!=locator["report_sha256"]:
        raise ValueError("Invalid chapter audio locator")
    return folder


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--chapter",type=int,choices=(1,2,3,4),default=1)
    args=parser.parse_args()
    asyncio.run(generate(project_dir(args.video_id),chapter=args.chapter))


if __name__=="__main__":
    main()
