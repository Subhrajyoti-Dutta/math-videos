"""Two original documentary storytelling pilots.

Use real explicit-formula data and finite prime-power multiplication.
Narration drives every important reveal, never an old storyboard timestamp.
"""
import numpy as np
from manim import (VGroup,VMobject,Line,Dot,SurroundingRectangle,FadeIn,FadeOut,
                   Create,Transform,TransformFromCopy,LaggedStart,DOWN,UP,LEFT,RIGHT)
from shared.core.documentary_scene import DocumentaryPrototype
from shared.core.layout import normalized_point,place_in_box
from shared.components.visuals import label,math_label,plot_axes,tile
from shared.mathematics.number_theory import primes_up_to
from shared.core.anchors import install_anchor,record_anchor
from chapter_one_layout import integer_strip,chapter_card


def text_at(text,x,y,w=.86,h=.075,*,role="text",size="body"):
    return place_in_box(label(text,role=role,size=size),(x,y),(w,h))


def eq_at(tex,x,y,w=.86,h=.12):
    return place_in_box(math_label(tex),(x,y),(w,h))


def graph(ax,x,y,color,width=2.8):
    origin=ax.c2p(0,0)
    pts=origin+np.asarray(x)[:,None]*(ax.c2p(1,0)-origin)+np.asarray(y)[:,None]*(ax.c2p(0,1)-origin)
    return VMobject(stroke_color=color,stroke_width=width).set_points_as_corners(pts)


def wave_data(arrays):
    # All displayed paths share an actual x grid and actual amplitude scale.
    x=arrays["reconstruction_x"]
    ix=np.unique(np.r_[np.arange(0,len(x),3),len(x)-1,np.searchsorted(x,13)])
    wave=arrays["pair_waves"][:,ix]
    baseline=arrays["baseline"][ix]
    return x[ix],wave,baseline,arrays["psi_vertices"]


