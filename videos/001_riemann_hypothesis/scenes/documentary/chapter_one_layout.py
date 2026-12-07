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
    return {"axes":ax,"labels":VGroup(xl,yl),"curves":VGroup(*curves),"gold":gold,"count":count}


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
