"""Exact Chapter 4 compositions and deterministic handoffs."""
import math
import numpy as np
from manim import VGroup,Line,Dot,Rectangle,DashedLine,UP,DOWN,LEFT,RIGHT
from shared.core.anchors import Anchor
from shared.core.layout import normalized_point,place_in_box
from shared.core.theme import load_theme
from shared.components.visuals import plot_axes,label
from shared.mathematics.distributions import step_vertices,chebyshev_values
from chapter_one_layout import heading,caption,eq_at,plot_formula,text_at,graph
from chapter_three_layout import Plane,zero_overview
from prototypes import wave_data

GOLD="prime_arithmetic"
CYAN="analytic_trend_real"
PURPLE="zeros_imaginary"
EXPLICIT=r"\psi_0(x)=x-\sum_\rho\frac{x^\rho}{\rho}-\ln(2\pi)-\frac12\ln(1-x^{-2})"
PAIR=r"-\frac{x^\rho}{\rho}-\frac{x^{\bar\rho}}{\bar\rho}=-2\operatorname{Re}\frac{x^\rho}{\rho}"
DERIVATIVE=r"-\frac{\zeta'(s)}{\zeta(s)}=\sum_p\frac{p^{-s}\cdot\ln p}{1-p^{-s}}=\sum_{n\ge1}\frac{\Lambda(n)}{n^s}"
PRODUCT=r"\zeta(s)=\prod_p(1-p^{-s})^{-1}"


def weights(arrays,n):
    """Von Mangoldt coefficients on integer inputs (zero for non-prime powers)."""
    return np.diff(chebyshev_values(np.arange(n+1),arrays["prime_power_events"]))


def fit_plot(*objects,center=(.5,.57),size=(.86,.55)):
    return place_in_box(VGroup(*objects),center,size)


def formula(tex,**kwargs):
    return plot_formula(tex,**kwargs)


def stage(name,title=None,tex=None,plot=None,note=None,**extra):
    objects={}
    if title:
        objects["title"]=heading(title)
    if tex:
        objects["formula"]=formula(tex)
    if plot is not None:
        objects["plot"]=plot
    if note:
        objects["caption"]=caption(note)
    objects.update(extra)
    return Anchor(name,objects)


def steps(arrays,limit,weighted=True,start=0):
    if weighted:
        events=[(int(q),math.log(int(p))) for q,p,k in arrays["prime_power_events"]]
    else:
        events=[(int(p),1.) for p in arrays["primes"] if p<=limit]
    return step_vertices(events,start=start,end=limit)


def counting_panels(arrays):
    th=load_theme();panels=[]
    for weighted,cx,name in ((False,.27,r"\pi(x)"),(True,.73,r"\psi(x)")):
        data=steps(arrays,12,weighted)
        ax=plot_axes(x_range=[0,12,3],y_range=[0,14,4],x_length=5.1,y_length=3.45,numbers=True)
        curve=graph(ax,data[:,0],data[:,1],th[GOLD],2.7)
        panel=VGroup(ax,curve)
        place_in_box(panel,(cx,.59),(.40,.49))
        panels.extend((eq_at(name,cx,.27,.25,.06),panel))
    return VGroup(*panels)


def weight_bars(arrays,*,n=9,half_at=None,prime_only=False):
    th=load_theme();w=weights(arrays,n)
    ax=plot_axes(x_range=[1,n+1,1],y_range=[0,3.2,1],x_length=10.6,y_length=3.6,numbers=False)
    bars=VGroup();labs=VGroup()
    for i in range(2,n+1):
        height=w[i-1] if not prime_only or i in arrays["primes"] else 0
        shown=height*(1 if half_at is None or i<half_at else .5 if i==half_at else 0)
        x=ax.c2p(i,0)
        labs.add(label(i,size="caption",role="text").next_to(x,DOWN,buff=.12))
        if shown>0:
            bars.add(Line(x,ax.c2p(i,shown),color=th[GOLD],stroke_width=13))
        else:
            bars.add(Dot(x,color=th["muted"],radius=.045))
        if n<=9:
            p=next((int(p) for q,p,k in arrays["prime_power_events"] if q==i),None)
            labs.add(label(f"ln {p}" if p and shown else "0",size="caption",role=GOLD if p else "muted")
                     .scale(.72).next_to(ax.c2p(i,shown),UP,buff=.10))
    if half_at is not None:
        marker=DashedLine(ax.c2p(half_at,0),ax.c2p(half_at,3.2),color=th[CYAN],stroke_width=2)
        labs.add(label("x = 13",size="caption",role=CYAN).next_to(marker,UP,buff=.10))
        bars.add(marker)
    return fit_plot(ax,bars,labs)


