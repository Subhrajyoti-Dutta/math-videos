"""Prepare Chapter 1 only, preserving the approved opening WAV byte for byte."""
import argparse
import asyncio
from importlib.metadata import version
import json
from pathlib import Path
import shutil
import tempfile

from pipeline.project import project_dir
from pipeline.preview_documentary import approved_audition
from pipeline.audition_documentary import groups_for,file_hash,PAUSE_POLICY
from pipeline.documentary_chapter import SCENES,CHAPTER_CONCEPT_ENDINGS
from pipeline.generate_narration import load_settings
from pipeline.render import output_lock
from shared.narration.cache import SAMPLE_RATE,cached_segment,frame_count,fingerprint,write_json
from shared.narration.edge_provider import synthesize
from shared.narration.pacing import build_version


async def generate(root,*,provider=synthesize):
    audition,identity,beats,samples=approved_audition(root)
    provider_version=version("edge-tts")
    if provider_version!=identity["provider_version"]:
        raise ValueError("Edge TTS version differs from the approved audition; retain the approved provider version")
    settings=dict(load_settings(),**{k:identity[k] for k in ("voice","rate","pitch","volume")})
    parent=root/"audio/documentary_ch01"
    parent.mkdir(parents=True,exist_ok=True)
    records={}
    with output_lock(parent):
        folder=Path(tempfile.mkdtemp(prefix="review-",dir=parent))
        # Existing approved planned PCM, including its original silence.
        opening=samples["01_opening"]
        source=audition/opening["planned_file"]
        dest=folder/"opening.wav"
        shutil.copyfile(source,dest)
        if file_hash(dest)!=opening["planned_sha256"]:
            raise ValueError("Opening copy mismatch")
        records["opening"]={"beats":["d01"],"planned":opening["planned"],
                            "file":dest.name,"sha256":file_hash(dest),"reused":True}
        print("d01: approved opening audio reused byte for byte",flush=True)
        for name,spec in list(SCENES.items())[1:]:
            groups,targets=groups_for([beats[i] for i in spec["beats"]],concept_endings=CHAPTER_CONCEPT_ENDINGS)
            cached=[]
            for j,g in enumerate(groups,1):
                _,path,_,meta,hit=await cached_segment(g["text"],settings,parent/".cache",provider_version,provider)
                cached.append((path,meta))
                print(f"{name} {j}/{len(groups)}: {'cached' if hit else 'generated'}",flush=True)
            dest=folder/f"{name}.wav"
            result=build_version(groups,cached,targets,dest)
            for entry,g,target in zip(result["groups"],groups,targets):
                entry.update(beat_id=g["beat_id"],pause_kind=g["pause_kind"],
                             target_gap_after_seconds=target,planned_gap_after_seconds=target)
            records[name]={"beats":list(spec["beats"]),"planned":result,
                           "file":dest.name,"sha256":file_hash(dest),"reused":False}
            print(f"{name}: {result['duration_seconds']:.3f}s",flush=True)
        report={"edition":"documentary","chapter":"ch01","status":"chapter_candidate",
                "audition_identity":identity,"audition_folder":audition.name,
                "pause_policy":PAUSE_POLICY,"chapter_concept_hash":fingerprint(CHAPTER_CONCEPT_ENDINGS),
                "samples":records}
        write_json(folder/"report.json",report)
        validate_bundle(root,folder)
        write_json(parent/"latest.json",{"folder":folder.name,"report_sha256":file_hash(folder/"report.json")})
        (folder/"review.m3u").write_text("#EXTM3U\n"+"\n".join(r["file"] for r in records.values())+"\n",encoding="utf-8")
    print(f"Chapter 1 narration: {folder}",flush=True)
    print(f"Additional measured narration: {sum(r['planned']['frames'] for k,r in records.items() if k!='opening')/SAMPLE_RATE:.3f}s",flush=True)
    return folder


def validate_bundle(root,folder):
    _,identity,beats,samples=approved_audition(root)
    report=json.loads((folder/"report.json").read_text())
    if (report["edition"]!="documentary" or report["chapter"]!="ch01" or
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
        if name=="opening":
            if r["sha256"]!=samples["01_opening"]["planned_sha256"] or r["planned"]!=samples["01_opening"]["planned"]:
                raise ValueError("Approved opening changed")
            continue
        expected,targets=groups_for([beats[i] for i in spec["beats"]],concept_endings=CHAPTER_CONCEPT_ENDINGS)
        actual=r["planned"]["groups"]
        if len(actual)!=len(expected) or any(
            g["text"]!=e["text"] or g["beat_id"]!=e["beat_id"] or
            g["pause_kind"]!=e["pause_kind"] or g["target_gap_after_seconds"]!=t
            for g,e,t in zip(actual,expected,targets)):
            raise ValueError(f"Stale chapter groups: {name}")
    return report,beats


def latest(root):
    parent=root/"audio/documentary_ch01"
    locator=json.loads((parent/"latest.json").read_text())
    folder=parent/locator["folder"]
    if folder.parent!=parent or not folder.name.startswith("review-") or file_hash(folder/"report.json")!=locator["report_sha256"]:
        raise ValueError("Invalid chapter audio locator")
    return folder


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    args=parser.parse_args()
    asyncio.run(generate(project_dir(args.video_id)))


if __name__=="__main__":
    main()