class DocumentaryOpening(DocumentaryPrototype):
    def animate_timed(self,c):
        th=self.theme
        revised=any(e.id=="revision:card:end" for e in c.schedule.events)
        if revised:
            c.wait_until("revision:blank:end")
            card=chapter_card(1,"A pattern nobody put there")
            end=c.schedule.event("revision:card:end").frame
            c.play_until(c.cursor+round(.6*c.schedule.fps),FadeIn(card))
            c.wait_until(end-round(.6*c.schedule.fps))
            c.play_until("revision:card:end",FadeOut(card))
        x,waves,baseline,vertices=wave_data(self.arrays)
        gold=th["prime_arithmetic"];cyan=th["analytic_trend_real"];purple=th["zeros_imaginary"]
        left_heading=text_at("Three waves",.27,.13,.39,.085,role="zeros_imaginary",size="title")
        right_heading=text_at("Weighted count",.73,.13,.39,.085,role="prime_arithmetic",size="title")
        common_height=min(left_heading.height,right_heading.height)
        for item in (left_heading,right_heading):
            item.scale_to_fit_height(common_height)
        bound=max(.5,np.ceil(np.max(np.abs(waves[:3]))*2)/2)
        small=place_in_box(plot_axes(x_range=[0,60,20],y_range=[0,65,20],
                                     x_length=5.25,y_length=3.8,numbers=True),(.73,.49),(.41,.53))
        top=small.c2p(0,65)[1];bottom=small.c2p(0,0)[1]
        height=(top-bottom)*.24
        panels=[];curves=[]
        for i,y in enumerate(np.linspace(top-height/2,bottom+height/2,3)):
            ax=plot_axes(x_range=[0,60,15],y_range=[-bound,bound,bound],
                         x_length=5.10,y_length=height)
            ax.move_to([normalized_point(.27,.49)[0],y,0])
            curve=graph(ax,x,waves[i],purple,2.4)
            panels.append(ax);curves.append(curve)
        step=graph(small,vertices[:,0],vertices[:,1],gold,2.8)
        mid=float(self.arrays["psi0"][np.searchsorted(self.arrays["reconstruction_x"],13)])
        marker=Dot(small.c2p(13,mid),radius=.082,color=gold).set_z_index(4)
        guide=Line(small.c2p(13,0),small.c2p(13,mid),color=gold,stroke_width=2).set_z_index(3)
        tag=label("13",role="prime_arithmetic",size="caption").next_to(small.c2p(13,0),DOWN,buff=.13)
        self.shot(c,"d01",1)
        self.move(c,2.4,FadeIn(left_heading),*[FadeIn(ax) for ax in panels],
                  LaggedStart(*[Create(curve) for curve in curves],lag_ratio=.18),
                  until="d01:extra:thirteen",window="three_real_waves")
        self.extra(c,"d01","thirteen")
        # A question first, then its concrete second image at the spoken cue.
        question=text_at("Why thirteen?",.72,.49,.39,.09,size="title")
        self.move(c,.8,FadeIn(question),until="d01:extra:right")
        self.extra(c,"d01","right")
        self.move(c,2.1,FadeOut(question),FadeIn(right_heading),FadeIn(small),Create(step),
                  FadeIn(marker),Create(guide),FadeIn(tag),until="d01:shot:2",window="introduce_exact_staircase")
        self.check_layout(c,"two_pictures",wave_title=left_heading,waves=VGroup(*panels,*curves),
                          count_title=right_heading,count_plot=VGroup(small,step,marker,guide,tag))
        self.shot(c,"d01",2)
        main=place_in_box(plot_axes(x_range=[0,60,20],y_range=[0,65,20],
                                     x_length=11.2,y_length=4.2,numbers=True),(.5,.565),(.84,.53))
        target_step=graph(main,vertices[:,0],vertices[:,1],gold,2.8)
        main_marker=Dot(main.c2p(13,mid),radius=.082,color=gold).set_z_index(4)
        main_guide=Line(main.c2p(13,0),main.c2p(13,mid),color=gold,stroke_width=2).set_z_index(3)
        main_tag=label("13",role="prime_arithmetic",size="caption").next_to(main.c2p(13,0),DOWN,buff=.13)
        heading=text_at("Adding the waves",.5,.105,.82,.08,size="title")
        exact=text_at("Exact weighted count",.28,.895,.38,.065,role="prime_arithmetic",size="caption")
        finite=text_at("Finite approximation",.73,.895,.38,.065,role="analytic_trend_real",size="caption")
        curve=graph(main,x,baseline,cyan,3)
        counter=text_at("Baseline",.5,.20,.65,.065,role="analytic_trend_real",size="caption")
        # Move the existing count into the centre; the axes and values agree.
        self.move(c,1.35,Transform(small,main),Transform(step,target_step),Transform(marker,main_marker),
                  FadeOut(left_heading),FadeOut(right_heading),Transform(tag,main_tag),Transform(guide,main_guide),
                  *[FadeOut(o) for o in (*panels,*curves)],FadeIn(heading),
                  until="d01:shot:3",window="split_to_common_axes")
        # A tight cue window can use the first part of the planned hold for the
        # addition itself; the actual settled approximation then remains visible.
        self.shot(c,"d01",3)
        self.move(c,.7,FadeIn(curve),FadeIn(counter),FadeIn(exact),FadeIn(finite),
                  until="d01:hold:3:start")
        self.check_layout(c,"baseline",title=heading,counter=counter,plot=VGroup(small,step,curve,marker,guide,tag),
                          exact=exact,approximation=finite)
        c.wait_until("d01:hold:3:start")
        finish=c.schedule.event("d01:hold:3:end").frame
        start=c.cursor
        budget=finish-start
        counts=(1,3,6,10,20,35,50) if revised else (1,5,20)
        if max(counts)>len(waves):
            raise ValueError("Insufficient computed zero pairs")
        cumulative=np.vstack((baseline,baseline+np.cumsum(waves[:max(counts)],axis=0)))
        for j,k in enumerate(counts):
            # Use corresponding numerical points, not shape interpolation
            # between unrelated mathematical objects. Label only settled totals.
            target=graph(main,x,cumulative[k],cyan,3)
            new_counter=text_at(f"{k} wave" if k==1 else f"{k} waves",.5,.20,.65,.065,
                                role="analytic_trend_real",size="caption")
            end=start+round(budget*.76*(j+1)/len(counts))
            c.play_until(end,Transform(curve,target),FadeOut(counter),FadeIn(new_counter))
            counter=new_counter
        self.review_motion(c,"sum_actual_waves",start)
        self.check_layout(c,"final_wave_reconstruction",title=heading,counter=counter,
                          plot=VGroup(small,step,curve,marker,guide,tag),exact=exact,approximation=finite)
        c.wait_until("d01:hold:3:end")
        self.extra(c,"d01","explain")
        pointer=guide
        self.move(c,1.4,marker.animate.scale(1.45),until="d01:shot:4",window="focus_jump")
        self.shot(c,"d01",4)
        # Revisit a genuine wave without drawing an invented counterexample.
        inset_ax=place_in_box(plot_axes(x_range=[0,60,15],y_range=[-bound,bound,bound],
                                          x_length=5.4,y_length=.9),(.5,.22),(.40,.09))
        inset_wave=graph(inset_ax,x,waves[0],purple,2.6)
        self.move(c,1.1,FadeOut(counter),FadeIn(inset_ax),Create(inset_wave),
                  until="d01:hold:4:start",window="one_wave_question")
        self.hold(c,"d01",4)
        self.extra(c,"d01","title")
        title=text_at("The Riemann Hypothesis",.5,.105,.86,.09,size="title")
        date=text_at("1859  •  Millennium Prize Problem",.5,.205,.78,.065,role="muted",size="caption")
        self.move(c,1.35,FadeOut(heading),FadeOut(inset_ax),FadeOut(inset_wave),
                  FadeIn(title),FadeIn(date),until="d01:shot:5",window="title_reveal")
        self.check_layout(c,"title",title=title,date=date,plot=VGroup(small,step,curve,pointer,marker,tag),
                          exact=exact,approximation=finite)
        self.shot(c,"d01",5)
        settled=integer_strip()
        numbers=settled.objects["numbers"]
        new_heading=settled.objects["title"]
        self.move(c,2.0,*[FadeOut(o) for o in (small,step,curve,marker,pointer,tag,exact,finite,title,date)],
                  FadeIn(new_heading),LaggedStart(*[FadeIn(m) for m in numbers],lag_ratio=.035),
                  window="return_to_integers")
        self.check_layout(c,"integer_strip",title=new_heading,integers=numbers)
        record_anchor(self,install_anchor(self,settled),"exit")


