"""Opening mystery: calculated zero waves become a weighted prime-power staircase."""
import numpy as np
from manim import Axes,VMobject,Text,VGroup,Line,Dot,FadeIn,FadeOut,Create,Transform,ReplacementTransform,ValueTracker,linear
from shared.core.compact_scene import CompactPrototype
from shared.core.anchors import install_anchor,record_anchor
from shared.components.visuals import label,plot_axes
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
        main=plot_axes(x_range=[0,60,10],y_range=[0,65,20],x_length=11.2,y_length=4.0,numbers=True).move_to([.1,-.4,0])
        baseline_large=self.graph(main,x,base,th["analytic_trend_real"])
        c.play_until(self.phase(1,1,"end"),Transform(small,main),Transform(base_curve,baseline_large),FadeOut(base_tag),
            *[FadeOut(o) for row in wave_panels for o in row])
        # Each integer step of the tracker displays the exact finite sum of that
        # many pairs; no interpolation is presented as an additional zero.
        c.wait_until(self.phase(1,2,"start"))
        tracker=ValueTracker(0)
        sum_curve=self.graph(main,x,cumulative[0],th["analytic_trend_real"],3.2)
        # Prebuild same-family counter labels. No default MathTex digit glyphs.
        counters=[place_in_box(label(f"Conjugate zero pairs: {k}",role="analytic_trend_real",size="caption"),
                               (.285,.125),(.44,.07)) for k in range(21)]
        counter=counters[0].copy()
        exact_vertices=self.arrays["psi_vertices"]
        step=self.graph(main,exact_vertices[:,0],exact_vertices[:,1],th["prime_arithmetic"],2.3)
        exact_tag=place_in_box(label("Exact staircase (midpoint at jumps)",role="prime_arithmetic",size="caption"),(.31,.91),(.50,.06))
        finite_tag=place_in_box(label("Finite approximation",role="analytic_trend_real",size="caption"),(.76,.91),(.32,.06))
        self.remove(base_curve)
        self.add(sum_curve,counter)
        last=[-1]
        def update(m):
            k=min(20,int(tracker.get_value()+1e-8))
            if k!=last[0]:
                m.become(self.graph(main,x,cumulative[k],th["analytic_trend_real"],3.2))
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
        question=place_in_box(label("Why 13? Why 1/2?",size="body"),(.74,.125),(.39,.075))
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
        history=place_in_box(label("1859  •  More than 150 years",size="caption"),(.50,.085),(.82,.06))
        self.brief_play(c,.6,FadeIn(history),until=self.cue(7))
        self.check_layout(c,"history",history=history,plot=small,exact_legend=exact_tag,finite_legend=finite_tag)
        c.wait_until(self.cue(7))
        heading=self.title("The Riemann Hypothesis",(.50,.165),(.86,.08))
        # Dated claim review remains a publication gate; don't add unverified
        # claims beyond the inherited compact script.
        status=place_in_box(label("Million-dollar problem  •  November 2026 announcement",role="muted",size="caption"),(.5,.235),(.88,.055))
        self.brief_play(c,1.0,FadeIn(heading),FadeIn(status),until="transition_start")
        self.check_layout(c,"title",history=history,title=heading,status=status,plot=small,exact_legend=exact_tag,finite_legend=finite_tag)
        c.wait_until("transition_start")
        target=prime_row()
        # Lift the actual integer positions from the plotted x-axis. 1 is outside
        # the explicit formula's x>1 domain; it is only an axis label here.
        glyphs=[]
        for n in range(1,31):
            number=target.objects[f"integer_{n}"][1].copy().scale(.63).move_to(main.c2p(n,0)+np.array([0,-.17,0]))
            glyphs.append(number)
        self.add(*glyphs)
        old=[m for m in self.mobjects if m is not self.camera.frame and m not in glyphs]
        c.play_until("transition_motion_end",*[FadeOut(m) for m in old],
            *[ReplacementTransform(g,target.objects[f"integer_{n}"]) for n,g in enumerate(glyphs,1)])
        settled=install_anchor(self,target)
        record_anchor(self,settled,"exit")
