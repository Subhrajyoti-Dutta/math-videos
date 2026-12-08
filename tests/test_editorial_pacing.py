from copy import deepcopy
import json
import pytest
from pipeline.project import project_dir, project_input
from pipeline.validate_pacing_plan import validate_plan


def test_revised_script_and_editorial_coverage():
    root=project_dir("001")
    plan=json.loads((project_input(root,"pacing_plan.json")).read_text())
    summary=validate_plan(root,plan)
    assert summary["segments"]==206
    assert summary["groups"]>206
    assert summary["visual_holds"]>=30
    assert summary["extended_holds"]>=1
    bad=deepcopy(plan)
    bad["segments"][0]["groups"][0]["text"]="Invented narration."
    with pytest.raises(ValueError,match="spoken text mismatch"):
        validate_plan(root,bad)
    with pytest.raises(ValueError,match="missing, duplicate or reordered"):
        validate_plan(root,dict(plan,segments=plan["segments"][1:]))
