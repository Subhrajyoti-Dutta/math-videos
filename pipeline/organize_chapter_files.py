"""Group chapter-version intermediates without changing rendered media.

Stop all render processes before applying. Default is dry run.
Only known chapter files and scene directories are moved.
"""
import argparse
import json
from pathlib import Path
import re

from pipeline.project import project_dir
from pipeline.preview_paths import chapter_previews
from pipeline.chapter_output_layout import (SCENE_NAMES,scene_folder,timed_narration,
    audio_folder,report_folder,boundary_folder,chapter_report)
from pipeline.rename_preview_versions import atomic_bytes,digest,encode


def destinations(version):
    moves={}
    def add(src,dst):
        if not src.exists():
            return
        if src.is_symlink() or dst.exists() or dst.is_symlink():
            raise ValueError(f"Unsafe move or destination collision: {src} -> {dst}")
        moves[src.relative_to(version)]=dst.relative_to(version)
    for name in SCENE_NAMES:
        add(version/name,scene_folder(version,name))
        for filename in (f"{name.upper()}_Timed_Narration.wav",f"{name}_revised.wav"):
            add(version/filename,timed_narration(version,name))
    for src in version.glob("boundary_*"):
        match=re.fullmatch(r"boundary_([a-z0-9]+)_([a-z0-9]+)",src.name)
        if match and all(n in SCENE_NAMES for n in match.groups()):
            add(src,boundary_folder(version,*match.groups()))
    for old,new in (("Narration.wav","Narration.wav"),("voice.wav","Narration.wav"),
                    ("Narration_and_Music.wav","Narration_and_Music.wav"),("mix.wav","Narration_and_Music.wav")):
        add(version/old,audio_folder(version)/new)
    for old,new in (("report.json","Chapter_Report.json"),("render_results.json","Render_Results.json"),
                    ("documentary_plan.json","Timing_Plan.json"),("concat.txt","Clip_Sequence.txt")):
        add(version/old,report_folder(version)/new)
    if len(set(moves.values()))!=len(moves):
        raise ValueError(f"Duplicate destination in {version}")
    for dst in moves.values():
        for parent in (version/dst).parents:
            if parent==version:
                break
            if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
                raise ValueError(f"Unsafe destination parent: {parent}")
    return moves


def relocated(rel,moves):
    for old,new in moves.items():
        if rel==old or rel.is_relative_to(old):
            return new/rel.relative_to(old)
    return rel


def remap_value(value,version,moves):
    """Preserve scene keys and IDs; only replace actual file/path references."""
    if isinstance(value,list):
        return [remap_value(v,version,moves) for v in value]
    if isinstance(value,dict):
        return {k:remap_value(v,version,moves) for k,v in value.items()}
    if not isinstance(value,str):
        return value
    for old,new in sorted(moves.items(),key=lambda pair:len(str(pair[0])),reverse=True):
        src=str(version/old)
        # Match complete path components, including quoted concat-list paths.
        value=re.sub(re.escape(src)+r"(?=$|/|['\"]|\s)",lambda _:str(version/new),value)
        if old.suffix and value==str(old):
            return str(new)
        if value.startswith(str(old)+"/"):
            return str(new)+value[len(str(old)):]
    return value


def metadata_edits(version,moves):
    edits={}
    known={"report.json","render_results.json","documentary_plan.json","timing_report.json",
           "layout_report.json","boundary_metrics.json","entry_anchor.json","exit_anchor.json",
           "concat.txt","Chapter_Report.json","Render_Results.json","Timing_Plan.json","Clip_Sequence.txt"}
    for path in version.rglob("*"):
        if not path.is_file() or path.is_symlink() or path.name not in known:
            continue
        rel=path.relative_to(version)
        if any(part.startswith(".") for part in rel.parts):
            continue
        before=path.read_bytes()
        if path.suffix==".json":
            value=json.loads(before)
            updated=remap_value(value,version,moves)
            if value==updated:
                continue
            after=encode(updated)
        else:
            after=remap_value(before.decode(),version,moves).encode()
        if before!=after:
            edits[relocated(rel,moves)]=(before,after)
    return edits


def organize_version(version,*,apply=False):
    version=Path(version).resolve()
    moves=destinations(version)
    if not moves:
        return 0
    edits=metadata_edits(version,moves)
    pointer_path=version.parent/"latest.json"
    pointer_before=pointer_path.read_bytes() if pointer_path.is_file() else None
    pointer=json.loads(pointer_before) if pointer_before is not None else None
    current=pointer is not None and pointer.get("folder")==version.name
    if current:
        old_report=chapter_report(version)
        if digest(old_report.read_bytes())!=pointer["report_sha256"]:
            raise ValueError(f"Existing report checksum mismatch: {old_report}")
        rel=relocated(old_report.relative_to(version),moves)
        pointer["report_file"]=str(rel)
        pointer["report_sha256"]=digest(edits[rel][1] if rel in edits else old_report.read_bytes())
    print(version)
    for src,dst in moves.items():
        print(f"  {src} -> {dst}")
    if not apply:
        return len(moves)
    undo=[]
    try:
        for src,dst in moves.items():
            source,target=version/src,version/dst
            target.parent.mkdir(parents=True,exist_ok=True)
            source.rename(target)
            undo.append(lambda s=source,t=target:t.rename(s))
        for rel,(before,after) in edits.items():
            path=version/rel
            atomic_bytes(path,after)
            undo.append(lambda p=path,b=before:atomic_bytes(p,b))
        if current:
            atomic_bytes(pointer_path,encode(pointer))
    except BaseException:
        for action in reversed(undo):
            action()
        if current:
            atomic_bytes(pointer_path,pointer_before)
        raise
    return len(moves)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--apply",action="store_true")
    args=parser.parse_args()
    root=project_dir(args.video_id)
    count=0
    for chapter in range(1,100):
        parent=chapter_previews(root,chapter)
        if not parent.is_dir():
            continue
        for version in sorted(parent.iterdir()):
            if (version.is_dir() and not version.is_symlink() and
                    re.fullmatch(r"V[1-9]\d*",version.name)):
                count+=organize_version(version,apply=args.apply)
    print(f"{count} file/folder moves {'completed' if args.apply else 'planned; use --apply to move'}")
    print("Chapter videos and version numbers retained; no rendering, synthesis or deletion.")


if __name__=="__main__":
    main()
