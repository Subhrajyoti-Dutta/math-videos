"""Live, labelled render progress with persistent per-worker logs (Linux).

Frame totals come from SceneClock. In-flight tqdm counts are displayed separately;
they are not assumed to be completed scene frames. A heartbeat is not evidence
of rendering activity. Interrupt/cancel terminates the child's process group.
"""
from collections import deque
import codecs
import os
import re
import selectors
import signal
import shutil
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from tqdm import tqdm
import threading
import time

FRAME = re.compile(r"FRAME_PROGRESS\s+(\d+)\s+(\d+)\s+(\d+)\s+(\S+)")
TQDM = re.compile(r"(\d+)\s*/\s*(\d+)\s*\[")
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
OUTPUT_LOCK = threading.RLock()
ACTIVE_POSITIONS = set()
DISPLAY = None
BAR_WIDTH = 32
SCENE_SCOPE = threading.local()


def interactive(stream=None):
    stream=sys.stdout if stream is None else stream
    return stream.isatty() and os.environ.get("TERM","") not in ("dumb",)


def say(message):
    # All interactive output shares one cursor owner. No tqdm.write or
    # per-worker cursor movement is allowed while the live block exists.
    with OUTPUT_LOCK:
        if DISPLAY is not None:
            DISPLAY.draw(str(message).splitlines())
        else:
            print(message,flush=True)


def terminal_size(stream):
    try:
        return os.get_terminal_size(stream.fileno())
    except (OSError,ValueError,AttributeError):
        return shutil.get_terminal_size(fallback=(120,24))


def fixed_bar_format(total):
    """Explicit bar cell count; terminal width may clip the tail, never resize the bar."""
    percent="{percentage:3.0f}%" if total else "  ?%"
    return ("{desc:<8.8}: "+percent+"|{bar:"+str(BAR_WIDTH)+"}| "
            "{n_fmt:>7}/{total_fmt:<7} [{elapsed:>8}]{postfix}")


def fixed_detail(status,animation=None,pid=None,idle=0):
    """Reserve every metadata column, including absent animation/idle counters."""
    state,_,cpu=status.partition("; ")
    a,b=animation if animation is not None else ("-","-")
    idle_text=f"{idle}s" if idle>=10 else "-"
    return (f"{state:<20.20} | {cpu or '-':<20.20} | "
            f"anim {a:>6}/{b:<6} | PID {pid if pid is not None else '-':>8} | "
            f"log idle {idle_text:>8}")


class TerminalRows:
    """One cursor owner for the entire live block, including completed rows.

    The cursor rests on the last live row (not on a trailing blank line).
    Before any redraw, erase exactly the old block from bottom to top.
    Completed rows are emitted above the remaining live rows in one write.
    Reserve the last terminal column to avoid delayed auto-wrap.
    """
    def __init__(self,stream):
        self.stream=stream
        self.bars={}
        self.drawn=0

    def width(self):
        return max(1,terminal_size(self.stream).columns-1)

    def draw(self,messages=()):
        width=self.width()
        # Leave space for the prompt and surrounding output on short terminals.
        capacity=max(1,terminal_size(self.stream).lines-2)
        ordered=[self.bars[i] for i in sorted(self.bars)]
        if len(ordered)>capacity:
            rows=[bar.format(width) for bar in ordered[:capacity-1]]
            rows.append(f"... {len(ordered)-len(rows)} more active render jobs"[:width])
        else:
            rows=[bar.format(width) for bar in ordered]
        parts=[]
        if self.drawn:
            parts.append("\r\x1b[2K")
            for _ in range(self.drawn-1):
                parts.append("\x1b[1A\r\x1b[2K")
        # Diagnostics are intentionally not clipped; they may wrap normally
        # before the new live block starts. Render rows never wrap.
        parts.extend(message+"\r\n" for message in messages)
        parts.append("\r\n".join(rows))
        self.stream.write("".join(parts))
        self.stream.flush()
        self.drawn=len(rows)


class RenderBar:
    """tqdm formatting without tqdm's independent cursor/close lifecycle."""
    def __init__(self,display,position,label,total):
        self.display=display
        self.position=position
        self.desc=label
        self.total=total
        self.n=0
        self.started=time.monotonic()
        self.bar_format=fixed_bar_format(total)
        self.postfix=fixed_detail("starting; CPU unknown")
        self.final=False
        self.closed=False

    def format(self,width):
        row=tqdm.format_meter(self.n,self.total,time.monotonic()-self.started,
                              prefix=self.desc,ncols=width,
                              bar_format=self.bar_format,postfix=self.postfix)
        # format_meter may omit ncols trimming in special/unknown-total cases.
        # Our labels/statuses and the default block glyphs are single-cell.
        return row[:width]

    def __str__(self):
        return self.format(self.display.width())

    def refresh(self):
        with OUTPUT_LOCK:
            if not self.closed:
                self.display.draw()

    def set_postfix_str(self,value,refresh=True):
        with OUTPUT_LOCK:
            self.postfix=value
            if refresh:
                self.refresh()

    def close(self):
        with OUTPUT_LOCK:
            if self.closed:
                return
            final=str(self) if self.final else None
            self.closed=True
            del self.display.bars[self.position]
            self.display.draw([final] if final is not None else [])


