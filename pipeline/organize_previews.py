"""Organize existing generated previews without deleting any files.

Run with no render processes active. Dry run by default.
Only recognized output folders are moved, never tracked project inputs.
"""
import argparse
import json
from pathlib import Path
import re

from pipeline.project import project_dir
from pipeline.chapter_output_layout import chapter_report
from pipeline.rename_preview_versions import metadata_edits,atomic_bytes,digest,encode


def destinations(root):
    root=Path(root).resolve()
    previews=root/"previews"
    rows=[]
    for source in sorted(previews.iterdir()) if previews.is_dir() else []:
        if not source.is_dir() or source.is_symlink():
            continue
        name=source.name
        match=re.fullmatch(r"documentary_ch(\d{2})",name)
        if match:
            dest=previews/f"Chapter_{match.group(1)}"
        elif name in ("compact_prototypes","documentary_prototypes"):
            dest=root/"archive"/"Experimental_Previews"/(name.replace("_prototypes","").title()+"_Prototypes")
        elif name=="s00" or re.fullmatch(r"qa\d+",name):
            dest=root/"qa"/"generated"/"Scene_Previews"/name
        else:
            continue
        if dest.exists() or dest.is_symlink():
            raise ValueError(f"Destination already exists; no files moved: {dest}")
        rows.append((source,dest))
    # Migrate already-organized historical previews and full-quality diagnostics.
    for name in ("Compact_Prototypes","Documentary_Prototypes"):
        source=previews/"Archive"/name
        if source.is_dir() and not source.is_symlink():
            rows.append((source,root/"archive"/"Experimental_Previews"/name))
    renders=root/"renders"
    for source in sorted(renders.iterdir()) if renders.is_dir() else []:
        if source.is_dir() and not source.is_symlink() and (source.name=="s00" or re.fullmatch(r"qa\d+",source.name)):
            rows.append((source,root/"qa"/"generated"/"Scene_Renders"/source.name))
    if len({new for _,new in rows})!=len(rows):
        raise ValueError("Multiple source folders for one destination; reconcile manually.")
    for old,new in rows:
        if new.exists() or new.is_symlink():
            raise ValueError(f"Destination already exists; no files moved: {new}")
        for parent in new.parents:
            if parent==root:
                break
            if parent.is_symlink():
                raise ValueError(f"Unsafe destination parent: {parent}")
    return rows


def prepare(root):
    rows=[]
    for old,new in destinations(root):
        edits=metadata_edits(old,new,{})
        pointer=old/"latest.json"
        if pointer.is_file():
            before=pointer.read_bytes()
            data=json.loads(before)
            if "report_sha256" in data:
                name=data.get("folder")
                if not isinstance(name,str) or Path(name).name!=name or name in (".",".."):
                    raise ValueError(f"Unsafe pointer: {pointer}")
                rel=chapter_report(old/name).relative_to(old)
                existing=(old/rel).read_bytes()
                if digest(existing)!=data["report_sha256"]:
                    raise ValueError(f"Report checksum mismatch: {old/rel}")
                if rel in edits:
                    data["report_sha256"]=digest(edits[rel][1])
                    edits[Path("latest.json")]=(before,encode(data))
        rows.append((old,new,edits))
    return rows


def incomplete_versions(parent):
    """No completion report means the run is incomplete, not safe to delete."""
    if not parent.is_dir() or parent.is_symlink():
        return []
    pointer=parent/"latest.json"
    latest=json.loads(pointer.read_text()).get("folder") if pointer.is_file() else None
    result=[]
    for path in sorted(parent.iterdir()):
        if (not path.is_dir() or path.is_symlink() or
                not re.fullmatch(r"V[1-9]\d*",path.name) or path.name==latest or
                chapter_report(path).is_file()):
            continue
        dest=parent/"Incomplete_Runs"/path.name
        if dest.exists() or dest.is_symlink():
            raise ValueError(f"Incomplete run archive collision: {dest}")
        result.append((path,dest))
    return result


def category_paths(root):
    """Active chapters and historical prototypes; exclude custom directories."""
    parent=root/"previews"
    active=[p for p in (parent.iterdir() if parent.is_dir() else []) if p.is_dir() and not p.is_symlink()
            and re.fullmatch(r"(?:Chapter_|documentary_ch)\d{2}",p.name)]
    prototypes=[parent/"compact_prototypes",parent/"documentary_prototypes",
                parent/"Archive/Compact_Prototypes",parent/"Archive/Documentary_Prototypes",
                root/"archive/Experimental_Previews/Compact_Prototypes",
                root/"archive/Experimental_Previews/Documentary_Prototypes"]
    return sorted(set(active+prototypes))


def organize(root,*,apply=False):
    root=Path(root).resolve()
    rows=prepare(root)
    for old,new,edits in rows:
        print(f"{old.relative_to(root)} -> {new.relative_to(root)} ({len(edits)} metadata updates)")
    # Check incomplete-run archive collisions before any category is moved.
    mapping={old:new for old,new,_ in rows}
    incomplete=[]
    for parent in category_paths(root):
        for old,new in incomplete_versions(parent):
            moved_parent=mapping.get(parent,parent)
            source=moved_parent/old.name
            target=moved_parent/"Incomplete_Runs"/old.name
            incomplete.append((source,target))
            print(f"{source.relative_to(root)} -> {target.relative_to(root)} (no completion report)")
    if not apply:
        return len(rows)+len(incomplete)
    undo=[]
    try:
        for old,new,edits in rows:
            new.parent.mkdir(parents=True,exist_ok=True)
            old.rename(new)
            undo.append(lambda o=old,n=new:n.rename(o))
            for rel,(before,after) in edits.items():
                atomic_bytes(new/rel,after)
                undo.append(lambda p=new/rel,b=before:atomic_bytes(p,b))
        for old,new in incomplete:
            edits=metadata_edits(old,new,{})
            new.parent.mkdir(parents=True,exist_ok=True)
            old.rename(new)
            undo.append(lambda o=old,n=new:n.rename(o))
            for rel,(before,after) in edits.items():
                atomic_bytes(new/rel,after)
                undo.append(lambda p=new/rel,b=before:atomic_bytes(p,b))
    except BaseException:
        for action in reversed(undo):
            action()
        raise
    # Remove the old archive container only if genuinely empty.
    old_archive=root/"previews"/"Archive"
    if old_archive.is_dir() and not old_archive.is_symlink() and not any(old_archive.iterdir()):
        old_archive.rmdir()
    return len(rows)+len(incomplete)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--apply",action="store_true")
    args=parser.parse_args()
    root=project_dir(args.video_id)
    count=organize(root,apply=args.apply)
    print(f"{count} folder moves {'completed' if args.apply else 'planned; use --apply to move'}")
    print("All version folders and media retained. Tracked inputs, audio and unknown directories untouched.")


if __name__=="__main__":
    main()
