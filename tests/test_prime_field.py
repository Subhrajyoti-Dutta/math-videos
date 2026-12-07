import numpy as np
from shared.components.prime_field import square_paths


def test_disjoint_prime_cells_have_exact_centers():
    coords=np.array([[1,0],[-2,3],[5,-1]])
    center=np.array([0.,-.25,0.])
    points=square_paths(coords,center,.1).reshape(-1,16,3)
    np.testing.assert_allclose((points.max(axis=1)+points.min(axis=1))/2,
        np.column_stack((coords*.1,np.zeros(len(coords))))+center,atol=1e-12)
    np.testing.assert_allclose(points[:,0],points[:,-1],atol=1e-12)
    np.testing.assert_allclose(points.max(axis=1)[:,:2]-points.min(axis=1)[:,:2],.072)
    assert not np.allclose(points[0,-1],points[1,0])



def test_full_101_square_with_actual_heading_and_legend(monkeypatch):
    from pipeline.project import project_dir
    from shared.components.prime_field import ulam_display,prime_field
    from shared.mathematics.number_theory import ulam_coordinates,primes_up_to
    from shared.core.layout_audit import check_regions,bounds
    from shared.core.theme import load_theme
    import pytest
    monkeypatch.setenv("MATH_VIDEO_THEME",str(project_dir("001")/"theme.yaml"))
    xy=np.asarray(ulam_coordinates(101**2))
    mask=np.isin(np.arange(1,len(xy)+1),primes_up_to(len(xy)))
    center=np.array([0.,-.25,0.])
    field,heading,legend,spacing=ulam_display(xy,mask,center)
    boxes=check_regions({"heading":heading,"field":field,"legend":legend},gap=.018)
    assert boxes["legend"][1]-boxes["field"][3]>=.018
    assert spacing*101<=5.2+1e-8
    # The old field is rejected against the deliberately stronger spacing
    # requirement with the same actual text shapes.
    old=prime_field(xy,mask,center,5.8/101,load_theme()["prime_arithmetic"])
    with pytest.raises(ValueError,match="collision"):
        check_regions({"heading":heading,"field":old,"legend":legend},gap=.018)
    # All prime cells still exist and retain their correct scaled positions.
    points=field.get_points().reshape(-1,16,3)
    assert len(points)==int(mask.sum())
    np.testing.assert_allclose((points.max(axis=1)+points.min(axis=1))/2,
        np.column_stack((xy[mask]*spacing,np.zeros(mask.sum())))+center,atol=1e-10)
