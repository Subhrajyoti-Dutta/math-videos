"""Narration-aligned Chapter 4: from prime powers to the hidden rhythm."""
import numpy as np
from manim import VGroup,FadeIn,FadeOut,Transform,Create,UpdateFromAlphaFunc,linear
from shared.core.anchors import install_anchor
from shared.core.theme import load_theme
from shared.core.layout import normalized_point
from chapter_two import ConnectedBeat
from chapter_one_layout import chapter_card,eq_at,heading,caption,text_at,graph
from chapter_three_layout import critical_line_and_pair,Plane,zero_overview
from chapter_four_layout import (
    GOLD,CYAN,PURPLE,EXPLICIT,PAIR,DERIVATIVE,PRODUCT,stage,fit_plot,
    counting_panels,weight_bars,staircase_plot,weighted_count_and_product,
    product_rows,log_derivative_and_zeros,contour_plot,explicit_formula_pair,
    wave_plot,actual_zero_waves,reconstruction_stage,reconstructed_staircase,
    growth_plot,bounded_fluctuation,
)


class RhythmBeat(ConnectedBeat):
    """Use every measured cue and hold, with no arbitrary extra silence.

    Each switch is bounded by the next event; formula changes use fades,
    never arbitrary glyph morphs. Canonical boundary factories are shared.
    """
    def at(self,c,key):
        target=c.schedule.event(key).frame
        for event in c.schedule.events:
            if event.frame<=target and event.id not in c.marks:
                c.wait_until(event.id)

    def motion(self,c,*animations,window=None,seconds=1.5):
        start=c.cursor
        upcoming=[e.frame for e in c.schedule.events if e.frame>start and e.id not in c.marks]
        stop=min([c.schedule.frames-3,start+max(1,round(seconds*c.schedule.fps)),*upcoming])
        if stop<=start:
            raise ValueError("No motion budget at current cue")
        c.play_until(stop,*animations)
        if window:
            self.review_motion(c,window,start)

    def start(self,c,anchor):
        self.current=self.begin(c,anchor)

    def switch(self,c,target,*,window=None,morph=(),keep=(),seconds=1.5):
        previous=self.current
        new=target.objects
        keep=set(keep)&previous.keys()&new.keys()
        morph=(set(morph)&previous.keys()&new.keys())-keep
        animations=[FadeOut(o) for k,o in previous.items() if k not in keep|morph]
        animations += [Transform(previous[k],new[k]) for k in sorted(morph)]
        animations += [FadeIn(o) for k,o in new.items() if k not in keep|morph]
        self.motion(c,*animations,window=window,seconds=seconds)
        # Reinstall exact, settled geometry before checking and proceeding.
        self.current=install_anchor(self,target).objects
        self.check_layout(c,target.name,**self.current)

    def finish(self,c,anchor):
        # The final composition was already rendered; consume remaining holds.
        for event in c.schedule.events:
            if event.id not in c.marks:
                c.wait_until(event.id)
        self.settle(c,anchor)


class WeightedPrimeCount(RhythmBeat):
    def animate_timed(self,c):
        a=self.arrays;self.start(c,critical_line_and_pair(a))
        c.wait_until(3)
        card=chapter_card(4,"The Hidden Rhythm")
        c.play_until("revision:blank:end",*[FadeOut(m) for m in self.current.values()])
        c.play_until(c.cursor+round(.6*c.schedule.fps),FadeIn(card))
        end=c.schedule.event("revision:card:end").frame
        c.wait_until(end-round(.6*c.schedule.fps))
        c.play_until("revision:card:end",FadeOut(card))
        self.current={}
        self.at(c,"d16:shot:1")
        self.switch(c,stage("two_counters","Weighted Prime Counts",plot=counting_panels(a)),
                    window="compare_counts")
        self.at(c,"d16:shot:2")
        self.switch(c,stage("integer_weights","Weighted Prime Counts",
                            tex=r"\Lambda(p^k)=\ln p",plot=weight_bars(a)),keep=("title",),
                    window="prime_power_weights",seconds=2.3)
        self.at(c,"d16:shot:3")
        self.switch(c,stage("small_staircase","Weighted Prime Counts",
                            tex=r"\psi(x)=\sum_{n\le x}\Lambda(n)",plot=staircase_plot(a,limit=12)),
                    keep=("title",),window="accumulate_weights")
        self.at(c,"d16:shot:4")
        self.switch(c,stage("linear_trend","Weighted Prime Counts",tex=r"\psi(x)\sim x",
                            plot=staircase_plot(a,limit=60,trend=True)),
                    keep=("title",),morph=("plot",),window="large_scale_trend")
        self.at(c,"d16:extra:psi")
        self.at(c,"d16:shot:5")
        target=weighted_count_and_product(a)
        self.switch(c,target,keep=("title",),window="return_to_product")
        self.finish(c,target)


