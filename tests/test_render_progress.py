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
    with rp.worker_bar("s01",10) as a:
        with rp.worker_bar("s02",20) as b:
            assert (a.position,b.position)==(0,1)
        with rp.worker_bar("s03",30) as c:
            assert c.position==1
    assert all(x.closed for x in (a,b,c))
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
    original=rp.RenderBar
    def make_bar(*args):
        bar=original(*args)
        instances.append(bar)
        return bar
    monkeypatch.setattr(rp,"RenderBar",make_bar)
    monkeypatch.setattr(rp,"terminal_size",lambda _:os.terminal_size((180,24)))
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
    assert "PASSED" in output
    assert "FAILED" in output
    assert instances[0].n==10 and instances[1].n==9
    assert "bad: PASS" not in output
    assert all(b.closed for b in instances)
    assert not rp.ACTIVE_POSITIONS


class Screen:
    """Small terminal emulator for the exact CSI subset used by TerminalRows.

    Models delayed wrap, scrolling, CR, LF, erase-line and cursor-up. A raw
    string assertion alone would miss the original split-label/blank-row bug.
    """
    def __init__(self,columns=160,lines=24):
        self.columns=columns
        self.lines=lines
        self.cells=[[" "]*columns for _ in range(lines)]
        self.row=self.col=0
        self.pending_wrap=False
        self.wraps=0

    def fileno(self):
        raise OSError("simulated terminal")

    def flush(self):
        pass

    def newline(self):
        self.row+=1
        if self.row==self.lines:
            self.cells.pop(0)
            self.cells.append([" "]*self.columns)
            self.row-=1

    def write(self,data):
        import re
        for token in re.findall(r"\x1b\[\d+[AK]|[^\x1b]",data):
            if token=="\r":
                self.col=0
                self.pending_wrap=False
            elif token=="\n":
                self.newline()
                self.pending_wrap=False
            elif token=="\x1b[2K":
                self.cells[self.row]=[" "]*self.columns
                self.pending_wrap=False
            elif token.endswith("A") and token.startswith("\x1b["):
                self.row=max(0,self.row-int(token[2:-1]))
                self.pending_wrap=False
            else:
                if self.pending_wrap:
                    self.wraps+=1
                    self.col=0
                    self.newline()
                    self.pending_wrap=False
                self.cells[self.row][self.col]=token
                if self.col==self.columns-1:
                    self.pending_wrap=True
                else:
                    self.col+=1

    def content(self):
        return ["".join(row).rstrip() for row in self.cells]


@pytest.mark.parametrize("columns",[60,80,120,160,200])
def test_live_terminal_rows_never_wrap_or_leave_gaps(monkeypatch,columns):
    from pipeline import render_progress as rp
    screen=Screen(columns,24)
    monkeypatch.setattr(rp,"terminal_size",lambda _:os.terminal_size((columns,24)))
    display=rp.TerminalRows(screen)
    labels=["d16","d17","d18a","d18b","d18c","d18d","d18e","d18f","d19","d20","d21"]
    def add(position,label):
        bar=rp.RenderBar(display,position,label,6420)
        display.bars[position]=bar
        bar.refresh()
        return bar
    active={i:add(i,label) for i,label in enumerate(labels[:8])}
    completed=[]
    # Finish out of order, reuse slots, and interleave long status updates.
    for index,position in enumerate([3,0,6,1,7,2,4,5,0,3,6]):
        for bar in active.values():
            bar.n=3210
            bar.set_postfix_str(rp.fixed_detail("NO PROGRESS 123s; no CPU tick increase",(999,1000),955841,123))
        bar=active.pop(position)
        bar.n=bar.total
        bar.set_postfix_str(rp.fixed_detail("PASSED"),refresh=False)
        bar.final=True
        bar.close()
        completed.append(bar.desc)
        if index<3:
            active[position]=add(position,labels[8+index])
        expected=completed+[active[i].desc for i in sorted(active)]
        rows=screen.content()
        assert [row.split()[0] for row in rows[:len(expected)]]==expected
        assert all(not row for row in rows[len(expected):])
        assert screen.wraps==0
        assert screen.row==len(expected)-(1 if active else 0)
    screen.write("Next stage\r\n")
    rows=screen.content()
    assert rows[11]=="Next stage"
    assert all(row for row in rows[:12])
    assert not display.bars and display.drawn==0


def test_diagnostics_and_short_terminal_share_cursor(monkeypatch):
    from pipeline import render_progress as rp
    screen=Screen(80,5)
    monkeypatch.setattr(rp,"terminal_size",lambda _:os.terminal_size((80,5)))
    display=rp.TerminalRows(screen)
    for i in range(8):
        display.bars[i]=rp.RenderBar(display,i,f"d{i}",100)
    display.draw()
    assert screen.content()[2]=="... 6 more active render jobs"
    display.draw(["Diagnostic message"])
    assert screen.content()[0]=="Diagnostic message"
    assert screen.content()[1].startswith("d0")
    assert screen.content()[3]=="... 6 more active render jobs"
    assert screen.wraps==0
