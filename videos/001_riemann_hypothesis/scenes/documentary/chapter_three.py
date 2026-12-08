"""Chapter 3: rotation, complex sums, maps, continuation and zeros."""
import math
import cmath
import numpy as np
from manim import (VGroup,Line,Dot,DashedLine,Arrow,FadeIn,FadeOut,Create,
                   Transform,TransformFromCopy,Rotate,LaggedStart,UpdateFromAlphaFunc,
                   Indicate,Circle,linear,UP,DOWN,LEFT,RIGHT)
from chapter_two import ConnectedBeat
from chapter_two_layout import euler_boundary
from chapter_one_layout import heading,caption,eq_at,plot_formula,text_at,chapter_card
from chapter_three_layout import (Plane,single_plane,rotation_plane,complex_plane,arrow_planes,panel_names,
    zeta_value,partial_objects,zeta_input_output,map_groups,map_planes,mapping_pairs,zeta_map,
    zero_overview,critical_line_and_pair,critical_output_plane)
from shared.components.visuals import label
from shared.mathematics.complex_analysis import partial_sum_path,critical_line_samples,polyline_crossings
from shared.core.anchors import install_anchor,record_anchor


class ComplexNumbers(ConnectedBeat):
    def animate_timed(self,c):
        th=self.theme;cyan=th["analytic_trend_real"];gold=th["prime_arithmetic"];purple=th["zeros_imaginary"]
        state=self.begin(c,euler_boundary())
        c.wait_until(3)
        card=chapter_card(3,"A function that leaves the number line")
        c.play_until("revision:blank:end",*[FadeOut(m) for m in state.values()])
        c.play_until(c.cursor+round(.6*c.schedule.fps),FadeIn(card))
        end=c.schedule.event("revision:card:end").frame
        c.wait_until(end-round(.6*c.schedule.fps))
        c.play_until("revision:card:end",FadeOut(card))
        self.shot(c,"d11",1)
        title=heading("Bernhard Riemann, 1859")
        paper=text_at("On the Number of Primes Less Than a Given Magnitude",.5,.36,.83,.11,size="title")
        euler=eq_at(r"\zeta(s)=\sum_{n=1}^{\infty} n^{-s}",.5,.62,.85,.14)
        note=caption("Title of the 1859 paper, in English translation")
        self.move(c,1.2,FadeIn(title),FadeIn(paper),FadeIn(euler),FadeIn(note),
                  until="d11:extra:numberline",window="riemann_question")
        self.extra(c,"d11","numberline")
        p=rotation_plane()
        axis=p.real_axis
        arrow=p.arrow(2,color=cyan)
        new=heading("The Complex Plane")
        self.fade_to(c,[title,paper,euler,note],[new,axis,arrow],
                     until="d11:shot:2",window="real_direction")
        self.shot(c,"d11",2)
        vertical=p.imag_axis
        grid=p.grid
        newtitle=new
        unit=p.arrow(1,color=cyan)
        self.move(c,1.1,Transform(arrow,unit),Create(vertical),FadeIn(grid),
                  until="d11:extra:i_squared",window="grow_complex_axes")
        self.extra(c,"d11","i_squared")
        begin=c.cursor;end=c.schedule.event("d11:shot:3").frame
        mid=begin+round((end-begin)*.34)
        c.play_until(mid,Rotate(arrow,angle=math.pi/2,about_point=p.project(0)))
        stop=begin+round((end-begin)*.68)
        c.play_until(stop,Rotate(arrow,angle=math.pi/2,about_point=p.project(0)))
        identity=plot_formula(r"i^2=-1",w=.85,h=.11)
        c.play_until(end-1,FadeIn(identity))
        self.review_motion(c,"rotate_unit",begin)
        self.check_layout(c,"two_quarter_turns",title=newtitle,formula=identity,
                          plot=VGroup(grid,axis,vertical,arrow))
        self.shot(c,"d11",3)
        double=plot_formula(r"1\cdot2=2",w=.85,h=.11)
        begin=c.cursor;end=c.schedule.event("d11:hold:3:start").frame
        finish=min(end,begin+round(1.7*c.schedule.fps))
        if finish-begin<3:
            raise ValueError("Insufficient doubling demonstration time")
        mid=begin+max(1,round((finish-begin)*.34))
        c.play_until(mid,Transform(arrow,p.arrow(1,color=cyan)),FadeOut(identity))
        c.play_until(finish,Transform(arrow,p.arrow(2,color=cyan)),FadeIn(double))
        identity=double
        self.review_motion(c,"double_length",begin)
        self.hold(c,"d11",3)
        self.extra(c,"d11","negative")
        neg=plot_formula(r"2\cdot(-1)=-2",w=.85,h=.11)
        self.move(c,1.5,Rotate(arrow,angle=math.pi,about_point=p.project(0)),Transform(identity,neg),
                  until="d11:extra:rotate",window="half_turn")
        self.extra(c,"d11","rotate")
        quarter=plot_formula(r"(-2)\cdot i=-2i",w=.85,h=.11)
        self.move(c,1.2,Rotate(arrow,angle=math.pi/2,about_point=p.project(0)),Transform(identity,quarter),
                  until="d11:extra:coordinates",window="quarter_turn")
        self.extra(c,"d11","coordinates")
        big=p;point=3+4j
        ztitle=newtitle
        zformula=plot_formula(r"z=3+4i",w=.85,h=.11)
        zarrow=big.arrow(point,color=cyan)
        hx=DashedLine(big.project(0),big.project(3),color=gold,stroke_width=2)
        vy=DashedLine(big.project(3),big.project(point),color=purple,stroke_width=2)
        xlab=label("3",role="prime_arithmetic",size="caption").next_to(hx,UP,buff=.10)
        ylab=label("4",role="zeros_imaginary",size="caption").next_to(vy,RIGHT,buff=.08)
        begin=c.cursor;end=c.schedule.event("d11:shot:4").frame
        mid=begin+max(1,round((end-begin)*.48))
        c.play_until(mid,FadeOut(identity),FadeIn(zformula),
                     Transform(arrow,zarrow))
        c.play_until(end,Create(hx),Create(vy),FadeIn(xlab),FadeIn(ylab))
        zarrow=arrow
        self.review_motion(c,"rectangular_coordinates",begin)
        self.shot(c,"d11",4)
        polar=plot_formula(r"|z|=\sqrt{3^2+4^2}=5,\quad \theta=\arctan(4/3)",w=.85,h=.11)
        self.move(c,1.25,FadeOut(zformula),FadeIn(polar),until="d11:shot:5",
                  window="polar_coordinates")
        zformula=polar
        self.check_layout(c,"rectangular_and_polar",title=ztitle,formula=zformula,
                          plot=VGroup(big.axes,zarrow,hx,vy,xlab,ylab))
        self.shot(c,"d11",5)
        q=p
        first=2*cmath.exp(1j*math.pi/6)
        second=cmath.exp(1j*math.pi/3)
        b=q.arrow(second,color=purple)
        mul=heading("Complex Multiplication")
        start_formula=plot_formula(r"2e^{i30^\circ}\cdot e^{i60^\circ}",w=.85,h=.11)
        # Set up during the spoken explanation, not in the short pause.
        self.move(c,1.1,FadeOut(ztitle),FadeIn(mul),FadeOut(zformula),FadeIn(start_formula),
                  Transform(zarrow,q.arrow(first,color=cyan)),FadeIn(b),
                  *[FadeOut(m) for m in (hx,vy,xlab,ylab)],
                  until="d11:hold:5:start",window="multiplication_setup")
        c.wait_until("d11:hold:5:start")
        end=c.schedule.event("d11:hold:5:end").frame;begin=c.cursor
        product=plot_formula(r"2\cdot1=2,\quad30^\circ+60^\circ=90^\circ",w=.85,h=.11)
        stop=begin+max(1,round((end-begin)*.52))
        c.play_until(stop,Rotate(zarrow,angle=math.pi/3,about_point=q.project(0)),
                     FadeOut(b),FadeOut(start_formula),FadeIn(product))
        self.review_motion(c,"multiply_angles",begin)
        target=complex_plane()
        self.check_layout(c,"complex_plane_exit",title=mul,formula=product,plot=VGroup(grid,axis,vertical,zarrow))
        c.wait_until("d11:hold:5:end")
        # Leave the settled result visible throughout the final spoken
        # sentence. The exit anchor is the same grid, formula and arrow.
        self.settle(c,target)