def staircase_plot(arrays,*,limit=60,trend=False,weighted=True):
    th=load_theme()
    values=steps(arrays,limit,weighted)
    ax=plot_axes(x_range=[0,limit,limit/4],y_range=[0,math.ceil(limit*1.12),max(2,limit/4)],
                 x_length=10.4,y_length=4.2,numbers=True)
    stair=graph(ax,values[:,0],values[:,1],th[GOLD],2.8)
    parts=[ax,stair]
    if trend:
        parts.append(graph(ax,[0,limit],[0,limit],th[CYAN],2.5))
    return fit_plot(*parts)


def psi_axis_labels(ax,limit):
    """Fixed tick positions, truthful values for the currently visible domain."""
    items=VGroup()
    for tick in (15,30,45,60):
        value=tick*limit/60
        items.add(label(f"{value:g}",size="caption",role="muted")
                  .next_to(ax.c2p(tick,0),DOWN,buff=.13))
        items.add(label(f"{value:g}",size="caption",role="muted")
                  .next_to(ax.c2p(0,tick),LEFT,buff=.13))
    return items


def psi_curve_on_axis(arrays,ax,limit,*,events=None):
    """Recalculate the entire visible exact staircase in a stable viewport.

    Coordinates change only via the domain scale. No interpolation between
    unrelated paths, no fractional prime-power jumps, no invented points.
    """
    if events is None:
        events=[(int(q),math.log(int(p))) for q,p,k in arrays["prime_power_events"] if q<=60]
    v=step_vertices(events,start=0,end=limit)
    return graph(ax,v[:,0]*60/limit,v[:,1]*60/limit,load_theme()[GOLD],3)


def weighted_psi_chart(arrays,limit=12,trend=False):
    ax=plot_axes(x_range=[0,60,15],y_range=[0,68,15],x_length=10.4,
                 y_length=4.2,numbers=False)
    # Fit the axes before constructing labels and data so the coordinate
    # map is invariant under changes in numeric label width.
    place_in_box(ax,(.53,.57),(.75,.49))
    labs=psi_axis_labels(ax,limit)
    curve=psi_curve_on_axis(arrays,ax,limit)
    parts=[ax,labs,curve]
    if trend:
        parts.append(graph(ax,[0,60],[0,60],load_theme()[CYAN],2.5))
    return VGroup(*parts)


def weighted_count_and_product(arrays):
    th=load_theme()
    left=weighted_psi_chart(arrays,limit=60,trend=True)
    place_in_box(left,(.27,.58),(.40,.48))
    right=eq_at(r"\prod_p\frac1{1-p^{-s}}",.73,.55,.36,.19)
    return stage("weighted_count_and_product","Weighted Prime Counts",plot=VGroup(left,right),
                 note=None)


def product_rows(arrays):
    rows=[]
    for i,p in enumerate((2,3,5)):
        tex=rf"\ln {p}\,\left(\frac1{{{p}^s}}+\frac1{{{p**2}^s}}+\frac1{{{p**3}^s}}+\cdots\right)"
        rows.append(eq_at(tex,.5,.37+i*.17,.78,.12))
    return VGroup(*rows)


def log_derivative_and_zeros(arrays):
    th=load_theme()
    rho=complex(arrays["zeros"][0])
    plane=Plane((.73,.57),(-.25,1.25),(-22,22),width=4.0,height=3.55,
                xticks=(.5,1),yticks=(-20,20),compressed=True)
    return stage("log_derivative_and_zeros","The Arithmetic Hidden in Zeta",
                 tex=r"-\frac{\zeta'(s)}{\zeta(s)}=\sum_{n\ge1}\frac{\Lambda(n)}{n^s}",
                 plot=VGroup(plane.axes,plane.dot(rho,th[PURPLE],radius=.085),
                             plane.dot(rho.conjugate(),th[PURPLE],radius=.085),
                             eq_at(r"\rho\approx0.5+14.1347i",.26,.44,.38,.13),
                             eq_at(r"\zeta(\rho)=0",.26,.64,.34,.13)),
                 note="Complex input plane; different axis scales.")