class Powers:
    """Persistent grid identities; all entries are actual prime powers."""
    primes=(2,3,5,7)
    def __init__(self):
        self.rows={}
        self.cells={}
        self.headers=VGroup(*[text_at(f"k = {k}",.29+.17*k,.205,.13,.055,role="muted",size="caption")
                              for k in range(4)])
        for i,p in enumerate(self.primes):
            y=.305+.116*i
            lead=text_at(str(p),.13,y,.085,.075,role="prime_arithmetic",size="title")
            cells=[]
            for k in range(4):
                obj=eq_at(str(p**k),.29+.17*k,y,.13,.085)
                self.cells[p,k]=obj
                cells.append(obj)
            continuation=eq_at(r"\cdots",.885,y,.08,.07)
            self.rows[p]=VGroup(lead,*cells,continuation)
    def region(self):
        return VGroup(self.headers,*self.rows.values())
    def marks(self,choices,color):
        return VGroup(*[SurroundingRectangle(self.cells[p,k],color=color,buff=.14,corner_radius=.07,stroke_width=2.8)
                        for p,k in zip(self.primes,choices)])
    def reciprocal_transforms(self):
        return [Transform(o,eq_at("1" if p**k==1 else rf"{p**k}^{{-s}}",
                                  .29+.17*k,.305+.116*self.primes.index(p),.13,.085))
                for (p,k),o in self.cells.items()]


