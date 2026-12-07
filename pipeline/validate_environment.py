"""Check the local Python, rendering tools, fonts and LaTeX."""
import argparse
import importlib.metadata
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from pipeline.project import ROOT, read_yaml


def validate_environment():
    print(f"Python {sys.version.split()[0]}: {sys.executable}")
    if sys.version_info < (3, 11):
        raise RuntimeError("Python 3.11 or newer is required")
    for package in ("manim", "PyYAML", "numpy", "mpmath", "edge-tts", "pytest"):
        print(f"{package}: {importlib.metadata.version(package)}")
    for name in ("ffmpeg", "ffprobe", "latex", "dvisvgm"):
        path = shutil.which(name)
        if path is None:
            raise RuntimeError(f"Missing executable: {name}")
        print(f"{name}: {path}")
    subprocess.run([sys.executable, "-m", "manim", "--version"], check=True)
    from shared.core.theme import typography_identity
    identity=typography_identity()
    print(f"Typography: {identity['selected_font']} (preferred {identity['preferred_font']}; fallback={identity['fallback_used']}); {identity['math_template']}")
    from manim import tempconfig
    from shared.components.visuals import label,math_label
    with tempfile.TemporaryDirectory() as tmp:
        with tempconfig({"media_dir": tmp, "tex_dir": str(Path(tmp) / "Tex")}):
            formula = math_label(r"\zeta(s)=\sum_{n=1}^{\infty}n^{-s}")
            heading = label("Riemann zeta function",size="title")
            if heading.width<=0:
                raise RuntimeError("Computer Modern text produced no visible objects")
            if not formula.submobjects:
                raise RuntimeError("MathTex produced no visible objects")
    print("Computer Modern text and MathTex smoke check: PASS")
    files = []
    for folder in ("shared", "pipeline", "tests", "videos"):
        for path in (ROOT / folder).rglob("*.py"):
            if not any(p in {"audio", "renders", "previews", ".cache", "__pycache__", "generated"} for p in path.relative_to(ROOT).parts):
                compile(path.read_bytes(), str(path), "exec")
                files.append(path)
    print(f"Python source compilation: {len(files)} files PASS")


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    validate_environment()