class TurningArrows(ConnectedBeat):
    def animate_timed(self,c):
        th=self.theme;cyan=th["analytic_trend_real"];purple=th["zeros_imaginary"];gold=th["prime_arithmetic"]
        state=self.begin(c,complex_plane())
        self.first(c,"d12:shot:1")
        p=Plane((.26,.585),(0,3),(-1.5,1.5),height=4.25,xticks=(1,2,3),yticks=(-1,1))
        q=Plane((.73,.585),(-.5,.5),(-.5,.5),height=4.25,xticks=(-.25,.25),yticks=(-.25,.25))
        names=panel_names("Input s","Second term")
        input_dot=p.dot(2+1j,purple)
        title=heading("Complex Exponents")
        formula=plot_formula(r"s=2+i,\quad 2^{-s}=2^{-2-i}",w=.85,h=.105)
        arrow=q.arrow(.25,color=cyan)
        self.fade_to(c,list(state.values()),[title,formula,p.axes,q.axes,names,input_dot,arrow],
                     until="d12:extra:real",window="complex_input")
        self.extra(c,"d12","real")
        f=plot_formula(r"|2^{-2-i}|=2^{-2}=\frac14",w=.85,h=.105)
        self.move(c,.9,Transform(formula,f),until="d12:extra:rotation")
        self.extra(c,"d12","rotation")
        rotation=plot_formula(r"2^{-2-i}=\frac14e^{-i\ln2}",w=.85,h=.105)
        self.move(c,1.5,Rotate(arrow,angle=-math.log(2),about_point=q.project(0)),
                  Transform(formula,rotation),until="d12:shot:2",
                  window="complex_exponent_rotation")
        self.check_layout(c,"second_term",title=title,formula=formula,
                          plot=VGroup(p.axes,q.axes,names,input_dot,arrow))
        self.shot(c,"d12",2)
        general=plot_formula(r"n^{-s}=n^{-\sigma}e^{-it\ln n},\qquad s=\sigma+it",w=.85,h=.105)
        other=q.arrow(3**(-2)*cmath.exp(-1j*math.log(3)),color=purple)
        other_note=caption("Cyan: n=2. Purple: n=3. Both lengths remain fixed when t changes.")
        self.move(c,1.1,Transform(formula,general),FadeIn(other),FadeIn(other_note),
                  until="d12:extra:changing")
        self.extra(c,"d12","changing")
        begin=c.cursor;end=c.schedule.event("d12:extra:rates").frame
        stop=min(end,begin+round(2.6*c.schedule.fps))
        moving=VGroup(arrow,other,input_dot)
        self.remove(arrow,other,input_dot);self.add(moving)
        def rotate_terms(m,alpha):
            t=1-2*alpha
            input_dot.move_to(p.project(2+1j*t))
            arrow.become(q.arrow(.25*cmath.exp(-1j*t*math.log(2)),color=cyan))
            other.become(q.arrow((1/9)*cmath.exp(-1j*t*math.log(3)),color=purple))
        c.play_until(stop,UpdateFromAlphaFunc(moving,rotate_terms))
        self.review_motion(c,"rotating_terms",begin)
        self.extra(c,"d12","rates")
        self.shot(c,"d12",3)
        c.wait_until("d12:hold:3:start")
        end=c.schedule.event("d12:hold:3:end").frame;begin=c.cursor
        a=partial_objects(0.);pp,qq=arrow_planes()
        newtitle=heading("The Zeta Function in the Complex Plane")
        newformula=plot_formula(r"\zeta(2+it)=\sum_{n=1}^{\infty}n^{-2-it}",w=.85,h=.105)
        newnote=caption("The first 32 terms, with sigma fixed at 2; the gold ring marks the true sum.")
        c.play_until(begin+round((end-begin)*.28),
                     *[FadeOut(m) for m in (title,formula,p.axes,q.axes,names,moving,other_note)],
                     FadeIn(newtitle),FadeIn(newformula),FadeIn(a["planes"]),FadeIn(a["names"]),FadeIn(a["input"]),FadeIn(newnote))
        c.play_until(begin+round((end-begin)*.84),
                     LaggedStart(*[Create(m) for m in a["arrows"]],Create(a["tail"]),lag_ratio=.12),
                     FadeIn(a["finite"]),FadeIn(a["actual"]))
        self.check_layout(c,"sum_at_zero",title=newtitle,formula=newformula,
                          plot=VGroup(*a.values()),caption=newnote)
        c.wait_until("d12:hold:3:end")
        self.extra(c,"d12","zero")
        # Keep the meaningful finite-sum qualification stable while t varies.
        self.shot(c,"d12",4)
        c.wait_until("d12:hold:4:start")
        end=c.schedule.event("d12:hold:4:end").frame;begin=c.cursor
        moving=VGroup(a["arrows"],a["tail"],a["finite"],a["actual"],a["input"])
        self.remove(*moving);self.add(moving)
        def animate_t(start,finish):
            def update(m,alpha):
                t=start+(finish-start)*alpha
                z=2+1j*t;values=partial_sum_path(z,32)
                a["input"].move_to(pp.project(z))
                for i,ar in enumerate(a["arrows"],1):
                    ar.become(qq.arrow(values[i],values[i-1],cyan if i%2 else purple))
                a["tail"].become(qq.trace(values[8:],cyan,2))
                a["finite"].move_to(qq.project(values[-1]))
                a["actual"].move_to(qq.project(zeta_value(z)))
            return UpdateFromAlphaFunc(moving,update)
        c.play_until(begin+round((end-begin)*.38),animate_t(0,1))
        c.play_until(begin+round((end-begin)*.84),animate_t(1,2))
        c.wait_until("d12:hold:4:end")
        # Continue moving while the narrator describes the curling path;
        # use the spoken interval rather than rushing all examples in silence.
        self.move(c,4.0,animate_t(2,4),until="d12:extra:endpoint")
        self.review_motion(c,"partial_sum_motion",begin)
        self.extra(c,"d12","endpoint")
        target=zeta_input_output()
        self.move(c,1.1,Transform(newtitle,target.objects["title"]),Transform(newformula,target.objects["formula"]),
                  Transform(newnote,target.objects["caption"]),until="d12:shot:5",window="true_endpoint")
        self.shot(c,"d12",5)
        bound=plot_formula(r"\left|\sum_{n>32}n^{-2-it}\right|\leq\sum_{n>32}n^{-2}\leq\frac1{32}",w=.87,h=.105)
        self.move(c,1.1,Transform(newformula,bound),window="absolute_convergence")
        self.check_layout(c,"absolute_tail_bound",title=newtitle,formula=newformula,
                          plot=VGroup(a["planes"],a["names"],moving),caption=newnote)
        remain=c.schedule.frames-3-c.cursor
        if remain>=6:
            c.wait_until(c.cursor+round(remain*.5))
            self.move(c,.8,Transform(newformula,target.objects["formula"]),window="settle_complex_sum")
        self.settle(c,target)


