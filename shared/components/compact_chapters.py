"""Deterministic mathematical compositions for the next connected compact batch."""
import math
import numpy as np
from manim import Axes,Line,Arrow,Dot,Rectangle,RoundedRectangle,VGroup,VMobject,DOWN,UP,LEFT,RIGHT
from shared.core.anchors import Anchor
from shared.core.layout import normalized_point,place_in_box
from shared.core.theme import load_theme
from shared.components.visuals import label,math_label,tile
from shared.mathematics.distributions import step_vertices

def text_at(text,y,*,size="body",role="text",x=.5,w=.88,h=.075):
    return place_in_box(label(text,size=size,role=role),(x,y),(w,h))

def eq_at(tex,y,*,x=.5,w=.87,h=.105):
    return place_in_box(math_label(tex),(x,y),(w,h))

def title(text):
    return text_at(text,.105,size="title",h=.085)

def foot(text,role="muted"):
    return text_at(text,.875,size="caption",role=role,h=.065)

def prime_line(primes,cursor=False):
    th=load_theme()
    pset=set(int(p) for p in primes if p<=30)
    def point(n,y):
        return np.array(normalized_point(.09+(n-1)*.80/29,y))
    line=Line(point(1,.63),np.array(normalized_point(.925,.63)),color=th["axes"],stroke_width=th["stroke_width"])
    arrow=Arrow(point(30,.63),np.array(normalized_point(.94,.63)),buff=0,color=th["axes"],stroke_width=2,max_tip_length_to_length_ratio=.35)
    ticks=[];marks=[];labels=[]
    for n in range(1,31):
        pos=point(n,.63)
        ticks.append(Line(pos+UP*.065,pos+DOWN*.065,color=th["axes"],stroke_width=1.5))
        if n in pset:
            marks.append(Dot(pos,radius=.065,color=th["prime_arithmetic"]))
            labels.append(place_in_box(label(n,size="caption",role="prime_arithmetic"),(.09+(n-1)*.80/29,.68),(.051,.055)))
    objects={"line":VGroup(line,arrow,*ticks,*marks,*labels)}
    if cursor:
        objects["cursor"]=Arrow(np.array(normalized_point(.09,.49)),point(1,.61),buff=0,color=th["analytic_trend_real"],max_tip_length_to_length_ratio=.25)
    return objects

def prime_line_open_end(arrays):
    return Anchor("prime_line_open_end",prime_line(arrays["primes"]))

def gap_cursor_line(arrays):
    return Anchor("gap_cursor_line",prime_line(arrays["primes"],True))

def curve(axes,x,y,color,width=2.8):
    pts=np.array([axes.c2p(float(a),float(b)) for a,b in zip(x,y)])
    if len(pts)<2 or not np.isfinite(pts).all():
        raise ValueError("Invalid curve coordinates")
    return VMobject(stroke_color=color,stroke_width=width).set_points_as_corners(pts)

def axes_panel(xmax,ymin,ymax,*,xmin=0,xlabels=None,ylabels=None):
    th=load_theme()
    ax=Axes(x_range=[xmin,xmax,(xmax-xmin)/4],y_range=[ymin,ymax,(ymax-ymin)/4],
            x_length=9.6,y_length=3.0,tips=False,
            axis_config={"include_ticks":False,"color":th["axes"],"stroke_width":2})
    labs=[]
    if xlabels is None:
        xlabels=[(xmin,f"{xmin:g}"),(xmax,f"{xmax:g}")]
    if ylabels is None:
        ylabels=[(ymin,f"{ymin:g}"),(ymax,f"{ymax:g}")]
    for x,s in xlabels:
        labs.append(label(s,size="caption",role="muted").scale(.8).next_to(ax.c2p(x,ymin),DOWN,buff=.12))
    for y,s in ylabels:
        labs.append(label(s,size="caption",role="muted").scale(.8).next_to(ax.c2p(xmin,y),LEFT,buff=.12))
    return ax,labs

