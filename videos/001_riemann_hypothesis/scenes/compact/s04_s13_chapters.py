"""Connected compact scenes s04–s13, with measured cues and explicit holds."""
import math
import numpy as np
from manim import VGroup,FadeIn,FadeOut,Transform,TransformFromCopy,Create,Line,Arrow,Dot,DOWN,UP,Rectangle
from shared.core.compact_scene import CompactPrototype
from shared.core.anchors import Anchor,install_anchor,record_anchor
from shared.core.layout import normalized_point,place_in_box
from shared.core.theme import load_theme
from shared.components.visuals import label,math_label,tile
from shared.components.compact_chapters import (
    title,foot,text_at,eq_at,prime_line_open_end,gap_cursor_line,pi_state,pi_plot,
    pi_curve_1e6,pi_li_overlay,density_state,residual_state,residual_trace,
    reciprocal_tiles,convergent_series_tiles,halving_state,harmonic_blocks,
    zeta_sum_row,zeta_real_plot,prime_geometric_rows,prime_grid,selections,
    tuple_state,unique_tuple_product,zeta_domain_boundary)
from anchors import factor_leaf_row,integer_tile


class ChapterScene(CompactPrototype):
    """Explicit scene states; matching mathematical objects move continuously."""
    def begin(self,c,anchor):
        self.objects=install_anchor(self,anchor).objects.copy()
        record_anchor(self,anchor,"entry")

    def mark(self,c,key):
        c.wait_until(key)

    def verify(self,c,name):
        regions=dict(self.objects)
        # Intentional cursor/selection overlays form a single mathematical region.
        if "cancellations" in regions:
            regions["row"]=VGroup(regions["row"],regions.pop("shifted"),regions.pop("cancellations"))
        for under,over in (("line","cursor"),("grid","selection"),("line","intervals"),("plot","difference")):
            if under in regions and over in regions:
                regions[under]=VGroup(regions[under],regions.pop(over))
        self.check_layout(c,name,**regions)

    def change(self,c,target,seconds=1.0,*,until,window=None,check=None,replace=()):
        """Morph semantically matched geometry; crossfade unrelated notation."""
        end=c.schedule.event(until).frame if isinstance(until,str) else until
        end=min(end,c.cursor+max(1,round(seconds*c.schedule.fps))) if seconds is not None else end
        if end<=c.cursor:
            raise ValueError(f"No animation budget before {until}")
        start=c.cursor
        animations=[];new={}
        for key,obj in self.objects.items():
            if key not in target or key in replace:
                animations.append(FadeOut(obj))
            else:
                dest=target[key]
                same_tex=(hasattr(obj,"tex_string") and getattr(obj,"tex_string")==getattr(dest,"tex_string",None)
                          and np.allclose(obj.get_center(),dest.get_center(),atol=1e-8)
                          and abs(obj.width-dest.width)<1e-8 and abs(obj.height-dest.height)<1e-8)
                if same_tex:
                    new[key]=obj
                elif key in ("title","caption","formula","note","result","question") and obj is not dest:
                    # Do not deform unrelated prose or formula glyphs.
                    animations.extend((FadeOut(obj),FadeIn(dest)))
                    new[key]=dest
                elif obj is dest:
                    new[key]=obj
                else:
                    animations.append(Transform(obj,dest))
                    new[key]=obj
        for key,obj in target.items():
            if key not in self.objects or key in replace:
                animations.append(FadeIn(obj))
                new[key]=obj
        if animations:
            c.play_until(end,*animations)
        else:
            c.wait_until(end)
        self.objects=new
        if window:
            self.review_motion(c,window,start)
        if check:
            self.verify(c,check)

    def at(self,c,index,target,*,until,seconds=1.0,window=None,check=None,replace=()):
        self.mark(c,self.cue(index))
        self.change(c,target,seconds,until=until,window=window,check=check,replace=replace)

    def phase_move(self,c,group,index,target,*,window=None,check=None,replace=()):
        self.mark(c,self.phase(group,index,"start"))
        self.change(c,target,None,until=self.phase(group,index,"end"),window=window,check=check,replace=replace)
        self.mark(c,self.phase(group,index,"end"))

    def hold(self,c,group,index):
        self.mark(c,self.phase(group,index,"start"))
        self.mark(c,self.phase(group,index,"end"))

    def finish_to(self,c,anchor,*,replace=()):
        self.mark(c,"transition_start")
        # Always finish in the exact deterministic state, with a settled tail.
        self.change(c,anchor.objects,None,until="transition_motion_end",
                    window="outgoing_morph",replace=replace)
        self.mark(c,"transition_motion_end")
        settled=install_anchor(self,anchor)
        self.objects=settled.objects.copy()
        record_anchor(self,settled,"exit")


