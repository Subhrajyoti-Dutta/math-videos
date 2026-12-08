from pipeline.project import project_dir
from pipeline.validate import validate

def test_catalogue():
    assert project_dir("001").name == "001_riemann_hypothesis"
    assert validate("001") == 1



def test_archived_inputs_and_shared_research():
    from pipeline.project import project_input,legacy_dir,LEGACY_INPUTS,RESEARCH_INPUTS
    from pipeline.validate_all import active_stages
    from pipeline.project import read_yaml
    root=project_dir("001")
    assert legacy_dir(root)==root/"editions/legacy"
    for name in LEGACY_INPUTS:
        assert project_input(root,name)==root/"editions/legacy"/name
        assert project_input(root,name).is_file()
        assert not (root/name).exists()
    for name in RESEARCH_INPUTS:
        assert project_input(root,name)==root/"research"/name
        assert project_input(root,name).is_file()
        assert not (root/name).exists()
    assert active_stages(root,read_yaml(root/"video.yaml"))=={
        "environment","project","tests","documentary","math"}


def test_flat_template_and_missing_archived_input(tmp_path):
    from pipeline.project import project_input
    old=tmp_path/"script.md"
    old.write_text("old")
    assert project_input(tmp_path,"script.md")==old
    (tmp_path/"editions/legacy").mkdir(parents=True)
    # Once the archive exists, never silently fall back to a stale root copy.
    assert project_input(tmp_path,"script.md")==tmp_path/"editions/legacy/script.md"
    assert not project_input(tmp_path,"script.md").exists()