def pi_plot(arrays,limit,overlay=False,*,inset=False,gap=False,trend=False):
    th=load_theme()
    primes=np.asarray(arrays["primes"])
    ymax=int(np.searchsorted(primes,limit,side="right"))
    ax,labs=axes_panel(limit,0,math.ceil(ymax*1.12),xlabels=[(0,"0"),(limit,f"{limit:,}")],
                       ylabels=[(ymax,f"{ymax:,}")])
    if limit<=1000:
        data=step_vertices([(int(p),1.) for p in primes if p<=limit],start=0,end=limit)
        count=curve(ax,data[:,0],data[:,1],th["prime_arithmetic"])
        dots=VGroup(*[Dot(ax.c2p(int(p),i+1),radius=.036,color=th["prime_arithmetic"])
                       for i,p in enumerate(primes[:ymax])]) if limit<=10 else VGroup()
    else:
        x=np.asarray(arrays["prime_x"]); y=np.asarray(arrays["prime_pi"])
        count=curve(ax,x,y,th["prime_arithmetic"])
        dots=VGroup()
    children=[ax,*labs,count,*dots]
    if trend:
        x=np.asarray(arrays["prime_x"])
        children.append(curve(ax,x,x/np.log(x),th["analytic_trend_real"]))
    if overlay:
        x=np.asarray(arrays["prime_x"]); y=np.asarray(arrays["li_from_two"])
        children.append(curve(ax,x,y,th["analytic_trend_real"]))
        if gap:
            idx=int(np.argmax(np.abs(np.asarray(arrays["prime_pi"])-y)))
            px=float(x[idx]); py=float(arrays["prime_pi"][idx]); ly=float(y[idx])
            children.append(Line(ax.c2p(px,ly),ax.c2p(px,py),stroke_width=5,color=th["zeros_imaginary"]))
            children.extend([Dot(ax.c2p(px,py),radius=.065,color=th["prime_arithmetic"]),
                             Dot(ax.c2p(px,ly),radius=.065,color=th["analytic_trend_real"])])
    if limit==1_000_000 and not overlay and not trend:
        main=place_in_box(VGroup(*children),(.355,.53),(.56,.51))
        small=pi_plot(arrays,30)
        small.scale_to_fit_width(2.85).move_to(normalized_point(.805,.56))
        inset_title=text_at("Exact steps to 30",.36,size="caption",x=.805,w=.23,h=.06)
        return VGroup(main,inset_title,small)
    return place_in_box(VGroup(*children),(.5,.53),(.84,.51))

def pi_state(arrays,limit,overlay=False,gap=False):
    n=int(np.searchsorted(arrays["primes"],limit,side="right"))
    out={"title":title("Counting primes"),
         "formula":eq_at(r"\pi(x)=\#\{p\leq x\}",.22),
         "plot":pi_plot(arrays,limit,overlay,gap=gap),
         "caption":foot(f"Exact count at {limit:,}: {n:,}"+("  |  large-scale sampled curve" if limit>1000 else "  |  right-continuous staircase"))}
    if overlay:
        out["formula"]=eq_at(r"\pi(x)\quad\mathrm{and}\quad L_2(x)=\int_2^x\frac{dt}{\ln t}",.22)
        out["caption"]=foot("Gold: sampled prime count    |    Cyan: integral from 2")
    return out

def pi_curve_1e6(arrays):
    return Anchor("pi_curve_1e6",pi_state(arrays,1_000_000))

def pi_li_overlay(arrays):
    return Anchor("pi_li_overlay",pi_state(arrays,1_000_000,True,True))

def density_state():
    th=load_theme()
    x=np.linspace(2,100,150)
    y=1/np.log(x)
    ax,labs=axes_panel(100,0,1.6,xmin=2,xlabels=[(2,"2"),(100,"100")],ylabels=[(1,"1")])
    graph=curve(ax,x,y,th["analytic_trend_real"])
    rects=[]
    for a,b in zip(np.linspace(2,100,17)[:-1],np.linspace(2,100,17)[1:]):
        h=1/math.log(a)
        ll=ax.c2p(a,0);ur=ax.c2p(b,h)
        rects.append(Rectangle(width=ur[0]-ll[0],height=ur[1]-ll[1],stroke_color=th["analytic_trend_real"],
                               stroke_width=1,fill_color=th["analytic_trend_real"],fill_opacity=.20).move_to((ll+ur)/2))
    base={"title":title("A changing prime density"),"formula":eq_at(r"\frac{1}{\ln x}",.22),
          "plot":place_in_box(VGroup(ax,*labs,graph),(.5,.53),(.84,.51)),
          "caption":foot("A local density heuristic, not the probability of a fixed integer")}
    area={"title":title("Add the small slices"),"formula":eq_at(r"\int_2^x\frac{dt}{\ln t}",.22),
          "plot":place_in_box(VGroup(ax.copy(),*[r.copy() for r in rects],*[l.copy() for l in labs],graph.copy()),(.5,.53),(.84,.51)),
          "caption":foot("Rectangles approximate the integral; their width tends to zero")}
    return base,area

