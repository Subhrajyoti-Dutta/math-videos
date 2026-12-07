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
