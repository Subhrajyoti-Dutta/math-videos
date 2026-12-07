"""Stable, independently constructible Chapter 1 visual compositions."""
import math
import numpy as np
from manim import VGroup,Line,Dot,VMobject,Rectangle,UP,DOWN,LEFT
from shared.core.anchors import Anchor
from shared.core.layout import normalized_point,place_in_box
from shared.core.theme import load_theme
from shared.components.visuals import label,math_label,plot_axes,tile
from shared.mathematics.number_theory import primes_up_to
from shared.mathematics.distributions import step_vertices


def text_at(text,x,y,w=.86,h=.075,*,role="text",size="body"):
    return place_in_box(label(text,role=role,size=size),(x,y),(w,h))


def eq_at(tex,x,y,w=.86,h=.12):
    return place_in_box(math_label(tex),(x,y),(w,h))


def heading(text):
    return text_at(text,.5,.105,.86,.085,size="title")


def caption(text,role="muted"):
    return text_at(text,.5,.885,.86,.065,size="caption",role=role)


def graph(ax,x,y,color,width=2.8):
    origin=ax.c2p(0,0)
    pts=origin+np.asarray(x)[:,None]*(ax.c2p(1,0)-origin)+np.asarray(y)[:,None]*(ax.c2p(0,1)-origin)
    if len(pts)<2 or not np.isfinite(pts).all():
        raise ValueError("Invalid graph coordinates")
    return VMobject(stroke_color=color,stroke_width=width).set_points_as_corners(pts)


