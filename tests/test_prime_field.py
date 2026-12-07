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
