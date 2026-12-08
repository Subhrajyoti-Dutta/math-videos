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
    assert legacy_dir(root)==root/"archive/Legacy_Edition"
    for name in LEGACY_INPUTS:
        assert project_input(root,name)==root/"archive/Legacy_Edition"/name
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
    (tmp_path/"archive/Legacy_Edition").mkdir(parents=True)
    # Once the archive exists, never silently fall back to a stale root copy.
    assert project_input(tmp_path,"script.md")==tmp_path/"archive/Legacy_Edition/script.md"
    assert not project_input(tmp_path,"script.md").exists()



def test_single_archive_and_old_layout_compatibility(tmp_path):
    import pytest
    from pipeline.project import edition_dir
    root=project_dir("001")
    assert edition_dir(root,"documentary")==root/"documentary"
    assert edition_dir(root,"compact")==root/"archive/Compact_Edition"
    assert not (root/"editions").exists()
    previous=tmp_path/"editions/documentary"
    previous.mkdir(parents=True)
    assert edition_dir(tmp_path,"documentary")==previous
    (tmp_path/"documentary").mkdir()
    with pytest.raises(ValueError,match="Duplicate"):
        edition_dir(tmp_path,"documentary")