def euclid_list():
    return {"title":title("Suppose this is the complete list"),
            "factor_1_2":integer_tile(2,.88).move_to(normalized_point(.17,.43)),
            "factor_3_3":integer_tile(3,.88).move_to(normalized_point(.30,.43)),
            "factor_4_5":integer_tile(5,.88).move_to(normalized_point(.43,.43)),
            "next":integer_tile(7,.88).move_to(normalized_point(.56,.43)),
            "ellipsis":eq_at(r"\cdots",.43,x=.68,w=.09,h=.09),
            "last":eq_at(r"p_k",.43,x=.82,w=.10,h=.10),
            "caption":foot("A hypothetical finite list of distinct primes")}


class EuclidInfinity(ChapterScene):
    def animate_timed(self,c):
        self.begin(c,factor_leaf_row())
        distinct=euclid_list()
        self.mark(c,self.cue(1))
        # Explicitly merge the duplicate 2 into one list member.
        dup=self.objects.pop("factor_2_2")
        first=self.objects["factor_1_2"]
        start=c.cursor
        self.brief_play(c,.75,FadeOut(dup,shift=first.get_center()-dup.get_center()),until=self.cue(2))
        self.review_motion(c,"merge_duplicate_prime",start)
        self.change(c,distinct,1.3,until=self.cue(2),check="distinct_primes")
        product={**distinct,"formula":eq_at(r"P=\prod_{j=1}^{k}p_j,\qquad N=P+1",.24)}
        self.at(c,2,product,until=self.phase(1,1,"start"),check="euclid_construction")
        setup={**product,"question":eq_at(r"N\div p_i:\quad\text{remainder }?",.66)}
        self.phase_move(c,1,1,setup,check="division_prediction")
        self.hold(c,1,2)
        answer={**product,"result":eq_at(r"N\bmod p_i=1\quad(1\leq i\leq k)",.66)}
        self.at(c,3,answer,until=self.cue(4),check="remainder_one")
        missing={**answer,"title":title("The list cannot be complete"),
                 "note":text_at("N need not be prime; some prime divisor q is not listed.",.77,size="caption")}
        self.at(c,4,missing,until="transition_start",check="missing_prime")
        self.finish_to(c,prime_line_open_end(self.arrays))


def gaps_state(arrays):
    th=load_theme()
    base=prime_line_open_end(arrays).objects
    def p(n,y):return np.array(normalized_point(.09+(n-1)*.80/29,y))
    lines=[]
    for a,b,n in ((11,13,2),(23,29,6)):
        y=.51
        lines.append(Line(p(a,y),p(b,y),color=th["prime_arithmetic"],stroke_width=4))
        lines.append(label(str(n),role="prime_arithmetic",size="caption").next_to((p(a,y)+p(b,y))/2,UP,buff=.08))
    return {"title":title("Prime gaps can grow"),**base,"intervals":VGroup(*lines),
            "caption":foot("These are distances between consecutive primes")}

def factorial_state(mode=0):
    state={"title":title("Build a gap using factorials"),
           "formula":eq_at(r"6!=1\cdot2\cdot3\cdot4\cdot5\cdot6=720",.23)}
    if mode>=1:
        for i,k in enumerate(range(2,7)):
            x=.14+i*.18
            state[f"offset_{k}"]=eq_at(rf"720+{k}",.41,x=x,w=.16,h=.09)
        state["caption"]=foot("What do these five consecutive numbers have in common?")
    if mode>=2:
        for i,k in enumerate(range(2,7)):
            x=.14+i*.18
            state[f"number_{k}"]=eq_at(str(720+k),.55,x=x,w=.14,h=.09)
    if mode>=3:
        for i,k in enumerate(range(2,7)):
            x=.14+i*.18
            state[f"divisor_{k}"]=eq_at(rf"\div {k}",.67,x=x,w=.13,h=.08)
        state["caption"]=foot("All five are composite: each is divisible by its offset")
    if mode>=4:
        state["note"]=eq_at(r"k\mid(n!+k),\quad 2\leq k\leq n",.78,h=.07)
        state["caption"]=foot("Arbitrarily long composite runs; their endpoints need not be prime")
    return state