class FunctionMaps(ConnectedBeat):
    def animate_timed(self,c):
        th=self.theme;gold=th["prime_arithmetic"];purple=th["zeros_imaginary"];cyan=th["analytic_trend_real"]
        state=self.begin(c,zeta_input_output())
        self.first(c,"d13:shot:1")
        p,q,grid,out=map_groups("square")
        title=heading("Complex Functions")
        formula=plot_formula(r"z\mapsto z^2",w=.85,h=.105)
        names=panel_names()
        self.fade_to(c,list(state.values()),[title,formula,p.axes,q.axes,names,grid],
                     until="d13:shot:2",window="input_grid")
        self.shot(c,"d13",2)
        self.extra(c,"d13","example_two")
        source=p.dot(2,gold);target=q.dot(4,gold)
        eq=plot_formula(r"2^2=4",w=.85,h=.105)
        begin=c.cursor;end=c.schedule.event("d13:extra:angle").frame
        stop=begin+max(1,round((end-begin)*.48))
        c.play_until(stop,FadeIn(source),TransformFromCopy(source,target),Transform(formula,eq))
        i0=p.dot(1j,purple);i1=q.dot(-1,purple)
        c.play_until(min(end,stop+round(1.0*c.schedule.fps)),FadeIn(i0),TransformFromCopy(i0,i1),
                     Transform(formula,plot_formula(r"i^2=-1",w=.85,h=.105)))
        self.review_motion(c,"square_two",begin)
        self.extra(c,"d13","angle")
        z=cmath.exp(1j*math.pi/4)
        a=p.arrow(z,color=cyan);b=q.arrow(z*z,color=cyan)
        angle=plot_formula(r"(e^{i45^\circ})^2=e^{i90^\circ}",w=.85,h=.105)
        self.move(c,1.0,FadeIn(a),TransformFromCopy(a,b),Transform(formula,angle),
                  until="d13:shot:3",window="double_angle")
        self.shot(c,"d13",3)
        c.wait_until("d13:hold:3:start")
        end=c.schedule.event("d13:hold:3:end").frame;begin=c.cursor
        pairs=mapping_pairs("square",p,q)
        next_formula=plot_formula(r"z\mapsto z^2",w=.85,h=.105)
        c.play_until(begin+round((end-begin)*.72),
                     *[FadeOut(m) for m in (source,target,i0,i1,a,b)],
                     FadeOut(formula),FadeIn(next_formula),
                     LaggedStart(*[TransformFromCopy(g,h) for g,h,_ in pairs],lag_ratio=.035))
        formula=next_formula
        self.remove(*[h for _,h,_ in pairs]);self.add(out)
        self.review_motion(c,"square_grid",begin)
        self.check_layout(c,"square_map",title=title,formula=formula,plot=VGroup(p.axes,q.axes,names,grid,out))
        c.wait_until("d13:hold:3:end")
        self.shot(c,"d13",4)
        pp,qq,inputs,outputs=map_groups("partial")
        target=zeta_map()
        newtitle=target.objects["title"];newformula=target.objects["formula"];newnote=target.objects["caption"]
        # The right-hand region and pole are explicitly marked on the input
        # plane. No straight path across the excluded pole is constructed.
        boundary=target.objects["plot"][4];pole=target.objects["plot"][5];names2=target.objects["plot"][6]
        self.fade_to(c,[title,formula,p.axes,q.axes,names,grid,out],
                     [newtitle,newformula,pp.axes,qq.axes,inputs,boundary,pole,names2,newnote],
                     until="d13:extra:actual",window="zeta_input_domain")
        self.extra(c,"d13","actual")
        pairs=mapping_pairs("partial",pp,qq)
        vertical=[(a,b) for a,b,h in pairs if not h]
        horizontal=[(a,b) for a,b,h in pairs if h]
        if not vertical or not horizontal:
            raise ValueError("Missing corresponding grid families")
        # Show a clearly visible major curve first, then the minor family.
        vertical.sort(key=lambda pair:pair[0].get_stroke_width(),reverse=True)
        horizontal.sort(key=lambda pair:pair[0].get_stroke_width(),reverse=True)
        ordered=[vertical[0],horizontal[0],*vertical[1:],*horizontal[1:]]
        start=c.cursor;end=c.schedule.event("d13:shot:5").frame
        finish=min(end,start+round(14.0*c.schedule.fps))
        if finish-start<6:
            raise ValueError("Insufficient grid mapping budget")
        first=start+round((finish-start)*.20);second=start+round((finish-start)*.40)
        c.play_until(first,TransformFromCopy(*ordered[0]))
        c.play_until(second,TransformFromCopy(*ordered[1]))
        c.play_until(finish,LaggedStart(*[TransformFromCopy(a,b) for a,b in ordered[2:]],lag_ratio=.025))
        self.review_motion(c,"zeta_grid",start)
        # Consolidate only after the actual source-to-image paths are settled.
        self.remove(*[b for _,b in ordered]);self.add(outputs)
        self.shot(c,"d13",5)
        self.check_layout(c,"partial_zeta_map",**target.objects)
        self.settle(c,target)
        self.hold(c,"d13",5)


