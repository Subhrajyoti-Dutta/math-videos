"""Numerically grounded complex-plane compositions for Chapter 3.

Each ordinary complex plane uses equal real/imaginary units. The critical
strip overview intentionally uses different scales and explicitly says so.
"""
from functools import lru_cache
import math
import numpy as np
from manim import (VGroup,VMobject,Line,Arrow,Dot,DashedLine,Rectangle,Circle,
                   UP,DOWN,LEFT,RIGHT)
from shared.core.anchors import Anchor
from shared.core.layout import normalized_point
from shared.core.theme import load_theme
from shared.components.visuals import label,math_label
from shared.mathematics.complex_analysis import continued_zeta,partial_sum_path
from chapter_one_layout import heading,caption,eq_at,text_at


def path(points,color,width=2.7):
    points=np.asarray(points,dtype=float)
    if points.ndim!=2 or len(points)<2 or not np.isfinite(points).all():
        raise ValueError("Invalid complex path")
    return VMobject(stroke_color=color,stroke_width=width).set_points_as_corners(points)


# Compact tips in logical scene units, independent of resolution.
ARROW_TIP_LENGTH=.12
ARROW_TIP_RATIO=.13
GRID_STROKE_WIDTH=1.25
GRID_OPACITY=.24


class Plane:
    """Fixed affine viewport; every curve, arrow and marker uses project()."""
    def __init__(self,center,xlim,ylim,*,width=5.0,height=3.35,xticks=None,yticks=None,
                 compressed=False,complex_ticks=True,grid=False,axis_names=False):
        self.xlim=xlim;self.ylim=ylim
        x0,x1=xlim;y0,y1=ylim
        ux=width/(x1-x0);uy=height/(y1-y0)
        if not compressed:
            ux=uy=min(ux,uy)
        self.units=(ux,uy)
        self.center=np.asarray(normalized_point(*center),dtype=float)
        self.mid=(x0+x1)/2+1j*(y0+y1)/2
        th=load_theme()
        def tick_values(lim):
            lo,hi=lim
            step=max(1,int(math.ceil((hi-lo)/6)))
            return range(math.ceil(lo/step)*step,math.floor(hi/step)*step+1,step)
        xticks=tick_values(xlim) if xticks is None else xticks
        yticks=tick_values(ylim) if yticks is None else yticks
        yy=min(y1,max(y0,0));xx=min(x1,max(x0,0))
        # Named groups allow a number line to grow into a plane without
        # depending on positional indices in a list of tick marks.
        self.real_axis=VGroup(Line(self.project(x0+1j*yy),self.project(x1+1j*yy),
                                   color=th["axes"],stroke_width=2))
        self.imag_axis=VGroup(Line(self.project(xx+1j*y0),self.project(xx+1j*y1),
                                   color=th["axes"],stroke_width=2))
        self.x_labels={};self.y_labels={}
        for x in xticks:
            if x==0 or not x0<=x<=x1:
                continue
            p=self.project(x+1j*yy)
            tick=Line(p+UP*.055,p+DOWN*.055,color=th["axes"],stroke_width=1.5)
            name=label(f"{x:g}",size="caption",role="muted").scale(.8).next_to(p,DOWN,buff=.09)
            self.real_axis.add(tick,name);self.x_labels[x]=name
        for y in yticks:
            if y==0 or not y0<=y<=y1:
                continue
            p=self.project(xx+1j*y)
            tick=Line(p+LEFT*.055,p+RIGHT*.055,color=th["axes"],stroke_width=1.5)
            if complex_ticks:
                # The coefficient and i form one mathematical label.
                name=math_label(f"{y:g}i",color=th["muted"],
                                font_size=.8*th["caption_font_size"])
            else:
                name=label(f"{y:g}",size="caption",role="muted").scale(.8)
            name.next_to(p,LEFT,buff=.09)
            self.imag_axis.add(tick,name);self.y_labels[y]=name
        if axis_names:
            self.real_axis.add(math_label(r"\mathrm{Re}",font_size=th["body_font_size"])
                               .next_to(self.project(x1+1j*yy),RIGHT,buff=.14))
            self.imag_axis.add(math_label(r"\mathrm{Im}",font_size=th["body_font_size"])
                               .next_to(self.project(xx+1j*y1),RIGHT,buff=.14))
            if x0<0<x1 and y0<0<y1:
                self.real_axis.add(label("0",size="caption",role="muted").scale(.8)
                                   .next_to(self.project(0),DOWN,buff=.09))
        self.grid=VGroup()
        if grid:
            # One true unit per grid cell on both axes, behind the data.
            for x in range(math.ceil(x0),math.floor(x1)+1):
                if x!=0:
                    self.grid.add(Line(self.project(x+1j*y0),self.project(x+1j*y1),
                                       color=th["muted"],stroke_width=GRID_STROKE_WIDTH,
                                       stroke_opacity=GRID_OPACITY))
            for y in range(math.ceil(y0),math.floor(y1)+1):
                if y!=0:
                    self.grid.add(Line(self.project(x0+1j*y),self.project(x1+1j*y),
                                       color=th["muted"],stroke_width=GRID_STROKE_WIDTH,
                                       stroke_opacity=GRID_OPACITY))
            self.grid.set_z_index(-1)
        self.axes=VGroup(*([self.grid] if grid else []),self.real_axis,self.imag_axis)

    def project(self,z):
        z=np.asarray(z,dtype=complex)-self.mid
        return self.center+np.stack((z.real*self.units[0],z.imag*self.units[1],np.zeros(z.shape)),axis=-1)

    def contains(self,z):
        return self.xlim[0]<=z.real<=self.xlim[1] and self.ylim[0]<=z.imag<=self.ylim[1]

    def arrow(self,z,start=0j,color=None):
        th=load_theme()
        return Arrow(self.project(start),self.project(z),buff=0,stroke_width=4,
                     color=color or th["analytic_trend_real"],tip_length=ARROW_TIP_LENGTH,
                     max_tip_length_to_length_ratio=ARROW_TIP_RATIO)

    def dot(self,z,color=None,radius=.065):
        return Dot(self.project(z),radius=radius,color=color or load_theme()["prime_arithmetic"]).set_z_index(3)

    def trace(self,z,color,width=2.7):
        return path(self.project(z),color,width)


