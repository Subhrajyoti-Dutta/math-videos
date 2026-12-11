import pytest
from shared.core.theme import load_theme,typography_identity,validate_theme
from shared.core.layout_audit import validate_regions,check_regions


def test_font_policy():
    theme=load_theme()
    identity=typography_identity(theme)
    assert identity["selected_font"]=="Computer Modern"
    assert identity["text_backend"]=="latex"
    assert not identity["fallback_used"]
    with pytest.raises(ValueError,match="Computer Modern"):
        validate_theme(dict(theme,font="Consolas"))


def test_plain_text_escaping():
    from shared.components.typography import escape_text
    assert escape_text("4 = 2 × 2 • 50%")==r"4 = 2 \(\times\) 2 \(\bullet\) 50\%"
    assert escape_text("$1,000 & x_y")==r"\$1,000 \& x\_y"
    assert escape_text("x ≈ 100,000.5")==r"x \(\approx\) 100,000.5"


def test_overlapping_headers_rejected():
    with pytest.raises(ValueError,match="collision"):
        validate_regions({"counter":[.25,.06,.65,.14],"history":[.30,.07,.70,.15]})
    with pytest.raises(ValueError,match="Unsafe"):
        validate_regions({"title":[.01,.07,.60,.15]})
    assert validate_regions({"counter":[.06,.08,.49,.17],"question":[.52,.08,.94,.17]})


def test_actual_text_bounds_and_axis_labels():
    from manim import Tex
    from shared.components.visuals import label,plot_axes
    from shared.components.typography import PREAMBLE
    from shared.core.layout import place_in_box
    a=place_in_box(label("Conjugate zero pairs: 20",size="caption"),(.285,.125),(.44,.07))
    b=place_in_box(label("Why 13? Why 1/2?",size="body"),(.74,.125),(.39,.075))
    assert all(isinstance(obj,Tex) and obj.tex_template.preamble==PREAMBLE for obj in (a,b))
    check_regions({"counter":a,"question":b})
    axes=plot_axes(x_range=[0,60,10],y_range=[0,65,20],x_length=11.2,y_length=4,numbers=True).move_to([.1,-.4,0])
    assert len(axes.x_axis.labels)==6 and len(axes.y_axis.labels)==3
    assert all(isinstance(t,Tex) and t.tex_template.preamble==PREAMBLE for axis in (axes.x_axis,axes.y_axis) for t in axis.labels)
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


def test_matching_text_and_math_template():
    from shared.components.visuals import label,math_label
    from shared.components.typography import PREAMBLE
    title=label("Riemann zeta function",size="title")
    expression=math_label(r"\zeta(s)=\sum_{n=1}^\infty\frac{1}{n^s}")
    assert title.tex_template.preamble==expression.tex_template.preamble==PREAMBLE
    assert title.width>0 and expression.height>0


def test_approximate_number_label_compiles_with_computer_modern():
    from shared.components.visuals import label
    obj=label("x ≈ 100,000.5",size="caption")
    assert obj.width>0 and obj.height>0


def test_plain_text_inequalities_use_math_glyphs():
    from shared.components.typography import escape_text
    from shared.components.visuals import label
    assert escape_text("c > 1; x < 2; x ≠ 0")==r"c \(>\) 1; x \(<\) 2; x \(\ne\) 0"
    assert label("c > 1; x < 2; x ≠ 0",size="caption").width>0