class AnalyticContinuation(ConnectedBeat):
    def animate_timed(self,c):
        th=self.theme;cyan=th["analytic_trend_real"];purple=th["zeros_imaginary"];gold=th["prime_arithmetic"]
        state=self.begin(c,zeta_map())
        self.first(c,"d14:shot:1")
        title=heading("Analytic Continuation")
        formula=eq_at(r"\sum_{n=1}^{\infty}\frac1n=1+\frac12+\frac13+\frac14+\cdots",.5,.43,.86,.15)
        note=caption("The ordinary harmonic sum diverges.")
        self.fade_to(c,list(state.values()),[title,formula,note],
                     until="d14:shot:2",window="recall_series_boundary")
        self.shot(c,"d14",2)
        c.wait_until("d14:hold:2:start")
        end=c.schedule.event("d14:hold:2:end").frame
        example=heading("Analytic Continuation")
        series=eq_at(r"1+r+r^2+r^3+\cdots",.5,.44,.85,.16)
        self.move(c,1.1,FadeOut(title),FadeIn(example),Transform(formula,series),FadeOut(note),
                  until="d14:hold:2:end",window="geometric_example")
        c.wait_until("d14:hold:2:end")
        self.extra(c,"d14","r")
        self.extra(c,"d14","fraction")
        p=Plane((.5,.55),(-1.5,2.5),(-4,4),width=8.4,height=3.4,compressed=True,complex_ticks=False,
                xticks=(-1,1,2),yticks=(-3,-1,1,3))
        r=np.linspace(-.999,.75,180);y=1/(1-r)
        good=p.trace(r+1j*y,cyan)
        valid=plot_formula(r"1+r+r^2+\cdots=\frac1{1-r},\quad |r|<1",w=.85,h=.105)
        goodnote=caption("Cyan: the ordinary sum where the series converges.")
        self.move(c,1.6,Transform(formula,valid),FadeIn(p.axes),Create(good),FadeIn(goodnote),
                  until="d14:extra:two",window="geometric_sum_domain")
        self.extra(c,"d14","two")
        rr=np.unique(np.r_[np.linspace(1.25,2.5,150),2.]);yy=1/(1-rr)
        ext=p.trace(rr+1j*yy,purple)
        asym=DashedLine(p.project(1-4j),p.project(1+4j),color=gold,stroke_width=1.6)
        mark=p.dot(2-1j,gold)
        extended=plot_formula(r"\frac1{1-2}=-1",w=.85,h=.105)
        enote=caption("Purple: the fraction evaluated beyond the original convergence interval.")
        self.move(c,2.0,Create(ext),Create(asym),FadeIn(mark),Transform(formula,extended),Transform(goodnote,enote),
                  until="d14:extra:not_sum",window="geometric_extension")
        self.check_layout(c,"fraction_extension",title=example,formula=formula,
                          plot=VGroup(p.axes,good,ext,asym,mark),caption=goodnote)
        self.extra(c,"d14","not_sum")
        not_equal=plot_formula(r"1+2+4+8+\cdots\ne-1\quad\text{as an ordinary sum}",w=.86,h=.105)
        warning=caption("The fraction has an extended value. The original infinite sum diverges.")
        self.move(c,1.0,Transform(formula,not_equal),Transform(goodnote,warning),
                  until="d14:extra:extension",window="distinguish_sum_from_extension")
        self.extra(c,"d14","extension")
        self.extra(c,"d14","smooth")
        self.shot(c,"d14",3)
        # Show a local perpendicular crossing and its computed square map.
        # At a nonzero input the derivative rotates/scales both tangents equally.
        z=1+.5j;w=z*z
        # Magnify both local neighborhoods. Draw actual curves and exact
        # tangent directions; no misleading global-angle assertion.
        pp=Plane((.26,.55),(.60,1.40),(.10,.90),height=3.2,xticks=(),yticks=())
        qq=Plane((.73,.55),(-.10,1.60),(.15,1.85),height=3.2,xticks=(),yticks=())
        u=np.linspace(-.26,.26,61);h=z+u;v=z+1j*u
        input_cross=VGroup(pp.trace(h,cyan,4),pp.trace(v,purple,4),pp.dot(z,gold))
        output_cross=VGroup(qq.trace(h*h,cyan,4),qq.trace(v*v,purple,4),qq.dot(w,gold))
        d=2*z;unit=d/abs(d)
        tangents=VGroup(qq.trace([w-.31*unit,w+.31*unit],gold,1.5),
                        qq.trace([w-.31j*unit,w+.31j*unit],gold,1.5))
        def square_corner(plane,center,direction,length):
            e=direction*length
            return plane.trace([center+e,center+e+1j*e,center+1j*e],gold,2)
        input_cross.add(square_corner(pp,z,1,.075))
        tangents.add(square_corner(qq,w,unit,.15))
        localtitle=heading("Analytic Continuation")
        localformula=plot_formula(r"f(z)=z^2,\quad f'(z)=2z\ne0",w=.85,h=.105)
        localnote=caption("Magnified neighborhoods: the local tangents stay perpendicular when the derivative is nonzero.")
        names=panel_names()
        self.fade_to(c,[example,formula,p.axes,good,ext,asym,mark,goodnote],
                     [localtitle,localformula,names,input_cross,output_cross,tangents,localnote],
                     until="d14:shot:4",window="local_angles")
        self.check_layout(c,"local_angles",title=localtitle,formula=localformula,
                          plot=VGroup(names,input_cross,output_cross,tangents),caption=localnote)
        self.shot(c,"d14",4)
        c.wait_until("d14:hold:4:start")
        end=c.schedule.event("d14:hold:4:end").frame;begin=c.cursor
        old=zeta_map();target=zeta_map(True)
        c.play_until(begin+round((end-begin)*.55),
                     *[FadeOut(m) for m in (localtitle,localformula,names,input_cross,output_cross,tangents,localnote)],
                     *[FadeIn(m) for m in old.objects.values()])
        c.wait_until("d14:hold:4:end")
        self.shot(c,"d14",5)
        self.extra(c,"d14","functional")
        hero=heading("The Functional Equation")
        identity=eq_at(r"\zeta(s)=2^s\pi^{s-1}\sin\left(\frac{\pi s}{2}\right)\Gamma(1-s)\zeta(1-s)",.5,.34,.90,.16)
        self.fade_to(c,list(old.objects.values()),[hero,identity],
                     until="d14:extra:gamma",seconds=1.6,window="functional_equation")
        self.extra(c,"d14","gamma")
        gamma=eq_at(r"\Gamma(n)=(n-1)!,\quad n=1,2,\ldots",.5,.55,.75,.10)
        sine=eq_at(r"\sin\left(\frac{\pi s}{2}\right)",.5,.70,.65,.10)
        self.move(c,1.2,FadeIn(gamma),FadeIn(sine),until="d14:extra:negative_two")
        self.extra(c,"d14","negative_two")
        reflection=eq_at(r"s=-2,\qquad 1-s=3",.5,.55,.82,.13)
        domain=eq_at(r"\operatorname{Re}(s)<0\ \Longrightarrow\ \operatorname{Re}(1-s)>1",.5,.70,.87,.10)
        self.move(c,1.4,FadeOut(gamma),FadeOut(sine),FadeIn(reflection),FadeIn(domain),
                  until="d14:extra:extend_grid",window="reflect_input")
        self.check_layout(c,"functional_equation",title=hero,formula=identity,reflection=reflection,domain=domain)
        self.extra(c,"d14","extend_grid")
        # Restore the original grid and extend only the additional domain.
        # All paths are calculated and retain corresponding parameters.
        p0,q0,_,_=map_groups("partial")
        _,_,more_in,more_out=map_groups("continued")
        cend=c.schedule.frames-3
        begin=c.cursor
        mid=begin+round((cend-begin)*.20)
        finish=begin+round((cend-begin)*.67)
        c.play_until(mid,*[FadeOut(m) for m in (hero,identity,reflection,domain)],
                     *[FadeIn(m) for m in old.objects.values()])
        pairs=mapping_pairs("continued",p0,q0)
        c.play_until(finish,LaggedStart(*[Create(m) for m in more_in],lag_ratio=.025),
                     LaggedStart(*[TransformFromCopy(g,h) for g,h,_ in pairs],lag_ratio=.025))
        self.review_motion(c,"continue_grid",begin)
        self.remove(*[h for _,h,_ in pairs]);self.add(more_out)
        install_anchor(self,target)
        self.check_layout(c,"continued_zeta_grid",**target.objects)
        # Retain the previous negative-value example as a continued value.
        vals=plot_formula(r"\zeta(-1)=-\frac1{12}",w=.85,h=.10)
        self.move(c,.9,FadeOut(target.objects["formula"]),FadeIn(vals))
        c.wait_until(max(c.cursor,cend-round(1.0*c.schedule.fps)))
        self.move(c,.8,FadeOut(vals),FadeIn(target.objects["formula"]))
        self.settle(c,zeta_map(True))


