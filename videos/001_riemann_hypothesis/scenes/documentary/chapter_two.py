"""Chapter 2: concrete distances, actual sums, then the domain boundary."""
import math
import mpmath as mp
import numpy as np
from manim import (VGroup,Line,Dot,Rectangle,DashedLine,Arrow,FadeIn,FadeOut,Create,
                   Transform,TransformFromCopy,LaggedStart,UpdateFromAlphaFunc,UP,DOWN,LEFT)
from shared.core.documentary_scene import DocumentaryPrototype
from shared.core.anchors import install_anchor,record_anchor
from shared.core.layout import normalized_point
from shared.components.visuals import label,plot_axes
from chapter_one_layout import heading,caption,eq_at,plot_formula,text_at,integer_ruler,chapter_card,graph
from chapter_two_layout import fraction_row,term_bars,harmonic_terms,real_data,real_plot,zeta_real_curve,zeta_terms_and_primes


class ConnectedBeat(DocumentaryPrototype):
    def begin(self,c,anchor):
        state=install_anchor(self,anchor)
        record_anchor(self,state,"entry")
        return state.objects

    def settle(self,c,anchor):
        record_anchor(self,install_anchor(self,anchor),"exit")

    def first(self,c,key):
        c.wait_until(key)
        c.wait_until(max(c.cursor,3))

    def fade_to(self,c,old,new,*,until,window=None,seconds=1.3):
        self.move(c,seconds,*[FadeOut(m) for m in old],*[FadeIn(m) for m in new],
                  until=until,window=window)