def pole_surface_view(arrays):
    from chapter_four_surface import PoleSurface
    rho=complex(arrays["zeros"][0])
    return stage("pole_surface","Poles of the Logarithmic Derivative",
                 tex=r"\left|\frac{\zeta'(s)}{\zeta(s)}\right|,\qquad s\in\mathbb C",
                 plot=PoleSurface(rho),
                 note="Height capped at 12; real and imaginary axes use different scales.")


def contour_plot(arrays,shifted=False,highlight=False):
    th=load_theme();p=Plane((.5,.57),(-3,3),(-28,28),width=10,height=4.0,
                            xticks=(-2,-1,.5,1,2),yticks=(-20,-10,10,20),compressed=True)
    dots=VGroup(p.dot(1,th[GOLD]),p.dot(0,th["muted"]),p.dot(-2,th["muted"]))
    for z in np.asarray(arrays["zeros"])[:3]:
        dots.add(p.dot(z,th[PURPLE]),p.dot(z.conjugate(),th[PURPLE]))
    old=DashedLine(p.project(2-28j),p.project(2+28j),color=th[CYAN],stroke_width=2)
    if shifted:
        new=Line(p.project(-2.5-28j),p.project(-2.5+28j),color=th[CYAN],stroke_width=2.6)
        top=Line(p.project(2+28j),p.project(-2.5+28j),color=th[CYAN],stroke_width=1.6)
        bottom=Line(p.project(-2.5-28j),p.project(2-28j),color=th[CYAN],stroke_width=1.6)
        return fit_plot(p.axes,dots,old,new,top,bottom)
    return fit_plot(p.axes,dots,old)


def explicit_formula_pair(arrays):
    th=load_theme();rho=complex(arrays["zeros"][0])
    p=Plane((.25,.58),(-.25,1.25),(-23,23),width=4.2,height=3.65,
            xticks=(0,.5,1),yticks=(-20,-10,10,20),compressed=True)
    left=VGroup(p.axes,p.dot(rho,th[PURPLE]),p.dot(rho.conjugate(),th[PURPLE]),
                DashedLine(p.project(.5-23j),p.project(.5+23j),color=th[GOLD],stroke_width=1.5))
    right=eq_at(PAIR,.72,.56,.40,.22)
    return stage("explicit_formula_pair","The Explicit Formula",plot=VGroup(left,right),
                 note="Input axes use different scales.")


def wave_plot(arrays,*,logarithmic=False,count=3,envelope=True):
    th=load_theme()
    x,waves,_,_=wave_data(arrays)
    z=np.asarray(arrays["zeros"])
    u=np.log(x) if logarithmic else x
    ymax=float(np.max(2*x**z[0].real/abs(z[0])))*1.12
    start=float(u[0]);end=float(u[-1])
    ax=plot_axes(x_range=[start,end,(end-start)/4],y_range=[-ymax,ymax,ymax/2],
                 x_length=10.4,y_length=4.0,numbers=False)
    parts=[ax]
    for j in range(count):
        color=th[PURPLE] if j==0 else th[CYAN] if j==1 else th[GOLD]
        parts.append(graph(ax,u,waves[j],color,2.4))
    if envelope:
        e=2*x**z[0].real/abs(z[0])
        for sign in (-1,1):
            parts.append(graph(ax,u,sign*e,th["muted"],1.15))
    parts.extend((label("ln x" if logarithmic else "x",size="caption",role="text").next_to(ax.x_axis,RIGHT,buff=.10),
                  label("0",size="caption",role="muted").next_to(ax.c2p(start,0),LEFT,buff=.08)))
    return fit_plot(*parts)


def actual_zero_waves(arrays):
    return stage("actual_zero_waves","Waves From Zeta Zeros",tex=PAIR,
                 plot=wave_plot(arrays,logarithmic=False))


