"""Retain the two latest completed generated render versions per output family.

Only numbered, recognized generated runs are eligible. Never touch source
inputs, audio bundles, caches, unknown directories or symlink targets.
Call pruning under the same family lock used for the entire render.
"""
import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil

from pipeline.chapter_output_layout import chapter_report

KEEP=2
POINTER_KINDS={"chapter","compact","documentary","outro"}
MARKERS={
    "chapter":("Production_Files","timing_plan.json","render_results.json","report.json",
               "Animation_Only.mp4","Narration_Only.mp4"),
    "compact":("compact_plan.json","report.json"),
    "documentary":("documentary_plan.json","render_results.json","report.json"),
    "outro":("report.json","Narration.wav","Narration_Only.mp4","render.log"),
    "preflight":("synthetic_plan.json","render_results.json","report.json"),
    "batch":("report.json",),
}


@contextmanager
def family_lock(parent,prefix=""):
    """Serialize revisions/cleanup of one family, not its scene workers."""
    parent=Path(parent)
    if parent.resolve()!=parent.absolute():
        raise ValueError(f"Unsafe render family: {parent}")
    if not re.fullmatch(r"[A-Za-z0-9_-]*",prefix):
        raise ValueError("Invalid render family prefix")
    parent.mkdir(parents=True,exist_ok=True)
    lock_path=parent/f".retention-{prefix or 'versions'}.lock"
    if lock_path.is_symlink():
        raise ValueError(f"Unsafe retention lock: {lock_path}")
    with lock_path.open("a") as lock:
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError(f"Render or cleanup already active for {parent} ({prefix or 'versions'})") from exc
        try:
            yield
        finally:
            fcntl.flock(lock,fcntl.LOCK_UN)


def report_for(folder,kind):
    return chapter_report(folder) if kind=="chapter" else folder/"report.json"


def completed(folder,kind):
    try:
        path=report_for(folder,kind)
        if path.is_symlink() or not path.resolve().is_relative_to(folder.resolve()):
            return False
        report=json.loads(path.read_text())
        if kind=="chapter":
            name=report.get("review_video")
            return (report.get("status")=="rendered_candidate"
                    and bool(report.get("scenes")) and all(r.get("ok") is True for r in report["scenes"])
                    and isinstance(name,str) and Path(name).name==name
                    and not (folder/name).is_symlink() and (folder/name).is_file())
        if kind=="batch":
            return report.get("passed") is True
        return report.get("status")=={
            "preflight":"synthetic_preflight_pass","compact":"rendered_candidate",
            "documentary":"prototype_review","outro":"preview_candidate"}[kind]
    except (OSError,ValueError,TypeError,AttributeError,KeyError):
        return False


def prune_versions(parent,kind,*,prefix="",apply=True):
    """Keep the newest published/validated version and one completed fallback.

    Newer failed/unpublished attempts remain available for recovery until a
    later successful render supersedes them. Unknown/legacy folders stay put.
    Cleanup failures warn rather than invalidating a successful render.
    Caller holds family_lock.
    """
    parent=Path(parent)
    if kind not in MARKERS or parent.resolve()!=parent.absolute():
        raise ValueError("Unknown or unsafe render family")
    pattern=re.compile(re.escape(prefix)+r"V([1-9]\d*)")
    try:
        numbered=[]
        archive=parent/"Incomplete_Runs"
        for base in (parent,archive):
            if not base.is_dir() or base.is_symlink():
                continue
            for path in base.iterdir():
                match=pattern.fullmatch(path.name)
                if match and path.is_dir() and not path.is_symlink():
                    numbered.append((int(match.group(1)),path))
        done=sorted((n,p) for n,p in numbered if p.parent==parent and completed(p,kind))
        if not done:
            return []
        if kind in POINTER_KINDS:
            pointer=parent/"latest.json"
            if pointer.is_symlink():
                raise ValueError("Unsafe latest pointer")
            data=json.loads(pointer.read_text())
            match=pattern.fullmatch(data["folder"])
            if not match:
                raise ValueError("Latest is not a numbered version; migrate or recover it first")
            latest=int(match.group(1))
            current=parent/data["folder"]
            if (latest,current) not in done:
                raise ValueError("Latest version has no valid completion report")
            report=report_for(current,kind)
            if hashlib.sha256(report.read_bytes()).hexdigest()!=data["report_sha256"]:
                raise ValueError("Latest report checksum mismatch")
        else:
            latest=done[-1][0]
        keep={p for n,p in [item for item in done if item[0]<=latest][-KEEP:]}
        removed=[]
        for n,path in sorted(numbered):
            if n>=latest or path in keep:
                continue
            # Empty reservations and recognized output directories only.
            if not any((path/m).exists() for m in MARKERS[kind]) and any(path.iterdir()):
                continue
            if apply:
                try:
                    shutil.rmtree(path)
                except OSError as exc:
                    print(f"Retention warning: could not remove {path}: {exc}",flush=True)
                    continue
            print(f"{'Removed' if apply else 'Would remove'} old render: {path}",flush=True)
            removed.append(path)
        return removed
    except (OSError,ValueError,TypeError,AttributeError,KeyError) as exc:
        print(f"Retention skipped for {parent}: {exc}",flush=True)
        return []


def cleanup_project(root,*,apply=False):
    """Inspect known output families only; never scan arbitrary Vn directories."""
    from pipeline.preview_paths import chapter_previews,prototype_previews
    from pipeline.project import ROOT
    root=Path(root)
    families=[(chapter_previews(root,n),"chapter","") for n in range(1,100)]
    families.extend((prototype_previews(root,k),k,"") for k in ("compact","documentary"))
    qa=root/"qa/generated"
    families.extend([(qa,"batch","batch-"),(qa,"preflight","documentary-preflight-")])
    families.extend((qa,"preflight",f"documentary-ch{n:02d}-preflight-") for n in range(2,100)
                    if qa.is_dir() and any(qa.glob(f"documentary-ch{n:02d}-preflight-V*")))
    families.append((ROOT/".cache/outro","outro",""))
    removed=[]
    for parent,kind,prefix in families:
        if not parent.is_dir() or parent.is_symlink():
            continue
        try:
            with family_lock(parent,prefix):
                removed.extend(prune_versions(parent,kind,prefix=prefix,apply=apply))
        except (RuntimeError,ValueError,OSError) as exc:
            print(f"Retention skipped for {parent}: {exc}",flush=True)
    return removed


def main():
    from pipeline.project import project_dir
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_id")
    parser.add_argument("--apply",action="store_true",help="Permanently remove eligible older generated runs")
    args=parser.parse_args()
    removed=cleanup_project(project_dir(args.video_id),apply=args.apply)
    print(f"{len(removed)} old render folders {'removed' if args.apply else 'eligible (dry run; use --apply to delete)'}")


if __name__=="__main__":
    main()