class InfiniteSums(ConnectedBeat):
    def animate_timed(self,c):
        th=self.theme;cyan=th["analytic_trend_real"];gold=th["prime_arithmetic"]
        state=self.begin(c,integer_ruler(self.arrays))
        c.wait_until(3)
        card=chapter_card(2,"The sum that contains every prime")
        c.play_until("revision:blank:end",*[FadeOut(m) for m in state.values()])
        c.play_until(c.cursor+round(.6*c.schedule.fps),FadeIn(card))
        end=c.schedule.event("revision:card:end").frame
        c.wait_until(end-round(.6*c.schedule.fps))
        c.play_until("revision:card:end",FadeOut(card))
        self.shot(c,"d06",1)
        title=heading("One metre from a wall")
        a=np.array(normalized_point(.12,.52));b=np.array(normalized_point(.88,.52))
        point=lambda x:a+(b-a)*x
        ruler=Line(a,b,color=th["axes"],stroke_width=3)
        # A labelled destination, not a bright solid bar. The endpoint
        # and its 1 m label remain unobstructed.
        wall_line=Line(b,b+UP*.88,color=th["axes"],stroke_width=3)
        wall_name=label("Wall",size="caption",role="muted").next_to(wall_line,UP,buff=.12)
        wall=VGroup(wall_line,wall_name)
        distance=eq_at(r"1\ \mathrm{m}",.5,.72,.3,.085)
        person=Dot(a,radius=.10,color=cyan).set_z_index(3)
        zero=label("0",size="caption",role="muted").next_to(a,DOWN,buff=.14)
        one=label("1 m",size="caption",role="muted").next_to(b,DOWN,buff=.14)
        self.move(c,1.0,FadeIn(title),Create(ruler),FadeIn(wall),FadeIn(person),FadeIn(zero),FadeIn(one),FadeIn(distance),
                  until="d06:extra:half",window="one_metre")
        self.extra(c,"d06","half")
        segments=VGroup();labels=VGroup()
        begin=c.cursor;end=c.schedule.event("d06:extra:distances").frame
        for i,k in enumerate((1,2,3)):
            start=1-2.**(-(k-1));stop=1-2.**(-k)
            seg=Line(point(start),point(stop),color=cyan if i%2==0 else gold,stroke_width=10)
            frac=eq_at(rf"\frac{{1}}{{{2**k}}}",.12+.76*(start+stop)/2,.40,.105,.09)
            segments.add(seg);labels.add(frac)
            c.play_until(begin+round((end-begin)*(i+1)/3),Create(seg),person.animate.move_to(point(stop)),FadeIn(frac))
        self.review_motion(c,"half_steps",begin)
        self.extra(c,"d06","distances")
        rem=DashedLine(point(.875)+UP*.30,b+UP*.30,color=gold,stroke_width=2,dash_length=.06)
        rem_label=text_at("Still a little distance left",.67,.67,.40,.065,size="caption",role="prime_arithmetic")
        self.move(c,1.25,FadeOut(distance),Create(rem),FadeIn(rem_label),until="d06:shot:2",
                  window="remaining_distance")
        self.shot(c,"d06",2)
        c.wait_until("d06:hold:2:start")
        end=c.schedule.event("d06:hold:2:end").frame;begin=c.cursor
        for i,k in enumerate((4,5,6,7)):
            start=1-2.**(-(k-1));stop=1-2.**(-k)
            seg=Line(point(start),point(stop),color=cyan if i%2 else gold,stroke_width=10)
            segments.add(seg)
            target=DashedLine(point(stop)+UP*.30,b+UP*.30,color=gold,stroke_width=2,dash_length=.04)
            c.play_until(begin+round((end-begin)*.60*(i+1)/4),Create(seg),person.animate.move_to(point(stop)),Transform(rem,target))
        identity=eq_at(r"\frac12+\frac14+\frac18+\cdots=1",.5,.79,.78,.12)
        self.move(c,.7,FadeIn(identity),until="d06:hold:2:end")
        self.check_layout(c,"geometric_limit",title=title,diagram=VGroup(ruler,wall,person,zero,one,segments,labels,rem,rem_label),formula=identity)
        c.wait_until("d06:hold:2:end")
        self.extra(c,"d06","shrink")
        contrast=heading("Do shrinking terms always have a finite sum?")
        self.move(c,.8,FadeOut(title),FadeIn(contrast),until="d06:shot:3")
        self.shot(c,"d06",3)
        hr=harmonic_terms()
        self.fade_to(c,[contrast,ruler,wall,person,zero,one,segments,labels,rem,rem_label,identity],
                     [hr.objects["title"],hr.objects["terms"],hr.objects["bars"]],until="d06:extra:groups",window="harmonic_terms")
        self.extra(c,"d06","groups")
        group_title=heading("Group the terms into blocks")
        # Every bar is drawn to the same numerical length scale. The block
        # widths are sums of exact reciprocals; lower-bound strips are 1/2.
        rows=[];block_labels=[];bounds=[]
        for j,(lo,hi) in enumerate(((3,4),(5,8),(9,16))):
            y=.34+.18*j
            desc=eq_at(rf"\frac1{{{lo}}}+\cdots+\frac1{{{hi}}}" if lo>3 else r"\frac13+\frac14",.21,y,.27,.09)
            origin=np.array(normalized_point(.39,y))
            cursor=0.;pieces=[]
            for n in range(lo,hi+1):
                width=6./n
                rect=Rectangle(width=width,height=.34,stroke_color=th["background"],stroke_width=1,
                               fill_color=cyan,fill_opacity=.75)
                rect.move_to(origin+np.array([cursor+width/2,0.,0.]))
                cursor+=width;pieces.append(rect)
            benchmark=Line(origin+DOWN*.36,origin+np.array([3.,-.36,0.]),color=gold,stroke_width=3)
            value=eq_at(rf"{hi-lo+1}\cdot\frac1{{{hi}}}=\frac12",.82,y,.23,.09)
            rows.append(VGroup(*pieces));block_labels.append(desc);bounds.append(VGroup(benchmark,value))
        note=caption("Cyan: exact reciprocal lengths. Gold: a half-unit lower bound.")
        self.fade_to(c,[hr.objects["title"],hr.objects["terms"],hr.objects["bars"]],
                     [group_title,block_labels[0],rows[0],bounds[0],note],until="d06:shot:4",window="first_harmonic_block")
        self.shot(c,"d06",4)
        self.move(c,1.2,FadeIn(block_labels[1]),LaggedStart(*[FadeIn(m) for m in rows[1]],lag_ratio=.15),
                  FadeIn(bounds[1]),until="d06:hold:4:start")
        c.wait_until("d06:hold:4:start")
        self.move(c,1.6,FadeIn(block_labels[2]),LaggedStart(*[FadeIn(m) for m in rows[2]],lag_ratio=.08),
                  FadeIn(bounds[2]),until="d06:hold:4:end",window="harmonic_blocks")
        self.check_layout(c,"three_harmonic_blocks",title=group_title,rows=VGroup(*rows,*block_labels,*bounds),caption=note)
        c.wait_until("d06:hold:4:end")
        self.extra(c,"d06","double")
        continuation=text_at("Each new block adds at least one half.",.5,.79,.82,.065,role="prime_arithmetic")
        self.move(c,1.0,FadeIn(continuation),until="d06:extra:diverge")
        self.extra(c,"d06","diverge")
        new=heading("A lower bound that grows without limit")
        inequality=eq_at(r"1+\frac12+\frac12+\frac12+\cdots\longrightarrow\infty",.5,.47,.83,.15)
        self.fade_to(c,[group_title,*rows,*block_labels,*bounds,note,continuation],
                     [new,inequality],until="d06:shot:5",window="unbounded_sum")
        self.shot(c,"d06",5)
        compare=heading("Two very different infinite sums")
        left=text_at("Geometric",.27,.30,.40,.085,size="title",role="analytic_trend_real")
        right=text_at("Harmonic",.73,.30,.40,.085,size="title",role="prime_arithmetic")
        lsum=eq_at(r"\frac12+\frac14+\frac18+\cdots",.27,.48,.42,.12)
        rsum=eq_at(r"1+\frac12+\frac13+\cdots",.73,.48,.42,.12)
        limit=eq_at(r"=1",.27,.67,.40,.12)
        diverge=eq_at(r"\longrightarrow\infty",.73,.67,.40,.12)
        self.move(c,1.2,FadeOut(new),FadeOut(inequality),FadeIn(compare),FadeIn(left),FadeIn(right),
                  FadeIn(lsum),FadeIn(rsum),FadeIn(limit),FadeIn(diverge),window="compare_infinite_sums")
        self.check_layout(c,"convergent_divergent",title=compare,left=VGroup(left,lsum,limit),
                          right=VGroup(right,rsum,diverge))
        remaining=c.schedule.frames-3-c.cursor
        if remaining<3:
            raise ValueError("No comparison observation budget")
        c.wait_until(c.cursor+round(remaining*.55))
        target=harmonic_terms()
        self.move(c,1.3,*[FadeOut(m) for m in (compare,left,right,lsum,rsum,limit,diverge)],
                  *[FadeIn(m) for m in target.objects.values()],window="return_to_reciprocals")
        self.check_layout(c,"harmonic_exit",**target.objects)
        self.settle(c,target)