class PrimeGaps(ChapterScene):
    def animate_timed(self,c):
        self.begin(c,prime_line_open_end(self.arrays))
        self.at(c,1,gaps_state(self.arrays),until=self.cue(2),check="consecutive_prime_gaps")
        self.at(c,2,factorial_state(),until=self.cue(3),check="factorial")
        self.at(c,3,factorial_state(1),until=self.phase(1,1,"start"))
        self.phase_move(c,1,1,factorial_state(2),window="align_factorial_offsets",check="predict_composites")
        self.hold(c,1,2)
        self.mark(c,self.cue(4))
        full=factorial_state(3)
        # Divisibility is revealed in order; the first two divide exactly as narrated.
        state=factorial_state(2)
        state["caption"]=foot("Test the offsets as divisors")
        for k in (2,3,4,5,6):
            state={**state,f"divisor_{k}":full[f"divisor_{k}"]}
            self.change(c,state,.55,until="transition_start")
        self.change(c,factorial_state(4),1.2,until="transition_start",check="general_factorial_gap")
        self.finish_to(c,gap_cursor_line(self.arrays))


class PrimeCounting(ChapterScene):
    def animate_timed(self,c):
        self.begin(c,gap_cursor_line(self.arrays))
        self.mark(c,self.cue(1))
        line=self.objects["line"]
        cursor=self.objects["cursor"]
        start=c.cursor
        # The existing marker moves along the number line, not between invented primes.
        self.brief_play(c,2.0,cursor.animate.shift(np.array(normalized_point(.09+9*.80/29,.49))-np.array(normalized_point(.09,.49))),
                        until=self.phase(1,1,"start"))
        self.review_motion(c,"counting_cursor",start)
        state=pi_state(self.arrays,10)
        state["title"]=title("A staircase: one step per prime")
        self.mark(c,self.phase(1,1,"start"))
        start=c.cursor
        plot=state["plot"]
        dots=list(plot.submobjects[-4:])
        plot.remove(*dots)
        # Map the actual first four prime markers to their exact right-limit
        # staircase endpoints. Copies travel from the number line, not from nowhere.
        origins=list(line.submobjects[32:36])
        if len(origins)!=4 or len(dots)!=4:
            raise ValueError("Missing prime-marker correspondence")
        c.play_until(self.phase(1,1,"end"),FadeOut(line),FadeOut(cursor),FadeIn(plot),
                     *[TransformFromCopy(a,b) for a,b in zip(origins,dots)],
                     FadeIn(state["title"]),FadeIn(state["formula"]),FadeIn(state["caption"]))
        self.remove(plot,*dots)
        plot.add(*dots)
        self.add(plot)
        self.objects=state
        self.review_motion(c,"markers_to_exact_staircase",start)
        self.verify(c,"first_staircase")
        self.mark(c,self.cue(2))
        self.mark(c,self.cue(3))
        self.change(c,pi_state(self.arrays,10),.65,until=self.cue(4),check="pi_definition")
        self.mark(c,self.cue(4))
        self.mark(c,self.cue(5))
        self.change(c,pi_state(self.arrays,100),1.4,until=self.cue(6),window="zoom_to_100",check="pi_100")
        self.at(c,6,pi_state(self.arrays,1000),until=self.cue(7),seconds=1.4,check="pi_1000")
        self.at(c,7,pi_state(self.arrays,1_000_000),until=self.phase(2,1,"start"),seconds=1.7,
                window="zoom_to_million",check="pi_million")
        self.hold(c,2,1)
        self.finish_to(c,pi_curve_1e6(self.arrays))


