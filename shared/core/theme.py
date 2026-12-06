from pathlib import Path
from functools import lru_cache

import yaml

ROOT = Path(__file__).resolve().parents[2]

@lru_cache(maxsize=1)
def load_theme():
    return yaml.safe_load((ROOT / "config/theme.yaml").read_text(encoding="utf-8"))