def residual_state(arrays,scaled=True):
    th=load_theme()
    x=np.asarray(arrays["prime_x"]); y=np.asarray(arrays["prime_pi"])-np.asarray(arrays["li_from_two"])
    bound=math.ceil(max(1.,float(np.max(np.abs(y))))*1.15)
    if not scaled:
        bound*=2
    ax,labs=axes_panel(1_000_000,-bound,bound,xlabels=[(0,"0"),(1_000_000,"1,000,000")],
                       ylabels=[(-bound,f"{-bound:.0f}"),(0,"0"),(bound,f"{bound:.0f}")])
    zero=Line(ax.c2p(0,0),ax.c2p(1_000_000,0),color=th["axes"],stroke_width=2)
    plot=place_in_box(VGroup(ax,*labs,zero,curve(ax,x,y,th["zeros_imaginary"])),(.5,.53),(.84,.51))
    return {"title":title("The fluctuation remains"),"formula":eq_at(r"\pi(x)-L_2(x)",.22),
            "plot":plot,"caption":foot("Signed differences at the same sampled x values; zero is the baseline")}

def residual_trace(arrays):
    return Anchor("residual_trace",residual_state(arrays))

def reciprocal_tiles(power=1):
    out={}
    for i,n in enumerate(range(1,7)):
        tex="1" if n==1 else (r"\frac{1}{%d}"%(n**power) if power else str(n))
        out[f"term_{i}"]=eq_at(tex,.52,x=.12+i*.152,w=.115,h=.15)
    return out

def convergent_series_tiles():
    return Anchor("convergent_series_tiles",{"title":title("Reciprocal terms"),**reciprocal_tiles(),
                                           "caption":foot("The harmonic series diverges; what if the terms shrink faster?")})

def halving_state(count=1):
    th=load_theme()
    left=np.array(normalized_point(.10,.52));right=np.array(normalized_point(.90,.52))
    line=Line(left,right,color=th["axes"],stroke_width=3)
    wall=Line(right+UP*.48,right+DOWN*.48,color=th["text"],stroke_width=4)
    bars=[]
    palette=(th["analytic_trend_real"],th["prime_arithmetic"])
    for k in range(1,count+1):
        a=1-2**(-(k-1));b=1-2**(-k)
        p=left+(right-left)*a;q=left+(right-left)*b
        bars.append(Line(p,q,stroke_color=palette[(k-1)%2],stroke_width=9))
        if k<=4:
            bars.append(label(f"1/{2**k}",size="caption").scale(.85).next_to((p+q)/2,UP,buff=.2))
    dot=Dot(left+(right-left)*(1-2**(-count)),radius=.09,color=th["prime_arithmetic"])
    return {"title":title("Half the remaining distance"),"formula":eq_at(r"\frac12+\frac14+\frac18+\cdots",.24),
            "distance":VGroup(line,wall,*bars,dot),"caption":foot("The wall stays at distance 1")}

def harmonic_blocks(reveal=False):
    th=load_theme()
    bars=[]
    # Three exact blocks, widths proportional to their reciprocal terms.
    for j,(a,b) in enumerate(((3,4),(5,8),(9,16))):
        y=.38+j*.16
        x0=.20
        total=0.
        for n in range(a,b+1):
            width=.65/n
            left=np.array(normalized_point(x0+total*.65,y))
            right=np.array(normalized_point(x0+total*.65+width,y))
            box=Rectangle(width=right[0]-left[0],height=.45,stroke_color=th["background"],stroke_width=1,
                          fill_color=th["analytic_trend_real"],fill_opacity=.8).move_to((left+right)/2)
            bars.append(box);total+=1/n
        bars.append(text_at(f"{a} to {b}",y,x=.12,w=.10,h=.06,size="caption"))
        if reveal:
            x=.20+.65*.5
            bars.append(Line(np.array(normalized_point(x,y-.04)),np.array(normalized_point(x,y+.04)),
                             color=th["prime_arithmetic"],stroke_width=4))
            bars.append(eq_at(r"\geq\frac12",y,x=.79,w=.16,h=.08))
    return {"title":title("Group the harmonic series"),"formula":eq_at(r"1+\frac12+\left(\frac13+\frac14\right)+\cdots",.22),
            "blocks":VGroup(*bars),"caption":foot("Every block has at least one half" if reveal else "The terms shrink, but the number of terms in each block doubles")}

def zeta_sum_row():
    return Anchor("zeta_sum_row",{"title":title("The zeta function"),
       "formula":eq_at(r"\zeta(s)=\sum_{n=1}^{\infty}n^{-s}",.25),
       **{f"term_{i}":eq_at("1" if n==1 else rf"{n}^{{-s}}",.52,x=.12+i*.152,w=.115,h=.15) for i,n in enumerate(range(1,7))},
       "caption":foot("Original series for real s > 1; first six terms shown")})