def single_plane():
    return Plane((.5,.55),(-9.5,9.5),(-4.5,4.5),width=8.6,height=4.0,
                 xticks=(-8,-6,-4,-2,2,4,6,8),yticks=(-4,-3,-2,-1,1,2,3,4),
                 grid=True,axis_names=True)


def rotation_plane():
    # Wider real range rather than unequal unit scaling.
    return Plane((.5,.565),(-6.5,6.5),(-3.1,3.1),width=9.25,height=4.4,
                 xticks=(-6,-5,-4,-3,-2,-1,1,2,3,4,5,6),
                 yticks=(-3,-2,-1,1,2,3),grid=True,axis_names=True)


def complex_plane():
    p=rotation_plane()
    arrow=p.arrow(2j)
    return Anchor("complex_plane",{"title":heading("Multiplication turns and stretches"),
        "formula":eq_at(r"2e^{i\pi/6}\cdot e^{i\pi/3}=2i",.5,.22,.85,.11),
        "plot":VGroup(p.axes,arrow),"caption":caption("Lengths multiply; angles add.")})


def arrow_planes():
    return (Plane((.26,.55),(0,3),(-.5,4.5),height=3.35,xticks=(1,2,3),yticks=(1,2,3,4)),
            Plane((.73,.55),(-.2,1.85),(-.9,.9),height=3.35,xticks=(.5,1,1.5),yticks=(-.5,.5)))


def panel_names(left="Input",right="Output"):
    return VGroup(text_at(left,.26,.30,.40,.06,size="body"),text_at(right,.73,.30,.40,.06,size="body"))


@lru_cache(maxsize=256)
def zeta_value(z):
    return continued_zeta(complex(z),digits=25)


def partial_objects(t,n=32):
    th=load_theme();p,q=arrow_planes()
    z=2+1j*t
    values=partial_sum_path(z,n)
    # Exact first few arrows, remainder is an equally accurate polygonal path.
    arrows=VGroup(*[q.arrow(values[i],values[i-1],
                      th["analytic_trend_real"] if i%2 else th["zeros_imaginary"])
                    for i in range(1,9)])
    tail=q.trace(values[8:],th["analytic_trend_real"],2)
    finite=q.dot(values[-1],th["analytic_trend_real"],.055)
    actual=Circle(radius=.085,color=th["prime_arithmetic"],stroke_width=2.4,
                  fill_opacity=0).move_to(q.project(zeta_value(z))).set_z_index(4)
    return {"planes":VGroup(p.axes,q.axes),"names":panel_names("Input s","Output zeta(s)"),
            "input":p.dot(z,th["zeros_imaginary"]),"arrows":arrows,"tail":tail,
            "finite":finite,"actual":actual}