def integer_strip():
    """Exactly the owner-approved opening's settled composition."""
    primes=set(primes_up_to(30))
    numbers=VGroup(*[tile(n,role="prime_arithmetic" if n in primes else "muted",
                           width=.70,height=.70).move_to(normalized_point(.15+(i%10)*.078,.34+(i//10)*.16))
                     for i,n in enumerate(range(1,31))])
    return Anchor("integer_strip",{"title":text_at("The integers",.5,.14,.8,.085,size="title"),"numbers":numbers})


def factor_multiset():
    factors=VGroup(*[tile(n,role="prime_arithmetic",width=1.0,height=1.0)
                      .move_to(normalized_point(.29+i*.14,.48)) for i,n in enumerate((2,2,3,5))])
    return Anchor("factor_multiset",{"title":heading("Prime ingredients of 60"),"factors":factors,
        "product":eq_at(r"60=2^2\times3\times5",.5,.70,.8,.13)})


def number_line(arrays,*,start=1,end=30,y=.58,x0=.085,x1=.915,all_labels=False):
    th=load_theme();primes=set(int(p) for p in arrays["primes"] if p<=end)
    def p(n):
        return np.array(normalized_point(x0+(n-start)/(end-start)*(x1-x0),y))
    axis=Line(p(start),p(end),color=th["axes"],stroke_width=2.5)
    ticks=[];dots={};labels=[]
    for n in range(start,end+1):
        pos=p(n);prime=n in primes
        ticks.append(Line(pos+UP*.065,pos+DOWN*.065,color=th["axes"],stroke_width=1.4))
        if prime:
            dots[n]=Dot(pos,radius=.065,color=th["prime_arithmetic"])
        if all_labels or prime or n in (start,end):
            lab=label(n,role="prime_arithmetic" if prime else "muted",size="caption")
            if lab.width>.34 and not all_labels:
                lab.scale_to_fit_width(.34)
            lab.next_to(pos,DOWN,buff=.15)
            labels.append(lab)
    return VGroup(axis,*ticks,*dots.values(),*labels),dots,p


def prime_number_line(arrays):
    line,_,_=number_line(arrays)
    return Anchor("prime_number_line",{"title":heading("Prime numbers"),"line":line})


def count_parts(arrays,limit,*,overlay=False,trend=False):
    """Fixed x mapping; exact staircases through 1000, sampled above that."""
    th=load_theme();primes=np.asarray(arrays["primes"])
    count=int(np.searchsorted(primes,limit,side="right"))
    if limit<=1000:
        data=step_vertices([(int(p),1.) for p in primes[:count]],start=0,end=limit)
        x,y=data[:,0],data[:,1]
    else:
        if limit!=1_000_000:
            raise ValueError("Large plot must use validated million-range samples")
        x=np.asarray(arrays["prime_x"]);y=np.asarray(arrays["prime_pi"])
    ymax=math.ceil(max(count,float(np.max(arrays["li_from_two"])) if overlay else count)*1.13)
    # Position axes first; all other geometry is computed in that coordinate map.
    ax=plot_axes(x_range=[0,limit,limit/5],y_range=[0,ymax,ymax/4],x_length=10.4,y_length=3.35)
    ax.move_to(normalized_point(.53,.535))
    xl=VGroup(label("0",size="caption",role="muted").next_to(ax.c2p(0,0),DOWN,buff=.12),
              label(f"{limit:,}",size="caption",role="muted").next_to(ax.c2p(limit,0),DOWN,buff=.12))
    yl=VGroup(label(f"{count:,}",size="caption",role="prime_arithmetic").next_to(ax.c2p(0,count),LEFT,buff=.12))
    gold=graph(ax,x,y,th["prime_arithmetic"],3)
    curves=[gold]
    if overlay:
        curves.append(graph(ax,arrays["prime_x"],arrays["li_from_two"],th["analytic_trend_real"],2.8))
    if trend:
        px=np.asarray(arrays["prime_x"])
        curves.append(graph(ax,px,px/np.log(px),th["analytic_trend_real"],2.8))
    return {"axes":ax,"labels":VGroup(xl,yl),"curves":VGroup(*curves),"gold":gold,"count":count,
            "view":(0,limit,0,ymax)}


def plot_group(parts):
    return VGroup(parts["axes"],parts["labels"],parts["curves"])


def count_and_estimate(arrays):
    parts=count_parts(arrays,1_000_000,overlay=True)
    return Anchor("count_and_estimate",{"title":heading("Counting primes"),
        "formula":eq_at(r"L_2(x)=\int_2^x\frac{dt}{\ln t}",.5,.22,.85,.10),
        "plot":plot_group(parts),
        "legend":caption("Gold: sampled prime count    |    Cyan: integral estimate from 2")})


def residual_parts(arrays,*,wide=False):
    th=load_theme();x=np.asarray(arrays["prime_x"])
    y=np.asarray(arrays["prime_pi"])-np.asarray(arrays["li_from_two"])
    bound=math.ceil(max(1.,float(np.max(np.abs(y))))*1.15)*(2 if wide else 1)
    ax=plot_axes(x_range=[0,1_000_000,200_000],y_range=[-bound,bound,bound],
                 x_length=10.4,y_length=3.35).move_to(normalized_point(.53,.535))
    labs=VGroup(label("0",size="caption",role="muted").next_to(ax.c2p(0,0),LEFT,buff=.12),
                label(str(bound),size="caption",role="muted").next_to(ax.c2p(0,bound),LEFT,buff=.12),
                label(str(-bound),size="caption",role="muted").next_to(ax.c2p(0,-bound),LEFT,buff=.12),
                label("1,000,000",size="caption",role="muted").next_to(ax.c2p(1_000_000,-bound),DOWN,buff=.12))
    trace=graph(ax,x,y,th["zeros_imaginary"],2.6)
    return {"axes":ax,"labels":labs,"curve":trace,"bound":bound}


def residual_group(parts):
    return VGroup(parts["axes"],parts["labels"],parts["curve"])


def integer_ruler(arrays):
    ruler,_,_=number_line(arrays,start=1,end=10,y=.52,x0=.13,x1=.87,all_labels=True)
    # The next chapter deals with all positive integers, so remove prime emphasis.
    ruler.set_color(load_theme()["text"])
    return Anchor("integer_ruler",{"title":heading("Every positive integer"),"ruler":ruler})


def density_diagram(partitions=None):
    """Same density plot geometry for all refinements.

    Rectangles use a genuine left-endpoint Riemann sum on [2,100].
    The value at x is not a probability assigned to a fixed integer.
    """
    th=load_theme()
    x=np.linspace(2,100,180)
    ax=plot_axes(x_range=[2,100,49],y_range=[0,1.6,.4],x_length=10.4,y_length=3.35)
    ax.move_to(normalized_point(.53,.535))
    labels=VGroup(label("2",size="caption",role="muted").next_to(ax.c2p(2,0),DOWN,buff=.12),
                  label("100",size="caption",role="muted").next_to(ax.c2p(100,0),DOWN,buff=.12),
                  label("1",size="caption",role="muted").next_to(ax.c2p(2,1),LEFT,buff=.12))
    trace=graph(ax,x,1/np.log(x),th["analytic_trend_real"],3)
    state={"title":heading("A changing prime density" if partitions is None else "Accumulate the changing density"),
           "formula":eq_at(r"\frac{1}{\ln x}",.5,.22,.85,.10),
           "plot":VGroup(ax,labels,trace),
           "caption":caption("Average density heuristic, not a probability for a fixed integer" if partitions is None else
                             "Refining the slices approximates the area under the curve")}
    if partitions:
        rects=[]
        edges=np.linspace(2,100,partitions+1)
        for a,b in zip(edges[:-1],edges[1:]):
            lo=ax.c2p(a,0);hi=ax.c2p(b,1/math.log(a))
            rect=Rectangle(width=hi[0]-lo[0],height=hi[1]-lo[1],
                           fill_color=th["analytic_trend_real"],fill_opacity=.20,
                           stroke_color=th["analytic_trend_real"],stroke_width=1)
            rect.move_to((lo+hi)/2).set_z_index(-1)
            rects.append(rect)
        state["slices"]=VGroup(*rects)
    return state


def difference_inset(x,count,estimate):
    """Magnify the vertical difference at one *actual* cached x value.

    The small ruler has its own labelled scale. It is not a second count
    curve, and the difference is never exaggerated on the overview.
    """
    th=load_theme()
    if not all(math.isfinite(a) for a in (x,count,estimate)) or count==estimate:
        raise ValueError("Expected a finite nonzero difference")
    high=max(count,estimate);low=min(count,estimate)
    span=high-low
    # Separate the x-coordinate label from the upper numerical ruler mark.
    y=lambda v: .67-.22*(v-low)/span
    top=text_at("Magnified gap",.745,.31,.32,.06,size="body")
    where=text_at(f"x = {x:,.0f}" if x.is_integer() else f"x ≈ {x:,.1f}",.745,.365,.32,.055,size="caption",role="muted")
    # Both heights use one affine ruler, not two arbitrary label positions.
    left=.655;right=.705
    marks=[]
    for value,role,name in ((count,"prime_arithmetic","Count"),(estimate,"analytic_trend_real","Estimate")):
        yy=y(value)
        a=np.array(normalized_point(left,yy));b=np.array(normalized_point(right,yy))
        marks.extend([Line(a,b,color=th[role],stroke_width=4),
                      text_at(f"{name}: {value:,.1f}",.805,yy,.245,.07,size="caption",role=role)])
    ruler=Line(np.array(normalized_point(left,y(low))),np.array(normalized_point(left,y(high))),
               color=th["zeros_imaginary"],stroke_width=5)
    delta=text_at(f"Signed difference: {count-estimate:+.1f}",.76,.765,.32,.065,
                  size="caption",role="zeros_imaginary")
    return VGroup(top,where,ruler,*marks,delta)


def chapter_card(number,title):
    """Reusable understated chapter title; no opening logo or extra intro."""
    return VGroup(text_at(f"Chapter {number}",.5,.40,.82,.10,role="prime_arithmetic",size="title"),
                  text_at(title,.5,.56,.84,.13,size="title"))


def count_window(primes,lo,hi):
    """True right-continuous count, exact vertical steps for a narrow window."""
    left=int(np.searchsorted(primes,lo,side="right"))
    right=int(np.searchsorted(primes,hi,side="right"))
    if hi-lo<=1500:
        pp=np.asarray(primes[left:right],dtype=float)
        xx=np.r_[lo,np.repeat(pp,2),hi]
        yy=np.r_[left,np.column_stack((np.arange(left,right),np.arange(left+1,right+1))).ravel(),right]
    else:
        xx=np.linspace(lo,hi,1201)
        yy=np.searchsorted(primes,xx,side="right")
    return xx,yy


def count_view(arrays,lo,hi):
    """Local window: the same pi(x), with absolute count labels, not reset to 0."""
    th=load_theme();primes=np.asarray(arrays["primes"])
    x,y=count_window(primes,lo,hi)
    bottom=int(y[0])-2;top=int(y[-1])+2
    ax=plot_axes(x_range=[lo,hi,(hi-lo)/5],y_range=[bottom,top,(top-bottom)/4],
                 x_length=10.4,y_length=3.35)
    ax.shift(np.asarray(normalized_point(.53,.535))+np.array([-5.2,-1.675,0])-ax.c2p(lo,bottom))
    labels=VGroup(VGroup(label(f"{lo:,}",size="caption",role="muted").next_to(ax.c2p(lo,bottom),DOWN,buff=.12),
                         label(f"{hi:,}",size="caption",role="muted").next_to(ax.c2p(hi,bottom),DOWN,buff=.12)),
                  VGroup(label(f"{bottom:,}",size="caption",role="muted").next_to(ax.c2p(lo,bottom),LEFT,buff=.12),
                         label(f"{top:,}",size="caption",role="prime_arithmetic").next_to(ax.c2p(lo,top),LEFT,buff=.12)))
    gold=graph(ax,x,y,th["prime_arithmetic"],3)
    return {"axes":ax,"labels":labels,"curves":VGroup(gold),"gold":gold,"view":(lo,hi,bottom,top)}


def zoom_count_curve(arrays,source,target,alpha,mob):
    """A continuous viewport change: reproject numerical counts every frame.

    The interval widths interpolate geometrically, not via a path morph or a
    crossfade. Tick labels are handled independently by the scene.
    """
    if alpha<=0:
        return mob
    if alpha>=1:
        return mob.become(target["gold"].copy())
    a,b,c,d=source["view"];A,B,C,D=target["view"]
    width=(b-a)*((B-A)/(b-a))**alpha
    height=(d-c)*((D-C)/(d-c))**alpha
    # Interpolate centers relative to the endpoint widths. For a fixed left
    # edge (0 to 10 -> 0 to 100), the left edge stays exactly fixed.
    lo=(1-alpha)*a+alpha*A
    bottom=(1-alpha)*c+alpha*C
    if a!=A:
        ratio=(width-(b-a))/((B-A)-(b-a)) if (B-A)!=(b-a) else alpha
        lo=a+(A-a)*ratio
    if c!=C:
        ratio=(height-(d-c))/((D-C)-(d-c)) if (D-C)!=(d-c) else alpha
        bottom=c+(C-c)*ratio
    hi=lo+width;top=bottom+height
    primes=np.asarray(arrays["primes"])
    xx,yy=count_window(primes,lo,hi)
    ca,cb=np.searchsorted(primes,[a,b],side="right")
    cA,cB=np.searchsorted(primes,[A,B],side="right")
    span=max(1,int(yy[-1]-yy[0]))
    # Interpolate padding relative to the actual count range in view. This
    # keeps every visible point mathematically correct, without clipping.
    lower=(1-alpha)*(ca-c)/max(1,cb-ca)+alpha*(cA-C)/max(1,cB-cA)
    upper=(1-alpha)*(d-cb)/max(1,cb-ca)+alpha*(D-cB)/max(1,cB-cA)
    bottom=yy[0]-max(0,lower)*span
    top=yy[-1]+max(0,upper)*span
    height=max(1,top-bottom)
    base=source["axes"].c2p(a,c)
    dx=source["axes"].c2p(b,c)-base
    dy=source["axes"].c2p(a,d)-base
    pts=base+((xx-lo)/width)[:,None]*dx+((yy-bottom)/height)[:,None]*dy
    return mob.set_points_as_corners(pts)
