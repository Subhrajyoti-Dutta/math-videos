from threading import Lock, Barrier
import pytest
from pipeline.render_batch import execute_jobs, select_scenes
from pipeline.render import output_lock, positive_int


def test_bounded_parallel_jobs_and_failure():
    barrier = Barrier(2, timeout=5)
    lock = Lock()
    active = peak = 0

    def job(sid):
        nonlocal active, peak
        with lock:
            active += 1
            peak = max(peak, active)
        try:
            if sid in ("a", "b"):
                barrier.wait()
            if sid == "c":
                raise RuntimeError("test failure")
            return {"video": sid + ".mp4"}
        finally:
            with lock:
                active -= 1

    results = execute_jobs(["a", "b", "c"], 2, job)
    assert peak == 2
    assert [r["scene"] for r in results] == ["a", "b", "c"]
    assert [r["ok"] for r in results] == [True, True, False]
    assert "test failure" in results[-1]["error"]


def test_selection():
    manifest = {"scenes": [{"id": "s00", "kind": "diagnostic"},
                           {"id": "qa01", "kind": "diagnostic"}, {"id": "s01"}]}
    assert select_scenes(manifest) == ["s01"]
    assert select_scenes(manifest, ["qa01", "s00"]) == ["qa01", "s00"]
    with pytest.raises(ValueError, match="Duplicate"):
        select_scenes(manifest, ["s00", "s00"])
    with pytest.raises(ValueError, match="Unregistered"):
        select_scenes(manifest, ["s02"])
    with pytest.raises(ValueError, match="No renderable"):
        select_scenes({"scenes": manifest["scenes"][:2]})
    for value in (0, -1, True, 2.5):
        with pytest.raises(ValueError):
            positive_int(value, "workers")


def test_same_output_is_locked(tmp_path):
    with output_lock(tmp_path):
        with pytest.raises(RuntimeError, match="already active"):
            with output_lock(tmp_path):
                pass
    with output_lock(tmp_path):
        pass