def zeta_input_output():
    a=partial_objects(4.)
    return Anchor("zeta_input_output",{"title":heading("One input, one complex output"),
        "formula":eq_at(r"s=2+4i,\quad \zeta(s)=\sum_{n=1}^{\infty} n^{-s}",.5,.21,.85,.105),
        "plot":VGroup(a["planes"],a["names"],a["input"],a["arrows"],a["tail"],a["finite"],a["actual"]),
        "caption":caption("Cyan: 32-term path. Gold ring: true zeta value. Tail error at most 1/32.")})


def map_planes(kind):
    if kind=="square":
        return (Plane((.26,.55),(-2.2,2.2),(-2.2,2.2),xticks=(-2,-1,1,2),yticks=(-2,-1,1,2)),
                Plane((.73,.55),(-4.5,4.5),(-4.5,4.5),xticks=(-4,-2,2,4),yticks=(-4,-2,2,4)))
    return (Plane((.26,.55),(-2.5,3.2),(-2.2,2.2),xticks=(-2,-1,1,2,3),yticks=(-2,-1,1,2)),
            Plane((.73,.55),(-1.,5.5),(-2.8,2.8),xticks=(1,2,3,4,5),yticks=(-2,-1,1,2)))


def split_visible(z,w,q,pole_radius=0.):
    """Split sampled paths at pole exclusions and off-screen output runs.

    No bridge is drawn across the singularity or a clipped region.
    """
    z=np.asarray(z,dtype=complex);w=np.asarray(w,dtype=complex)
    pieces=[];run=[]
    for i,(a,b) in enumerate(zip(z,w)):
        valid=np.isfinite(b.real) and np.isfinite(b.imag) and q.contains(b)
        if pole_radius and abs(a-1)<=pole_radius:
            valid=False
        if run and pole_radius:
            old=z[run[-1]];delta=a-old
            u=np.clip(((1-old)*delta.conjugate()).real/abs(delta)**2,0.,1.) if delta else 0.
            if abs(old+u*delta-1)<=pole_radius:
                if len(run)>1:
                    pieces.append(w[run])
                run=[]
        if valid:
            run.append(i)
        else:
            if len(run)>1:
                pieces.append(w[run])
            run=[]
    if len(run)>1:
        pieces.append(w[run])
    return pieces


@lru_cache(maxsize=3)
def map_data(kind):
    """Return actual sampled input and output grid lines; no hand drawn curves."""
    if kind=="square":
        horizontal=[np.linspace(-1.5,1.5,81)+1j*y for y in (-1.5,-1.,-.5,0,.5,1.,1.5)]
        vertical=[x+1j*np.linspace(-1.5,1.5,81) for x in (-1.5,-1.,-.5,0,.5,1.,1.5)]
        return [(z,z*z,i<len(horizontal)) for i,z in enumerate(horizontal+vertical)]
    if kind not in ("partial","continued"):
        raise ValueError("Unknown map type")
    if kind=="partial":
        horizontal=[np.linspace(1.25,3.,61)+1j*y for y in (-2.,-1.,-.5,0.,.5,1.,2.)]
        vertical=[x+1j*np.linspace(-2.,2.,65) for x in (1.25,1.75,2.25,2.75)]
    else:
        # Keep the original right-half-plane paths and extend horizontally
        # on the other side. Do not join across the pole.
        horizontal=[np.linspace(-2.5,1.25,81)+1j*y for y in (-2.,-1.,-.5,0.,.5,1.,2.)]
        vertical=[x+1j*np.linspace(-2.,2.,65) for x in (-2.,-1.,0.,.5,1.)]
    result=[]
    for i,z in enumerate(horizontal+vertical):
        w=np.asarray([complex(np.nan,np.nan) if abs(a-1)<=.17 else zeta_value(complex(a)) for a in z])
        result.append((z,w,i<len(horizontal)))
    return result