@contextmanager
def worker_bar(label,total):
    """Reuse a free worker slot; all rows are drawn by a single owner."""
    global DISPLAY
    if getattr(SCENE_SCOPE,"active",False):
        bar=SCENE_SCOPE.bar
        if bar is not None and total:
            with OUTPUT_LOCK:
                bar.total=total
                bar.bar_format=fixed_bar_format(total)
                bar.refresh()
        yield bar
        return
    if not interactive():
        yield None
        return
    with OUTPUT_LOCK:
        if DISPLAY is None:
            DISPLAY=TerminalRows(sys.stdout)
        position=next(i for i in range(len(ACTIVE_POSITIONS)+1) if i not in ACTIVE_POSITIONS)
        ACTIVE_POSITIONS.add(position)
        bar=RenderBar(DISPLAY,position,label,total)
        DISPLAY.bars[position]=bar
        try:
            bar.refresh()
        except BaseException:
            del DISPLAY.bars[position]
            ACTIVE_POSITIONS.remove(position)
            if not ACTIVE_POSITIONS:
                DISPLAY=None
            raise
    try:
        yield bar
    finally:
        with OUTPUT_LOCK:
            try:
                bar.close()
            finally:
                ACTIVE_POSITIONS.remove(position)
                if not ACTIVE_POSITIONS:
                    DISPLAY=None


@contextmanager
def scene_progress(label):
    """Keep the live row through validation; commit its final state atomically."""
    if getattr(SCENE_SCOPE,"active",False):
        yield
        return
    with worker_bar(str(label),None) as bar:
        SCENE_SCOPE.active=True
        SCENE_SCOPE.bar=bar
        try:
            yield
        except BaseException:
            if bar is not None:
                with OUTPUT_LOCK:
                    bar.set_postfix_str(fixed_detail("FAILED"),refresh=False)
                    bar.final=True
            else:
                say(f"{label}: FAILED")
            raise
        else:
            if bar is not None:
                with OUTPUT_LOCK:
                    if not bar.total:
                        # Untimed render: one completed job, not fake frame counts.
                        bar.total=1
                        bar.bar_format=fixed_bar_format(1)
                    bar.n=bar.total
                    bar.set_postfix_str(fixed_detail("PASSED"),refresh=False)
                    bar.final=True
            else:
                say(f"{label}: PASSED")
        finally:
            SCENE_SCOPE.active=False
            SCENE_SCOPE.bar=None


def cpu_ticks(pid):
    """Linux process CPU ticks (including waited-for children); no psutil needed."""
    try:
        fields=Path(f"/proc/{pid}/stat").read_text().rsplit(")",1)[1].split()
        # Fields begin with process state (field 3). utime/stime/cutime/cstime.
        return sum(int(fields[i]) for i in (11,12,13,14))
    except (OSError,ValueError,IndexError):
        return None


class Activity:
    """Distinguish observed rendering progress from a merely surviving process."""
    def __init__(self,pid,now):
        self.pid=pid
        self.last_ticks=cpu_ticks(pid)
        self.last_progress=now
        self.previous=None

    def observe(self,progress,now):
        ticks=cpu_ticks(self.pid)
        busy=ticks is not None and self.last_ticks is not None and ticks>self.last_ticks
        known=ticks is not None and self.last_ticks is not None
        self.last_ticks=ticks
        current=(progress.done,progress.end,progress.animation,progress.phase)
        if current!=self.previous:
            self.previous=current
            self.last_progress=now
        stalled=int(now-self.last_progress)
        cpu="CPU active" if busy else ("no CPU tick increase" if known else "CPU unknown")
        if stalled>=30:
            return f"NO PROGRESS {stalled}s; {cpu}"
        return f"{progress.phase}; {cpu}"


def update_bar(bar,progress,status,label,pid,started,now):
    if bar is None:
        say(progress.format(label,pid,started,now)+" | "+status)
        return
    with OUTPUT_LOCK:
        if progress.total is not None:
            if not bar.total:
                bar.bar_format=fixed_bar_format(progress.total)
            bar.total=progress.total
            bar.n=progress.done
        idle=int(now-progress.last_output)
        bar.set_postfix_str(fixed_detail(status,progress.animation,pid,idle),refresh=False)
        bar.refresh()



def elapsed_text(seconds):
    m,s=divmod(int(seconds),60)
    h,m=divmod(m,60)
    return f"{h:d}:{m:02d}:{s:02d}"