class LogDerivative(RhythmBeat):
    def animate_timed(self,c):
        a=self.arrays;self.start(c,weighted_count_and_product(a))
        self.at(c,"d17:shot:1")
        self.switch(c,stage("product_to_log","The Logarithmic Derivative",
                            tex=PRODUCT,plot=eq_at(r"\ln\zeta(s)=-\sum_p\ln(1-p^{-s})",.5,.55,.87,.20),
                            note="Re(s) > 1."),window="take_logarithm")
        self.at(c,"d17:shot:2")
        self.switch(c,stage("derivative","The Logarithmic Derivative",
                            tex=r"-\frac{\zeta'(s)}{\zeta(s)}",
                            plot=eq_at(r"\sum_p\frac{\ln p}{p^s-1}",.5,.54,.75,.22),
                            note="Re(s) > 1."),keep=("title","caption"),window="differentiate")
        self.at(c,"d17:shot:3")
        self.switch(c,stage("geometric_rows","The Logarithmic Derivative",
                            tex=r"\frac{\ln p}{p^s-1}=\ln p\sum_{k\ge1}p^{-ks}",
                            plot=product_rows(a),note="Re(s) > 1."),
                    keep=("title","caption"),window="expand_prime_rows",seconds=2.3)
        self.at(c,"d17:extra:rows")
        self.at(c,"d17:shot:4")
        self.switch(c,stage("recover_coefficients","The Logarithmic Derivative",tex=DERIVATIVE,
                            plot=weight_bars(a)),keep=("title",),window="recover_weights")
        self.at(c,"d17:hold:4:end")
        self.at(c,"d17:shot:5")
        target=log_derivative_and_zeros(a)
        self.switch(c,target,keep=("title",),window="zero_singularities")
        self.finish(c,target)


class ExplicitFormula(RhythmBeat):
    def animate_timed(self,c):
        a=self.arrays;self.start(c,log_derivative_and_zeros(a))
        self.at(c,"d18:shot:1")
        self.switch(c,stage("full_weights","The Explicit Formula",
                            tex=r"\Lambda(n)",plot=weight_bars(a,n=16)),window="index_filter")
        self.at(c,"d18:extra:half")
        self.switch(c,stage("half_weights","The Explicit Formula",
                            tex=r"\psi_0(13)=\sum_{n<13}\Lambda(n)+\tfrac12\ln13",
                            plot=weight_bars(a,n=16,half_at=13)),
                    keep=("title",),morph=("plot",),window="half_at_jump")
        self.at(c,"d18:shot:2")
        self.switch(c,stage("vertical_contour","The Explicit Formula",
                            tex=r"-\frac{\zeta'(s)}{\zeta(s)}\frac{x^s}{s}",
                            plot=contour_plot(a),
                            note="Schematic contour; real and imaginary axes use different scales."),
                    keep=("title",),window="integration_filter")
        self.at(c,"d18:extra:path")
        self.switch(c,stage("shifted_contour","The Explicit Formula",
                            tex=r"\frac{1}{2\pi i}\int_{c-iT}^{c+iT}-\frac{\zeta'(s)}{\zeta(s)}\frac{x^s}{s}\,ds",
                            plot=contour_plot(a,shifted=True),
                            note="Schematic contour; real and imaginary axes use different scales."),
                    keep=("title","caption"),morph=("plot",),window="shift_contour")
        self.at(c,"d18:shot:3")
        terms=VGroup(eq_at(r"s=1:\quad x",.5,.36,.80,.10),
                     eq_at(r"s=\rho:\quad-\frac{x^\rho}{\rho}",.5,.53,.80,.12),
                     eq_at(r"s=0,\,-2,\,-4,\ldots:\quad\text{remaining corrections}",.5,.70,.85,.10))
        self.switch(c,stage("residues","The Explicit Formula",plot=terms),keep=("title",),
                    window="collect_residues")
        self.at(c,"d18:shot:4")
        self.switch(c,stage("complete_formula","The Explicit Formula",
                            plot=eq_at(EXPLICIT,.5,.47,.88,.23),
                            note="x > 1; zeros counted with multiplicity in symmetric height order."),
                    keep=("title",),window="explicit_formula")
        self.at(c,"d18:shot:5")
        target=explicit_formula_pair(a)
        self.switch(c,target,keep=("title",),window="isolate_pair")
        self.finish(c,target)


