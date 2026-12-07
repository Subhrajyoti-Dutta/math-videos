"""Explicit compact prototype scheduling; never fall back to legacy Ava timing."""
import json
import os
from pathlib import Path
from manim import RendererType,config
from shared.core.base_scene import MovingMathScene
from shared.core.scheduled_scene import SceneClock
from shared.core.timing import compile_scene
from pipeline.math_data import load_bundle
from shared.core.layout_audit import check_regions
from shared.core.theme import typography_identity
from shared.narration.cache import write_json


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
        self.layout_checks=[]
        self.motion_checks=[]
        self.animate_timed(clock)
        clock.finish()
        if not self.layout_checks or not self.motion_checks:
            raise ValueError('Missing layout or motion review checkpoints')
        write_json(Path(os.environ['MATH_VIDEO_RENDER_DIR'])/'layout_report.json',
                   {'typography':typography_identity(self.theme),'checks':self.layout_checks,'motion_checks':self.motion_checks})

    def check_layout(self,clock,name,**objects):
        if not name.replace('_','').isalnum() or any(c['name']==name for c in self.layout_checks):
            raise ValueError('Invalid or duplicate layout checkpoint')
        regions=check_regions(objects,margin=self.theme['safe_margin_fraction'])
        self.layout_checks.append({'name':name,'frame':clock.cursor,'regions':regions})

    def review_motion(self,clock,name,start):
        if not name.replace('_','').isalnum() or any(m["name"]==name for m in self.motion_checks):
            raise ValueError("Invalid or duplicate motion review name")
        if type(start) is not int or not 0<=start<clock.cursor<=clock.schedule.frames:
            raise ValueError("Invalid review motion window")
        self.motion_checks.append({"name":name,"start_frame":start,"end_frame":clock.cursor})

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
