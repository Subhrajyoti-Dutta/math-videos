from copy import deepcopy
import pytest
from pipeline.project import project_dir, read_yaml
from pipeline.validate_storyboard import validate_choreography


def test_revised_choreography():
    board = read_yaml(project_dir("001") / "storyboard.yaml")
    validate_choreography(board)
    for mutation, error in (
        (lambda b: b["scenes"][1]["choreography"].update(entry_anchor="wrong"), "discontinuous entry"),
        (lambda b: b["scenes"][0]["choreography"]["shots"].pop(), "coverage"),
        (lambda b: b["scenes"][0]["choreography"]["shots"][0].update(start=999), "shot start"),
    ):
        changed = deepcopy(board)
        mutation(changed)
        with pytest.raises(ValueError, match=error):
            validate_choreography(changed)

def test_seamless_transitions():
    import json
    from pipeline.validate_storyboard import validate_transitions
    root = project_dir("001")
    board = read_yaml(root / "storyboard.yaml")
    plan = json.loads((root / "transitions.json").read_text())
    validate_transitions(board, plan)
    for mutation, error in (
        (lambda p: p["transitions"].pop(), "Transition count"),
        (lambda p: p["transitions"][0].update(to_scene="s03"), "nonadjacent"),
        (lambda p: p["transitions"][0].update(anchor="wrong"), "anchor mismatch"),
        (lambda p: p["transitions"][0].update(start=0), "outside outgoing pause"),
        (lambda p: p["transitions"][0]["object"].update(center=[0, 0]), "outside safe area"),
    ):
        changed = deepcopy(plan)
        mutation(changed)
        with pytest.raises(ValueError, match=error):
            validate_transitions(board, changed)
