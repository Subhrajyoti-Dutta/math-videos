"""Narration-aligned Chapter 4: from prime powers to the hidden rhythm."""
import numpy as np
from manim import (VGroup,Line,Dot,FadeIn,FadeOut,Transform,Create,UpdateFromAlphaFunc,linear,
                   TransformFromCopy,TransformMatchingTex,ReplacementTransform,AnimationGroup,LaggedStart,UP,DOWN,RIGHT)
from shared.core.anchors import install_anchor
from shared.core.theme import load_theme
from shared.core.layout import normalized_point,place_in_box,FRAME_WIDTH
from shared.components.visuals import math_label,plot_axes
from shared.mathematics.distributions import chebyshev_values,step_vertices
from chapter_two import ConnectedBeat
from chapter_one_layout import chapter_card,eq_at,heading,caption,text_at,graph
from chapter_three_layout import critical_line_and_pair,Plane,zero_overview
from chapter_four_layout import (
    GOLD,CYAN,PURPLE,EXPLICIT,PAIR,DERIVATIVE,PRODUCT,stage,fit_plot,
    counting_panels,weight_bars,staircase_plot,weighted_count_and_product,
    product_rows,log_derivative_and_zeros,contour_plot,explicit_formula_pair,
    wave_plot,actual_zero_waves,reconstruction_stage,reconstructed_staircase,
    growth_plot,bounded_fluctuation,weighted_psi_chart,psi_axis_labels,psi_curve_on_axis,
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

    def sequence(self,c,phases,*,window,seconds=None):
        """Allocate measured frames to semantic phases, not overlapping slides.

        Each phase is a callable or a tuple of simultaneous animations.
        Use all available narration time unless a shorter budget is deliberate.
        """
        start=c.cursor
        upcoming=[e.frame for e in c.schedule.events if e.frame>start and e.id not in c.marks]
        stop=min([c.schedule.frames-3,*upcoming])
        if seconds is not None:
            stop=min(stop,start+round(seconds*c.schedule.fps))
        if stop-start<len(phases):
            raise ValueError(f"Insufficient motion budget for {window}: {stop-start} frames")
        for i,phase in enumerate(phases,1):
            animations=phase() if callable(phase) else phase
            end=start+round((stop-start)*i/len(phases))
            c.play_until(end,*animations)
        self.review_motion(c,window,start)

    def commit_view(self,c,anchor):
        self.current=install_anchor(self,anchor).objects
        self.check_layout(c,anchor.name,**self.current)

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



def derivation(name,title,*rows,note=None):
    """Readable successive equations, with a fixed shared safe-area grid."""
    return stage(name,title,plot=VGroup(*[
        eq_at(tex,.5,.30+i*.48/max(1,len(rows)-1),.84,min(.13,.36/len(rows)))
        for i,tex in enumerate(rows)]),note=note)


def equation(*parts,y=.46,w=.83,h=.20):
    """Independently matchable TeX tokens with consistent shared typography."""
    return place_in_box(math_label(*parts,roles={r"\ln p":GOLD,r"p^{-s}":CYAN,
                         r"p^s":CYAN,r"\ln 2":GOLD,r"\ln 3":GOLD}).scale(1.35),
                        (.5,y),(w,h))


class MappedEquationTransform(AnimationGroup):
    """Match TeX operands without Manim's fragile FadeTransformPieces key_map.

    Manim 0.20.1 implements explicit key_map entries as FadeTransformPieces,
    which requires equal family sizes during ghost_to. A reciprocal and a
    logarithm generally have different nested glyph counts. Pair tokens
    explicitly and let ordinary Transform align each pair's point data.
    Unchanged operands keep their identity; only genuinely new/removed
    tokens fade. Keep the pristine target as the settled equation.
    """
    def __init__(self,source,target,*,key_map=None):
        self.source_equation=source
        self.target_equation=target
        old=list(TransformMatchingTex.get_mobject_parts(source))
        new=list(TransformMatchingTex.get_mobject_parts(target))
        self.target_copies=[]
        animations=[]
        # Explicit semantic substitutions take precedence over identical
        # spelling. Match repeated tokens in their actual reading order.
        for source_key,target_key in (key_map or {}).items():
            left=next((x for x in old if x.tex_string==source_key),None)
            right=next((x for x in new if x.tex_string==target_key),None)
            if left is None or right is None:
                raise ValueError(f"Unknown explicit TeX mapping: {source_key!r} -> {target_key!r}")
            old.remove(left);new.remove(right)
            animations.append(Transform(left,right))
        for left in old[:]:
            right=next((x for x in new if x.tex_string==left.tex_string),None)
            if right is not None:
                old.remove(left);new.remove(right)
                animations.append(Transform(left,right))
        animations.extend(FadeOut(x) for x in old)
        for right in new:
            copied=right.copy()
            self.target_copies.append(copied)
            animations.append(FadeIn(copied))
        super().__init__(*animations,lag_ratio=0)

    def clean_up_from_scene(self,scene):
        # Follow TransformMatchingTex's cleanup contract: restore the source
        # before discarding it, then install the untouched target exactly.
        for anim in self.animations:
            anim.interpolate(0)
        scene.remove(self.mobject,self.source_equation,*self.target_copies)
        scene.add(self.target_equation)


def fraction_parts(top,bottom,*,x=.5,y=.52,w=.68,h=.24):
    """Numerator and denominator are separate semantic animation objects."""
    colors={r"\ln p":GOLD,r"\ln 2":GOLD,r"\ln 3":GOLD,r"p^{-s}":CYAN,r"p^s":CYAN}
    num=math_label(*top,roles=colors)
    den=math_label(*bottom,roles=colors)
    line=Line(LEFT_POINT,RIGHT_POINT,color=load_theme()["text"],stroke_width=2.2)
    line.set_length(max(num.width,den.width)+.18)
    group=VGroup(num,line,den).arrange(DOWN,buff=.10)
    place_in_box(group,(x,y),(w,h))
    return group


LEFT_POINT=np.array([-1.,0.,0.])
RIGHT_POINT=np.array([1.,0.,0.])


def derivative_fraction_row(prime,top,bottom,*,y=.48):
    """Treat the operator and fraction as one centred, baseline-aligned row.

    Independent numerator/denominator objects are retained for algebraic
    cancellation. Position the fraction by its actual width, not by an
    absolute right-hand column that leaves empty space as terms contract.
    """
    lhs=math_label(r"-\frac{d}{ds}",r"\ln",rf"F_{prime}(s)","=").scale(1.35)
    frac=fraction_parts(top,bottom,w=.60,h=.22)
    frac.next_to(lhs,RIGHT,buff=.23)
    # Align the fraction rule with the middle of the equals sign.
    frac.shift(UP*(lhs[-1].get_center()[1]-frac[1].get_center()[1]))
    row=VGroup(lhs,frac)
    place_in_box(row,(.5,y),(.84,.24))
    return lhs,frac


def fraction_change(old,new):
    """Match the actual factors, keep the fraction bar, replace only operands."""
    return (TransformMatchingTex(old[0],new[0]),
            Transform(old[1],new[1]),
            TransformMatchingTex(old[2],new[2]))


def fraction_adopt(old,new):
    return VGroup(new[0],old[1],new[2])


def series_row(p,*,y=.52):
    """Three separate fractions, making the coefficient-copy operation visible."""
    parts=[];fracs=[]
    for k in (1,2,3):
        f=fraction_parts((rf"\ln {p}",),(rf"{p**k}^s",),w=.20,h=.19)
        fracs.append(f);parts.append(f)
        parts.append(math_label("+"))
    parts.append(math_label(r"\cdots"))
    group=VGroup(*parts).arrange(RIGHT,buff=.25)
    place_in_box(group,(.5,y),(.82,.20))
    return group,fracs


class WeightedPrimeCount(RhythmBeat):
    def animate_timed(self,c):
        a=self.arrays;th=self.theme;gold=th[GOLD]
        self.start(c,critical_line_and_pair(a))
        c.wait_until(3)
        card=chapter_card(4,"The Hidden Rhythm")
        c.play_until("revision:blank:end",*[FadeOut(m) for m in self.current.values()])
        c.play_until(c.cursor+round(.6*c.schedule.fps),FadeIn(card))
        end=c.schedule.event("revision:card:end").frame
        c.wait_until(end-round(.6*c.schedule.fps))
        c.play_until("revision:card:end",FadeOut(card))
        self.current={}
        title="Weighted Prime Counts"

        self.at(c,"d16:shot:1")
        ordinary=stage("ordinary",title,tex=r"\pi(x)",plot=staircase_plot(a,limit=12,weighted=False))
        o=ordinary.objects
        self.sequence(c,[(FadeIn(o["title"]),FadeIn(o["formula"]),FadeIn(o["plot"][0])),
                         (Create(o["plot"][1],rate_func=linear),)],
                      window="ordinary_trace",seconds=8)
        self.commit_view(c,ordinary)

        # The next three cues share ONE ruler. No cross-topology Transform.
        self.at(c,"d16:shot:2")
        barsplot=weight_bars(a)
        axis,bars,labs=barsplot
        indices=VGroup(*[labs[2*i] for i in range(8)])
        prime_indices=(0,1,3,5)  # integer slots 2,3,5,7
        old=self.current
        self.sequence(c,[(FadeOut(old["formula"]),FadeOut(old["plot"])),
                         (FadeIn(axis),FadeIn(indices)),
                         (LaggedStart(*[Create(bars[i]) for i in prime_indices],lag_ratio=.32),
                          LaggedStart(*[FadeIn(labs[2*i+1]) for i in prime_indices],lag_ratio=.32))],
                      window="prime_bars",seconds=9)

        self.at(c,"d16:shot:3")
        # Copy the actual bar (and its weight), rather than fabricating a morph.
        phases=[]
        for src,dst in ((0,2),(0,6),(1,7)):
            phases.append((TransformFromCopy(bars[src],bars[dst]),
                           TransformFromCopy(labs[2*src+1],labs[2*dst+1])))
        self.sequence(c,phases,window="echoes",seconds=9)

        self.at(c,"d16:shot:4")
        rule=eq_at(r"\Lambda(p^k)=\ln p,\qquad \Lambda(6)=0",.5,.18,.82,.11)
        self.sequence(c,[(FadeIn(bars[4]),FadeIn(labs[9])),(FadeIn(rule),)],
                      window="weights",seconds=5)
        self.commit_view(c,stage("weights",title,plot=barsplot,tex=r"\Lambda(p^k)=\ln p,\qquad \Lambda(6)=0"))

        self.at(c,"d16:shot:5")
        old=self.current;left=old["plot"];left_target=left.copy()
        place_in_box(left_target,(.265,.61),(.40,.48))
        # Two independent diagrams. The bars stay where they are; the
        # staircase is drawn in its own coordinate system, never from bars.
        chart=weighted_psi_chart(a,limit=12)
        place_in_box(chart,(.735,.61),(.40,.48))
        ax,labs,exact=chart
        point=lambda x,y: ax.c2p(5*x,5*y)
        left_title=text_at("Individual weights",.265,.32,.38,.065)
        right_title=text_at("Running total",.735,.32,.38,.065)
        formula=eq_at(r"\psi(x)=\sum_{n\le x}\Lambda(n)",.5,.18,.82,.11)
        cursor=Dot(point(0,0),radius=.065,color=th[CYAN]).set_z_index(5)
        values=chebyshev_values(np.arange(13),a["prime_power_events"])
        counters=[text_at(f"Total at {n}: {values[n]:.2f}",.735,.90,.38,.045,
                          size="caption",role=CYAN) for n in range(13)]
        phases=[(FadeOut(old["formula"]),Transform(left,left_target)),
                (FadeIn(ax),FadeIn(labs),FadeIn(left_title),FadeIn(right_title),
                 FadeIn(cursor),FadeIn(formula),FadeIn(counters[0]))]
        segments=VGroup()
        for n in range(1,13):
            previous=float(values[n-1]);total=float(values[n])
            horizontal=Line(point(n-1,previous),point(n,previous),color=gold,stroke_width=3)
            segments.add(horizontal)
            phases.append(lambda line=horizontal,n=n,previous=previous:
                          (Create(line,rate_func=linear),
                           cursor.animate(rate_func=linear).move_to(point(n,previous)),
                           FadeOut(counters[n-1])))
            if total>previous+1e-10:
                jump=Line(point(n,previous),point(n,total),color=gold,stroke_width=3)
                segments.add(jump)
                phases.append(lambda n=n,jump=jump,total=total:
                              (Create(jump,rate_func=linear),
                               cursor.animate(rate_func=linear).move_to(point(n,total)),
                               FadeIn(counters[n])))
            else:
                phases.append((FadeIn(counters[n]),))
        self.sequence(c,phases,window="accumulate")
        # Replace the individually drawn segments by the identical numerical
        # path, then keep that path live throughout the viewport expansion.
        self.remove(*segments);self.add(exact)
        self.remove(ax,labs,exact);self.add(chart)
        self.check_layout(c,"cumulative_weighted_count",title=old["title"],formula=formula,
                          panel_names=VGroup(left_title,right_title),
                          diagram=VGroup(left,chart,cursor),total=counters[-1])

        self.at(c,"d16:shot:6")
        full_small=weighted_psi_chart(a,limit=12)
        scale=full_small[0].x_axis.get_length()/ax.x_axis.get_length()
        psi_name=text_at("Chebyshev's psi function",.5,.18,.86,.075)
        # First promote the *same* chart from the right panel. Then expand
        # the domain continuously, recomputing exact step vertices per frame.
        events=[(int(q),float(np.log(p))) for q,p,k in a["prime_power_events"] if q<=60]
        def expand_domain(curve,alpha):
            limit=12+48*alpha
            curve.become(psi_curve_on_axis(a,ax,limit,events=events))
        # Build target labels after the chart has reached its new geometry.
        trend=stage("trend",title,tex=r"\psi(x)/x\to1",
                    plot=weighted_psi_chart(a,limit=60,trend=True))
        final_labels=trend.objects["plot"][1]
        trend_line=trend.objects["plot"][3]
        final_formula=trend.objects["formula"]
        self.sequence(c,[(FadeOut(left),FadeOut(left_title),FadeOut(right_title),
                          FadeOut(cursor),FadeOut(counters[-1]),
                          Transform(formula,psi_name)),
                         (chart.animate.scale(scale,about_point=ax.c2p(0,0)).shift(full_small[0].c2p(0,0)-ax.c2p(0,0)),),
                         (FadeOut(labs),),
                         (UpdateFromAlphaFunc(exact,expand_domain,rate_func=linear),),
                         (FadeIn(final_labels),Create(trend_line,rate_func=linear),
                          Transform(formula,final_formula))],
                      window="trend")
        self.commit_view(c,trend)

        self.at(c,"d16:extra:product")
        target=weighted_count_and_product(a);new=target.objects
        self.sequence(c,[(FadeOut(self.current["formula"]),
                          Transform(self.current["plot"],new["plot"][0])),
                         (FadeIn(new["plot"][1]),)],window="return_to_product")
        self.commit_view(c,target)
        self.finish(c,target)


class LogDerivative(RhythmBeat):
    def animate_timed(self,c):
        a=self.arrays;th=self.theme
        self.start(c,weighted_count_and_product(a))
        title=heading("The Arithmetic Hidden in Zeta")
        context=equation(r"\zeta(s)","=",r"\prod_p",r"(1-p^{-s})^{-1}",y=.19,h=.11)
        main=equation(r"F_p(s)","=",r"(1-p^{-s})^{-1}",y=.46)
        domain=caption("Real part of s greater than 1.",role="muted")
        self.at(c,"d17:shot:1")
        old=self.current
        self.sequence(c,[(FadeOut(old["title"]),FadeOut(old["plot"][0]),
                          Transform(old["plot"][1],old["plot"][1].copy().move_to(context))),
                         (FadeOut(old["plot"][1]),),
                         (FadeIn(title),FadeIn(context),FadeIn(main),FadeIn(domain))],
                      window="one_factor",seconds=7)
        self.check_layout(c,"generic_factor",title=title,context=context,equation=main,caption=domain)

        self.at(c,"d17:shot:2")
        log_context=equation(r"\ln",r"\zeta(s)","=",r"\sum_p",r"\ln F_p(s)",y=.19,h=.11)
        logged=equation(r"\ln",r"F_p(s)","=","-",r"\ln",r"(1-p^{-s})",y=.46)
        self.sequence(c,[(MappedEquationTransform(main,logged,key_map={r"(1-p^{-s})^{-1}":r"(1-p^{-s})"}),),
                         (MappedEquationTransform(context,log_context,key_map={r"\prod_p":r"\sum_p",r"(1-p^{-s})^{-1}":r"\ln F_p(s)"}),)],
                      window="take_log",seconds=6)
        main=logged;context=log_context

        self.at(c,"d17:shot:3")
        # Show the elementary derivative directly, in the owner's preferred
        # order. The same p^{-s} and ln p tokens remain identifiable.
        slope=equation(r"\frac{d}{ds}",r"p^{-s}","=","-",r"p^{-s}",r"\cdot",r"\ln p",
                       y=.72,h=.13)
        applied=equation(r"-\frac{d}{ds}",r"\ln",r"F_p(s)","=",
                         r"\frac{d}{ds}",r"\ln",r"(1-p^{-s})",y=.46)
        lhs,initial=derivative_fraction_row("p",(r"(1-p^{-s})'",),("1","-",r"p^{-s}"))
        lhs_substituted,frac=derivative_fraction_row("p",(r"p^{-s}",r"\cdot",r"\ln p"),
                                                   ("1","-",r"p^{-s}"))

        def split_derivative():
            # Re-parent existing visible tokens without changing their
            # geometry. The equation halves have independent identities.
            left=VGroup(*applied[:4]);right=VGroup(*applied[4:])
            self.remove(applied);self.add(left,right)
            return (ReplacementTransform(left,lhs),
                    ReplacementTransform(right,initial))

        def substitute_inner():
            # Keep the bar and denominator; replace only the differentiated
            # numerator. The direct derivative result stays on screen.
            return (Transform(lhs,lhs_substituted),ReplacementTransform(initial[0],frac[0]),
                    Transform(initial[1],frac[1]),
                    TransformMatchingTex(initial[2],frac[2]))

        self.sequence(c,[(TransformMatchingTex(main,applied),FadeIn(slope)),
                         split_derivative,
                         substitute_inner,
                         (FadeOut(slope),)],
                      window="chain_rule")
        frac=fraction_adopt(initial,frac)
        # Keep the exact settled fraction as three individually animated
        # objects, not a stale parent containing the pre-transform children.
        self.remove(initial,*initial.get_family(),*frac.get_family())
        self.add(*frac)
        self.check_layout(c,"chain_rule",title=title,context=context,operator=lhs,
                          fraction=frac,caption=domain)

        self.at(c,"d17:shot:4")
        lhs_multiplied,multiplied=derivative_fraction_row("p",
            (r"p^{-s}",r"p^s",r"\cdot",r"\ln p"),(r"p^s","-",r"p^{-s}",r"p^s"))
        lhs_reduced,reduced=derivative_fraction_row("p",(r"\ln p",),(r"p^s","-","1"))
        cancellation=equation(r"p^{-s}",r"p^s","=","1",y=.73,h=.11)
        marks=VGroup()
        for pair in (VGroup(*multiplied[0][:2]),VGroup(*multiplied[2][2:4])):
            marks.add(Line(pair.get_left()+DOWN*.13,pair.get_right()-DOWN*.13,
                           color=th["hypothetical_warning"],stroke_width=3))
        def reduce_factors():
            return (Transform(lhs,lhs_reduced),*fraction_change(fraction_adopt(frac,multiplied),reduced),FadeOut(marks))
        self.sequence(c,[(lambda: (Transform(lhs,lhs_multiplied),*fraction_change(frac,multiplied))),
                         (FadeIn(cancellation),Create(marks)),
                         reduce_factors],
                      window="cancel_powers")
        frac=fraction_adopt(frac,reduced)
        self.check_layout(c,"reduced_fraction",title=title,context=context,operator=lhs,
                          fraction=frac,note=cancellation,caption=domain)

        self.at(c,"d17:shot:5")
        lhs2,two=derivative_fraction_row("2",(r"\ln 2",),("2^s","-","1"))
        lhs_geo,geo=derivative_fraction_row("2",(r"2^{-s}",r"\cdot",r"\ln 2"),("1","-",r"2^{-s}"))
        ratio=equation("q","=",r"2^{-s}",y=.73,h=.11)
        self.sequence(c,[(FadeOut(cancellation),TransformMatchingTex(lhs,lhs2),*fraction_change(frac,two)),
                         lambda: (Transform(lhs2,lhs_geo),*fraction_change(fraction_adopt(frac,two),geo)),
                         (FadeIn(ratio),)],window="substitute_two")
        frac=fraction_adopt(frac,geo)
        self.check_layout(c,"specialized_fraction",title=title,context=context,operator=lhs2,
                          fraction=frac,note=ratio,caption=domain)

        self.at(c,"d17:shot:6")
        factored=equation(r"\ln 2","(",r"\frac1{2^s}","+",r"\frac1{4^s}","+",r"\frac1{8^s}","+",r"\cdots",")",
                          y=.39,h=.17)
        row2,fs2=series_row(2,y=.68)
        other_parts=[row2[i] for i in (1,3,5,6)]
        geometric=equation(r"\frac q{1-q}","=","q","+",r"q^2","+",r"q^3","+",r"\cdots",
                           y=.72,h=.13)
        def expand_geometric():
            # Separate the coefficient from the fraction before mapping its
            # geometric part to the first three explicit powers. The log 2
            # token moves as itself, not as a generic outline.
            coefficient=frac[0][-1]
            rest=VGroup(*frac[0][:-1],frac[1],frac[2])
            self.remove(frac,*frac.get_family());self.add(coefficient,rest)
            return (ReplacementTransform(coefficient,factored[0]),
                    ReplacementTransform(rest,VGroup(*factored[1:])),
                    FadeOut(lhs2),FadeOut(geometric))
        self.sequence(c,[(TransformMatchingTex(ratio,geometric),),
                         expand_geometric,
                         (FadeIn(VGroup(*other_parts,*[f[1] for f in fs2],*[f[2] for f in fs2])),),
                         *[(TransformFromCopy(factored[0],f[0]),) for f in fs2]],
                      window="geometric_echoes")
        self.remove(*factored.get_family());self.add(factored)
        self.check_layout(c,"expanded_two",title=title,context=context,factored=factored,row=row2,caption=domain)

        self.at(c,"d17:shot:7")
        # Keep the first row; duplicate its structure for the next prime.
        self.remove(*row2.get_family());self.add(row2)
        row2_target=row2.copy().move_to(normalized_point(.5,.39))
        row3,fs3=series_row(3,y=.64)
        self.sequence(c,[(FadeOut(factored),),
                         (Transform(row2,row2_target),),
                         (TransformFromCopy(row2,row3),)],
                      window="repeat_three",seconds=7)

        self.at(c,"d17:shot:8")
        generic=equation(r"\frac{\ln p}{p^s}","+",r"\frac{\ln p}{p^{2s}}","+",
                         r"\frac{\ln p}{p^{3s}}","+",r"\cdots",y=.50,h=.20)
        general=equation(r"\sum_{k\ge1}",r"\frac{\ln p}{p^{ks}}","=",r"\frac{\ln p}{p^s-1}",y=.57)
        def generalize_row():
            return (FadeOut(row3),
                    *[ReplacementTransform(fs2[i],generic[2*i]) for i in range(3)],
                    *[ReplacementTransform(row2[i],generic[i]) for i in (1,3,5,6)])
        def collect_general():
            self.remove(row2,*row2.get_family(),*generic.get_family());self.add(generic)
            return (TransformMatchingTex(generic,general),)
        self.sequence(c,[generalize_row,collect_general],
                      window="all_primes",seconds=6)

        self.at(c,"d17:shot:9")
        # Keep the general prime contribution in the sum; the left side
        # changes by the logarithmic derivative rule.
        summed=equation(r"-\frac{d}{ds}\ln\zeta(s)","=",r"\sum_p",r"\frac{\ln p}{p^s-1}",y=.48)
        identity=equation(r"-\frac{\zeta'(s)}{\zeta(s)}","=",r"\sum_p",r"\frac{\ln p}{p^s-1}",y=.48)
        self.sequence(c,[(TransformMatchingTex(general,summed),),
                         (TransformMatchingTex(summed,identity),)],
                      window="sum_log_derivative",seconds=9)

        self.at(c,"d17:shot:10")
        # Align the denominator n^s of each actual term with its integer slot.
        # Copy its numerator down to the physical weight bar.
        barsplot=weight_bars(a)
        place_in_box(barsplot,(.5,.68),(.84,.37))
        axis,bars,labs=barsplot
        top=equation(DERIVATIVE,y=.19,h=.12)
        powers={int(q):int(p) for q,p,k in a["prime_power_events"] if q<=9}
        terms=[]
        for n in range(2,10):
            x=float(bars[n-2].get_center()[0])/FRAME_WIDTH+.5
            numerator=rf"\ln {powers[n]}" if n in powers else "0"
            terms.append(fraction_parts((numerator,),(rf"{n}^s",),x=x,y=.38,w=.085,h=.15))
        indices=VGroup(*[labs[2*i] for i in range(8)])
        phases=[(FadeOut(context),FadeOut(identity)),(FadeIn(top),FadeIn(axis),FadeIn(indices)),
                (LaggedStart(*[FadeIn(term) for term in terms],lag_ratio=.12),)]
        for i,term in enumerate(terms):
            phases.append((TransformFromCopy(term[0],labs[2*i+1]),
                           Create(bars[i]) if i!=4 else FadeIn(bars[i])))
        self.sequence(c,phases,window="recover_weights")
        self.check_layout(c,"ordered_prime_weights",title=title,formula=top,
                          terms=VGroup(*terms),diagram=barsplot,caption=domain)

        self.at(c,"d17:shot:11")
        rho=complex(a["zeros"][0])
        plane=Plane((.73,.57),(-.25,1.25),(-22,22),width=4.0,height=3.55,
                    xticks=(.5,1),yticks=(-20,20),compressed=True)
        dot=plane.dot(rho,th[PURPLE],radius=.085)
        reflected=plane.dot(rho.conjugate(),th[PURPLE])
        name=eq_at(r"\rho\approx0.5+14.1347i",.26,.44,.38,.13)
        definition=eq_at(r"\zeta(\rho)=0",.26,.64,.34,.13)
        zero_view=stage("define_rho","The Arithmetic Hidden in Zeta",
                        tex=r"\rho:\ \text{a nontrivial zero}",
                        plot=VGroup(plane.axes,dot,reflected,name,definition),
                        note="Complex input plane; different axis scales.").objects
        self.sequence(c,[(FadeOut(top),FadeOut(barsplot),FadeOut(VGroup(*terms)),FadeOut(domain)),
                         (Create(plane.axes),FadeIn(zero_view["formula"]),FadeIn(zero_view["caption"])),
                         (FadeIn(dot,scale=1.5),FadeIn(reflected)),
                         (FadeIn(name),FadeIn(definition))],window="define_rho")
        self.check_layout(c,"define_rho",title=title,formula=zero_view["formula"],
                          plot=zero_view["plot"],caption=zero_view["caption"])

        self.at(c,"d17:shot:12")
        local=equation(r"\zeta(s)","=",r"(s-\rho)^m",r"g(s)",y=.36)
        derivative=equation(r"-\frac{\zeta'(s)}{\zeta(s)}","=",
                            r"-\frac{m(s-\rho)^{m-1}}{(s-\rho)^m}",
                            r"-\frac{g'(s)}{g(s)}",y=.58)
        simplified=equation(r"-\frac{\zeta'(s)}{\zeta(s)}","=",r"-\frac m{s-\rho}",
                            r"-\frac{g'(s)}{g(s)}",y=.58)
        regular=text_at("g is analytic and nonzero near the zero.",.5,.78,.85,.07,role="muted")
        self.sequence(c,[(FadeOut(zero_view["plot"]),FadeOut(zero_view["formula"]),FadeOut(zero_view["caption"])),
                         (FadeIn(local),FadeIn(regular)),
                         (FadeIn(derivative),),
                         (TransformMatchingTex(derivative,simplified),)],
                      window="local_factor")
        self.check_layout(c,"local_zero",title=title,factor=local,equation=simplified,note=regular)

        self.at(c,"d17:extra:bridge")
        target=log_derivative_and_zeros(a)
        t=target.objects
        self.sequence(c,[(FadeOut(title),FadeOut(local),FadeOut(regular),FadeOut(simplified)),
                         (FadeIn(t["title"]),FadeIn(t["formula"]),FadeIn(t["caption"]),
                          FadeIn(t["plot"][0]),Create(t["plot"][1][0]),FadeIn(t["plot"][1][1]))],
                      window="zero_bridge")
        self.commit_view(c,target)
        self.finish(c,target)



def counting_marker(arrays,chart,x,*,midpoint=False):
    th=load_theme();ax=chart[0]
    value=float(chebyshev_values([x],arrays["prime_power_events"],midpoint=midpoint)[0])
    point=ax.c2p(5*x,5*value)
    return VGroup(Line(ax.c2p(5*x,0),point,color=th[CYAN],stroke_width=2),
                  Dot(point,color=th[CYAN],radius=.075).set_z_index(4))


class ExplicitFormula(RhythmBeat):
    """One canonical narration beat, independently rendered in six parts.

    Boundary factories construct fresh, identical settled anchors; they
    never replay a preceding scene. Original cue IDs and narration stay
    unchanged. The render schedule owns the exact contiguous frame ranges.
    """
    TITLE="The Bridge Between Two Worlds"
    part=None

    def commit_view(self,c,anchor):
        super().commit_view(c,anchor)
        self._settled_anchor=anchor

    def animate_timed(self,c):
        if self.part is None:
            # Retained for diagnostic use with the original unsplit plan.
            self.start(c,log_derivative_and_zeros(self.arrays))
            for part in "abcdef":
                getattr(self,"_part_"+part)(c)
            return
        previous={"a":None,"b":4,"c":7,"d":10,"e":13,"f":16}[self.part]
        entry=(log_derivative_and_zeros(self.arrays) if previous is None
               else getattr(self,f"_boundary_{previous}")())
        self.start(c,entry)
        getattr(self,"_part_"+self.part)(c)
        if self.part!="f":
            self.finish(c,self._settled_anchor)

    def view(self,c,name,*objects,formula=None,note=None):
        """Retire the old content before drawing a new mathematical view."""
        target=stage(name,self.TITLE,plot=VGroup(*objects),note=note,
                     **({"formula":formula} if formula is not None else {}))
        if c is None:
            return target
        self.sequence(c,[(FadeOut(VGroup(*self.current.values())),),
                         (FadeIn(target.objects["title"]),
                          *[FadeIn(obj) for key,obj in target.objects.items() if key!="title"])],
                      window=name,seconds=4)
        self.commit_view(c,target)
        return target

    def chain(self,c,name,steps,*,context=(),end=(),note=None,maps=None):
        """Transform equation tokens in place, retaining separate context."""
        maps=maps or {}
        target=stage(name,self.TITLE,plot=VGroup(*context,steps[-1],*end),note=note)
        if c is None:
            return target
        phases=[(FadeOut(VGroup(*self.current.values())),),
                (FadeIn(target.objects["title"]),FadeIn(steps[0]),
                 *[FadeIn(m) for m in context])]
        for i,(before,after) in enumerate(zip(steps,steps[1:])):
            phases.append((MappedEquationTransform(before,after,key_map=maps.get(i)),))
        if end:
            phases.append(tuple(FadeIn(m) for m in end))
        if note:
            phases.append((FadeIn(target.objects["caption"]),))
        self.sequence(c,phases,window=name)
        self.commit_view(c,target)
        return target

    def eq(self,*parts,y=.49,w=.84,h=.15):
        return equation(*parts,y=y,w=w,h=h)

    def small_chart(self,x,midpoint=False):
        chart=weighted_psi_chart(self.arrays,limit=12)
        place_in_box(chart,(.5,.57),(.78,.45))
        return chart,counting_marker(self.arrays,chart,x,midpoint=midpoint)


    def _boundary_4(self,c=None):
        a=self.arrays;th=self.theme;rho=complex(a["zeros"][0]);title=self.TITLE
        if c is not None:
            self.at(c,"d18:shot:4")
        from manim import Polygon
        # For c=1 plot the actual coefficient of i, namely -t/(1+t^2).
        ax=plot_axes(x_range=[-4,4,2],y_range=[-.65,.65,.5],x_length=5.1,y_length=2.2)
        t=np.linspace(-4,4,401)
        curve=graph(ax,t,-t/(1+t*t),th[CYAN],2.7)
        lobes=VGroup()
        for sign in (-1,1):
            u=np.linspace(0,sign*4,161)
            vertices=[ax.c2p(0,0),*[ax.c2p(v,-v/(1+v*v)) for v in u],ax.c2p(sign*4,0)]
            lobes.add(Polygon(*vertices,stroke_width=0,fill_color=th[CYAN] if sign>0 else th[PURPLE],
                              fill_opacity=.22))
        odd=VGroup(ax,lobes,curve)
        place_in_box(odd,(.5,.69),(.50,.28))
        odd_label=eq_at(r"-\frac{t}{1+t^2}:\ \text{odd}\quad(c=1)",.5,.87,.62,.07)
        context=eq_at(r"y=1,\quad s=c+it,\quad ds=i\,dt",.5,.20,.84,.10)
        steps=[
            self.eq(r"K_T(1)","=",r"\frac1{2\pi i}",r"\int_{c-iT}^{c+iT}\frac1s\,ds",y=.40),
            self.eq(r"K_T(1)","=",r"\frac1{2\pi}",r"\int_{-T}^{T}\frac1{c+it}\,dt",y=.40),
            self.eq(r"K_T(1)","=",r"\frac1{2\pi}",r"\int_{-T}^{T}\frac{c-it}{c^2+t^2}\,dt",y=.40),
            self.eq(r"K_T(1)","=",r"\frac1{2\pi}",r"\int_{-T}^{T}\frac{c}{c^2+t^2}\,dt",y=.40),
            self.eq(r"K_T(1)","=",r"\frac1{2\pi}",r"\left[\arctan(t/c)\right]_{-T}^{T}",y=.40),
            self.eq(r"K_T(1)","=",r"\frac{\arctan(T/c)}{\pi}",y=.40),
            self.eq(r"\lim_{T\to\infty}K_T(1)","=",r"\frac{\pi/2}{\pi}","=",r"\frac12",y=.40),
        ]
        target=stage("kernel_half",title,plot=VGroup(context,steps[-1],odd,odd_label))
        if c is None:
            return target
        self.sequence(c,[(FadeOut(VGroup(*self.current.values())),),
                         (FadeIn(target.objects["title"]),FadeIn(context),FadeIn(steps[0])),
                         (MappedEquationTransform(steps[0],steps[1]),),
                         (MappedEquationTransform(steps[1],steps[2]),),
                         (Create(ax),FadeIn(lobes),Create(curve),FadeIn(odd_label)),
                         (MappedEquationTransform(steps[2],steps[3]),),
                         (MappedEquationTransform(steps[3],steps[4]),),
                         (MappedEquationTransform(steps[4],steps[5]),),
                         (MappedEquationTransform(steps[5],steps[6]),)],window="kernel_half")
        self.commit_view(c,target)
        return target

    def _boundary_7(self,c=None):
        a=self.arrays;th=self.theme;rho=complex(a["zeros"][0]);title=self.TITLE
        if c is not None:
            self.at(c,"d18:shot:7")
        integ=eq_at(r"\psi_0(x)=\frac1{2\pi i}\int_{c-i\infty}^{c+i\infty}F(s)\,ds",.5,.20,.84,.12)
        definition=eq_at(r"F(s)=-\frac{\zeta'(s)}{\zeta(s)}\frac{x^s}{s}",.5,.37,.77,.13)
        chart=weighted_psi_chart(a,limit=60)
        place_in_box(chart,(.5,.68),(.62,.35))
        return self.view(c,"two_evaluations",definition,chart,formula=integ,
             note="x is fixed; s is the complex integration variable.")

    def _boundary_10(self,c=None):
        a=self.arrays;th=self.theme;rho=complex(a["zeros"][0]);title=self.TITLE
        if c is not None:
            self.at(c,"d18:shot:10")
        # A true circle with a moving point, followed by two actual poles.
        from manim import Circle,Arrow
        p=Plane((.27,.40),(-1.5,1.5),(-1.5,1.5),width=3.8,height=2.8,
                xticks=(),yticks=(),compressed=False)
        centre=p.dot(0,th[PURPLE])
        centre_label=math_label("a").scale(.65).next_to(centre,DOWN,buff=.10)
        circle=Circle(radius=p.units[0],color=th[CYAN],stroke_width=2.4).move_to(p.project(0))
        point=p.dot(1,th[CYAN])
        path_label=eq_at(r"s-a=re^{it}",.73,.27,.39,.11)
        contour_calc=eq_at(r"\oint\frac{ds}{s-a}=\int_0^{2\pi}i\,dt=2\pi i",
                           .73,.43,.39,.15)
        higher=eq_at(r"\oint (s-a)^k ds=0\quad(k\ne-1,\ k\in\mathbb Z)",.5,.58,.84,.10)
        theorem=eq_at(r"\frac1{2\pi i}\oint_C F(s)\,ds="
                      r"\sum_{a\ \mathrm{inside}\ C}\operatorname{Res}_{s=a}F(s)",
                      .5,.76,.85,.14)
        top_theorem=theorem.copy()
        place_in_box(top_theorem,(.5,.20),(.85,.13))
        circle_group=VGroup(p.axes,centre,centre_label,circle,point)
        demo=Plane((.5,.62),(0,5),(-1.5,1.5),width=8.5,height=2.5,
                   xticks=(1,2,3,4,5),yticks=(),compressed=True)
        poles=VGroup(demo.dot(2,th[PURPLE],radius=.08),demo.dot(4,th[PURPLE],radius=.08))
        pole_labels=VGroup(math_label(r"\operatorname{Res}=3").scale(.56).next_to(poles[0],UP,buff=.10),
                           math_label(r"\operatorname{Res}=5").scale(.56).next_to(poles[1],UP,buff=.10))
        def box_around(right):
            corners=[1.35-.98j,right-.98j,right+.98j,1.35+.98j,1.35-.98j]
            return VGroup(*[Arrow(demo.project(u),demo.project(v),buff=0,
                                  color=th[CYAN],stroke_width=2.3,tip_length=.14)
                            for u,v in zip(corners,corners[1:])])
        boundary=box_around(2.65)
        expanded=box_around(4.65)
        function=eq_at(r"F(s)=\frac3{s-2}+\frac5{s-4}",.5,.37,.84,.11)
        first=eq_at(r"\frac1{2\pi i}\oint_C F(s)\,ds=3",.5,.88,.84,.09)
        both=eq_at(r"\frac1{2\pi i}\oint_C F(s)\,ds=3+5=8",.5,.88,.84,.09)
        target=stage("residue_theorem",title,plot=VGroup(top_theorem,function,
                     demo.axes,poles,pole_labels,expanded.copy(),both))
        def turn(mob,alpha):
            mob.move_to(p.project(np.exp(2j*np.pi*alpha)))
        if c is None:
            return target
        self.sequence(c,[(FadeOut(VGroup(*self.current.values())),),
                         (FadeIn(target.objects["title"]),Create(p.axes),FadeIn(centre),FadeIn(centre_label),
                          Create(circle),FadeIn(point)),
                         (FadeIn(path_label),UpdateFromAlphaFunc(point,turn,rate_func=linear)),
                         (FadeIn(contour_calc),FadeIn(higher)),
                         (FadeIn(theorem),),
                         (FadeOut(circle_group),FadeOut(path_label),FadeOut(contour_calc),FadeOut(higher),
                          Transform(theorem,top_theorem)),
                         (FadeIn(function),Create(demo.axes),FadeIn(poles),FadeIn(pole_labels)),
                         (Create(boundary),FadeIn(first)),
                         (Transform(boundary,expanded),TransformMatchingTex(first,both))],
                      window="residue_theorem")
        self.commit_view(c,target)
        return target

    def _boundary_13(self,c=None):
        a=self.arrays;th=self.theme;rho=complex(a["zeros"][0]);title=self.TITLE
        if c is not None:
            self.at(c,"d18:shot:13")
        local=eq_at(r"F(s)=\left[-\frac m{s-\rho}-\frac{g'(s)}{g(s)}\right]\frac{x^s}{s}",
                    .5,.22,.84,.13)
        steps=[
            self.eq(r"\operatorname{Res}_{s=\rho}F(s)","=",r"\lim_{s\to\rho}",r"(s-\rho)F(s)",y=.46),
            self.eq(r"\lim_{s\to\rho}",r"(s-\rho)",
               r"\left[-\frac m{s-\rho}-\frac{g'(s)}{g(s)}\right]",r"\frac{x^s}{s}",y=.46),
            self.eq(r"\lim_{s\to\rho}",r"\left[-m-(s-\rho)\frac{g'(s)}{g(s)}\right]",r"\frac{x^s}{s}",y=.46),
            self.eq(r"\lim_{s\to\rho}",r"(-m)",r"\frac{x^s}{s}",y=.46),
            self.eq(r"-m",r"\frac{x^\rho}{\rho}",y=.46)
        ]
        summed=eq_at(r"\sum_{\rho\ {\rm distinct}}-m_\rho\frac{x^\rho}{\rho}"
                     r"=-\sum_\rho\frac{x^\rho}{\rho}",.5,.73,.84,.14)
        summed.set_color(th[PURPLE])
        return self.chain(c,"zero_correction",steps,context=(local,),end=(summed,),
              note="The second sum counts zeros with multiplicity.",
              maps={3:{r"(-m)":r"-m",r"\frac{x^s}{s}":r"\frac{x^\rho}{\rho}"}})

    def _boundary_16(self,c=None):
        a=self.arrays;th=self.theme;rho=complex(a["zeros"][0]);title=self.TITLE
        if c is not None:
            self.at(c,"d18:shot:16")
        context=eq_at(r"F(s)=-\frac{\zeta'(s)}{\zeta(s)}x^s\cdot\frac1s",.5,.21,.84,.12)
        steps=[
            self.eq(r"\operatorname{Res}_{s=0}F(s)","=",r"\lim_{s\to0}sF(s)",y=.46),
            self.eq(r"\operatorname{Res}_{s=0}F(s)","=",r"\lim_{s\to0}",
               r"-\frac{\zeta'(s)}{\zeta(s)}",r"x^s",y=.46),
            self.eq(r"\operatorname{Res}_{s=0}F(s)","=",r"-\frac{\zeta'(0)}{\zeta(0)}",y=.46),
            self.eq(r"\operatorname{Res}_{s=0}F(s)","=",r"-\frac{-\frac12\ln(2\pi)}{-\frac12}",y=.46),
            self.eq(r"\operatorname{Res}_{s=0}F(s)","=",r"-\ln(2\pi)",y=.46)
        ]
        values=eq_at(r"\zeta(0)=-\frac12,\qquad \zeta'(0)=-\frac12\ln(2\pi)",.5,.71,.84,.13)
        return self.chain(c,"origin_residue",steps,context=(context,values))

    def _part_a(self,c):
        a=self.arrays;th=self.theme;rho=complex(a["zeros"][0]);title=self.TITLE
        self.at(c,"d18:shot:1")
        chart,mark=self.small_chart(6.5)
        name=eq_at(r"\psi(x)=\sum_{n\le x}\Lambda(n)",.5,.18,.84,.11)
        example=eq_at(r"\psi(6.5)=\ln2+\ln3+\ln2+\ln5+0=\ln60",.5,.86,.84,.08)
        target=stage("theorem",title,plot=VGroup(chart,mark),formula=name,example=example)
        o=target.objects
        self.sequence(c,[(FadeOut(VGroup(*self.current.values())),),
                         (FadeIn(o["title"]),FadeIn(name),FadeIn(chart[0]),FadeIn(chart[1])),
                         (Create(chart[2],rate_func=linear),),
                         (Create(mark[0]),FadeIn(mark[1]),FadeIn(example))],window="theorem")
        self.commit_view(c,target)

        self.at(c,"d18:shot:2")
        cases=eq_at(r"K(y)=\begin{cases}1&y>1\\1/2&y=1\\0&0<y<1\end{cases}",
                    .26,.37,.38,.26)
        ratios=eq_at(r"y=\frac{x}{n}",.73,.26,.30,.11)
        comparison=eq_at(r"n<x\Rightarrow y>1",.73,.43,.38,.09)
        comparison2=eq_at(r"n>x\Rightarrow y<1",.73,.55,.38,.09)
        row=VGroup();selected=VGroup();rejected=VGroup()
        for n in range(2,10):
            x=.14+(n-2)*.103
            role=GOLD if n<6.5 else "muted"
            num=eq_at(str(n),x,.70,.075,.065)
            q=next((int(p) for q,p,k in a["prime_power_events"] if q==n),None)
            weight=eq_at(rf"\ln {q}" if q else "0",x,.80,.082,.07)
            weight.set_color(th[role]);num.set_color(th[role])
            row.add(num);(selected if n<6.5 else rejected).add(weight)
        total=eq_at(r"\sum_{n\ge1}\Lambda(n)K(x/n)=\ln60\quad(x=6.5)",.5,.89,.83,.08)
        cutoff=Line(normalized_point(.6035,.665),normalized_point(.6035,.845),
                    color=th[CYAN],stroke_width=2)
        target=stage("counting_gate",title,plot=VGroup(cases,ratios,comparison,comparison2,
                     row,cutoff,selected,rejected,total))
        self.sequence(c,[(FadeOut(VGroup(*self.current.values())),),
                         (FadeIn(target.objects["title"]),FadeIn(cases),FadeIn(ratios)),
                         (FadeIn(comparison),FadeIn(comparison2)),
                         (FadeIn(row),Create(cutoff)),
                         (LaggedStart(*[FadeIn(m) for m in selected],lag_ratio=.2),),
                         (LaggedStart(*[FadeIn(m) for m in rejected],lag_ratio=.2),),
                         (FadeIn(total),)],window="counting_gate")
        self.commit_view(c,target)

        self.at(c,"d18:shot:3")
        kernel=self.eq(r"K(y)","=",r"\lim_{T\to\infty}\frac1{2\pi i}",
                  r"\int_{c-iT}^{c+iT}\frac{y^s}{s}\,ds",y=.23,h=.14)
        p=Plane((.5,.60),(-2,3),(-3,3),width=7.6,height=3.15,
                xticks=(-1,1,2),yticks=(-2,2),compressed=True)
        path=Line(p.project(1-2.6j),p.project(1+2.6j),color=th[CYAN],stroke_width=3)
        ends=VGroup(eq_at(r"c+iT",.65,.38,.16,.07),eq_at(r"c-iT",.65,.81,.16,.07))
        direction=eq_at(r"c>0,\quad s=c+it",.23,.51,.28,.10)
        target=stage("kernel",title,plot=VGroup(p.axes,path,ends,direction),formula=kernel)
        self.sequence(c,[(FadeOut(VGroup(*self.current.values())),),
                         (FadeIn(target.objects["title"]),FadeIn(kernel),Create(p.axes)),
                         (Create(path,rate_func=linear),FadeIn(ends)),
                         (FadeIn(direction),)],window="kernel")
        self.commit_view(c,target)

        self._boundary_4(c)

    def _part_b(self,c):
        a=self.arrays;th=self.theme;rho=complex(a["zeros"][0]);title=self.TITLE
        self.at(c,"d18:shot:5")
        chart,mark=self.small_chart(6.5)
        midpoint=counting_marker(a,chart,5,midpoint=True)
        mid_formula=eq_at(r"\psi_0(x)=\tfrac12\bigl(\psi(x^-)+\psi(x^+)\bigr)",.5,.18,.84,.11)
        mid_example=eq_at(r"\psi_0(5)=\ln12+\tfrac12\ln5",.5,.86,.84,.08)
        target=stage("midpoint",title,plot=VGroup(chart,mark),
                     formula=mid_formula,example=mid_example)
        self.sequence(c,[(FadeOut(VGroup(*self.current.values())),),
                         (FadeIn(target.objects["title"]),FadeIn(mid_formula),FadeIn(chart),FadeIn(mark)),
                         (Transform(mark,midpoint),FadeIn(mid_example))],window="midpoint")
        self.commit_view(c,target)

        self.at(c,"d18:shot:6")
        steps=[
            self.eq(r"\psi_0(x)","=",r"\sum_{n\ge1}",r"\Lambda(n)",r"K(x/n)",y=.43),
            self.eq(r"\psi_0(x)","=",r"\sum_{n\ge1}",r"\Lambda(n)",
               r"\frac1{2\pi i}\int_{c-i\infty}^{c+i\infty}\frac{(x/n)^s}{s}\,ds",y=.43),
            self.eq(r"\psi_0(x)","=",r"\frac1{2\pi i}\int_{c-i\infty}^{c+i\infty}",
               r"\frac{x^s}{s}",r"\sum_{n\ge1}\frac{\Lambda(n)}{n^s}",r"\,ds",y=.43),
            self.eq(r"\psi_0(x)","=",r"\frac1{2\pi i}\int_{c-i\infty}^{c+i\infty}",
               r"\frac{x^s}{s}",r"-\frac{\zeta'(s)}{\zeta(s)}",r"\,ds",y=.43)
        ]
        known=eq_at(r"\sum_{n\ge1}\frac{\Lambda(n)}{n^s}=-\frac{\zeta'(s)}{\zeta(s)}",
                    .5,.70,.76,.14)
        known.set_color(th[GOLD])
        # Do not expose the replacement until the ratio has split.
        target=stage("substitute_kernel",title,plot=VGroup(steps[-1],known),
                     note="c > 1; symmetric height limit (Perron's formula).")
        self.sequence(c,[(FadeOut(VGroup(*self.current.values())),),
                         (FadeIn(target.objects["title"]),FadeIn(steps[0])),
                         (MappedEquationTransform(steps[0],steps[1]),),
                         (MappedEquationTransform(steps[1],steps[2]),),
                         (FadeIn(known),),
                         (MappedEquationTransform(steps[2],steps[3],
                            key_map={r"\sum_{n\ge1}\frac{\Lambda(n)}{n^s}":r"-\frac{\zeta'(s)}{\zeta(s)}"}),
                          FadeIn(target.objects["caption"]))],window="substitute_kernel")
        self.commit_view(c,target)

        self._boundary_7(c)

    def _part_c(self,c):
        a=self.arrays;th=self.theme;rho=complex(a["zeros"][0]);title=self.TITLE
        self.at(c,"d18:shot:8")
        steps=[
            self.eq(r"f(s)","=",r"\frac5{s-2}","+","3",y=.40),
            self.eq(r"(s-2)f(s)","=",r"(s-2)",r"\frac5{s-2}","+",r"3(s-2)",y=.40),
            self.eq(r"(s-2)f(s)","=","5","+",r"3(s-2)",y=.40),
            self.eq(r"\lim_{s\to2}(s-2)f(s)","=","5",y=.40),
        ]
        general=eq_at(r"f(s)=\frac{A}{s-a}+\text{analytic terms}",.5,.64,.82,.11)
        rule=eq_at(r"\operatorname{Res}_{s=a}f(s)=\lim_{s\to a}(s-a)f(s)=A",.5,.81,.84,.11)
        rule.set_color(th[GOLD])
        self.chain(c,"residue_definition",steps,end=(general,rule),
              maps={0:{r"f(s)":r"(s-2)f(s)","3":r"3(s-2)"},1:{r"\frac5{s-2}":"5"}})

        self.at(c,"d18:shot:9")
        example=eq_at(r"f(s)=\frac3{(s-a)^2}+\frac5{s-a}",.5,.22,.80,.13)
        steps=[
            self.eq(r"(s-a)^2f(s)","=","3","+",r"5(s-a)",y=.43),
            self.eq(r"\lim_{s\to a}(s-a)^2f(s)","=","3",y=.43),
            self.eq(r"\frac{d}{ds}\left[(s-a)^2f(s)\right]","=","5",y=.43),
            self.eq(r"\operatorname{Res}_{s=a}f(s)","=","5",y=.43)
        ]
        general=eq_at(r"\operatorname{Res}_{s=a}f(s)=\frac1{(m-1)!}"
                      r"\lim_{s\to a}\frac{d^{m-1}}{ds^{m-1}}\left[(s-a)^mf(s)\right]",
                      .5,.74,.84,.16)
        self.chain(c,"higher_poles",steps,context=(example,),end=(general,),
              note="The residue is always the coefficient of (s - a) to the power -1.")

        self._boundary_10(c)

    def _part_d(self,c):
        a=self.arrays;th=self.theme;rho=complex(a["zeros"][0]);title=self.TITLE
        from manim import Arrow
        self.at(c,"d18:shot:11")
        p=Plane((.5,.55),(-6,3),(-30,30),width=10,height=3.75,
                xticks=(-6,-4,-2,1,2),yticks=(-20,-10,10,20),compressed=True)
        dots=VGroup(p.dot(1,th[GOLD],radius=.085),p.dot(0,th["muted"],radius=.085),
                    p.dot(-2,th[PURPLE]),p.dot(-4,th[PURPLE]))
        for z in np.asarray(a["zeros"])[:3]:
            dots.add(p.dot(z,th[PURPLE]),p.dot(z.conjugate(),th[PURPLE]))
        def rectangle(left,height):
            coords=[2-height*1j,2+height*1j,left+height*1j,left-height*1j,2-height*1j]
            return VGroup(*[Arrow(p.project(u),p.project(v),buff=0,
                                  color=th[CYAN] if i==0 else th["muted"],
                                  stroke_width=2.4,tip_length=.15)
                            for i,(u,v) in enumerate(zip(coords,coords[1:]))])
        edges=rectangle(-2.5,18)
        labels=VGroup(math_label(r"\rho").scale(.60).next_to(dots[4],RIGHT,buff=.10),
                      math_label(r"\bar\rho").scale(.60).next_to(dots[5],RIGHT,buff=.10))
        identity=eq_at(r"\frac1{2\pi i}\left(\int_{\rm right}+\int_{\rm top}"
                       r"+\int_{\rm left}+\int_{\rm bottom}\right)F(s)\,ds"
                       r"=\sum_{a\in\mathrm{int}(C)}\operatorname{Res}_{s=a}F(s)",
                       .5,.19,.88,.13)
        note="Finite counterclockwise rectangle; actual zero locations; axes have different scales."
        target=stage("contour_bridge",title,plot=VGroup(p.axes,dots,edges,labels),
                     formula=identity,note=note)
        self.sequence(c,[(FadeOut(VGroup(*self.current.values())),),
                         (FadeIn(target.objects["title"]),Create(p.axes),FadeIn(dots),FadeIn(labels)),
                         (Create(edges[0]),),
                         (Create(edges[1]),),(Create(edges[2]),),(Create(edges[3]),),
                         (FadeIn(identity),FadeIn(target.objects["caption"]))],window="contour_bridge")
        self.commit_view(c,target)

        self.at(c,"d18:shot:12")
        o=self.current
        expanded=rectangle(-5.3,28)
        magnitude=eq_at(r"x^s=x^\sigma e^{it\ln x},\quad |x^s|=x^\sigma",
                        .5,.19,.84,.12)
        decay=eq_at(r"x>1:\quad x^\sigma\longrightarrow0\quad(\sigma\to-\infty)",
                    .5,.85,.86,.09)
        summed=eq_at(r"\psi_0(x)=\sum_a\operatorname{Res}_{s=a}F(s)",.5,.19,.84,.12)
        note="Suitable contour limits; technical bounds omitted; symmetric height ordering."
        newcaption=caption(note)
        ax=plot_axes(x_range=[-6,2,2],y_range=[0,4,1],x_length=5.0,y_length=2.7,numbers=True)
        sig=np.linspace(-6,2,401)
        curve=graph(ax,sig,2.**sig,th[CYAN],2.7)
        graph_label=eq_at(r"x=2:\quad 2^\sigma",.28,.32,.36,.08)
        decay_plot=VGroup(ax,curve)
        place_in_box(decay_plot,(.28,.57),(.39,.36))
        left=eq_at(r"y>1:\ y^\sigma\to0\ (\sigma\to-\infty)",.73,.46,.39,.12)
        right=eq_at(r"0<y<1:\ y^\sigma\to0\ (\sigma\to+\infty)",.73,.64,.39,.12)
        # Keep the contour objects independent while retiring/reinstalling
        # the auxiliary edges. Never morph a complex plane into a real graph.
        self.remove(o["plot"])
        self.add(p.axes,dots,edges,labels)
        self.sequence(c,[(TransformMatchingTex(o["formula"],magnitude),
                          ReplacementTransform(o["caption"],newcaption)),
                         (Transform(edges,expanded),),
                         (FadeOut(VGroup(p.axes,dots,edges,labels)),),
                         (Create(ax),Create(curve),FadeIn(graph_label)),
                         (FadeIn(left),FadeIn(right),FadeIn(decay)),
                         (FadeOut(decay_plot),FadeOut(graph_label),FadeOut(left),FadeOut(right),FadeOut(decay)),
                         (FadeIn(p.axes),FadeIn(dots),FadeIn(labels),FadeIn(edges)),
                         (FadeOut(edges[1]),FadeOut(edges[2]),FadeOut(edges[3])),
                         (TransformMatchingTex(magnitude,summed),)],window="contour_limit")
        self.commit_view(c,stage("contour_limit",title,
                         plot=VGroup(p.axes,dots,edges[0],labels),formula=summed,note=note))

        self._boundary_13(c)

    def _part_e(self,c):
        a=self.arrays;th=self.theme;rho=complex(a["zeros"][0]);title=self.TITLE
        self.at(c,"d18:shot:14")
        # Actual rectangles and real t^-s samples for a fixed s=1.5.
        from manim import Rectangle
        ax=plot_axes(x_range=[1,7,1],y_range=[0,1.1,.5],x_length=6.8,y_length=2.5,numbers=True)
        t=np.linspace(1,7,361)
        curve=graph(ax,t,t**(-1.5),th[CYAN],2.7)
        rects=VGroup()
        for n in range(1,7):
            lo=ax.c2p(n,0);hi=ax.c2p(n+1,n**(-1.5))
            rects.add(Rectangle(width=hi[0]-lo[0],height=hi[1]-lo[1],
                       stroke_color=th[GOLD],stroke_width=1.4,fill_color=th[GOLD],
                       fill_opacity=.16).move_to((lo+hi)/2))
        graph_group=VGroup(ax,rects,curve)
        place_in_box(graph_group,(.5,.43),(.65,.39))
        first=eq_at(r"\zeta(s)=\sum_{n\ge1}n^{-s},\quad s>1\ \text{real}",.5,.18,.84,.10)
        compare=self.eq(r"\int_1^\infty t^{-s}dt",r"\le\zeta(s)\le",
                   r"1+\int_1^\infty t^{-s}dt",y=.68,h=.11)
        integral=self.eq(r"\int_1^\infty t^{-s}dt","=",r"\frac1{s-1}",y=.68,h=.11)
        inequality=self.eq(r"\frac1{s-1}",r"\le\zeta(s)\le",r"1+\frac1{s-1}",y=.68,h=.11)
        squeeze=self.eq(r"1\le",r"(s-1)\zeta(s)",r"\le1+(s-1)",y=.68,h=.11)
        limit=eq_at(r"\lim_{s\to1^+}(s-1)\zeta(s)=1",.5,.82,.84,.10)
        local=eq_at(r"\zeta(s)=\frac1{s-1}+\text{analytic terms}",.5,.82,.84,.10)
        target=stage("pole_order_one",title,plot=VGroup(first,graph_group,squeeze,local),
                     note="Real-axis comparison plus meromorphic continuation; curve shown for s=1.5.")
        self.sequence(c,[(FadeOut(VGroup(*self.current.values())),),
                         (FadeIn(target.objects["title"]),FadeIn(first),Create(ax),Create(curve)),
                         (LaggedStart(*[FadeIn(r) for r in rects],lag_ratio=.15),FadeIn(compare)),
                         (MappedEquationTransform(compare,integral),),
                         (MappedEquationTransform(integral,inequality),),
                         (MappedEquationTransform(inequality,squeeze),FadeIn(limit)),
                         (TransformMatchingTex(limit,local),FadeIn(target.objects["caption"]))],
                      window="pole_order_one")
        self.commit_view(c,target)

        self.at(c,"d18:shot:15")
        # Isolate the source of the sign, then apply the same residue rule.
        context=eq_at(r"f(s)=\frac1{s-1},\qquad f'(s)=-\frac1{(s-1)^2}",.5,.21,.84,.12)
        steps=[
            self.eq(r"\frac{f'(s)}{f(s)}","=",r"\frac{-(s-1)^{-2}}{(s-1)^{-1}}",y=.40),
            self.eq(r"\frac{f'(s)}{f(s)}","=",r"-(s-1)^{-2}",r"\cdot(s-1)",y=.40),
            self.eq(r"\frac{f'(s)}{f(s)}","=",r"-\frac1{s-1}",y=.40),
            self.eq(r"-\frac{\zeta'(s)}{\zeta(s)}","=",r"\frac1{s-1}",r"+\text{regular terms}",y=.40),
            self.eq(r"\operatorname{Res}_{s=1}F(s)","=",r"\lim_{s\to1}",r"\frac{s-1}{s-1}",r"\frac{x^s}{s}",y=.40),
            self.eq(r"\operatorname{Res}_{s=1}F(s)","=",r"\frac{x^1}{1}","=","x",y=.40)
        ]
        signs=eq_at(r"\text{Zeta pole: }+\frac1{s-1}\qquad"
                    r"\text{Zeta zero: }-\frac{m}{s-\rho}",.5,.60,.84,.12)
        signs.set_color(th[PURPLE])
        table=VGroup()
        for x,label_tex in zip((.20,.40,.60,.80),(r"s-1",r"|f|",r"|f'|",r"|f'/f|")):
            table.add(eq_at(label_tex,x,.54,.17,.07))
        for i,k in enumerate((1,2,3)):
            y=.63+.08*i
            for x,value in zip((.20,.40,.60,.80),(f"10^{{-{k}}}",f"10^{k}",f"10^{2*k}",f"10^{k}")):
                table.add(eq_at(value,x,y,.17,.06))
        ax=plot_axes(x_range=[0,10,5],y_range=[0,10,5],x_length=4.4,y_length=1.6)
        trend=graph(ax,[0,10],[0,10],th[CYAN],2.5)
        trend_group=VGroup(ax,trend)
        place_in_box(trend_group,(.5,.80),(.44,.19))
        target=stage("pole_at_one",title,plot=VGroup(context,steps[-1],signs,trend_group))
        self.sequence(c,[(FadeOut(VGroup(*self.current.values())),),
                         (FadeIn(target.objects["title"]),FadeIn(context),FadeIn(steps[0])),
                         (MappedEquationTransform(steps[0],steps[1]),),
                         (MappedEquationTransform(steps[1],steps[2]),),
                         (FadeIn(table),),
                         (FadeOut(table),MappedEquationTransform(steps[2],steps[3]),FadeIn(signs)),
                         (MappedEquationTransform(steps[3],steps[4]),),
                         (MappedEquationTransform(steps[4],steps[5],
                            key_map={r"\frac{x^s}{s}":r"\frac{x^1}{1}"}),),
                         (Create(ax),Create(trend))],window="pole_at_one")
        self.commit_view(c,target)

        self._boundary_16(c)

    def _part_f(self,c):
        a=self.arrays;th=self.theme;rho=complex(a["zeros"][0]);title=self.TITLE
        self.at(c,"d18:shot:17")
        context=eq_at(r"a=-2k,\quad -\frac{x^a}{a}=\frac{x^{-2k}}{2k}",.5,.21,.84,.12)
        steps=[
            self.eq(r"\sum_{k\ge1}\frac{x^{-2k}}{2k}","=",
               r"\frac{x^{-2}}2", "+",r"\frac{x^{-4}}4","+",r"\frac{x^{-6}}6","+",r"\cdots",y=.45),
            self.eq(r"\sum_{k\ge1}\frac{x^{-2k}}{2k}","=",r"\frac12",
               r"\left[x^{-2}+\frac{x^{-4}}2+\frac{x^{-6}}3+\cdots\right]",y=.45),
            self.eq(r"\sum_{k\ge1}\frac{x^{-2k}}{2k}","=",r"-\frac12\ln(1-x^{-2})",y=.45)
        ]
        logseries=eq_at(r"-\ln(1-z)=z+\frac{z^2}2+\frac{z^3}3+\cdots,\quad z=x^{-2}",
                        .5,.72,.84,.13)
        self.chain(c,"trivial_residues",steps,context=(context,logseries),
              note="x > 1, so the logarithm series converges.")

        self.at(c,"d18:shot:18")
        power=self.eq(r"s=1:","x",y=.25,h=.13)
        power[1].set_color(th[CYAN])
        zero_sum=self.eq(r"\text{Nontrivial zeros:}",r"-\sum_\rho\frac{x^\rho}{\rho}",y=.43,h=.13)
        zero_sum[1].set_color(th[PURPLE])
        origin=self.eq(r"s=0:",r"-\ln(2\pi)",y=.61,h=.12)
        trivial=self.eq(r"s=-2,-4,\ldots:",r"-\frac12\ln(1-x^{-2})",y=.79,h=.13)
        old_context,old_series,old_result=self.current["plot"]
        target=stage("collect_residues",title,plot=VGroup(power,zero_sum,origin,trivial))
        self.remove(self.current["plot"])
        self.add(old_context,old_series,old_result)
        self.sequence(c,[(FadeOut(old_context),FadeOut(old_series),FadeOut(self.current["caption"]),
                          MappedEquationTransform(old_result,trivial)),
                         (FadeIn(power),),(FadeIn(zero_sum),),(FadeIn(origin),)],window="collect_residues")
        self.commit_view(c,target)

        self.at(c,"d18:shot:19")
        full=self.eq(r"\psi_0(x)","=","x",r"-\sum_\rho\frac{x^\rho}{\rho}",
                r"-\ln(2\pi)",r"-\frac12\ln(1-x^{-2})",y=.20,h=.13)
        full[0].set_color(th[GOLD]);full[2].set_color(th[CYAN]);full[3].set_color(th[PURPLE])
        chart=weighted_psi_chart(a,limit=60,trend=True)
        place_in_box(chart,(.5,.58),(.81,.48))
        note=caption("x > 1; midpoint at jumps; sum in symmetric height order, counting multiplicity.")
        o=self.current
        old_power,old_zeros,old_origin,old_trivial=o["plot"]
        self.sequence(c,[(TransformFromCopy(old_power[-1],full[2]),
                          TransformFromCopy(old_zeros[-1],full[3]),
                          TransformFromCopy(old_origin[-1],full[4]),
                          TransformFromCopy(old_trivial[-1],full[5])),
                         (FadeOut(o["plot"]),FadeIn(full[0]),FadeIn(full[1])),
                         (FadeIn(chart[0]),FadeIn(chart[1]),FadeIn(note)),
                         (Create(chart[2],rate_func=linear),Create(chart[3],rate_func=linear))],
                      window="complete_formula")
        self.commit_view(c,stage("complete_formula",title,plot=chart,formula=full,
                         note="x > 1; midpoint at jumps; sum in symmetric height order, counting multiplicity."))

        self.at(c,"d18:shot:20")
        target=explicit_formula_pair(a)
        o=self.current;t=target.objects
        # Select the zero sum only. Do not morph the main trend or the
        # unrelated constant/trivial-zero contributions into wave terms.
        previous=o["formula"]
        zero_term=previous[3]
        other_terms=VGroup(*[previous[i] for i in (0,1,2,4,5)])
        self.remove(previous)
        self.add(zero_term,other_terms)
        selected=eq_at(r"-\sum_\rho\frac{x^\rho}{\rho}",.5,.36,.65,.16)
        expanded=eq_at(r"-\frac{x^\rho}{\rho}-\frac{x^{\bar\rho}}{\bar\rho}"
                       r"+\text{other zero terms}",.5,.36,.82,.16)
        pair=eq_at(r"-\frac{x^\rho}{\rho}-\frac{x^{\bar\rho}}{\bar\rho}",.72,.56,.40,.22)
        selected.set_color(th[PURPLE])
        self.sequence(c,[(FadeOut(o["plot"]),FadeOut(o["caption"]),FadeOut(other_terms)),
                         (ReplacementTransform(zero_term,selected),),
                         (TransformMatchingTex(selected,expanded),),
                         (TransformMatchingTex(expanded,pair),Create(t["plot"][0])),
                         (TransformMatchingTex(pair,t["plot"][1]),FadeOut(o["title"]),
                          FadeIn(t["title"]),FadeIn(t["caption"]))],
                      window="explicit_formula_pair")
        self.commit_view(c,target)
        self.at(c,"d18:extra:pair")
        self.finish(c,target)



class PerronCountingSwitch(ExplicitFormula):
    part="a"


class PerronIntegral(ExplicitFormula):
    part="b"


class ResidueTheorem(ExplicitFormula):
    part="c"


class ContourAndZeroResidues(ExplicitFormula):
    part="d"


class PoleAndOriginResidues(ExplicitFormula):
    part="e"


class ExplicitFormulaAssembly(ExplicitFormula):
    part="f"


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
        self.at(c,"d19:shot:4")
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
        self.at(c,"d19:shot:5")
        self.switch(c,stage("log_frequency","Waves From Zeta Zeros",tex=r"\frac{2x^\beta}{|\rho|}",
                            plot=wave_plot(a,logarithmic=True)),keep=("title",),window="logarithmic_waves")
        self.at(c,"d19:shot:6")
        self.switch(c,stage("ordinary_frequency","Waves From Zeta Zeros",tex=PAIR,
                            plot=wave_plot(a,logarithmic=False)),keep=("title",),
                    morph=("plot",),window="ordinary_x")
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
        self.at(c,"d20:shot:5")
        self.add_pairs(c,reconstruction_stage(a,50,zoom=True,name="fifty_pairs_local"),"add_fifty")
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
                            plot=staircase_plot(a,trend=True),
                            note="An individual term bound does not bound the infinite sum."),
                    keep=("title",),window="sum_warning")
        self.at(c,"d21:shot:5")
        self.switch(c,stage("equivalent_bound","Why One Half Matters",
                            plot=VGroup(strip.copy(),p.axes.copy(),edges.copy(),line.copy(),marks.copy(),heights.copy()),
                            note="Every nontrivial zero must lie on the critical line."),
                    keep=("title",),window="equivalence")
        self.at(c,"d21:shot:6")
        target=bounded_fluctuation(a)
        self.switch(c,target,keep=("title",),window="return_to_counts")
        self.finish(c,target)