def map_groups(kind):
    p,q=map_planes("square" if kind=="square" else "zeta")
    th=load_theme()
    inputs=VGroup();outputs=VGroup()
    for z,w,horizontal in map_data(kind):
        color=th["zeros_imaginary"] if horizontal else th["analytic_trend_real"]
        # Also omit the excluded pole from the INPUT path, not only output.
        for segment in split_visible(z,z,p,0 if kind=="square" else .17):
            inputs.add(p.trace(segment,color,1.9))
        for segment in split_visible(z,w,q,0 if kind=="square" else .17):
            outputs.add(q.trace(segment,color,2.1))
    return p,q,inputs,outputs


def zeta_map(continued=False):
    p,q,inputs,outputs=map_groups("partial")
    if continued:
        _,_,more_inputs,more_outputs=map_groups("continued")
        inputs.add(*more_inputs);outputs.add(*more_outputs)
    th=load_theme()
    boundary=DashedLine(p.project(1-2.2j),p.project(1+2.2j),color=th["prime_arithmetic"],stroke_width=1.6)
    pole=Circle(radius=.085,color=th["prime_arithmetic"],stroke_width=2,
                fill_color=th["background"],fill_opacity=1).move_to(p.project(1)).set_z_index(4)
    if continued:
        names=panel_names("Extended input plane","Output zeta(s)")
        note=caption("Computed continuation; pole excluded. Off-screen output segments are clipped.")
    else:
        names=panel_names("Inputs to the right of 1","Output zeta(s)")
        note=caption("Same colors identify input grid lines and their computed images.")
    return Anchor("continued_zeta_map" if continued else "partial_zeta_map",
        {"title":heading("Beyond the original series" if continued else "A grid transformed by zeta"),
         "formula":eq_at(r"s\mapsto\zeta(s)",.5,.21,.85,.10),
         "plot":VGroup(p.axes,q.axes,inputs,outputs,boundary,pole,names),"caption":note})


def zero_overview(arrays,*,pair_only=False):
    """The y-axis is compressed relative to x: explicitly disclose this."""
    th=load_theme()
    p=Plane((.50 if not pair_only else .30,.55),(-.25,1.25),(-28,28),
            width=5.0 if not pair_only else 4.2,height=3.35,xticks=(0,.5,1),yticks=(-20,-10,10,20),compressed=True)
    lo=p.project(0-28j);hi=p.project(1+28j)
    strip=Rectangle(width=hi[0]-lo[0],height=hi[1]-lo[1],fill_color=th["analytic_trend_real"],
                    fill_opacity=.12,stroke_opacity=0).move_to((lo+hi)/2)
    edges=VGroup(*[Line(p.project(x-28j),p.project(x+28j),color=th["axes"],stroke_width=2) for x in (0,1)])
    line=DashedLine(p.project(.5-28j),p.project(.5+28j),color=th["prime_arithmetic"],stroke_width=2.4)
    zeros=np.asarray(arrays["zeros"],dtype=complex)[:1 if pair_only else 3]
    marks=VGroup(*[p.dot(z,th["zeros_imaginary"],.075) for a in zeros for z in (a,a.conjugate())])
    heights=VGroup(*[label(f"{a.imag:.2f}",size="caption",role="zeros_imaginary").scale(.85)
                      .next_to(p.project(a),RIGHT,buff=.12) for a in zeros])
    return p,strip,edges,line,marks,heights


def critical_line_and_pair(arrays):
    th=load_theme()
    p,strip,edges,line,marks,heights=zero_overview(arrays,pair_only=True)
    from shared.components.visuals import plot_axes
    x=np.asarray(arrays["reconstruction_x"]);w=np.asarray(arrays["pair_waves"])[0]
    bound=max(1.,float(np.max(np.abs(w)))*1.12)
    xmax=float(x[-1])
    ax=plot_axes(x_range=[0,xmax,xmax/3],y_range=[-bound,bound,bound],
                 x_length=4.7,y_length=2.6).move_to(normalized_point(.75,.55))
    from chapter_one_layout import graph
    wave=graph(ax,x,w,th["zeros_imaginary"],2.7)
    return Anchor("critical_line_and_pair",{"title":heading("Why should zeros know about primes?"),
        "formula":eq_at(r"\rho=\frac12\pm 14.134725\ldots i",.5,.215,.86,.10),
        "left":VGroup(strip,p.axes,edges,line,marks,heights),
        "right":VGroup(ax,wave),
        "caption":caption("One conjugate pair and its actual wave contribution; different axis scales on the left.")})