class PrimeDensity(ChapterScene):
    def animate_timed(self,c):
        self.begin(c,pi_curve_1e6(self.arrays))
        density,area=density_state()
        self.at(c,1,density,until=self.cue(2),replace=("plot",),check="density_heuristic")
        trend=pi_state(self.arrays,1_000_000)
        trend["title"]=title("The prime number theorem")
        trend["formula"]=eq_at(r"\frac{\pi(x)}{x/\ln x}\longrightarrow1",.22)
        trend["plot"]=pi_plot(self.arrays,1_000_000,trend=True)
        trend["caption"]=foot("1896: Hadamard and de la Vallée Poussin | gold: pi, cyan: x/log x")
        self.at(c,2,trend,until=self.cue(3),replace=("plot",),check="prime_number_theorem")
        relative={**trend,"caption":foot("Relative error tends to zero; absolute error need not")}
        # Show the relative-vs-absolute distinction before returning to density.
        self.change(c,relative,.8,until=self.cue(3))
        self.at(c,3,density_state()[0],until=self.cue(4),replace=("plot",))
        self.at(c,4,area,until=self.cue(5),window="integrate_density_slices",check="density_slices")
        self.mark(c,self.cue(5))
        named={**area,"title":title("The logarithmic integral")}
        self.change(c,named,.75,until=self.phase(2,1,"start"))
        overlay=pi_state(self.arrays,1_000_000,True,True)
        self.phase_move(c,2,1,overlay,window="overlay_prime_count_integral",check="pi_integral_overlay",replace=("plot",))
        self.hold(c,2,2)
        self.finish_to(c,pi_li_overlay(self.arrays))


class PrimeResidual(ChapterScene):
    def animate_timed(self,c):
        self.begin(c,pi_li_overlay(self.arrays))
        self.mark(c,self.cue(1))
        self.verify(c,"same_x_overlay")
        self.mark(c,self.cue(2))
        base=pi_state(self.arrays,1_000_000,True,True)
        base["formula"]=eq_at(r"\pi(x)-L_2(x)",.22)
        base["caption"]=foot("At each x, subtract the cyan value from the gold value")
        self.change(c,base,1.1,until=self.phase(1,1,"start"),check="signed_subtraction")
        # Select genuine shared x-coordinates; transfer signed vertical
        # differences to the residual's zero baseline.
        x=np.asarray(self.arrays["prime_x"])
        y=np.asarray(self.arrays["prime_pi"])
        li=np.asarray(self.arrays["li_from_two"])
        idx=np.unique([int(np.argmin(abs(x-a))) for a in (100000,250000,400000,600000,800000,950000)])
        idx=[i for i in idx if abs(y[i]-li[i])>1e-8]
        old_ax=self.objects["plot"][0]
        color=self.theme["zeros_imaginary"]
        differences=VGroup(*[Line(old_ax.c2p(x[i],li[i]),old_ax.c2p(x[i],y[i]),color=color,stroke_width=4) for i in idx])
        self.change(c,{**base,"difference":differences},.7,until=self.phase(1,1,"start"))
        self.mark(c,self.phase(1,1,"start"))
        start=c.cursor
        residual=residual_state(self.arrays,False)
        new_ax=residual["plot"][0]
        dest=VGroup(*[Line(new_ax.c2p(x[i],0),new_ax.c2p(x[i],y[i]-li[i]),color=color,stroke_width=4) for i in idx])
        c.play_until(self.phase(1,1,"end"),Transform(differences,dest),
                     FadeOut(self.objects["plot"]),FadeIn(residual["plot"]),
                     FadeOut(self.objects["title"]),FadeIn(residual["title"]),
                     FadeOut(self.objects["caption"]),FadeIn(residual["caption"]))
        residual["formula"]=self.objects["formula"]
        self.objects={**residual,"difference":differences}
        self.review_motion(c,"difference_to_residual",start)
        self.verify(c,"signed_residual")
        self.phase_move(c,1,2,residual_state(self.arrays),window="magnify_residual",check="magnified_residual")
        self.mark(c,self.cue(3))
        question={**residual_state(self.arrays),"caption":foot("Where is the information in these irregular fluctuations?")}
        self.change(c,question,.8,until="transition_start")
        self.finish_to(c,residual_trace(self.arrays))


