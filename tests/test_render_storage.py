import errno
from types import SimpleNamespace
import pytest
from pipeline import render_storage as storage


def test_space_guard_blocks_low_bytes_and_inodes(tmp_path,monkeypatch):
    def stats(free,inodes):
        monkeypatch.setattr(storage.os,"statvfs",lambda p:SimpleNamespace(
            f_bavail=free,f_frsize=1,f_files=100000,f_favail=inodes))
    stats(storage.GIB-1,2000)
    with pytest.raises(OSError) as exc:
        storage.require_space(tmp_path/"not-created")
    assert exc.value.errno==errno.ENOSPC
    stats(10*storage.GIB,1)
    with pytest.raises(OSError):
        storage.require_space(tmp_path)
    stats(10*storage.GIB,2000)
    assert storage.require_space(tmp_path,extra=storage.GIB)==10*storage.GIB


def test_discard_only_current_scene_fragments(tmp_path):
    clip=tmp_path/"Scene.mp4"
    clip.write_bytes(b"complete")
    partial=tmp_path/"partial_movie_files"/"Scene"
    partial.mkdir(parents=True)
    (partial/"chunk.mp4").write_bytes(b"temporary")
    other=partial.parent/"Other"
    other.mkdir()
    storage.discard_uncached_partials(clip,"Scene")
    assert not partial.exists()
    assert other.is_dir() and clip.read_bytes()==b"complete"


def test_assembly_budget(tmp_path):
    clip=tmp_path/"clip.mp4"
    clip.write_bytes(b"x"*100)
    assert storage.assembly_extra([clip],10)==560
    assert storage.assembly_extra([clip],10,music=False)==460
