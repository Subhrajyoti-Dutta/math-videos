"""Diagnostic excerpt of S12, using its real word cues, not final scene code."""
from manim import VGroup, RIGHT, DOWN, FadeIn, Transform, SurroundingRectangle
from shared.core.scheduled_scene import ScheduledMathScene
from shared.components.visuals import tile, label, panel, math_label


class TimedEulerDiagnostic(ScheduledMathScene):
    def animate_timed(self,clock):
        heading=self.heading("Which powers make the number?")
        rows=[]
        for prime in (2,3,5):
            row=VGroup(label(f"p = {prime}",size="label"),
                       *(tile(prime**k,role="prime_arithmetic",width=1.1) for k in range(3)))
            row.arrange(RIGHT,buff=.25)
            rows.append(row)
        bank=VGroup(*rows).arrange(DOWN,buff=.24)
        panel(bank,(.5,.48),(.82,.53))
        self.add(heading,bank)
        fps=clock.schedule.fps
        cue="ch02_p023:cue:"
        question=panel(math_label(r"12^{-s}\;=?"),(.5,.85),(.8,.10))
        clock.play_at(cue+"1",round(.4*fps),FadeIn(question))
        def boxes(indices):
            return VGroup(*(SurroundingRectangle(rows[i][k+1],color=self.theme["analytic_trend_real"],buff=.06)
                            for i,k in enumerate(indices)))
        selected=boxes((2,1,0))
        answer=panel(math_label(r"4\times3\times1=12"),(.5,.85),(.8,.10))
        clock.play_at(cue+"2",round(.6*fps),FadeIn(selected),Transform(question,answer))
        new_boxes=boxes((1,1,1))
        answer2=panel(math_label(r"2\times3\times5=30"),(.5,.85),(.8,.10))
        clock.play_at(cue+"3",round(.6*fps),Transform(selected,new_boxes),Transform(question,answer2))
