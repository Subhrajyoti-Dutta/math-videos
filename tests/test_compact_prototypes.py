import json
import numpy as np
from pipeline.project import project_dir,read_yaml
from shared.core.timing import frame_at


def test_opening_prototype_manifest():
    root=project_dir("001")
    folder=root/"archive/Compact_Edition"
    plan=json.loads((folder/"pacing_plan.json").read_text())
    cues=json.loads((folder/"word_cues.json").read_text())
    spec=read_yaml(folder/"prototypes.yaml")
    assert spec["sequence"]==[f"s{i:02d}" for i in range(1,14)]
    for s in spec["sequence"]:
        assert (root/spec["scenes"][s]["file"]).is_file()
    assert plan["segments"][0]["exit_anchor"]==plan["segments"][1]["entry_anchor"]=="prime_row_1_30"
    assert [len(g.get("visual_hold",{}).get("phases",[])) for g in plan["segments"][0]["groups"]]==[3,2,0]
    assert len([c for c in cues["cues"] if c["scene_id"]=="s01"])+len(plan["segments"][0]["groups"])==7
    assert len([c for c in cues["cues"] if c["scene_id"]=="s02"])+len(plan["segments"][1]["groups"])==4


def test_factor_tree_math_and_actual_layout(monkeypatch):
    from collections import Counter
    from shared.components.factor_tree import TREES,LEAF_ORDER,factor_layout,tree_group,aligned_regions
    from shared.core.layout_audit import check_regions
    root=project_dir("001")
    monkeypatch.setenv("MATH_VIDEO_THEME",str(root/"theme.yaml"))
    for values,order in zip(TREES,LEAF_ORDER):
        a,b,*leaves=values
        assert a*b==60 and leaves[0]*leaves[1]==a and leaves[2]*leaves[3]==b
        assert Counter(leaves)==Counter({2:2,3:1,5:1})
        assert tuple(leaves[i] for i in order)==(2,2,3,5)
    layout=factor_layout()
    left,right=layout["trees"]
    check_regions(dict(title=layout["title"],left=tree_group(left),right=tree_group(right),question=layout["question"]))
    check_regions(aligned_regions(layout))
    plan=json.loads((root/"archive/Compact_Edition/pacing_plan.json").read_text())
    assert plan["segments"][1]["exit_anchor"]==plan["segments"][2]["entry_anchor"]=="prime_tiles_factor_60"
    assert plan["segments"][2]["exit_anchor"]==plan["segments"][3]["entry_anchor"]=="factor_leaf_row"
    assert [p["seconds"] for p in plan["segments"][2]["groups"][0]["visual_hold"]["phases"]]==[2,1,1]
