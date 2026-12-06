from pipeline.project import project_dir
from pipeline.validate import validate

def test_catalogue():
    assert project_dir("001").name == "001_riemann_hypothesis"
    assert validate("001") == 1
