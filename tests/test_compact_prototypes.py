import json
import numpy as np
from pipeline.project import project_dir,read_yaml
from shared.core.timing import frame_at


def test_opening_prototype_manifest():
    root=project_dir("001")
    folder=root/"editions/compact"
    plan=json.loads((folder/"pacing_plan.json").read_text())
    cues=json.loads((folder/"word_cues.json").read_text())
    spec=read_yaml(folder/"prototypes.yaml")
    assert spec["sequence"]==["s01","s02"]
    for s in spec["sequence"]:
        assert (root/spec["scenes"][s]["file"]).is_file()
    assert plan["segments"][0]["exit_anchor"]==plan["segments"][1]["entry_anchor"]=="prime_row_1_30"
    assert [len(g.get("visual_hold",{}).get("phases",[])) for g in plan["segments"][0]["groups"]]==[3,2,0]
    assert len([c for c in cues["cues"] if c["scene_id"]=="s01"])+len(plan["segments"][0]["groups"])==7
    assert len([c for c in cues["cues"] if c["scene_id"]=="s02"])+len(plan["segments"][1]["groups"])==4