class ZeroWaves(RhythmBeat):
    def animate_timed(self,c):
        a=self.arrays;th=self.theme;rho=complex(a["zeros"][0]);self.start(c,explicit_formula_pair(a))
        self.at(c,"d19:shot:1")
        p,strip,edges,line,marks,heights=zero_overview(a,pair_only=True)
        left=VGroup(p.axes,strip,edges,line,marks,heights)
        place=eq_at(r"\rho=\beta+i\gamma,\quad\bar\rho=\beta-i\gamma",.73,.56,.38,.16)
        self.switch(c,stage("beta_gamma","Waves From Zeta Zeros",plot=VGroup(left,place),
                            note="Input axes use different scales."),window="identify_zero")
        self.at(c,"d19:shot:2")
        p=Plane((.5,.58),(-1.35,1.35),(-1.35,1.35),width=7,height=4.1,grid=True)
        z=-2**rho/rho
        pair=VGroup(p.arrow(z,color=th[PURPLE]),p.arrow(z.conjugate(),color=th[CYAN]))
        self.switch(c,stage("rotating_pair","Waves From Zeta Zeros",
                            tex=r"-\frac{x^\rho}{\rho}=-\frac{x^\beta}{\rho}e^{i\gamma\ln x}",plot=VGroup(p.axes,pair)),
                    keep=("title",),window="complex_power")
        # Update the actual conjugate corrections; fixed equal-unit viewport.
        pair=self.current["plot"][1]
        def rotate(group,alpha):
            x=2*np.exp(np.log(30)*alpha)
            z=-x**rho/rho
            group[0].become(p.arrow(z,color=th[PURPLE]))
            group[1].become(p.arrow(z.conjugate(),color=th[CYAN]))
        self.motion(c,UpdateFromAlphaFunc(pair,rotate,rate_func=linear),
                    window="rotate_contributions",seconds=4)
        self.at(c,"d19:shot:3")
        z=-60**rho/rho
        # Head-to-tail vector addition on the existing plane: the second
        # vector retains its length and direction as its tail moves to z.
        # The resulting gold arrow lies on the real axis.
        total=z+z.conjugate()
        translated=p.arrow(total,start=z,color=th[CYAN])
        resultant=p.arrow(total,color=th[GOLD])
        arrows=VGroup(p.arrow(z,color=th[PURPLE]),translated,resultant)
        target=stage("real_pair","Waves From Zeta Zeros",tex=PAIR,
                     plot=VGroup(p.axes.copy(),arrows))
        self.motion(c,Transform(pair[1],translated.copy()),FadeIn(resultant.copy()),
                    FadeOut(self.current["formula"]),FadeIn(target.objects["formula"]),
                    window="cancel_imaginary",seconds=2.0)
        self.current=install_anchor(self,target).objects
        self.check_layout(c,target.name,**self.current)
        self.at(c,"d19:extra:log")
        self.switch(c,stage("log_frequency","Waves From Zeta Zeros",tex=r"\frac{2x^\beta}{|\rho|}",
                            plot=wave_plot(a,logarithmic=True)),keep=("title",),window="logarithmic_waves")
        self.at(c,"d19:shot:4")
        self.at(c,"d19:extra:ordinary")
        self.switch(c,stage("ordinary_frequency","Waves From Zeta Zeros",tex=PAIR,
                            plot=wave_plot(a,logarithmic=False)),keep=("title",),
                    morph=("plot",),window="ordinary_x")
        self.at(c,"d19:shot:5")
        target=actual_zero_waves(a)
        # Same mathematical composition as the preceding view.
        self.finish(c,target)


