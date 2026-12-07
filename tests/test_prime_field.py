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
    # Verify the explicit diagram band independently of font metrics.
    assert boxes["field"][1]>=.20-1e-8 and boxes["field"][3]<=.86+1e-8
    # All prime cells still exist and retain their correct scaled positions.
    points=field.get_points().reshape(-1,16,3)
    assert len(points)==int(mask.sum())
    np.testing.assert_allclose((points.max(axis=1)+points.min(axis=1))/2,
        np.column_stack((xy[mask]*spacing,np.zeros(mask.sum())))+center,atol=1e-10)



def test_extracted_cells_are_not_duplicated():
    from shared.components.prime_field import split_prime_field,neutral_cell,square_paths
    from shared.mathematics.number_theory import ulam_coordinates,primes_up_to
    import pytest
    xy=np.asarray(ulam_coordinates(101**2))
    mask=np.isin(np.arange(1,len(xy)+1),primes_up_to(len(xy)))
    center=np.array([0.,-.25,0.])
    spacing=.05
    rest,cells=split_prime_field(xy,mask,center,spacing,"#F4C66A",(2,3,5))
    remaining=mask.copy()
    remaining[[1,2,4]]=False
    np.testing.assert_allclose(rest.get_points(),square_paths(xy[remaining],center,spacing))
    for n,cell in cells.items():
        np.testing.assert_allclose(cell.get_points(),square_paths(xy[n-1:n],center,spacing))
        assert cell.get_stroke_width()==0
    assert not mask[59]
    neutral=neutral_cell(xy,60,center,spacing,"#9CA9B8")
    np.testing.assert_allclose(neutral.get_points(),square_paths(xy[59:60],center,spacing))
    with pytest.raises(ValueError,match="actual primes"):
        split_prime_field(xy,mask,center,spacing,"#F4C66A",(60,))
