"""Explicit compact prototype scheduling; never fall back to legacy Ava timing."""
import json
import os
from pathlib import Path
from manim import RendererType,config
from shared.core.base_scene import MovingMathScene
from shared.core.scheduled_scene import SceneClock
from shared.core.timing import compile_scene
from pipeline.math_data import load_bundle


class CompactPrototype(MovingMathScene):
    def construct(self):
        if config.renderer!=RendererType.CAIRO:
            raise ValueError("Compact timed prototypes require Cairo")
        root=Path(os.environ["MATH_VIDEO_PROJECT_DIR"])
        sid=os.environ["MATH_VIDEO_SCENE_ID"]
        plan=json.loads(Path(os.environ["MATH_VIDEO_COMPACT_PLAN"]).read_text())
        if plan["board"]["edition"]!="compact":
            raise ValueError("Compact timing required")
        self.entry=next(s for s in plan["board"]["scenes"] if s["id"]==sid)
        transition=next((t for t in plan["transitions"]["transitions"] if t["from_scene"]==sid),None)
        self.arrays,_,_=load_bundle(root)
        clock=SceneClock(self,compile_scene(self.entry,transition,int(config.frame_rate)))
        self.animate_timed(clock)
        clock.finish()

    def cue(self,index):
        return f"{self.entry['beats'][0]['segment_id']}:cue:{index}"

    def phase(self,group,index,edge):
        return f"{self.entry['beats'][0]['segment_id']}_g{group:02d}:phase:{index}:{edge}"

    def brief_play(self,clock,seconds,*animations,until=None,**kwargs):
        end=clock.cursor+max(1,round(seconds*clock.schedule.fps))
        if until is not None:
            end=min(end,clock.schedule.event(until).frame)
        if end<=clock.cursor:
            raise ValueError("No motion budget before next cue")
        clock.play_until(end,*animations,**kwargs)
