"""Chapter 2 canonical compositions and numerical graph data."""
from functools import lru_cache
import math
import mpmath as mp
import numpy as np
from manim import VGroup,Rectangle,Line,Dot,DOWN,LEFT
from shared.core.anchors import Anchor
from shared.core.layout import normalized_point
from shared.core.theme import load_theme
from shared.components.visuals import label,math_label,plot_axes
from chapter_one_layout import heading,caption,eq_at,text_at,graph


def fraction_row(exponent=1,*,symbolic=False,primes=False,y=.32):
    xs=(.19,.33,.47,.61,.75)
    terms=[]
    for n,x in zip(range(1,6),xs):
        denominator=rf"{n}^s" if symbolic else str(n if exponent==1 else n**exponent)
        tex="1" if n==1 else rf"\frac{{1}}{{{denominator}}}"
        obj=eq_at(tex,x,y,.095,.13)
        if primes and n in (2,3,5):
            obj.set_color(load_theme()["prime_arithmetic"])
        terms.append(obj)
    plus=[eq_at("+",(a+b)/2,y,.04,.05) for a,b in zip(xs,xs[1:])]
    plus.extend((eq_at("+",.82,y,.04,.05),eq_at(r"\cdots",.88,y,.06,.05)))
    return VGroup(*terms,*plus)


def term_bars(exponent,*,y=.62):
    th=load_theme();bars=[]
    for n,x in zip(range(1,6),(.19,.33,.47,.61,.75)):
        length=2.0*n**(-exponent)
        bottom=np.array(normalized_point(x,y+.13))
        bar=Rectangle(width=.68,height=length,fill_color=th["analytic_trend_real"],fill_opacity=.66,
                      stroke_color=th["analytic_trend_real"],stroke_width=1.4)
        bar.move_to(bottom+np.array([0,length/2,0]))
        bars.append(bar)
    return VGroup(*bars)


def harmonic_terms():
    return Anchor("harmonic_terms",{"title":heading("Adding reciprocal lengths"),
        "terms":fraction_row(),
        "bars":term_bars(1),
        "caption":caption("Each term shrinks, but the infinite sum grows without bound")})


@lru_cache(maxsize=1)
def real_data():
    # Keep the original series domain; no finite value at s=1.
    s=np.unique(np.r_[np.linspace(1.16,6.,241),1.2,2.,3.,4.,6.])
    with mp.workdps(25):
        z=np.asarray([float(mp.zeta(float(t))) for t in s])
    return s,z


def real_plot(exponent=4.):
    th=load_theme()
    ax=plot_axes(x_range=[1,6,1],y_range=[0,8,2],x_length=8.6,y_length=3.10,numbers=True)
    ax.move_to(normalized_point(.5,.57))
    ax.add(label("s",size="caption",role="muted").next_to(ax.c2p(6,0),UP,buff=.12),
           label("ζ(s)",size="caption",role="muted").next_to(ax.c2p(1,8),LEFT,buff=.16))
    s,z=real_data()
    curve=graph(ax,s,z,th["analytic_trend_real"],3)
    asym=Line(ax.c2p(1,0),ax.c2p(1,8),color=th["axes"],stroke_width=2)
    point=Dot(ax.c2p(exponent,float(mp.zeta(exponent))),radius=.075,color=th["prime_arithmetic"]).set_z_index(3)
    return {"axes":ax,"curve":curve,"asymptote":asym,"point":point,
            "plot":VGroup(ax,asym,curve,point)}


def zeta_real_curve():
    return Anchor("zeta_real_curve",{"title":heading("One function, many infinite sums"),
        "formula":eq_at(r"\zeta(s)=\sum_{n=1}^{\infty}\frac{1}{n^s},\quad s>1",.5,.22,.85,.11),
        "plot":real_plot(4.)["plot"],
        "caption":caption("At s = 4, the sum is approximately 1.0823")})


def zeta_terms_and_primes():
    return Anchor("zeta_terms_and_primes",{"title":heading("Where are the primes hiding?"),
        "formula":eq_at(r"\zeta(s)=\sum_{n=1}^{\infty}\frac{1}{n^s}",.5,.22,.85,.11),
        "terms":fraction_row(symbolic=True,primes=True,y=.47),
        "caption":caption("Gold: prime bases. Composite terms remain in the sum.")})


def euler_boundary():
    return Anchor("zeta_product_boundary",{"title":heading("Euler's product formula"),
        "left":text_at("All positive integers",.5,.225,.8,.045,role="muted",size="caption"),
        "lhs":eq_at(r"\zeta(s)=\sum_{n=1}^{\infty} n^{-s}",.5,.34,.86,.14),
        "rhs":eq_at(r"=\prod_{p}\frac{1}{1-p^{-s}}",.5,.57,.86,.18),
        "right":text_at("Only prime numbers",.5,.71,.8,.06,role="prime_arithmetic",size="caption"),
        "domain":eq_at(r"\operatorname{Re}(s)>1",.5,.82,.68,.10)})
