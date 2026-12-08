from pipeline.project import project_dir
from pipeline.validate_documentary import validate

def test_documentary_editorial_package():
    summary = validate(project_dir("001"))
    assert summary["words"] > 5000
    assert summary["beats"] == 25
    assert summary["shot_cues"] >= 120
    # Chapter 4 now spends its explanation budget on animated speech, not
    # a minimum quota of silence. validate() already checks the exact sum.
    assert summary["observation_seconds"] > 0
