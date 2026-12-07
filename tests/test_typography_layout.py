import pytest
from shared.core.theme import load_theme,choose_font
from shared.core.layout_audit import validate_regions,check_regions


def test_font_policy():
    theme=load_theme()
    assert choose_font(theme,{"Consolas","DejaVu Sans Mono"})=="Consolas"
    assert choose_font(theme,{"DejaVu Sans Mono"})=="DejaVu Sans Mono"
    with pytest.raises(RuntimeError):
        choose_font(theme,{"Other Font"})


def test_overlapping_headers_rejected():
    with pytest.raises(ValueError,match="collision"):
        validate_regions({"counter":[.25,.06,.65,.14],"history":[.30,.07,.70,.15]})
    with pytest.raises(ValueError,match="Unsafe"):
        validate_regions({"title":[.01,.07,.60,.15]})
    assert validate_regions({"counter":[.06,.08,.49,.17],"question":[.52,.08,.94,.17]})


def test_actual_text_bounds_and_axis_labels():
    from manim import Text
    from shared.components.visuals import label,plot_axes
    from shared.core.theme import resolve_font
    from shared.core.layout import place_in_box
    a=place_in_box(label("Conjugate zero pairs: 20",size="caption"),(.285,.125),(.44,.07))
    b=place_in_box(label("Why 13? Why 1/2?",size="body"),(.74,.125),(.39,.075))
    assert a.font==b.font==resolve_font()
    check_regions({"counter":a,"question":b})
    axes=plot_axes(x_range=[0,60,10],y_range=[0,65,20],x_length=11.2,y_length=4,numbers=True).move_to([.1,-.4,0])
    assert len(axes.x_axis.labels)==6 and len(axes.y_axis.labels)==3
    assert all(isinstance(t,Text) and t.font==resolve_font() for axis in (axes.x_axis,axes.y_axis) for t in axis.labels)
    check_regions({"counter":a,"question":b,"plot":axes})



def test_opening_complete_header_preflight(monkeypatch):
    from pipeline.project import project_dir
    from shared.components.reconstruction_layout import reconstruction_layout
    from shared.core.layout_audit import bounds
    monkeypatch.setenv("MATH_VIDEO_THEME",str(project_dir("001")/"theme.yaml"))
    layout=reconstruction_layout(history_text="1859  •  More than 150 years",
        title_text="The Riemann Hypothesis",
        status_text="Million-dollar problem  •  November 2026 announcement",
        question_text="Why 13? Why 1/2?")
    names=("history","title","status","plot","exact_legend","finite_legend")
    boxes=check_regions({k:layout[k] for k in names},gap=.012)
    assert boxes["plot"][1]-boxes["status"][3]>=.012-1e-8
    assert boxes["plot"][1]>=.28-1e-8
    assert boxes["status"][3]<=.235+1e-8
    assert boxes["plot"][3]<=.84+1e-8
    assert len(layout["counters"])==21
    # Actual bounds from the owner's failed render: negative 0.00284375 gap.
    with pytest.raises(ValueError,match="status and plot"):
        validate_regions({"status":[.11223068281249993,.22890625,.8877693171875001,.27109375],
                          "plot":[.08016145348437487,.26825,.9339010465156251,.83175]})
