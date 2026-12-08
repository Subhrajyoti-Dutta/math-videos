"""Migrate historical preview folders without rerendering or changing media bytes.

Run dry-run first. Do not run while a preview or renderer is active.
Audio bundles, caches and QA archives retain their existing paths because
historical reports can contain provenance references to those paths.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

from pipeline.project import project_dir
from pipeline.output_versions import is_version_name
from pipeline.chapter_output_layout import chapter_report

MEDIA_NAMES={
    "01_voice_only.mp4":"Narration_Only.mp4",
    "02_with_music.mp4":"Narration_and_Music.mp4",
    "connected_silent.mp4":"Animation_Only.mp4",
    "voice.wav":"Narration.wav",
    "mix.wav":"Narration_and_Music.wav",
    "review.m3u":"Preview_Playlist.m3u",
}


def filename(name):
    if name in MEDIA_NAMES:
        return MEDIA_NAMES[name]
    match=re.fullmatch(r"([a-z][a-z0-9]*)_revised\.wav",name)
    return f"{match.group(1).upper()}_Timed_Narration.wav" if match else name


def timestamp(folder):
    """Birth time when available, otherwise file/directory modification time."""
    try:
        raw=subprocess.check_output(["stat","-c","%W",str(folder)],text=True).strip()
        if int(raw)>0:
            return int(raw)*1_000_000_000,"creation time"
    except (OSError,ValueError,subprocess.CalledProcessError):
        pass
    report=folder/"report.json"
    return (report if report.is_file() else folder).stat().st_mtime_ns,"modification time"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(data):
    return (json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode()


def plan(parent):
    """Plan all moves and metadata edits, rejecting collisions before writing."""
    parent=Path(parent).resolve()
    if not parent.is_dir():
        return []
    legacy=[p for p in parent.iterdir() if p.is_dir() and not p.is_symlink()
            and p.name.startswith("review-") and is_version_name(p.name)]
    if not legacy:
        return []
    times={p:timestamp(p) for p in legacy}
    legacy.sort(key=lambda p:(times[p][0],p.name))
    occupied={p.name for p in parent.iterdir()}
    pointer_path=parent/"latest.json"
    pointer=json.loads(pointer_path.read_text()) if pointer_path.is_file() else None
    if pointer is not None:
        selected=pointer.get("folder")
        if not is_version_name(selected):
            raise ValueError(f"Unsafe latest pointer: {pointer_path}")
        report=chapter_report(parent/selected)
        if "report_sha256" in pointer and digest(report.read_bytes())!=pointer["report_sha256"]:
            raise ValueError(f"Existing report checksum mismatch: {report}")
    rows=[]
    number=1
    for old in legacy:
        while f"V{number}" in occupied:
            number+=1
        new=parent/f"V{number}"
        occupied.add(new.name)
        number+=1
        files={}
        for p in old.rglob("*"):
            if not p.is_file() or p.is_symlink():
                continue
            rel=p.relative_to(old)
            dest=rel.with_name(filename(rel.name))
            if dest!=rel:
                if (old/dest).exists() or (old/dest).is_symlink() or dest in files.values():
                    raise ValueError(f"Media name collision: {old/dest}")
                files[rel]=dest
        rows.append((old,new,files,times[old][1]))
    return rows


def remap_text(value,old,new,files):
    """Rewrite exact filenames, relative paths and paths into this preview."""
    for src,dst in sorted(files.items(),key=lambda x:len(str(x[0])),reverse=True):
        if value==str(src) or value==src.name:
            return str(dst) if value==str(src) else dst.name
        absolute=str(old/src)
        if absolute in value:
            value=value.replace(absolute,str(new/dst))
    value=value.replace(str(old)+"/",str(new)+"/")
    if value==str(old):
        value=str(new)
    # Relative playlist and report paths; match a complete trailing filename.
    for src,dst in files.items():
        if value.endswith("/"+str(src)):
            value=value[:-len(str(src))]+str(dst)
        elif value.endswith("/"+src.name):
            value=value[:-len(src.name)]+dst.name
    return value


def remap_json(value,old,new,files):
    if isinstance(value,str):
        return remap_text(value,old,new,files)
    if isinstance(value,list):
        return [remap_json(v,old,new,files) for v in value]
    if isinstance(value,dict):
        result={}
        for key,v in value.items():
            name=remap_text(key,old,new,files)
            if name in result:
                raise ValueError(f"Metadata key collision: {name}")
            result[name]=remap_json(v,old,new,files)
        return result
    return value


def metadata_edits(old,new,files):
    edits={}
    for path in old.rglob("*"):
        if not path.is_file() or path.is_symlink():
            continue
        rel=path.relative_to(old)
        if any(part.startswith(".") for part in rel.parts):
            continue
        # Only known application metadata, not media, logs or Manim internals.
        if path.name not in {"report.json","render_results.json","documentary_plan.json",
                              "timing_report.json","layout_report.json","boundary_metrics.json",
                              "concat.txt","review.m3u","playlist.m3u","Chapter_Report.json",
                              "Timing_Plan.json","Render_Results.json","Clip_Sequence.txt"}:
            continue
        before=path.read_bytes()
        if path.suffix==".json":
            value=json.loads(before)
            updated=remap_json(value,old,new,files)
            if updated==value:
                continue
            after=encode(updated)
        else:
            text=before.decode("utf-8")
            after=("".join(remap_text(line.rstrip("\r\n"),old,new,files)+
                           line[len(line.rstrip("\r\n")):] for line in text.splitlines(keepends=True))).encode()
        if before!=after:
            edits[files.get(rel,rel)]=(before,after)
    return edits


def atomic_bytes(path,data):
    import os
    import tempfile
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as temp:
        tmp=Path(temp.name)
        try:
            temp.write(data)
            temp.flush()
            os.fsync(temp.fileno())
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def migrate(parent,*,apply=False):
    parent=Path(parent).resolve()
    rows=plan(parent)
    prepared=[(old,new,files,metadata_edits(old,new,files),basis)
              for old,new,files,basis in rows]
    if not prepared:
        return 0
    print(parent)
    for old,new,files,edits,basis in prepared:
        print(f"  {old.name} -> {new.name} ({basis}; {len(files)} media/playlist renames)")
        for src,dst in files.items():
            if src.parent==Path("."):
                print(f"    {src} -> {dst}")
    if not apply:
        return len(prepared)
    pointer_path=parent/"latest.json"
    pointer_bytes=pointer_path.read_bytes() if pointer_path.is_file() else None
    pointer=json.loads(pointer_bytes) if pointer_bytes is not None else None
    undo=[]
    try:
        for old,new,files,edits,basis in prepared:
            old.rename(new)
            undo.append(lambda o=old,n=new:n.rename(o))
            for src,dst in files.items():
                (new/src).rename(new/dst)
                undo.append(lambda s=new/src,d=new/dst:d.rename(s))
            for rel,(before,after) in edits.items():
                atomic_bytes(new/rel,after)
                undo.append(lambda p=new/rel,b=before:atomic_bytes(p,b))
            if pointer is not None and pointer.get("folder")==old.name:
                pointer["folder"]=new.name
                if "report_sha256" in pointer:
                    pointer["report_sha256"]=digest(chapter_report(new).read_bytes())
        if pointer is not None:
            atomic_bytes(pointer_path,encode(pointer))
    except BaseException:
        for action in reversed(undo):
            action()
        if pointer_bytes is not None:
            atomic_bytes(pointer_path,pointer_bytes)
        raise
    return len(prepared)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--apply",action="store_true",help="Perform the displayed renames; default is dry run")
    args=parser.parse_args()
    root=project_dir(args.video_id)
    from pipeline.preview_paths import chapter_previews,prototype_previews
    parents=sorted({chapter_previews(root,n) for n in range(1,100)} |
                   {prototype_previews(root,e) for e in ("compact","documentary")})
    count=sum(migrate(p,apply=args.apply) for p in parents)
    print(f"{count} historical preview folders {'migrated' if args.apply else 'planned; use --apply to rename'}")
    print("Version order uses filesystem timestamps, not inferred approval order. Audio and QA history unchanged.")


if __name__=="__main__":
    main()
