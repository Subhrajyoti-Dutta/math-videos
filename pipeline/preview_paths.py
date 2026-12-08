"""Stable, human-readable preview categories with legacy-path compatibility."""
from pathlib import Path
import re


def choose_path(old,new):
    old,new=Path(old),Path(new)
    if old.exists() and new.exists():
        raise ValueError(f"Both preview locations exist; reconcile without overwriting: {old} and {new}")
    return old if old.exists() else new


def chapter_previews(root,chapter):
    return choose_path(root/"previews"/f"documentary_ch{chapter:02d}",
                       root/"previews"/f"Chapter_{chapter:02d}")


def prototype_previews(root,edition):
    if edition not in ("compact","documentary"):
        raise ValueError("Unknown prototype edition")
    old=root/"previews"/f"{edition}_prototypes"
    intermediate=root/"previews"/"Archive"/f"{edition.title()}_Prototypes"
    new=root/"archive"/"Experimental_Previews"/f"{edition.title()}_Prototypes"
    return choose_path(choose_path(old,intermediate),new)


def scene_previews(root,scene_id):
    if scene_id=="s00" or re.fullmatch(r"qa\d+",scene_id):
        return choose_path(root/"previews"/scene_id,
                           root/"qa"/"generated"/"Scene_Previews"/scene_id)
    return root/"previews"/scene_id



def scene_renders(root,scene_id):
    if scene_id=="s00" or re.fullmatch(r"qa\d+",scene_id):
        return choose_path(root/"renders"/scene_id,
                           root/"qa"/"generated"/"Scene_Renders"/scene_id)
    return root/"renders"/scene_id
