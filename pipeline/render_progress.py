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
import subprocess
import threading
import time

FRAME = re.compile(r"FRAME_PROGRESS\s+(\d+)\s+(\d+)\s+(\d+)\s+(\S+)")
TQDM = re.compile(r"(\d+)\s*/\s*(\d+)\s*\[")
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
OUTPUT_LOCK = threading.Lock()


def say(message):
    with OUTPUT_LOCK:
        print(message,flush=True)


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


def run_logged(cmd,*,cwd,env,log_path,label,total_frames=None,cancel_event=None,interval=3):
    """Tee stdout/stderr (including carriage-return tqdm updates) to a local log.

    Print per-scene progress at a bounded interval, even when the child is
    silent. On nonzero exit, show the last diagnostic lines in the terminal.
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
    def consume(chunk,final=False):
        nonlocal buffer
        buffer+=decoder.decode(chunk,final=final)
        lines=re.split(r"[\r\n]+",buffer)
        buffer=lines.pop()
        if final and buffer:
            lines.append(buffer)
            buffer=""
        for line in lines:
            if line.strip():
                progress.feed(line)
                if not TQDM.search(line):
                    tail.append(ANSI.sub("",line))
    with log_path.open("wb") as log:
        process=subprocess.Popen(cmd,cwd=cwd,env=dict(env,PYTHONUNBUFFERED="1"),
                                 stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                                 start_new_session=True)
        say(f"{label}: started | PID {process.pid} | log {log_path}")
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
                    if now-last_print>=interval:
                        say(progress.format(label,process.pid,started,now))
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
        say(f"{label}: render process finished in {elapsed_text(time.monotonic()-started)}; validating encoded output")