class InfiniteSums(ChapterScene):
    def animate_timed(self,c):
        self.begin(c,residual_trace(self.arrays))
        self.at(c,1,halving_state(1),until=self.phase(1,1,"start"),window="residual_to_distance",check="first_half")
        self.mark(c,self.phase(1,1,"start"))
        start=c.cursor
        end=c.schedule.event(self.phase(1,1,"end")).frame
        for i,n in enumerate((2,3,4,6),1):
            bound=start+round((end-start)*i/4)
            self.change(c,halving_state(n),None,until=bound)
        self.review_motion(c,"successive_halving",start)
        self.mark(c,self.phase(1,1,"end"))
        self.hold(c,1,2)
        self.mark(c,self.cue(2))
        total=halving_state(6);total["formula"]=eq_at(r"\frac12+\frac14+\frac18+\cdots=1",.24)
        self.change(c,total,.8,until=self.cue(3),check="geometric_limit")
        harmonic={"title":title("What if we shrink more slowly?"),**reciprocal_tiles(),
                  "caption":foot("The harmonic series: are shrinking terms enough?")}
        self.change(c,harmonic,1.3,until=self.cue(3),check="harmonic_terms")
        self.at(c,3,harmonic_blocks(False),until=self.phase(2,1,"start"),check="harmonic_groups")
        self.phase_move(c,2,1,harmonic_blocks(True),window="harmonic_lower_bounds",check="harmonic_lower_bound")
        self.hold(c,2,2)
        divergent=harmonic_blocks(True)
        divergent["title"]=title("Infinitely many blocks of at least one half")
        divergent["formula"]=eq_at(r"\sum_{n=1}^{\infty}\frac1n=\infty",.22)
        self.at(c,4,divergent,until="transition_start",check="divergence")
        self.finish_to(c,convergent_series_tiles())


class BaselZeta(ChapterScene):
    def animate_timed(self,c):
        self.begin(c,convergent_series_tiles())
        squares={"title":title("Square the denominators"),**reciprocal_tiles(2),
                 "caption":foot("The reciprocal squares form a convergent series")}
        self.at(c,1,squares,until=self.cue(2),window="square_denominators",check="reciprocal_squares")
        basel={**squares,"title":title("Euler's Basel problem"),
               "formula":eq_at(r"\sum_{n=1}^{\infty}\frac{1}{n^2}=\frac{\pi^2}{6}",.24),
               "caption":foot("The exact identity is a theorem, not proved by this illustration")}
        self.at(c,2,basel,until=self.cue(3),check="basel_identity")
        self.at(c,3,zeta_sum_row().objects,until=self.cue(4),window="vary_exponent",check="zeta_definition")
        self.at(c,4,zeta_real_plot(),until="transition_start",check="real_zeta_curve")
        self.finish_to(c,zeta_sum_row())


def geometric_state(mode=0):
    # The shifted rS row has an intentionally blank first column; every
    # matching power is horizontally aligned with S.
    state={"title":title("Keep only powers of two"),"formula":eq_at(r"r=2^{-s}",.22),
           "row":VGroup(eq_at(r"S=", .40,x=.115,w=.10,h=.09),
                      *[eq_at(t,.40,x=.25+.145*i,w=.11,h=.09) for i,t in enumerate(("1","r","r^2","r^3",r"\cdots"))],
                      *[eq_at("+",.40,x=.25+.145*(i+.5),w=.035,h=.06) for i in range(4)]),
           "caption":foot("The integer bases are 1, 2, 4, 8, 16, ...")}
    if mode>=1:
        state["shifted"]=VGroup(eq_at(r"rS=", .56,x=.115,w=.10,h=.09),
                                *[eq_at(t,.56,x=.25+.145*i,w=.11,h=.09) for i,t in enumerate(("1","r","r^2","r^3",r"\cdots")) if i],
                                *[eq_at("+",.56,x=.25+.145*(i+.5),w=.035,h=.06) for i in range(1,4)])
        state["note"]=text_at("Subtract the shifted row from the original.",.70,size="caption")
    if mode>=2:
        th=load_theme()
        lines=[]
        for i in range(1,5):
            for y in (.40,.56):
                x=.25+.145*i
                a=np.array(normalized_point(x-.037,y+.026))
                b=np.array(normalized_point(x+.037,y-.026))
                lines.append(Line(a,b,color=th["prime_arithmetic"],stroke_width=3))
        state["cancellations"]=VGroup(*lines)
        state["formula"]=eq_at(r"S-rS=1",.22)
        state["note"]=eq_at(r"(1-r)S=1",.70,h=.09)
        state["caption"]=foot("The same tail cancels, provided the series converges")
    if mode>=3:
        state={"title":title("An infinite row becomes one fraction"),
               "formula":eq_at(r"|r|<1,\quad S=\frac{1}{1-r}",.23),
               "row":eq_at(r"1+2^{-s}+4^{-s}+8^{-s}+\cdots=\frac{1}{1-2^{-s}}",.48),
               "caption":foot("For the original zeta series, Re(s) > 1")}
    return state


