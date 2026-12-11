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


def test_activity_distinguishes_progress_and_cpu(monkeypatch):
    from pipeline import render_progress as rp
    ticks=iter([10,12,12,12,20])
    monkeypatch.setattr(rp,"cpu_ticks",lambda pid:next(ticks))
    p=rp.Progress(100)
    a=rp.Activity(123,0)
    assert "CPU active" in a.observe(p,1)
    assert "NO PROGRESS" in a.observe(p,32)
    p.feed("FRAME_PROGRESS 10 20 100 play")
    assert "NO PROGRESS" not in a.observe(p,33)
    assert "CPU active" in a.observe(p,34)


def test_fixed_worker_rows_are_reused(monkeypatch):
    from pipeline import render_progress as rp
    monkeypatch.setattr(rp,"interactive",lambda:True)
    instances=[]
    class FakeBar:
        def __init__(self,**kw):
            self.position=kw["position"]
            self.closed=False
            instances.append(self)
        def close(self):
            self.closed=True
    monkeypatch.setattr(rp,"tqdm",FakeBar)
    with rp.worker_bar("s01",10) as a:
        with rp.worker_bar("s02",20) as b:
            assert (a.position,b.position)==(0,1)
        with rp.worker_bar("s03",30) as c:
            assert c.position==1
    assert all(x.closed for x in instances)
    assert not rp.ACTIVE_POSITIONS


def test_noninteractive_has_no_escape_sequences(tmp_path,capsys):
    run_logged([sys.executable,"-c","print('FRAME_PROGRESS 10 10 10 completed')"],
               cwd=tmp_path,env=os.environ,log_path=tmp_path/"ok.log",label="s01",total_frames=10)
    captured=capsys.readouterr().out
    assert "\x1b" not in captured
    assert "render process finished" in captured


def test_fixed_bar_and_metadata_columns_across_status_changes():
    from tqdm import tqdm
    from pipeline.render_progress import BAR_WIDTH,fixed_bar_format,fixed_detail
    cases=[
        ("d16",3044,3857,48,"completed; CPU active",None,955834,0),
        ("d18a",1717,4938,49,"play; CPU active",(158,205),955837,0),
        ("d18b",99,10000,3601,"NO PROGRESS 123s; no CPU tick increase",(9,1000),955839,123),
        ("opening",0,None,1,"starting; CPU unknown",None,None,0),
    ]
    rows=[]
    for label,n,total,elapsed,status,anim,pid,idle in cases:
        row=tqdm.format_meter(n,total,elapsed,prefix=label,ncols=200,
                              bar_format=fixed_bar_format(total),
                              postfix=fixed_detail(status,anim,pid,idle))
        rows.append(row)
        bars=[i for i,c in enumerate(row) if c=="|"]
        assert bars[1]-bars[0]-1==BAR_WIDTH
        assert len(row)<=200
    columns=lambda row: ([i for i,c in enumerate(row) if c=="|"],
                         row.index("anim "),row.index("PID "),row.index("log idle "))
    assert all(columns(row)==columns(rows[0]) for row in rows)
    assert "NO PROGRESS 123s" in rows[2]
    assert "no CPU tick increase" in rows[2]
    assert "?%" in rows[3]


def test_narrow_terminal_clips_tail_without_resizing_bar():
    from tqdm import tqdm
    from pipeline.render_progress import BAR_WIDTH,fixed_bar_format,fixed_detail
    for status in ("play; CPU active","NO PROGRESS 30s; no CPU tick increase"):
        row=tqdm.format_meter(50,100,3,prefix="d18a",ncols=80,
                              bar_format=fixed_bar_format(100),
                              postfix=fixed_detail(status,(1,99),123,30))
        assert len(row)<=80
        bars=[i for i,c in enumerate(row) if c=="|"]
        assert bars[1]-bars[0]-1==BAR_WIDTH


def test_batch_terminal_final_bar_only_after_validation(monkeypatch,capsys):
    from pipeline import render_progress as rp
    monkeypatch.setattr(rp,"interactive",lambda:True)
    instances=[]
    class FakeBar:
        def __init__(self,**kw):
            self.total=kw["total"]
            self.n=0
            self.postfix=""
            self.closed=False
            instances.append(self)
        def refresh(self):
            pass
        def set_postfix_str(self,value,refresh=True):
            self.postfix=value
        def close(self):
            self.closed=True
        def __str__(self):
            return f"{self.n}/{self.total} {self.postfix}"
    monkeypatch.setattr(rp,"tqdm",FakeBar)
    def job(sid):
        with rp.worker_bar(sid,10) as bar:
            bar.n=9
        assert not bar.closed
        if sid=="bad":
            raise ValueError("validation failed")
        return {"video":"ok.mp4"}
    results=execute_jobs(["good","bad"],1,job)
    assert [r["ok"] for r in results]==[True,False]
    output=capsys.readouterr().out
    assert "10/10 PASSED" in output
    assert "9/10 FAILED" in output
    assert "bad: PASS" not in output
    assert all(b.closed for b in instances)
    assert not rp.ACTIVE_POSITIONS
