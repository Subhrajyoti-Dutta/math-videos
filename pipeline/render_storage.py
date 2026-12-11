"""Conservative disk checks and disposable, uncached Manim intermediates."""
import os
from pathlib import Path
import shutil

GIB=1024**3
MIN_FREE=GIB
MIN_INODES=1024


def require_space(path, *, extra=0, stage="render"):
    """Reserve working headroom; check free blocks and available inodes."""
    path=Path(path)
    while not path.exists():
        path=path.parent
    info=os.statvfs(path)
    free=info.f_bavail*info.f_frsize
    required=MIN_FREE+extra
    if free<required or (info.f_files and info.f_favail<MIN_INODES):
        raise OSError(28, f"{stage}: insufficient disk space/inodes at {path}; "
                          f"{free/GIB:.2f} GiB free, {required/GIB:.2f} GiB required "
                          f"(including {MIN_FREE/GIB:.0f} GiB reserve), "
                          f"{info.f_favail} free inodes. Free space or move old generated "
                          "versions to another filesystem; no retained versions were deleted.")
    return free


def assembly_extra(clips, audio_samples, *, music=True):
    """Budget for connected video copies, remux scratch, PCM and AAC overhead."""
    video_bytes=sum(Path(p).stat().st_size for p in clips)
    # Two or three final video copies, plus one temporary remux/faststart copy.
    # PCM/audio budget is intentionally generous; QA PNGs use the base reserve.
    return (4 if music else 3)*video_bytes+audio_samples*16


def discard_uncached_partials(clip,scene_class):
    """Remove only this validated scene's disposable --disable_caching fragments."""
    clip=Path(clip)
    if clip.name!=scene_class+".mp4" or not clip.is_file() or clip.is_symlink():
        raise ValueError("Expected a validated complete scene MP4")
    parent=clip.parent/"partial_movie_files"
    folder=parent/scene_class
    if parent.is_symlink() or folder.is_symlink():
        return
    if folder.is_dir():
        shutil.rmtree(folder)
