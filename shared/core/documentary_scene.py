"""Independent documentary prototype clock, not the legacy/compact timeline."""
import json
import os
from pathlib import Path
from manim import RendererType,config
from shared.core.compact_scene import CompactPrototype
from shared.core.chapter_encoding import configure_chapter_writer
from shared.core.scheduled_scene import SceneClock
from shared.core.theme import typography_identity
from shared.narration.cache import write_json
from pipeline.documentary_timing import decode_schedule
from pipeline.math_data import load_bundle


class DocumentaryPrototype(CompactPrototype):
    def construct(self):
        if config.renderer!=RendererType.CAIRO:
            raise ValueError("Documentary timed prototype requires Cairo")
        root=Path(os.environ["MATH_VIDEO_PROJECT_DIR"])
        name=os.environ["MATH_VIDEO_SCENE_ID"]
        plan=json.loads(Path(os.environ["MATH_VIDEO_DOCUMENTARY_PLAN"]).read_text())
        if plan["edition"]!="documentary":
            raise ValueError("Documentary sample schedule required")
        self.arrays,_,_=load_bundle(root)
        clock=SceneClock(self,decode_schedule(plan["schedules"][name]))
        capture=configure_chapter_writer(self.renderer.file_writer,clock.schedule.frames) if plan.get("chapter") in ("ch01","ch02","ch03","ch04") else None
        self.layout_checks=[];self.motion_checks=[]
        self.animate_timed(clock)
        clock.finish()
        if capture is not None:
            capture.save(Path(os.environ["MATH_VIDEO_RENDER_DIR"]))
        if not self.layout_checks or not self.motion_checks:
            raise ValueError("Missing documentary visual checkpoints")
        write_json(Path(os.environ["MATH_VIDEO_RENDER_DIR"])/"layout_report.json",
                   {"typography":typography_identity(self.theme),"checks":self.layout_checks,"motion_checks":self.motion_checks})

    def move(self,c,seconds,*animations,until=None,window=None):
        """Bound each planned motion by its next measured cue."""
        end=min(c.schedule.frames-3,c.cursor+max(1,round(seconds*c.schedule.fps)))
        if until is not None:
            end=min(end,c.schedule.event(until).frame)
        if end<=c.cursor:
            raise ValueError(f"No available motion before {until}")
        start=c.cursor
        c.play_until(end,*animations)
        if window:
            self.review_motion(c,window,start)

    def shot(self,c,bid,index):
        c.wait_until(f"{bid}:shot:{index}")

    def extra(self,c,bid,key):
        c.wait_until(f"{bid}:extra:{key}")

    def hold(self,c,bid,index):
        c.wait_until(f"{bid}:hold:{index}:start")
        c.wait_until(f"{bid}:hold:{index}:end")