def reconstruction_parts(arrays,k,*,zoom=False,compare=False):
    """One numerical coordinate map for baseline, exact step and every curve."""
    th=load_theme();x=np.asarray(arrays["reconstruction_x"])
    waves=np.asarray(arrays["pair_waves"]);base=np.asarray(arrays["baseline"])
    lo,hi=(11.5,14.5) if zoom else (0.,60.)
    keep=np.flatnonzero((x>=lo)&(x<=hi))
    ix=np.unique(np.r_[keep[::1 if zoom else 3],keep[-1],np.searchsorted(x,13.)])
    v=steps(arrays,hi,True,start=lo)
    candidates=[base[ix]+np.sum(waves[:n,ix],axis=0) for n in (0,1,5,20,50)]
    if zoom:
        ymin=math.floor(min(v[:,1].min(),*(a.min() for a in candidates))-.2)
        ymax=math.ceil(max(v[:,1].max(),*(a.max() for a in candidates))+.2)
        dy=max(1,math.ceil((ymax-ymin)/5))
    else:
        ymin,ymax,dy=0,65,20
    # Match the opening's main plot axes exactly in the full view.
    if not zoom:
        ax=place_in_box(plot_axes(x_range=[0,60,20],y_range=[0,65,20],
                     x_length=11.2,y_length=4.2,numbers=True),(.5,.565),(.84,.53))
    else:
        ax=place_in_box(plot_axes(x_range=[lo,hi,.5],y_range=[ymin,ymax,dy],
                     x_length=11.2,y_length=4.2,numbers=True),(.5,.565),(.84,.53))
    stair=graph(ax,v[:,0],v[:,1],th[GOLD],2.8)
    curve=graph(ax,x[ix],base[ix]+np.sum(waves[:k,ix],axis=0),th[CYAN],2.7)
    midpoint=float(chebyshev_values([13],arrays["prime_power_events"],midpoint=True)[0])
    marker=Dot(ax.c2p(13,midpoint),color=th[GOLD],radius=.072).set_z_index(4)
    guide=DashedLine(ax.c2p(13,ymin),ax.c2p(13,midpoint),color=th[GOLD],stroke_width=1.5)
    extra=VGroup(marker,guide)
    if compare:
        extra.add(graph(ax,x[ix],base[ix]+np.sum(waves[:20,ix],axis=0),th[PURPLE],1.6))
    return ax,stair,curve,extra


def reconstruction_stage(arrays,k,*,zoom=False,compare=False,name="reconstruction"):
    ax,stair,curve,extra=reconstruction_parts(arrays,k,zoom=zoom,compare=compare)
    counter=(f"{k} zero pairs" if k!=1 else "1 zero pair") if k else "Smooth baseline"
    if compare:
        counter="20 pairs (purple)   50 pairs (cyan)"
    return stage(name,"Reconstructing the Staircase",plot=VGroup(ax,stair,curve,extra),
                 counter=text_at(counter,.5,.18,.78,.07,size="body",role=CYAN),
                 legend=text_at("Exact weighted count (gold)",.5,.88,.85,.042,size="caption",role=GOLD),
                 note="Finite approximation; the gold dot is the jump midpoint." if zoom else None)


def reconstructed_staircase(arrays):
    return reconstruction_stage(arrays,50,name="reconstructed_staircase")


def growth_plot():
    """Normalized individual envelopes, not actual prime errors or zeros."""
    th=load_theme();u=np.linspace(0,4,201)
    # Both axes are log10 coordinates, with explicitly labelled actual ratios.
    ax=plot_axes(x_range=[0,4,1],y_range=[0,3.2,1],x_length=10,y_length=4,numbers=False)
    a=graph(ax,u,.5*u,th[CYAN],2.8);b=graph(ax,u,.75*u,th["muted"],2.8)
    labs=VGroup()
    for i in range(5):
        labs.add(label(f"{10**i:,}",size="caption").scale(.8).next_to(ax.c2p(i,0),DOWN,buff=.12))
    for j in range(4):
        labs.add(label(f"{10**j:,}",size="caption").scale(.8).next_to(ax.c2p(0,j),LEFT,buff=.12))
    labs.add(label("100",size="caption",role=CYAN).next_to(ax.c2p(4,2),UP,buff=.11),
             label("1,000",size="caption").next_to(ax.c2p(4,3),UP,buff=.10))
    return fit_plot(ax,a,b,labs)


def bounded_fluctuation(arrays):
    th=load_theme();x=np.asarray(arrays["reconstruction_x"]);v=steps(arrays,60)
    ax=plot_axes(x_range=[0,60,15],y_range=[0,65,20],x_length=10.4,y_length=4.2,numbers=True)
    return stage("bounded_fluctuation","Why One Half Matters",
                 tex=r"\operatorname{Re}(\rho)=\frac12\quad\text{(RH)}",
                 plot=fit_plot(ax,graph(ax,v[:,0],v[:,1],th[GOLD]),graph(ax,[0,60],[0,60],th[CYAN])))