class GeometricPrimeRows(ChapterScene):
    def animate_timed(self,c):
        self.begin(c,zeta_sum_row())
        self.at(c,1,geometric_state(),until=self.cue(2),check="powers_of_two")
        self.at(c,2,geometric_state(1),until=self.phase(1,1,"start"),check="shifted_series")
        self.phase_move(c,1,1,geometric_state(2),window="subtract_geometric_tail",check="geometric_cancellation")
        self.hold(c,1,2)
        self.mark(c,self.cue(3))
        self.at(c,4,geometric_state(3),until="transition_start",check="geometric_condition",replace=("row",))
        self.finish_to(c,prime_geometric_rows())


def target_grid(n):
    base=prime_geometric_rows().objects
    base["title"]=title("Choose one term from each row")
    base["formula"]=eq_at(rf"\text{{Target: }}{n}^{{-s}}",.22)
    base["caption"]=foot("Which exponent choices give this integer? No choices selected.")
    return base


class UniqueChoices(ChapterScene):
    def animate_timed(self,c):
        self.begin(c,prime_geometric_rows())
        self.mark(c,self.cue(1))
        self.verify(c,"unselected_prime_rows")
        self.at(c,2,target_grid(12),until=self.phase(1,1,"start"),check="predict_twelve")
        self.hold(c,1,1)
        self.at(c,3,tuple_state(12,(2,1,0,0)),until=self.cue(4),window="select_twelve",check="tuple_twelve")
        self.at(c,4,target_grid(30),until=self.phase(2,1,"start"),check="predict_thirty")
        self.hold(c,2,1)
        self.at(c,5,tuple_state(30,(1,1,1,0)),until=self.cue(6),window="select_thirty",check="tuple_thirty")
        recall=tuple_state(60,(2,1,1,0))
        recall["title"]=title("Remember the two factor trees for 60")
        self.at(c,6,recall,until=self.phase(3,1,"start"),check="recall_sixty")
        self.phase_move(c,3,1,tuple_state(45,(0,2,1,0)),window="one_tuple_per_integer",check="unique_tuple_example")
        self.hold(c,3,2)
        self.finish_to(c,unique_tuple_product())


def euler_identity(domain=False):
    state={"title":title("Euler's product formula"),
           "formula":eq_at(r"\zeta(s)=\sum_{n=1}^{\infty}n^{-s}=\prod_{p}\frac{1}{1-p^{-s}}",.38,w=.90,h=.19),
           "caption":foot("The sum runs over integers; the product runs over primes")}
    if domain:
        state["note"]=eq_at(r"\operatorname{Re}(s)>1",.63)
        state["caption"]=foot("Absolute convergence permits rearrangement here; no claim outside this domain")
    return state


class EulerProduct(ChapterScene):
    def animate_timed(self,c):
        self.begin(c,unique_tuple_product())
        self.mark(c,self.cue(1))
        self.verify(c,"unique_choice_entry")
        # Contract the four displayed rows to their geometric-series factors,
        # then generalise to the infinite prime product during the reading hold.
        contracted={"title":title("From rows to factors"),
                    "formula":eq_at(r"\sum_{n=1}^{\infty}n^{-s}",.22),
                    "grid":VGroup(*[eq_at(rf"\frac{{1}}{{1-{p}^{{-s}}}}",.52,x=.15+.19*i,w=.16,h=.13)
                                    for i,p in enumerate((2,3,5,7))],eq_at(r"\cdots",.52,x=.91,w=.07,h=.08)),
                    "caption":foot("Four displayed prime factors; the infinite product includes every prime")}
        self.at(c,2,contracted,until=self.phase(1,1,"start"),window="contract_prime_rows",check="prime_factors")
        self.mark(c,self.phase(1,1,"start"))
        self.change(c,euler_identity(),1.0,until=self.phase(1,1,"end"),window="tuples_to_euler_product",check="euler_identity")
        self.mark(c,self.phase(1,1,"end"))
        self.mark(c,self.cue(3))
        self.at(c,4,euler_identity(True),until="transition_start",check="absolute_convergence")
        self.finish_to(c,zeta_domain_boundary())
