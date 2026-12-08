"""Readable, monotonically increasing directories for retained outputs."""
import re
from pathlib import Path


def is_version_name(name,prefix="",legacy_prefix="review-"):
    """Read both numbered and historical bundles, never arbitrary paths."""
    if not isinstance(name,str) or not name or Path(name).name!=name or name in (".",".."):
        return False
    if re.fullmatch(re.escape(prefix)+r"V[1-9]\d*",name):
        return True
    return bool(legacy_prefix and re.fullmatch(re.escape(legacy_prefix)+r"[A-Za-z0-9_-]+",name))


def new_version(parent,*,prefix="",legacy_prefix="review-"):
    """Reserve a unique version atomically, retaining failed attempts as well.

    Reserve the first N numbers for N unmigrated historical directories.
    mkdir's exclusive creation is the final arbiter under concurrent callers.
    """
    parent=Path(parent)
    parent.mkdir(parents=True,exist_ok=True)
    pattern=re.compile(re.escape(prefix)+r"V([1-9]\d*)")
    highest=legacy=0
    archive=parent/"Incomplete_Runs"
    archived=list(archive.iterdir()) if archive.is_dir() and not archive.is_symlink() else []
    for path in [*parent.iterdir(),*archived]:
        if not path.is_dir() or path.is_symlink():
            continue
        match=pattern.fullmatch(path.name)
        if match:
            highest=max(highest,int(match.group(1)))
        elif legacy_prefix and is_version_name(path.name,prefix,legacy_prefix):
            legacy+=1
    number=max(highest,legacy)+1
    while True:
        path=parent/f"{prefix}V{number}"
        try:
            path.mkdir()
        except FileExistsError:
            number+=1
            continue
        return path