def integer_matrix(reciprocal=False):
    """Finite distributive expansion; entries retain source pair identities."""
    top=(1,2,4);side=(1,3,9)
    def form(n):
        return str(n) if not reciprocal or n==1 else rf"{n}^{{-s}}"
    heads=VGroup(*[eq_at(form(n),.40+.16*i,.29,.12,.08) for i,n in enumerate(top)])
    sides=VGroup(*[eq_at(form(n),.23,.41+.12*j,.12,.08) for j,n in enumerate(side)])
    cells={}
    for j,b in enumerate(side):
        for i,a in enumerate(top):
            cells[a,b]=eq_at(form(a*b),.40+.16*i,.41+.12*j,.12,.08)
    return heads,sides,cells


class DocumentaryEuler(DocumentaryPrototype):
    def animate_timed(self,c):
        th=self.theme;gold=th["prime_arithmetic"]
        bid="d09"
        # Chapter 2 shares the preceding prime-highlighted sum as an entry
        # anchor. Keep the isolated approved pilot behavior unchanged.
        import json,os
        from pathlib import Path
        connected=json.loads(Path(os.environ["MATH_VIDEO_DOCUMENTARY_PLAN"]).read_text()).get("chapter")=="ch02"
        entry=[]
        if connected:
            from chapter_two_layout import zeta_terms_and_primes
            anchor=install_anchor(self,zeta_terms_and_primes())
            record_anchor(self,anchor,"entry")
            entry=list(anchor.objects.values())
        self.shot(c,bid,1)
        if connected:
            c.wait_until(max(c.cursor,3))
        title=text_at("Build sixty",.5,.105,.86,.085,size="title")
        fact=eq_at(r"60=2\times2\times3\times5",.5,.33,.79,.15)
        factors=VGroup(*[tile(n,role="prime_arithmetic",width=1.05,height=1.05).move_to(normalized_point(.29+i*.14,.55))
                          for i,n in enumerate((2,2,3,5))])
        self.move(c,1.8,*[FadeOut(m) for m in entry],FadeIn(title),FadeIn(fact),LaggedStart(*[FadeIn(m) for m in factors],lag_ratio=.2),
                  until="d09:extra:choices",window="recall_sixty")
        self.check_layout(c,"sixty",title=title,equation=fact,factors=factors)
        self.extra(c,bid,"choices")
        grid=Powers()
        grid_title=text_at("One row for each prime",.5,.105,.86,.085,size="title")
        note=text_at("Choose exactly one entry from each row",.5,.885,.86,.065,size="caption",role="muted")
        self.move(c,.8,FadeOut(title),FadeOut(fact),FadeOut(factors),FadeIn(grid_title),FadeIn(grid.headers),
                  until="d09:shot:2")
        self.shot(c,bid,2)
        self.move(c,1.25,LaggedStart(*[FadeIn(m) for m in grid.rows[2]],lag_ratio=.15),
                  until="d09:extra:three",window="powers_of_two")
        self.extra(c,bid,"three")
        self.move(c,1.25,LaggedStart(*[FadeIn(m) for m in grid.rows[3]],lag_ratio=.15),
                  until="d09:extra:other",window="powers_of_three")
        self.extra(c,bid,"other")
        self.move(c,1.5,FadeIn(grid.rows[5]),FadeIn(grid.rows[7]),FadeIn(note),until="d09:extra:twelve")
        self.check_layout(c,"integer_rows",title=grid_title,grid=grid.region(),note=note)
        self.extra(c,bid,"twelve")
        target=text_at("Can you make 12?",.5,.105,.86,.085,size="title")
        self.move(c,.6,FadeOut(grid_title),FadeIn(target),until="d09:shot:3")
        self.shot(c,bid,3)
        self.hold(c,bid,3)
        self.shot(c,bid,4)
        marks=grid.marks((2,1,0,0),gold)
        product=eq_at(r"4\times3\times1\times1=12",.5,.79,.85,.11)
        # Four independently copied entries become the explicit product; no
        # symbolic reciprocal powers have appeared yet.
        self.move(c,1.7,FadeIn(marks),
                  TransformFromCopy(VGroup(grid.cells[2,2],grid.cells[3,1],grid.cells[5,0],grid.cells[7,0]),product),
                  until="d09:extra:thirty",window="build_twelve")
        self.check_layout(c,"twelve",title=target,grid=VGroup(grid.region(),marks),product=product,note=note)
        self.extra(c,bid,"thirty")
        target30=text_at("What about 30?",.5,.105,.86,.085,size="title")
        self.move(c,.6,FadeOut(target),FadeIn(target30),FadeOut(marks),FadeOut(product),
                  until="d09:hold:4:start")
        self.hold(c,bid,4)
        self.shot(c,bid,5)
        marks=grid.marks((1,1,1,0),gold)
        product=eq_at(r"2\times3\times5\times1=30",.5,.79,.85,.11)
        self.move(c,1.25,FadeIn(marks),
                  TransformFromCopy(VGroup(grid.cells[2,1],grid.cells[3,1],grid.cells[5,1],grid.cells[7,0]),product),
                  until="d09:extra:unique",window="build_thirty")
        self.extra(c,bid,"unique")
        unique=text_at("One choice for each integer",.5,.105,.86,.085,size="title")
        marks60=grid.marks((2,1,1,0),gold)
        product60=eq_at(r"4\times3\times5\times1=60",.5,.79,.85,.11)
        self.move(c,1.3,FadeOut(target30),FadeIn(unique),Transform(marks,marks60),Transform(product,product60),
                  until="d09:extra:one",window="unique_choice")
        self.check_layout(c,"unique",title=unique,grid=VGroup(grid.region(),marks),product=product,note=note)
        self.extra(c,bid,"one")
        ones=grid.marks((0,0,0,0),gold)
        unit=eq_at(r"1\times1\times1\times1=1",.5,.79,.85,.11)
        self.move(c,1.15,Transform(marks,ones),Transform(product,unit),until="d09:shot:6",window="choose_no_prime")
        self.shot(c,bid,6)
        # Show a finite integer expansion before switching to reciprocal powers.
        finite=eq_at(r"1,\ 2,\ 3,\ 4,\ 6,\ 9,\ 12,\ 18,\ 36",.5,.79,.85,.11)
        finite_note=text_at("A finite example using the first two rows",.5,.885,.86,.065,size="caption",role="muted")
        self.move(c,1.5,FadeOut(marks),FadeOut(product),FadeIn(finite),FadeOut(note),FadeIn(finite_note),
                  until="d10:extra:enter",window="finite_integer_expansion")
        self.extra(c,"d10","enter")
        self.move(c,.5,FadeOut(finite),FadeOut(finite_note),until="d10:shot:1")
        self.shot(c,"d10",1)
        powers_title=text_at("Turn each choice into a reciprocal power",.5,.105,.86,.085,size="title")
        self.move(c,2.0,FadeOut(unique),FadeIn(powers_title),*grid.reciprocal_transforms(),
                  until="d10:extra:brackets",window="integer_to_reciprocal")
        self.check_layout(c,"reciprocal_rows",title=powers_title,grid=grid.region())
        self.extra(c,"d10","brackets")
        bracket=eq_at(r"(1+2^{-s}+4^{-s})(1+3^{-s}+9^{-s})",.5,.79,.85,.11)
        self.move(c,1.2,FadeIn(bracket),until="d10:shot:2")
        self.shot(c,"d10",2)
        # A genuine 3 by 3 distributive expansion. Highlight one factor pair
        # at a time; the products are calculated from the displayed choices.
        mh,ms,mc=integer_matrix(True)
        matrix_title=text_at("Multiply every choice by every choice",.5,.105,.86,.085,size="title")
        bracket_top=eq_at(r"(1+2^{-s}+4^{-s})(1+3^{-s}+9^{-s})",.5,.19,.85,.095)
        finite_caption=text_at("Finite expansion of two truncated rows",.5,.885,.86,.065,role="muted",size="caption")
        self.move(c,1.0,FadeOut(powers_title),FadeIn(matrix_title),
                  *[FadeOut(row) for row in grid.rows.values()],FadeOut(grid.headers),
                  Transform(bracket,bracket_top),FadeIn(mh),FadeIn(ms),FadeIn(finite_caption),
                  until="d10:shot:3",window="brackets_to_matrix")
        self.move(c,2.1,LaggedStart(*[TransformFromCopy(VGroup(mh[i],ms[j]),mc[a,b])
                                      for j,b in enumerate((1,3,9)) for i,a in enumerate((1,2,4))],lag_ratio=.16),
                  until="d10:shot:3",window="expand_nine_products")
        self.check_layout(c,"finite_product",title=matrix_title,brackets=bracket,
                          matrix=VGroup(mh,ms,*mc.values()),note=finite_caption)
        self.shot(c,"d10",3)
        focus=VGroup(*[SurroundingRectangle(m,color=gold,buff=.13,corner_radius=.06,stroke_width=2.6)
                       for m in (mh[2],ms[1],mc[4,3])])
        equation=eq_at(r"4^{-s}\times3^{-s}=12^{-s}",.5,.78,.80,.11)
        self.move(c,.8,FadeIn(focus),TransformFromCopy(mc[4,3],equation),
                  until="d10:hold:3:start",window="one_product_term")
        self.check_layout(c,"twelve_reciprocal",title=matrix_title,brackets=bracket,
                          matrix=VGroup(mh,ms,*mc.values(),focus),equation=equation,note=finite_caption)
        self.hold(c,"d10",3)
        self.extra(c,"d10","thirty")
        five=eq_at(r"5^{-s}",.865,.53,.105,.08)
        five_label=text_at("5 row",.865,.43,.12,.06,role="prime_arithmetic",size="caption")
        eq30=eq_at(r"2^{-s}\times3^{-s}\times5^{-s}=30^{-s}",.5,.78,.84,.11)
        newfocus=VGroup(*[SurroundingRectangle(m,color=gold,buff=.13,corner_radius=.06,stroke_width=2.6)
                          for m in (mh[1],ms[1],five)])
        self.move(c,.9,FadeOut(equation),FadeOut(focus),FadeIn(five),FadeIn(five_label),until="d10:shot:4")
        self.move(c,1.25,FadeIn(newfocus),TransformFromCopy(VGroup(mh[1],ms[1],five),eq30),
                  until="d10:shot:4",window="include_five")
        self.check_layout(c,"thirty_reciprocal",title=matrix_title,brackets=bracket,
                          matrix=VGroup(mh,ms,*mc.values(),newfocus,five,five_label),equation=eq30,note=finite_caption)
        self.shot(c,"d10",4)
        all_title=text_at("Every integer appears exactly once",.5,.105,.86,.085,size="title")
        sumline=eq_at(r"1+2^{-s}+3^{-s}+4^{-s}+5^{-s}+\cdots",.5,.79,.86,.11)
        self.move(c,1.7,FadeOut(matrix_title),FadeIn(all_title),FadeOut(bracket),
                  FadeOut(mh),FadeOut(ms),*[FadeOut(m) for m in mc.values()],FadeOut(eq30),FadeOut(finite_caption),
                  FadeOut(five),FadeOut(five_label),FadeOut(newfocus),
                  FadeIn(grid.headers),*[FadeIn(row) for row in grid.rows.values()],FadeIn(sumline),
                  until="d10:shot:5",window="return_to_prime_rows")
        self.check_layout(c,"all_integer_terms",title=all_title,rows=grid.region(),sum=sumline)
        self.shot(c,"d10",5)
        geometric_title=text_at("An infinite row becomes one fraction",.5,.105,.86,.085,size="title")
        # Equal powers occupy exactly the same columns; the shifted row has
        # an empty first column. Cancellation is a visible operation.
        powers=("1","r","r^2","r^3",r"\cdots")
        row_terms=[eq_at(v,.28+.14*i,.38,.10,.08) for i,v in enumerate(powers)]
        shift_terms=[eq_at(v,.28+.14*i,.52,.10,.08) for i,v in enumerate(powers) if i]
        row=VGroup(eq_at(r"S=",.15,.38,.11,.08),*row_terms,
                   *[eq_at("+",.28+.14*(i+.5),.38,.035,.06) for i in range(4)])
        shifted=VGroup(eq_at(r"rS=",.15,.52,.11,.08),*shift_terms,
                       *[eq_at("+",.28+.14*(i+.5),.52,.035,.06) for i in range(1,4)])
        self.move(c,1.3,FadeOut(all_title),FadeIn(geometric_title),FadeOut(grid.headers),
                  *[FadeOut(o) for o in grid.rows.values()],FadeOut(sumline),FadeIn(row),FadeIn(shifted),
                  until="d10:extra:geometric_ratio",window="geometric_shift")
        self.extra(c,"d10","geometric_ratio")
        ratio=eq_at(r"r=2^{-s},\quad |r|<1",.5,.22,.85,.095)
        subtract=eq_at(r"S-rS=1",.5,.69,.78,.115)
        cancels=VGroup(*[Line(m.get_corner(DOWN+LEFT),m.get_corner(UP+RIGHT),color=gold,stroke_width=3)
                          for m in (*row_terms[1:],*shift_terms)])
        self.move(c,1.1,FadeIn(ratio),LaggedStart(*[Create(l) for l in cancels],lag_ratio=.08),
                  FadeIn(subtract),until="d10:extra:geometric_sum",window="cancel_matching_powers")
        self.extra(c,"d10","geometric_sum")
        solved=eq_at(r"S=\frac{1}{1-r}=\frac{1}{1-2^{-s}}",.5,.69,.85,.14)
        self.move(c,1.3,Transform(subtract,solved),until="d10:extra:contract",window="solve_geometric_series")
        self.check_layout(c,"geometric_series",title=geometric_title,ratio=ratio,rows=VGroup(row,shifted,cancels),solution=subtract)
        self.extra(c,"d10","contract")
        fractions=VGroup(*[eq_at(rf"\frac{{1}}{{1-{p}^{{-s}}}}",.16+.19*i,.50,.16,.17) for i,p in enumerate((2,3,5,7))])
        continuation=eq_at(r"\cdots",.90,.50,.07,.07)
        other_fractions=list(fractions)[1:]
        self.move(c,1.4,FadeOut(row),FadeOut(shifted),FadeOut(cancels),FadeOut(ratio),
                  Transform(subtract,fractions[0]),*[FadeIn(m) for m in other_fractions],FadeIn(continuation),
                  until="d10:hold:5:start",window="contract_rows")
        factors=VGroup(subtract,*other_fractions)
        self.hold(c,"d10",5)
        self.shot(c,"d10",6)
        final_title=text_at("Euler's product formula",.5,.105,.86,.085,size="title")
        lhs=eq_at(r"\zeta(s)=\sum_{n=1}^{\infty} n^{-s}",.5,.34,.86,.14)
        rhs=eq_at(r"=\prod_{p}\frac{1}{1-p^{-s}}",.5,.57,.86,.18)
        domain=eq_at(r"\operatorname{Re}(s)>1",.5,.82,.68,.10)
        self.move(c,.8,FadeOut(geometric_title),FadeIn(final_title),FadeOut(factors),FadeOut(continuation),
                  FadeIn(lhs),FadeIn(rhs),FadeIn(domain),until="d10:hold:6:start",window="reveal_euler_identity")
        self.check_layout(c,"euler_identity",title=final_title,integer_sum=lhs,prime_product=rhs,domain=domain)
        self.hold(c,"d10",6)
        self.shot(c,"d10",7)
        left=text_at("All positive integers",.5,.225,.8,.045,role="muted",size="caption")
        right=text_at("Only prime numbers",.5,.71,.8,.06,role="prime_arithmetic",size="caption")
        self.move(c,1.15,FadeIn(left),FadeIn(right),until="d10:extra:domain",window="meaning_of_bridge")
        self.extra(c,"d10","domain")
        self.check_layout(c,"bridge_domain",title=final_title,left=left,integer_sum=lhs,prime_product=rhs,right=right,domain=domain)
        if connected:
            from chapter_two_layout import euler_boundary
            # Retain exactly the settled visible composition as the reusable
            # starting state for Chapter 3 (no cut or rearrangement).
            anchor=install_anchor(self,euler_boundary())
            record_anchor(self,anchor,"exit")