class BaselToZeta(ConnectedBeat):
    def animate_timed(self,c):
        th=self.theme;cyan=th["analytic_trend_real"];gold=th["prime_arithmetic"]
        state=self.begin(c,harmonic_terms())
        self.first(c,"d07:shot:1")
        title=heading("Square each denominator")
        terms=state["terms"];bars=state["bars"];note=state["caption"]
        self.move(c,2.1,FadeOut(state["title"]),FadeIn(title),FadeOut(note),
                  Transform(terms,fraction_row(2)),Transform(bars,term_bars(2)),
                  until="d07:extra:finite",window="square_terms")
        self.check_layout(c,"reciprocal_squares",title=title,terms=terms,bars=bars)
        self.extra(c,"d07","finite")
        partial=eq_at(r"1,\quad 1.25,\quad 1.3611\ldots",.5,.85,.82,.10)
        self.move(c,1.0,FadeIn(partial),until="d07:shot:2")
        self.shot(c,"d07",2)
        # Exact finite sums, sampled at actual integer N, against exact limit.
        ax=plot_axes(x_range=[0,30,10],y_range=[0,1.8,.5],x_length=10.4,y_length=4.25,numbers=True)
        ax.move_to(normalized_point(.52,.56))
        n=np.arange(1,31);vals=np.cumsum(1/n.astype(float)**2)
        limit=math.pi**2/6
        line=DashedLine(ax.c2p(0,limit),ax.c2p(30,limit),color=gold,stroke_width=2)
        limit_label=plot_formula(r"\frac{\pi^2}{6}\approx1.644934",w=.8,h=.11)
        trace=graph(ax,n,vals,cyan,3)
        dots=VGroup(*[Dot(ax.c2p(i,val),radius=.045,color=cyan) for i,val in zip(n,vals)])
        cap=caption("Actual finite partial sums; the Basel result is not proved here.")
        self.move(c,1.4,FadeOut(terms),FadeOut(bars),FadeOut(partial),FadeIn(ax),
                  Create(trace),LaggedStart(*[FadeIn(m) for m in dots],lag_ratio=.025),
                  Create(line),FadeIn(limit_label),FadeIn(cap),until="d07:hold:2:start",window="basel_partial_sums")
        self.check_layout(c,"basel_limit",title=title,formula=limit_label,plot=VGroup(ax,line,trace,dots),caption=cap)
        self.hold(c,"d07",2)
        self.extra(c,"d07","circle")
        # A circle is a visual reference to pi, not a purported proof.
        circle_note=caption("A circle constant appears in a sum of reciprocal squares.")
        self.move(c,1.0,Transform(cap,circle_note),until="d07:extra:basel")
        self.extra(c,"d07","basel")
        new=heading("The Basel problem")
        result=eq_at(r"1+\frac1{2^2}+\frac1{3^2}+\cdots=\frac{\pi^2}{6}",.5,.46,.88,.17)
        self.fade_to(c,[title,ax,line,trace,dots,limit_label,cap],[new,result],
                     until="d07:extra:variable",window="basel_identity")
        self.extra(c,"d07","variable")
        family=heading("What if the exponent were a variable?")
        explicit=eq_at(r"1+\frac1{2^s}+\frac1{3^s}+\frac1{4^s}+\cdots",.5,.46,.88,.17)
        self.move(c,1.0,FadeOut(new),FadeIn(family),until="d07:shot:3")
        self.shot(c,"d07",3)
        self.move(c,1.0,Transform(result,explicit),until="d07:extra:function",window="replace_exponent")
        self.extra(c,"d07","function")
        fn=eq_at(r"\zeta(s)=\sum_{n=1}^{\infty}\frac1{n^s}",.5,.24,.85,.13)
        self.move(c,1.0,FadeIn(fn),until="d07:shot:4")
        self.shot(c,"d07",4)
        # Substitute into the very same visible expression.
        value=eq_at(r"s=2,\qquad \zeta(2)=\frac{\pi^2}{6}",.5,.73,.85,.12)
        numeric=eq_at(r"1+\frac1{2^2}+\frac1{3^2}+\frac1{4^2}+\cdots",.5,.46,.88,.17)
        self.move(c,1.15,Transform(result,numeric),FadeIn(value),until="d07:extra:three",window="specialize_exponents")
        self.extra(c,"d07","three")
        cubic=eq_at(r"1+\frac1{2^3}+\frac1{3^3}+\frac1{4^3}+\cdots",.5,.46,.88,.17)
        v3=eq_at(r"s=3,\qquad\zeta(3)\approx1.202056",.5,.73,.85,.12)
        self.move(c,1.1,Transform(result,cubic),Transform(value,v3),until="d07:extra:four")
        self.extra(c,"d07","four")
        fourth=eq_at(r"1+\frac1{2^4}+\frac1{3^4}+\frac1{4^4}+\cdots",.5,.46,.88,.17)
        v4=eq_at(r"s=4,\qquad\zeta(4)\approx1.082323",.5,.73,.85,.12)
        self.move(c,1.0,Transform(result,fourth),Transform(value,v4),until="d07:shot:5")
        self.shot(c,"d07",5)
        target=zeta_real_curve()
        self.move(c,1.4,FadeOut(family),FadeOut(fn),FadeOut(result),FadeOut(value),
                  *[FadeIn(m) for m in target.objects.values()],window="family_to_real_curve")
        self.check_layout(c,"real_zeta_exit",**target.objects)
        self.settle(c,target)


