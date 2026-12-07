import os
import sys
import threading
import time
import subprocess
import pytest
from pipeline.render_progress import Progress,run_logged
from pipeline.render_batch import execute_jobs


def test_frame_progress_and_tqdm_separate():
    p=Progress(100)
    p.feed("FRAME_PROGRESS 10 50 100 play")
    p.feed("Animation 1: 50%|#####| 20/40 [00:01<00:01]")
    assert p.done==10 and p.animation==(20,40)
    assert "10/100 completed scene frames" in p.format("s01",123,0,1)
    p.feed("FRAME_PROGRESS 50 50 100 completed")
    assert p.done==50 and p.animation is None


def test_logged_failure_displays_traceback(tmp_path,capsys):
    path=tmp_path/"render.log"
    with pytest.raises(subprocess.CalledProcessError):
        run_logged([sys.executable,"-c","print('FRAME_PROGRESS 3 10 12 play',flush=True); raise ValueError('example failure')"],
            cwd=tmp_path,env=os.environ,log_path=path,label="s01",interval=.05)
    assert "example failure" in capsys.readouterr().out
    assert b"example failure" in path.read_bytes()


def test_cancel_active_process(tmp_path):
    cancel=threading.Event()
    timer=threading.Timer(.25,cancel.set)
    timer.start()
    start=time.monotonic()
    try:
        with pytest.raises(RuntimeError,match="cancelled"):
            run_logged([sys.executable,"-c","import time; time.sleep(60)"],cwd=tmp_path,env=os.environ,
                       log_path=tmp_path/"cancel.log",label="s02",cancel_event=cancel,interval=.05)
    finally:
        timer.cancel()
    assert time.monotonic()-start<5


def test_fail_fast_signals_other_workers():
    stop=threading.Event()
    def job(sid):
        if sid=="s01":
            raise ValueError("failed")
        assert stop.wait(2)
        raise RuntimeError("cancelled")
    rows=execute_jobs(["s01","s02"],2,job,cancel_event=stop,fail_fast=True)
    assert stop.is_set() and not any(r["ok"] for r in rows)
