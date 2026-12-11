"""Computer Modern text and mathematics, with explicit plain-text escaping."""
from manim import Tex, TexTemplate

# Explicit Computer Modern Roman; ordinary math uses the default CM math fonts.
# No system-font lookup or custom font downloads.
PREAMBLE = r"""
\usepackage{amsmath}
\usepackage{amssymb}
\renewcommand{\rmdefault}{cmr}
\renewcommand{\familydefault}{\rmdefault}
"""


def computer_modern_template():
    return TexTemplate(preamble=PREAMBLE)


# Escape each original character only once, without re-escaping generated TeX.
# Labels take literal text; use math_label for equations and TeX commands.
ESCAPES={
    "\\":r"\textbackslash{}", "{":r"\{", "}":r"\}", "$":r"\$",
    "&":r"\&", "%":r"\%", "#":r"\#", "_":r"\_",
    "~":r"\textasciitilde{}", "^":r"\textasciicircum{}",
    "•":r"\(\bullet\)", "·":r"\(\cdot\)", "×":r"\(\times\)",
    "<":r"\(<\)", ">":r"\(>\)", "≠":r"\(\ne\)", "|":r"\(\vert\)",
    "−":r"\(-\)", "≤":r"\(\leq\)", "≥":r"\(\geq\)",
    "→":r"\(\to\)", "∞":r"\(\infty\)", "≈":r"\(\approx\)", "π":r"\(\pi\)",
    "ζ":r"\(\zeta\)", "ψ":r"\(\psi\)", "ρ":r"\(\rho\)",
    "²":r"\({}^{2}\)", "³":r"\({}^{3}\)",
    "–":"--", "—":"---", "’":"'", "‘":"\x60", "“":"\x60\x60", "”":"''",
    "\n":r"\\",
}


def escape_text(text):
    return "".join(ESCAPES.get(c,c) for c in str(text))


def serif_text(text,*,font_size,color,**kwargs):
    if any(key in kwargs for key in ("font","tex_template","tex_environment")):
        raise ValueError("Ordinary text must use the shared Computer Modern template")
    # Text mode: upright roman rather than math italics.
    return Tex(escape_text(text),font_size=font_size,color=color,
               tex_template=computer_modern_template(),**kwargs)
