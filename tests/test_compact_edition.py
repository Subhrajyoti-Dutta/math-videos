from pipeline.project import project_dir
from pipeline.validate_compact_edition import validate_compact


def test_compact_edition_coverage():
    result=validate_compact(project_dir("001"))
    assert result["scenes"]==41
    assert result["legacy_paragraphs"]==206
    assert result["words"]<3500
    assert result["visual_holds"]>=25
