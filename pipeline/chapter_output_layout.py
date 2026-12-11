"""Readable chapter deliverables, with technical material grouped by purpose."""
from pathlib import Path
import re

SCENE_NAMES={
    "opening":"Opening",
    "d02":"Prime_Factorization",
    "d03":"Infinitely_Many_Primes",
    "d04":"Counting_Primes",
    "d05":"Prime_Counting_Error",
    "d06":"Infinite_Series",
    "d07":"Basel_and_Zeta",
    "d08":"Convergence",
    "euler":"Euler_Product",
    "d11":"Complex_Numbers",
    "d12":"Rotating_Arrows",
    "d13":"Complex_Functions",
    "d14":"Analytic_Continuation",
    "d15":"Critical_Line",
    "d16":"Weighted_Prime_Count",
    "d17":"Logarithmic_Derivative",
    "d18":"Explicit_Formula",
    "d18a":"Perron_Counting_Switch",
    "d18b":"Perron_Integral",
    "d18c":"Residue_Theorem",
    "d18d":"Contour_and_Zero_Residues",
    "d18e":"Pole_and_Origin_Residues",
    "d18f":"Explicit_Formula_Assembly",
    "d19":"Zero_Waves",
    "d20":"Reconstruction",
    "d21":"Why_One_Half_Matters",
}


def scene_name(scene_id,scene_class=None):
    if not re.fullmatch(r"[a-z][a-z0-9_]*",scene_id):
        raise ValueError(f"Invalid scene ID: {scene_id}")
    name=SCENE_NAMES.get(scene_id)
    if name is None:
        if not scene_class or not re.fullmatch(r"[A-Za-z][A-Za-z0-9]*",scene_class):
            raise ValueError(f"Missing descriptive scene name: {scene_id}")
        name=re.sub(r"(?<=[a-z0-9])(?=[A-Z])","_",scene_class)
    return name if scene_id=="opening" else f"{scene_id.upper()}_{name}"


def production_files(version):
    return version/"Production_Files"


def scene_folder(version,scene_id,scene_class=None):
    return production_files(version)/"Scenes"/scene_name(scene_id,scene_class)


def audio_folder(version):
    return production_files(version)/"Audio"


def timed_narration(version,scene_id,scene_class=None):
    return audio_folder(version)/f"{scene_name(scene_id,scene_class)}_Timed_Narration.wav"


def report_folder(version):
    return production_files(version)/"Reports"


def boundary_folder(version,a,b):
    return production_files(version)/"Quality_Checks"/f"{a.upper()}_to_{b.upper()}"


def chapter_report(version):
    """Existing completed runs remain readable before and after migration."""
    new=report_folder(version)/"Chapter_Report.json"
    old=version/"report.json"
    if new.exists() and old.exists():
        raise ValueError(f"Ambiguous completion report in {version}")
    return new if new.exists() else old


def create_folders(version):
    for folder in (audio_folder(version),report_folder(version),
                   production_files(version)/"Scenes",production_files(version)/"Quality_Checks"):
        folder.mkdir(parents=True,exist_ok=True)