class ConvergenceBoundary(ConnectedBeat):
    def animate_timed(self,c):
        th=self.theme;gold=th["prime_arithmetic"];cyan=th["analytic_trend_real"]
        state=self.begin(c,zeta_real_curve())
        self.first(c,"d08:shot:1")
        self.extra(c,"d08","larger")
        # The marker follows the sampled true zeta curve; no finite value
        # is displayed at 1. Numeric values appear only at settled inputs.
        ax,asym,curve,point=state["plot"]
        def travel(a,b,until,window,old_label):
            new=caption(f"At s = {b:g}, the sum is approximately {float(mp.zeta(b)):.4f}")
            def update(m,alpha):
                exponent=a+(b-a)*alpha
                value=float(mp.zeta(exponent))
                ss,zz=real_data()
                index=np.searchsorted(ss,exponent)
                x=np.insert(ss,index,exponent);y=np.insert(zz,index,value)
                curve.become(graph(ax,x,y,cyan,3))
                point.move_to(ax.c2p(exponent,value))
            # The entire graph family is a moving object; do not cache the
            # curve as a static background while its highlighted point moves.
            start=c.cursor
            end=min(c.schedule.event(until).frame,start+round(2.6*c.schedule.fps))
            if end-start<3:
                raise ValueError("Insufficient time to show zeta movement and settled numerical value")
            stop=start+max(1,round((end-start)*.78))
            c.play_until(stop,UpdateFromAlphaFunc(state["plot"],update),FadeOut(old_label))
            c.play_until(end,FadeIn(new))
            self.review_motion(c,window,start)
            return new
        note=travel(4.,6.,"d08:extra:smaller","vary_exponent",state["caption"])
        self.extra(c,"d08","smaller")
        note=travel(6.,1.2,"d08:shot:2","approach_one",note)
        self.shot(c,"d08",2)
        new=heading("At s = 1, the harmonic series returns")
        harmonic=eq_at(r"1+\frac12+\frac13+\frac14+\cdots\longrightarrow\infty",.5,.46,.88,.15)
        warning=caption("The original sum does not have a finite value at s = 1.",role="prime_arithmetic")
        self.fade_to(c,[state["title"],state["formula"],state["plot"],note],[new,harmonic,warning],
                     until="d08:extra:line",window="harmonic_boundary")
        self.extra(c,"d08","line")
        region_title=heading("Where the original series converges")
        origin=np.array(normalized_point(.14,.55));end=np.array(normalized_point(.86,.55))
        p=lambda s:origin+(end-origin)*((s+1)/6)
        axis=Line(origin,end,color=th["axes"],stroke_width=3)
        tick=VGroup(*[VGroup(Line(p(i)+UP*.08,p(i)+DOWN*.08,color=th["axes"],stroke_width=2),
                           label(i,size="caption",role="muted").next_to(p(i),DOWN,buff=.14))
                      for i in range(-1,6)])
        boundary=DashedLine(p(1)+UP*.10,p(1)+UP*1.25,color=gold,stroke_width=3)
        self.fade_to(c,[new,harmonic,warning],[region_title,axis,tick,boundary],until="d08:shot:3",window="domain_axis")
        self.shot(c,"d08",3)
        valid=Line(p(1)+UP*.60,p(5)+UP*.60,color=cyan,stroke_width=7)
        from manim import Circle
        open_end=Circle(radius=.085,color=cyan,stroke_width=3,fill_color=th["background"],fill_opacity=1).move_to(p(1)+UP*.60).set_z_index(2)
        valid_text=eq_at(r"s>1",.65,.34,.32,.11)
        converges=text_at("Series converges",.65,.71,.33,.075,role="analytic_trend_real")
        invalid=text_at("Series diverges",.255,.71,.30,.075,role="muted")
        self.move(c,1.2,Create(valid),FadeIn(open_end),FadeIn(valid_text),FadeIn(invalid),FadeIn(converges),until="d08:hold:3:start",
                  window="valid_series_domain")
        self.check_layout(c,"series_domain",title=region_title,plot=VGroup(axis,tick,boundary,valid,open_end,valid_text,invalid,converges))
        self.hold(c,"d08",3)
        self.extra(c,"d08","extension")
        promise=caption("A different definition will extend zeta beyond this boundary.")
        self.move(c,1.0,FadeIn(promise),until="d08:extra:primes")
        self.extra(c,"d08","primes")
        target=zeta_terms_and_primes()
        plain=fraction_row(symbolic=True,y=.47)
        self.fade_to(c,[region_title,axis,tick,boundary,valid,open_end,valid_text,invalid,converges,promise],
                     [target.objects["title"],target.objects["formula"],plain],until="d08:shot:4",window="return_to_integer_terms")
        self.shot(c,"d08",4)
        self.move(c,.8,Transform(plain,target.objects["terms"]),FadeIn(target.objects["caption"]),window="prime_bases")
        self.check_layout(c,"prime_bases_exit",**target.objects)
        self.settle(c,target)