def zeta_real_plot():
    from mpmath import mp
    th=load_theme()
    x=np.linspace(1.15,6,110)
    with mp.workdps(24):
        y=np.array([float(mp.zeta(float(t))) for t in x])
        vals=[float(mp.zeta(k)) for k in (2,3,4)]
    ax,labs=axes_panel(6,0,8,xmin=1,xlabels=[(1,"1"),(2,"2"),(3,"3"),(4,"4"),(6,"6")],
                       ylabels=[(1,"1"),(4,"4"),(8,"8")])
    graph=curve(ax,x,y,th["analytic_trend_real"])
    asym=Line(ax.c2p(1,1),ax.c2p(6,1),color=th["axes"],stroke_width=2)
    points=[Dot(ax.c2p(k,v),radius=.065,color=th["prime_arithmetic"]) for k,v in zip((2,3,4),vals)]
    return {"title":title("Real inputs to zeta"),"formula":eq_at(r"\zeta(s)=\sum_{n=1}^{\infty}n^{-s},\quad s>1",.22),
            "plot":place_in_box(VGroup(ax,*labs,asym,graph,*points),(.5,.53),(.84,.51)),
            "caption":foot("At 2: 1.645    |    at 3: 1.202    |    at 4: 1.0823")}

PRIME_ROWS=(2,3,5,7)
COLS=(0,1,2,3)
def prime_grid():
    cells=[]
    for j,p in enumerate(PRIME_ROWS):
        y=.34+.127*j
        cells.append(eq_at(rf"p={p}",y,x=.14,w=.14,h=.082))
        for i,k in enumerate(COLS):
            x=.31+.16*i
            tex="1" if k==0 else rf"{p**k}^{{-s}}"
            cells.append(eq_at(tex,y,x=x,w=.139,h=.082))
    return VGroup(*cells)

def prime_geometric_rows():
    return Anchor("prime_geometric_rows",{"title":title("One geometric series per prime"),
      "formula":eq_at(r"1+p^{-s}+p^{-2s}+\cdots=\frac{1}{1-p^{-s}}",.22),
      "grid":prime_grid(),"caption":foot("Four illustrative rows and four displayed powers; the series continue")})

def selections(exponents):
    th=load_theme()
    if len(exponents)!=len(PRIME_ROWS) or any(k not in COLS for k in exponents):
        raise ValueError("Invalid exponent tuple")
    boxes=[]
    for j,k in enumerate(exponents):
        pos=normalized_point(.31+.16*k,.34+.127*j)
        boxes.append(RoundedRectangle(width=1.55,height=.68,corner_radius=.07,
                        stroke_color=th["prime_arithmetic"],stroke_width=2.8,
                        fill_color=th["prime_arithmetic"],fill_opacity=.08).move_to(pos))
    return VGroup(*boxes)

def tuple_state(n,exponents):
    if math.prod(p**k for p,k in zip(PRIME_ROWS,exponents))!=n:
        raise ValueError("Tuple product mismatch")
    factors=[str(p**k) for p,k in zip(PRIME_ROWS,exponents) if k]
    product=r"\times".join(factors)
    return {"title":title("One choice per prime"),"formula":eq_at(rf"({product})^{{-s}}={n}^{{-s}}",.22),
            "grid":prime_grid(),"selection":selections(exponents),
            "caption":foot("Exponent tuple (2, 3, 5, 7): "+str(tuple(exponents))+"; all other exponents zero")}

def unique_tuple_product():
    return Anchor("unique_tuple_product",tuple_state(45,(0,2,1,0)))

def zeta_domain_boundary():
    th=load_theme()
    left=np.array(normalized_point(.13,.56));right=np.array(normalized_point(.90,.56))
    start=np.array(normalized_point(.34,.56));one=np.array(normalized_point(.52,.56))
    line=Line(left,right,color=th["axes"],stroke_width=3)
    ray=Arrow(one,right,buff=0,color=th["analytic_trend_real"],stroke_width=4,max_tip_length_to_length_ratio=.09)
    ticks=VGroup(*[Line(pos+UP*.10,pos+DOWN*.10,color=th["text"],stroke_width=2) for pos in (start,one)])
    marker=Dot(one,radius=.09,color=th["hypothetical_warning"],fill_color=th["background"],fill_opacity=1,stroke_color=th["hypothetical_warning"],stroke_width=2)
    axis=VGroup(line,ray,ticks,marker,
                label("0",size="body").next_to(start,DOWN,buff=.18),
                label("1",size="body").next_to(one,DOWN,buff=.18))
    return Anchor("zeta_domain_boundary",{"title":title("Where is the identity valid?"),
      "formula":eq_at(r"\operatorname{Re}(s)>1",.24),"axis":axis,
      "caption":foot("The original sum and product do not justify continuation outside this region")})