class CriticalLine(ConnectedBeat):
    def animate_timed(self,c):
        th=self.theme;purple=th["zeros_imaginary"];gold=th["prime_arithmetic"];warn=th["hypothetical_warning"]
        state=self.begin(c,zeta_map(True))
        self.first(c,"d15:shot:1")
        p=Plane((.26,.55),(-5,1.5),(-1.5,1.5),height=3.35,xticks=(-4,-2,1),yticks=(-1,1))
        q=Plane((.73,.55),(-1.6,1.6),(-1.6,1.6),height=3.35,xticks=(-1,1),yticks=(-1,1))
        names=panel_names("Input s","Output zeta(s)")
        origin=q.dot(0,gold,.09)
        title=heading("Trivial Zeros")
        formula=plot_formula(r"\zeta(s)=0",w=.85,h=.105)
        self.fade_to(c,list(state.values()),[title,formula,p.axes,q.axes,names,origin],
                     until="d15:extra:trivial",window="search_for_zero")
        self.extra(c,"d15","trivial")
        a=p.dot(-2,purple);b=p.dot(-4,purple)
        self.extra(c,"d15","sine")
        start=c.cursor
        first=plot_formula(r"\sin(-\pi)=0\quad(s=-2)",w=.85,h=.105)
        self.move(c,1.1,FadeOut(formula),FadeIn(first),FadeIn(a),TransformFromCopy(a,origin.copy()),
                  until="d15:extra:minus_four")
        self.extra(c,"d15","minus_four")
        second=plot_formula(r"\sin(-2\pi)=0\quad(s=-4)",w=.85,h=.105)
        self.move(c,1.1,FadeOut(first),FadeIn(second),FadeIn(b),TransformFromCopy(b,origin.copy()),
                  until="d15:extra:other_factors")
        self.extra(c,"d15","other_factors")
        values=plot_formula(r"\zeta(-2)=\zeta(-4)=\zeta(-6)=\cdots=0",w=.85,h=.105)
        self.move(c,1.0,FadeOut(second),FadeIn(values),until="d15:shot:2")
        formula=values
        self.review_motion(c,"trivial_zeros",start)
        coincident = [m for m in self.mobjects
                      if isinstance(m, Dot) and m is not origin
                      and np.allclose(m.get_center(), origin.get_center(), atol=1e-8)]
        self.remove(*coincident)
        self.shot(c,"d15",2)
        stripplane,strip,edges,line,marks,heights=zero_overview(self.arrays)
        newtitle=heading("The Critical Strip")
        inequality=eq_at(r"0<\operatorname{Re}(s)<1",.81,.085,.25,.045)
        stripnote=caption("Different real and imaginary axis scales on the input.")
        begin=c.cursor;end=c.schedule.event("d15:extra:first").frame
        middle=begin+round((end-begin)*.45)
        c.play_until(middle,Transform(p.axes,stripplane.axes),FadeOut(q.axes),FadeOut(names),
                     FadeOut(origin),FadeOut(a),FadeOut(b),FadeOut(title),FadeIn(newtitle),
                     FadeOut(formula),FadeIn(inequality),FadeIn(stripnote),FadeIn(strip),
                     Create(edges),Create(line))
        self.remove(p.axes);self.add(stripplane.axes)
        self.check_layout(c,"critical_strip_start",title=newtitle,formula=inequality,
                          plot=VGroup(strip,stripplane.axes,edges,line),caption=stripnote)
        # Numerical image of the critical line. Every vertex is evaluated,
        # including the first three known zero ordinates. No stylized spindle.
        ts,ws,roots=critical_line_samples(np.asarray(self.arrays["zeros"])[:10],stop=50.0)
        crossings=polyline_crossings(ts,ws)
        left,lstrip,ledges,lline,_,_=zero_overview(self.arrays,center=(.25,.57),width=5.0,height=4.55)
        right=critical_output_plane()
        initial=int(np.searchsorted(ts,3.0))
        trace=right.trace(ws[:2],purple,2.4)
        endpoint=right.dot(ws[0],gold,.065)
        moving_input=stripplane.dot(.5,gold,.065)
        initial_group=VGroup(trace,endpoint,moving_input)
        self.add(initial_group)
        def start_mapping(group,alpha):
            j=min(initial,max(1,round(initial*alpha)))
            group[0].set_points_as_corners(right.project(ws[:j+1]))
            group[1].move_to(right.project(ws[j]))
            z=.5+1j*ts[j]
            group[2].move_to((1-alpha)*stripplane.project(z)+alpha*left.project(z))
        c.play_until(end,Transform(stripplane.axes,left.axes),Transform(strip,lstrip),
                     Transform(edges,ledges),Transform(line,lline),FadeIn(right.axes),
                     UpdateFromAlphaFunc(initial_group,start_mapping,rate_func=linear),rate_func=linear)
        self.remove(initial_group);self.add(trace,endpoint,moving_input)
        self.review_motion(c,"critical_strip",begin)
        self.extra(c,"d15","first")
        begin=c.cursor;end=c.schedule.event("d15:extra:second").frame
        zoom_end=begin+max(1,round((end-begin)*.22))
        dominant=critical_output_plane(dominant=True)
        c.play_until(zoom_end,FadeOut(stripplane.axes),FadeOut(strip),FadeOut(edges),
                     FadeOut(line),FadeOut(moving_input),FadeOut(stripnote),FadeOut(inequality),
                     Transform(right.axes,dominant.axes),
                     Transform(trace,dominant.trace(ws[:initial+1],purple,2.4)),
                     Transform(endpoint,dominant.dot(ws[initial],gold,.065)))
        # Retain the transformed objects rather than swapping coordinate systems.
        output_axes=right.axes
        output_origin=dominant.dot(0,gold,.045)
        self.add(output_origin)
        rings=VGroup(*[Circle(radius=.085,color=gold,stroke_width=1.4,
                              stroke_opacity=0).move_to(dominant.project(z))
                       for _,z in crossings])
        sweep_group=VGroup(trace,endpoint,rings)
        self.remove(trace,endpoint);self.add(sweep_group)
        previous=initial
        zero_label=None

        def sweep(to_index,end_frame):
            nonlocal previous
            lo,hi=float(ts[previous]),float(ts[to_index])
            seconds=(end_frame-c.cursor)/c.schedule.fps
            if seconds<=0:
                raise ValueError("Missing critical-line animation budget")
            pulse_width=max(.001,(hi-lo)*.15/seconds)
            def update(group,alpha):
                now=lo+(hi-lo)*alpha
                j=min(to_index,max(1,int(np.searchsorted(ts,now,side="right")-1)))
                if j<to_index:
                    u=(now-ts[j])/(ts[j+1]-ts[j])
                    value=ws[j]+u*(ws[j+1]-ws[j])
                    vertices=np.r_[ws[:j+1],value]
                else:
                    value=ws[to_index]
                    vertices=ws[:to_index+1]
                group[0].set_points_as_corners(dominant.project(vertices))
                group[1].move_to(dominant.project(value))
                for ring,(time,_) in zip(group[2],crossings):
                    opacity=.40*max(0.,1.-abs(now-time)/pulse_width) if lo<time<hi else 0.
                    ring.set_stroke(opacity=opacity)
            c.play_until(end_frame,UpdateFromAlphaFunc(sweep_group,update,rate_func=linear))
            for ring in rings:
                ring.set_stroke(opacity=0)
            previous=to_index

        # Synchronize each origin arrival to the corresponding spoken height.
        # The displayed values are rounded numerical ordinates, hence approx.
        for i,(index,key) in enumerate(zip(roots[:3],("d15:extra:second","d15:extra:third","d15:shot:3"))):
            if i:
                self.extra(c,"d15",("second","third")[i-1])
                self.move(c,.20,FadeOut(zero_label),until=key)
                zero_label=None
            begin_i=c.cursor;end_i=c.schedule.event(key).frame
            hit=begin_i+max(1,round((end_i-begin_i)*.72))
            sweep(int(index),hit)
            text=eq_at(rf"s\approx\frac12+{ts[index]:.6f}i",.70,.17,.48,.085)
            animations=[FadeIn(text)]
            reveal=min(end_i,hit+max(1,round(.30*c.schedule.fps)))
            c.play_until(reveal,*animations)
            zero_label=text
            c.wait_until(end_i)
        self.review_motion(c,"reveal_zeros",begin)
        self.check_layout(c,"critical_line_output",title=newtitle,formula=zero_label,
                          plot=VGroup(output_axes,trace,endpoint,output_origin))
        self.shot(c,"d15",3)
        # Extend the actual mapped line in a dedicated observation window.
        # Keep the first three spoken examples; the extra seven are visual.
        c.wait_until("d15:hold:3:start")
        extension_start=c.cursor
        hold_end=c.schedule.event("d15:hold:3:end").frame
        fps=c.schedule.fps
        return_frames=round(1.2*fps)
        sweep_end=hold_end-return_frames
        zoom_end=c.cursor+round(.7*fps)
        if sweep_end-zoom_end<round(4.5*fps):
            raise ValueError("Insufficient continuous critical-line extension budget")
        expanded=critical_output_plane(dominant=True,extended=True)
        if not all(expanded.contains(z) for z in ws):
            raise ValueError("Extended zeta trace exceeds its output viewport")
        general=eq_at(r"s=\frac12+it,\quad 0\leq t\leq50",.70,.17,.48,.085)
        c.play_until(zoom_end,FadeOut(zero_label),FadeIn(general),
                     Transform(output_axes,expanded.axes),
                     Transform(trace,expanded.trace(ws[:previous+1],purple,2.4)),
                     Transform(endpoint,expanded.dot(ws[previous],gold,.065)),
                     Transform(output_origin,expanded.dot(0,gold,.045)))
        dominant=expanded
        for ring,(_,z) in zip(rings,crossings):
            ring.move_to(dominant.project(z))
        zero_label=general
        # Allocate time by input distance with a short readable label beat
        # at every additional numerical origin crossing. No fabricated zeros.
        extra_indices=[int(i) for i in roots[3:]]
        total_distance=float(ts[-1]-ts[previous])
        label_frames=max(1,round(.30*fps))
        motion_frames=sweep_end-c.cursor-label_frames*len(extra_indices)
        if motion_frames<=len(extra_indices)+1:
            raise ValueError("Missing frames for extended zero arrivals")
        origin_index=previous
        motion_start=c.cursor
        for j,index in enumerate(extra_indices):
            cumulative=round(motion_frames*(float(ts[index]-ts[origin_index])/total_distance))
            hit=motion_start+cumulative+j*label_frames
            sweep(index,hit)
            text=eq_at(rf"\text{{Zero {j+4}:}}\quad s\approx\frac12+{ts[index]:.3f}i",.68,.17,.56,.085)
            c.play_until(hit+label_frames,FadeOut(zero_label),FadeIn(text))
            zero_label=text
        sweep(len(ts)-1,sweep_end)
        self.review_motion(c,"extended_critical_line",extension_start)
        self.check_layout(c,"extended_critical_line",title=newtitle,formula=zero_label,
                          plot=VGroup(output_axes,trace,endpoint,output_origin))
        # Restore the original three spoken examples and preserve the exit anchor.
        midpoint=plot_formula(r"\operatorname{Re}(s)=\frac12",w=.85,h=.105)
        stripplane,strip,edges,line,marks,heights=zero_overview(self.arrays)
        stripformula=midpoint
        stripnote=caption("Different real and imaginary axis scales.")
        self.move(c,1.2,FadeOut(output_axes),FadeOut(sweep_group),FadeOut(output_origin),
                  FadeOut(zero_label),FadeIn(stripformula),FadeIn(stripnote),
                  FadeIn(stripplane.axes),FadeIn(strip),FadeIn(edges),FadeIn(line),
                  *[FadeIn(m) for m in marks[::2]],FadeIn(heights),
                  until="d15:hold:3:end",window="critical_line")
        self.check_layout(c,"first_three_zeros",title=newtitle,formula=stripformula,
                          plot=VGroup(strip,stripplane.axes,edges,line,*marks[::2],heights),caption=stripnote)
        c.wait_until("d15:hold:3:end")
        self.extra(c,"d15","half")
        self.extra(c,"d15","symmetry")
        self.move(c,1.1,LaggedStart(*[FadeIn(m) for m in marks[1::2]],lag_ratio=.16),
                  until="d15:shot:4",window="conjugate_zeros")
        self.shot(c,"d15",4)
        hypothetical=VGroup(*[stripplane.dot(x+1j*y,warn,.082)
                              for x in (.25,.75) for y in (-7,7)])
        hnote=caption("Red points are hypothetical symmetric locations, not observed zeros.",role="hypothetical_warning")
        self.move(c,1.0,FadeIn(hypothetical),Transform(stripnote,hnote),
                  until="d15:extra:statement",window="symmetry_is_not_enough")
        self.extra(c,"d15","statement")
        rh=heading("The Riemann Hypothesis")
        self.move(c,1.0,FadeOut(hypothetical),Transform(newtitle,rh),
                  Transform(stripnote,caption("Different real and imaginary axis scales.")),
                  until="d15:shot:5")
        self.shot(c,"d15",5)
        statement=plot_formula(r"\zeta(\rho)=0,\quad 0<\operatorname{Re}(\rho)<1\quad\Longrightarrow\quad\operatorname{Re}(\rho)=\frac12",w=.89,h=.105)
        self.move(c,1.2,Transform(stripformula,statement),until="d15:hold:5:start",
                  window="state_hypothesis")
        self.check_layout(c,"rh_statement",title=newtitle,formula=stripformula,
                          plot=VGroup(strip,stripplane.axes,edges,line,marks,heights),caption=stripnote)
        self.hold(c,"d15",5)
        self.shot(c,"d15",6)
        target=critical_line_and_pair(self.arrays)
        self.move(c,1.6,*[FadeOut(m) for m in (newtitle,stripformula,strip,stripplane.axes,edges,line,*marks,heights,stripnote)],
                  *[FadeIn(m) for m in target.objects.values()],window="zero_to_wave_question")
        self.check_layout(c,"critical_line_and_wave",**target.objects)
        self.settle(c,target)
