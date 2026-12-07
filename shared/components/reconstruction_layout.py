"""Preflight the actual opening reconstruction's coordinated visual regions.

All coordinates are normalized, independent of resolution. Axes are fitted
before any curve geometry is constructed, so numerical mappings remain exact.
"""
from shared.components.visuals import label,plot_axes,header_block
from shared.core.layout import place_in_box
from shared.core.layout_audit import check_regions
from shared.core.theme import load_theme


def reconstruction_layout(*, history_text, title_text, status_text, question_text):
    theme=load_theme()
    # Reserve the complete header band before adding mathematical content.
    # Fit the whole labelled axes, not just its unlabelled axis lengths.
    axes=place_in_box(plot_axes(x_range=[0,60,10],y_range=[0,65,20],
                                x_length=11.2,y_length=4.0,numbers=True),
                      (.5,.56),(.86,.56))
    exact=place_in_box(label("Exact staircase (midpoint at jumps)",role="prime_arithmetic",size="caption"),
                       (.31,.91),(.50,.06))
    finite=place_in_box(label("Finite approximation",role="analytic_trend_real",size="caption"),
                        (.76,.91),(.32,.06))
    counters=[place_in_box(label(f"Conjugate zero pairs: {k}",role="analytic_trend_real",size="caption"),
                           (.285,.125),(.44,.07)) for k in range(21)]
    question=place_in_box(label(question_text,size="body"),(.74,.125),(.39,.075))
    history=label(history_text,size="caption")
    title=label(title_text,size="title")
    status=label(status_text,role="muted",size="caption")
    # Arrange before fit; keep independent child objects for timed reveals.
    header_block(history,title,status,center=(.5,.145),max_size=(.88,.18),gap=.20)
    base={"plot":axes,"exact_legend":exact,"finite_legend":finite}
    for counter in counters:
        check_regions(dict(base,counter=counter,question=question),
                      margin=theme["safe_margin_fraction"],gap=.012)
    check_regions(dict(base,history=history,title=title,status=status),
                  margin=theme["safe_margin_fraction"],gap=.012)
    return dict(base,counters=counters,question=question,history=history,title=title,status=status)
