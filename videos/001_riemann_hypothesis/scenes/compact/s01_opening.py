"""Opening mystery: calculated zero waves become a weighted prime-power staircase."""
import numpy as np
from manim import Axes,VMobject,VGroup,Line,Dot,FadeIn,FadeOut,Create,Transform,ReplacementTransform,ValueTracker,LaggedStart,linear
from shared.core.compact_scene import CompactPrototype
from shared.core.anchors import install_anchor,record_anchor
from shared.components.visuals import label,plot_axes
from shared.components.reconstruction_layout import reconstruction_layout
from shared.core.layout import normalized_point,place_in_box
from anchors import prime_row


class OpeningMystery(CompactPrototype):
    def graph(self,axes,x,y,color,width=2.8):
        # Linear axes, sample coordinates mapped directly; no arbitrary sine waves.
        origin=axes.c2p(0,0)
        vx=axes.c2p(1,0)-origin
        vy=axes.c2p(0,1)-origin
        points=origin+np.asarray(x)[:,None]*vx+np.asarray(y)[:,None]*vy
        return VMobject(stroke_color=color,stroke_width=width).set_points_as_corners(points)

    def title(self,text,center,size=(.86,.10),role="text"):
        return place_in_box(label(text,role=role,size="title"),center,size)

    def animate_timed(self,c):
        th=self.theme
        x=self.arrays["reconstruction_x"]
        # Uniformly thin the dense path for Cairo; all shown samples are real data.
        ix=np.unique(np.r_[np.arange(0,len(x),3),len(x)-1])
        x=x[ix];waves=self.arrays["pair_waves"][:,ix]
        base=self.arrays["baseline"][ix]
        cumulative=np.vstack((base,base+np.cumsum(waves[:20],axis=0)))
        self.camera.background_color=th["background"]
        # All final header states are constructed and checked before any frames.
        layout=reconstruction_layout(history_text="1859  •  More than 150 years",
            title_text="The Riemann Hypothesis",
            status_text="Million-dollar problem  •  November 2026 announcement",
            question_text="Why 13? Why 1/2?")
        main=layout["plot"]
        counters=layout["counters"]
        exact_tag,finite_tag=layout["exact_legend"],layout["finite_legend"]
        question,history,heading,status=(layout[k] for k in ("question","history","title","status"))
        wave_panels=[]
        for i,y in enumerate((2.35,.8,-.75)):
            ax=plot_axes(x_range=[0,60,15],y_range=[-1.6,1.6,1.6],x_length=9.7,y_length=1.16).move_to([.65,y,0])
            wave=self.graph(ax,x,waves[i],th["zeros_imaginary"])
            tag=label(f"Pair {i+1}",role="muted",size="caption").move_to([-5.25,y,0])
            wave_panels.append((ax,wave,tag))
        small=plot_axes(x_range=[0,60,15],y_range=[0,60,30],x_length=9.7,y_length=1.13).move_to([.65,-2.35,0])
        base_curve=self.graph(small,x,base,th["analytic_trend_real"])
        base_tag=label("Baseline",role="analytic_trend_real",size="caption").move_to([-5.25,-2.35,0])
        c.wait_until(self.cue(1))
        self.brief_play(c,2.4,*[a for ax,w,tag in wave_panels for a in (FadeIn(ax),Create(w),FadeIn(tag))],until=self.cue(2))
        c.wait_until(self.cue(2))
        self.brief_play(c,1.35,FadeIn(small),Create(base_curve),FadeIn(base_tag),until=self.phase(1,1,"start"))
        c.wait_until(self.phase(1,1,"start"))
        baseline_large=self.graph(main,x,base,th["analytic_trend_real"])
        c.play_until(self.phase(1,1,"end"),ReplacementTransform(small,main),Transform(base_curve,baseline_large),FadeOut(base_tag),
            *[FadeOut(o) for row in wave_panels for o in row])
        small=main  # Keep the actual labelled axes, including its original tick glyphs.
        # Each integer step of the tracker displays the exact finite sum of that
        # many pairs; no interpolation is presented as an additional zero.
        c.wait_until(self.phase(1,2,"start"))
        tracker=ValueTracker(0)
        sum_curve=base_curve
        # Prebuild Computer Modern labels once, never compile TeX inside updaters.
        counter=counters[0].copy()
        exact_vertices=self.arrays["psi_vertices"]
        step=self.graph(main,exact_vertices[:,0],exact_vertices[:,1],th["prime_arithmetic"],2.3)
        # Retain the already visible baseline and introduce the counter gradually.
        c.play_until(c.cursor+max(1,round(.30*c.schedule.fps)),FadeIn(counter))
        last=[-1]
        def update(m):
            k=min(20,int(tracker.get_value()+1e-8))
            if k!=last[0]:
                m.become(self.graph(main,x,cumulative[k],th["analytic_trend_real"],2.8))
                counter.become(counters[k])
                last[0]=k
        sum_curve.add_updater(update)
        c.play_until(self.phase(1,2,"end"),tracker.animate.set_value(20),Create(step),FadeIn(exact_tag),FadeIn(finite_tag),rate_func=linear)
        sum_curve.clear_updaters()
        sum_curve.become(self.graph(main,x,cumulative[20],th["analytic_trend_real"],3.2))
        counter.become(counters[20])
        self.remove(tracker)
        self.check_layout(c,"reconstruction",counter=counter,plot=small,exact_legend=exact_tag,finite_legend=finite_tag)
        c.wait_until(self.phase(1,3,"start"))
        c.wait_until(self.phase(1,3,"end"))
        c.wait_until(self.cue(3))
        c.wait_until(self.cue(4))
        # The exact step plot shows vertical jump locations; explicit dots give
        # the midpoint convention of psi_0 at the integer discontinuities.
        q=self.arrays["prime_power_events"][:,0]
        allx=self.arrays["reconstruction_x"]
        mids=self.arrays["psi0"][np.searchsorted(allx,q)]
        dots=VGroup(*[Dot(main.c2p(int(n),float(y)),radius=.034,color=th["prime_arithmetic"]) for n,y in zip(q,mids)])
        self.brief_play(c,.65,FadeIn(dots),until=self.cue(5))
        c.wait_until(self.cue(5))
        mid=float(self.arrays["psi0"][np.searchsorted(allx,13)])
        marker=Line(main.c2p(13,0),main.c2p(13,mid),color=th["prime_arithmetic"],stroke_width=2)
        focus=Dot(main.c2p(13,mid),radius=.085,color=th["prime_arithmetic"])
        self.brief_play(c,1.0,Create(marker),FadeIn(focus),FadeIn(question),until=self.phase(2,1,"start"))
        self.check_layout(c,"question",counter=counter,question=question,plot=small,exact_legend=exact_tag,finite_legend=finite_tag)
        c.wait_until(self.phase(2,1,"start"))
        c.play_until(self.phase(2,1,"end"),focus.animate.scale(1.35))
        c.wait_until(self.phase(2,2,"start"))
        c.wait_until(self.phase(2,2,"end"))
        c.wait_until(self.cue(6))
        # Retire previous prompts before occupying their space. The graph
        # persists, so this is a continuous change of explanatory focus.
        self.brief_play(c,.3,FadeOut(counter),FadeOut(question),until=self.cue(7))
        self.brief_play(c,.6,FadeIn(history),until=self.cue(7))
        self.check_layout(c,"history",history=history,plot=small,exact_legend=exact_tag,finite_legend=finite_tag)
        c.wait_until(self.cue(7))
        # Dated claim review remains a publication gate; don't add unverified
        # claims beyond the inherited compact script.
        self.brief_play(c,1.0,FadeIn(heading),FadeIn(status),until="transition_start")
        self.check_layout(c,"title",history=history,title=heading,status=status,plot=small,exact_legend=exact_tag,finite_legend=finite_tag)
        c.wait_until("transition_start")
        start=c.cursor
        finish=c.schedule.event("transition_motion_end").frame
        middle=start+round((finish-start)*.46)
        target=prime_row()
        # The existing 10,20,30 tick labels are already visible. Detach them
        # from their parent without changing their geometry or opacity. No new
        # visible glyph is inserted at the transition's first frame.
        retained=dict(zip((10,20,30),list(main.x_axis.labels)[:3]))
        if any(m.tex_string!=str(n) for n,m in retained.items()):
            raise ValueError("Unexpected original x-axis tick glyphs")
        main.x_axis.labels.remove(*retained.values())
        self.add(*retained.values())
        old=[m for m in self.mobjects if m is not self.camera.frame and m not in retained.values()]
        # Move only the labels we actually have, while the graph recedes.
        c.play_until(middle,*[FadeOut(m) for m in old],
            *[Transform(m,target.objects[f"integer_{n}"][1].copy()) for n,m in retained.items()])
        # Reveal the other integers at their spaced destination positions.
        # Their outlines never appear over the old axis labels.
        additions=[target.objects[f"integer_{n}"] for n in range(1,31) if n not in retained]
        outlines=[target.objects[f"integer_{n}"][0].copy().set_z_index(-1) for n in retained]
        c.play_until("transition_motion_end",
            LaggedStart(*[FadeIn(m,shift=np.array([0.,.10,0.])) for m in additions],lag_ratio=.035),
            *[FadeIn(m) for m in outlines])
        settled=install_anchor(self,target)
        record_anchor(self,settled,"exit")
        self.review_motion(c,"graph_to_integer_row",start)