class Reconstruction(RhythmBeat):
    def add_pairs(self,c,target,window):
        """On an unchanged viewport only the calculated sum curve moves."""
        old=self.current;new=target.objects
        self.motion(c,Transform(old["plot"][2],new["plot"][2]),
                    FadeOut(old["counter"]),FadeIn(new["counter"]),
                    window=window,seconds=1.8)
        self.current=install_anchor(self,target).objects
        self.check_layout(c,target.name,**self.current)

    def animate_timed(self,c):
        a=self.arrays;self.start(c,actual_zero_waves(a))
        self.at(c,"d20:shot:1")
        self.switch(c,reconstruction_stage(a,0,name="baseline"),window="smooth_baseline")
        self.at(c,"d20:shot:2")
        self.add_pairs(c,reconstruction_stage(a,1,name="one_pair"),"add_one")
        self.at(c,"d20:shot:3")
        self.add_pairs(c,reconstruction_stage(a,5,name="five_pairs"),"add_five")
        self.at(c,"d20:extra:twenty")
        self.add_pairs(c,reconstruction_stage(a,20,name="twenty_pairs"),"add_twenty")
        self.at(c,"d20:shot:4")
        self.switch(c,reconstruction_stage(a,20,zoom=True,name="zoom_at_thirteen"),
                    keep=("title","legend"),morph=("plot",),window="zoom_thirteen",seconds=2.0)
        self.at(c,"d20:extra:fifty")
        self.add_pairs(c,reconstruction_stage(a,50,zoom=True,name="fifty_pairs_local"),"add_fifty")
        self.at(c,"d20:shot:5")
        comparison=reconstruction_stage(a,50,zoom=True,compare=True,name="midpoint")
        self.motion(c,FadeIn(comparison.objects["plot"][3][-1]),
                    FadeOut(self.current["counter"]),FadeIn(comparison.objects["counter"]),
                    window="compare_midpoint")
        self.current=install_anchor(self,comparison).objects
        self.check_layout(c,comparison.name,**self.current)
        self.at(c,"d20:shot:6")
        target=reconstructed_staircase(a)
        self.switch(c,target,keep=("title","legend"),morph=("plot",),window="return_to_opening",seconds=2)
        self.finish(c,target)


class WhyHalfMatters(RhythmBeat):
    def animate_timed(self,c):
        a=self.arrays;th=self.theme;rho=complex(a["zeros"][0]);self.start(c,reconstructed_staircase(a))
        self.at(c,"d21:shot:1")
        p,strip,edges,line,marks,heights=zero_overview(a,pair_only=True)
        self.switch(c,stage("actual_half","Why One Half Matters",
                            tex=r"\beta=\frac12,\quad |x^\rho|=\sqrt{x}",
                            plot=VGroup(strip,p.axes,edges,line,marks,heights),
                            note="Input axes use different scales."),window="actual_half")
        self.at(c,"d21:shot:2")
        fake=VGroup(*[p.dot(b+1j*t,th["hypothetical_warning"]) for b in (.25,.75) for t in (rho.imag,-rho.imag)])
        self.switch(c,stage("hypothetical_quartet","Why One Half Matters",
                            tex=r"\beta=\frac34\quad\text{(hypothetical)}",
                            plot=VGroup(strip.copy(),p.axes.copy(),edges.copy(),line.copy(),fake),
                            note="Red points are hypothetical, not actual zeros; input axes use different scales."),
                    keep=("title",),window="hypothetical_zeros")
        self.at(c,"d21:shot:3")
        self.switch(c,stage("growth_ratios","Why One Half Matters",
                            tex=r"10\,000^{1/2}=100,\qquad 10\,000^{3/4}=1000",
                            plot=growth_plot(),note="Log-log axes; normalized individual envelopes, not prime errors."),
                    keep=("title",),window="growth_comparison")
        self.at(c,"d21:shot:4")
        self.switch(c,stage("infinite_sum","Why One Half Matters",
                            plot=eq_at(r"-\sum_\rho\frac{x^\rho}{\rho}",.5,.51,.80,.23),
                            note="An individual term bound does not bound the infinite sum."),
                    keep=("title",),window="sum_warning")
        self.at(c,"d21:extra:theorem")
        self.switch(c,stage("equivalent_bound","Why One Half Matters",
                            plot=VGroup(eq_at(r"\mathrm{RH}\ \Longleftrightarrow",.5,.36,.84,.12),
                                eq_at(r"\psi(x)=x+O(x^{1/2+\varepsilon})",.5,.53,.86,.15),
                                eq_at(r"\text{for every fixed }\varepsilon>0",.5,.70,.80,.10)),
                            note="O means an eventual bound by a constant multiple."),
                    keep=("title",),window="equivalence")
        self.at(c,"d21:extra:log_bound")
        target=bounded_fluctuation(a)
        self.switch(c,target,keep=("title",),window="return_to_counts")
        self.at(c,"d21:shot:5")
        self.finish(c,target)
