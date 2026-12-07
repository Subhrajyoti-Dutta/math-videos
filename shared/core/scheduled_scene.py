"""Frame-budgeted Manim Cairo animations driven by a SceneSchedule.

Timed scenes render without partial-movie caching, so renderer.time is an
actual frame clock. The output packet count is checked independently.
"""
import json
import faulthandler
import os
from pathlib import Path

from manim import config
from shared.core.base_scene import MovingMathScene
from shared.narration.cache import write_json


class SceneClock:
    def __init__(self, scene, schedule):
        self.scene,self.schedule=scene,schedule
        self.cursor=0
        self.actions=[]
        self.marks={}
        if float(config.frame_rate)!=schedule.fps or not config.disable_caching:
            raise ValueError("Scheduled scene requires the selected fps and disabled Manim partial caching")
        self._assert_actual()
        self._progress(0,"ready")

    def _progress(self,end,phase):
        # Machine-readable progress; parent reports verified completed frames,
        # not guessed estimates from per-animation percentages.
        print(f"FRAME_PROGRESS {self.cursor} {end} {self.schedule.frames} {phase}",flush=True)

    def _assert_actual(self):
        actual=float(self.scene.time)*self.schedule.fps
        if abs(actual-self.cursor)>1e-5:
            raise ValueError(f"Manim frame clock mismatch: actual {actual:.8f}, expected {self.cursor}")

    def _target(self,key):
        return self.schedule.event(key).frame if isinstance(key,str) else key

    def mark(self,key):
        if key in self.marks or self.cursor!=self._target(key):
            raise ValueError(f"Repeated or mistimed cue: {key}")
        self._assert_actual()
        self.marks[key]=self.cursor

    def _advance(self,end,kind,action,*,static=False):
        if type(end) is not int or not self.cursor<end<=self.schedule.frames:
            raise ValueError("Animation exceeds frame budget or moves backwards")
        self._assert_actual()
        start=self.cursor
        n=end-start
        # Cairo 0.20 uses floor for frozen waits, arange for moving frames.
        # Choose a duration strictly inside the interval yielding n frames.
        seconds=(n+.125 if static else max(1,n-.125))/self.schedule.fps
        self._progress(end,kind)
        # A stall inside Cairo/Manim can leave the process alive without any
        # tqdm updates. Capture the actual Python call stack in the worker log.
        trace_after=float(os.environ.get("MATH_VIDEO_STALL_TRACE_SECONDS","0"))
        if trace_after>0:
            faulthandler.dump_traceback_later(trace_after,repeat=True)
        try:
            action(seconds)
        finally:
            if trace_after>0:
                faulthandler.cancel_dump_traceback_later()
        self.cursor=end
        self._assert_actual()
        self.actions.append({"kind":kind,"start":start,"end":end})
        self._progress(end,"completed")

    def wait_until(self,target):
        end=self._target(target)
        if end<self.cursor:
            raise ValueError("Cannot wait backwards")
        if end>self.cursor:
            self._advance(end,"hold",lambda seconds:self.scene.wait(seconds,frozen_frame=True),static=True)
        if isinstance(target,str):
            self.mark(target)

    def play_until(self,target,*animations,**kwargs):
        if "run_time" in kwargs:
            raise ValueError("SceneClock owns animation duration")
        self._advance(self._target(target),"play",
                      lambda seconds:self.scene.play(*animations,run_time=seconds,**kwargs))
        if isinstance(target,str):
            self.mark(target)

    def action_until(self,target,action):
        """One timed moving play (e.g. morph_to_anchor), not multiple plays."""
        self._advance(self._target(target),"transition",action)
        if isinstance(target,str):
            self.mark(target)

    def play_at(self,key,frames,*animations,**kwargs):
        self.wait_until(key)
        self.play_until(self.cursor+frames,*animations,**kwargs)

    def finish(self):
        # A final static hold is explicit; never silently truncate overrun.
        self.wait_until(self.schedule.frames)
        for event in self.schedule.events:
            if event.required and event.id not in self.marks:
                raise ValueError(f"Required cue not executed: {event.id}")
        self._assert_actual()
        report={"scene_id":self.schedule.scene_id,"fps":self.schedule.fps,
                "schedule_hash":self.schedule.fingerprint(),"frames":self.cursor,
                "marks":self.marks,"actions":self.actions}
        write_json(Path(os.environ["MATH_VIDEO_RENDER_DIR"])/"timing_report.json",report)


class ScheduledMathScene(MovingMathScene):
    """Subclass and implement animate_timed(clock); don't use unscheduled play/wait."""
    def construct(self):
        from pipeline.timing_plan import plans
        from manim import RendererType
        if config.renderer!=RendererType.CAIRO:
            raise ValueError("Scheduled animation currently requires the Cairo renderer")
        root=Path(os.environ["MATH_VIDEO_PROJECT_DIR"])
        sid=os.environ["MATH_VIDEO_SCENE_ID"]
        clock=SceneClock(self,plans(root,int(config.frame_rate))[sid])
        self.animate_timed(clock)
        clock.finish()

    def animate_timed(self,clock):
        raise NotImplementedError