class Progress:
    def __init__(self,total=None):
        self.done=0
        self.total=total
        self.end=None
        self.phase="starting"
        self.animation=None
        self.last_output=time.monotonic()

    def feed(self,line):
        line=ANSI.sub("",line).strip()
        if not line:
            return
        self.last_output=time.monotonic()
        match=FRAME.search(line)
        if match:
            a,b,total,phase=match.groups()
            self.done,self.end,self.total=int(a),int(b),int(total)
            self.phase=phase
            self.animation=None
        elif (match:=TQDM.search(line)):
            n,m=map(int,match.groups())
            if 0<=n<=m and m:
                self.animation=(n,m)

    def format(self,label,pid,started,now):
        if self.total:
            filled=min(20,20*self.done//self.total)
            bar="#"*filled+"-"*(20-filled)
            msg=f"{label} [{bar}] {100*self.done/self.total:5.1f}% | {self.done}/{self.total} completed scene frames | {self.phase}"
        else:
            msg=f"{label} | {self.phase}"
        if self.animation:
            n,m=self.animation
            msg+=f" | animation {n}/{m} ({100*n/m:.0f}%)"
        msg+=f" | elapsed {elapsed_text(now-started)} | PID {pid}"
        idle=now-self.last_output
        if idle>=10:
            msg+=f" | no new log output for {int(idle)}s (process still present)"
        return msg


def stop_group(process):
    if process.poll() is not None:
        return
    try:
        os.killpg(process.pid,signal.SIGTERM)
    except ProcessLookupError:
        pass
    try:
        process.wait(timeout=3)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid,signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()


def run_logged(cmd,*,cwd,env,log_path,label,total_frames=None,cancel_event=None,interval=1):
    """Tee stdout/stderr (including carriage-return tqdm updates) to a local log.

    Use one shared live display with tqdm-formatted rows in interactive terminals;
    fall back to labelled lines for redirected output. On failure show error tail.
    """
    if interval<=0:
        raise ValueError("Progress interval must be positive")
    if cancel_event is not None and cancel_event.is_set():
        raise RuntimeError(f"{label}: cancelled before launch")
    progress=Progress(total_frames)
    started=time.monotonic()
    tail=deque(maxlen=32)
    decoder=codecs.getincrementaldecoder("utf-8")(errors="replace")
    buffer=""
    trace_notice=False
    def consume(chunk,final=False):
        nonlocal buffer,trace_notice
        buffer+=decoder.decode(chunk,final=final)
        lines=re.split(r"[\r\n]+",buffer)
        buffer=lines.pop()
        if final and buffer:
            lines.append(buffer)
            buffer=""
        for line in lines:
            if line.strip():
                progress.feed(line)
                if line.startswith("Timeout (") and not trace_notice:
                    trace_notice=True
                    say(f"{label}: stall stack snapshot captured in {log_path} (diagnostic, not a confirmed deadlock)")
                if not TQDM.search(line):
                    tail.append(ANSI.sub("",line))
    with log_path.open("wb") as log,worker_bar(label,total_frames) as bar:
        process=subprocess.Popen(cmd,cwd=cwd,env=dict(env,PYTHONUNBUFFERED="1"),
                                 stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                                 start_new_session=True)
        if bar is None:
            say(f"{label}: started | PID {process.pid} | log {log_path}")
        activity=Activity(process.pid,started)
        heartbeat=interval if bar is not None else max(interval,3)
        try:
            with selectors.DefaultSelector() as selector:
                selector.register(process.stdout,selectors.EVENT_READ)
                last_print=started
                eof=False
                while not eof:
                    if cancel_event is not None and cancel_event.is_set():
                        raise RuntimeError(f"{label}: cancelled after another render failed or user interrupted")
                    for key,_ in selector.select(timeout=.25):
                        chunk=os.read(key.fd,65536)
                        if chunk:
                            log.write(chunk)
                            log.flush()
                            consume(chunk)
                        else:
                            eof=True
                            break
                    now=time.monotonic()
                    if now-last_print>=heartbeat:
                        status=activity.observe(progress,now)
                        update_bar(bar,progress,status,label,process.pid,started,now)
                        last_print=now
                consume(b"",final=True)
            result=process.wait()
        except BaseException:
            stop_group(process)
            raise
        finally:
            process.stdout.close()
        if result:
            say(f"{label}: renderer exited with code {result}; last diagnostic lines:\n"+"\n".join(f"  [{label}] {line}" for line in tail))
            raise subprocess.CalledProcessError(result,cmd)
        if bar is not None:
            update_bar(bar,progress,"validating",label,process.pid,started,time.monotonic())
        elif not getattr(SCENE_SCOPE,"active",False):
            say(f"{label}: render process finished in {elapsed_text(time.monotonic()-started)}; validating encoded output")
