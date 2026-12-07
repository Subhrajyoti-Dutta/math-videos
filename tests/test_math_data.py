import math
import numpy as np
import pytest
from mpmath import mp
from shared.mathematics.number_theory import prime_power_events, prime_factors, ulam_coordinates
from shared.mathematics.distributions import chebyshev_values, step_vertices, logarithmic_integral, schoenfeld_bound
from shared.mathematics.complex_analysis import dirichlet_terms, partial_sum_path, continued_zeta, zeta_path, euler_partial_product
from shared.mathematics.explicit_formula import zero_table, pair_correction, baseline, reconstruct
from pipeline.math_data import generate_arrays, validate_arrays


def test_prime_power_midpoints():
    events=prime_power_events(12)
    assert (8,2,3) in events and (9,3,2) in events
    assert 6 not in [q for q,p,k in events]
    assert prime_factors(60)==[2,2,3,5]
    assert chebyshev_values([4],events)[0]==pytest.approx(math.log(12))
    assert chebyshev_values([4],events,midpoint=True)[0]==pytest.approx(math.log(6)+math.log(2)/2)
    v=step_vertices([(2,1),(3,1)],start=1,end=4)
    assert v.tolist()==[[1,0],[2,0],[2,1],[3,1],[3,2],[4,2]]
    assert ulam_coordinates(9)==[(0,0),(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]
    assert logarithmic_integral([2],from_two=True)[0]==pytest.approx(0)
    with pytest.raises(ValueError):
        schoenfeld_bound(100)


def test_complex_and_formula_domains():
    s=2+1j*math.pi/(2*math.log(2))
    assert dirichlet_terms(s,2)[1]==pytest.approx(-.25j)
    assert partial_sum_path(2,2000)[-1]==pytest.approx(float(mp.zeta(2)),abs=.00051)
    assert continued_zeta(-2)==pytest.approx(0j)
    assert euler_partial_product(2,[2,3])==pytest.approx(1.5)
    for bad in (1, .5+14j):
        with pytest.raises(ValueError):
            dirichlet_terms(bad,10)
    with pytest.raises(ValueError):
        continued_zeta(1)
    with pytest.raises(ValueError):
        zeta_path([.5,1.5])
    with pytest.raises(ValueError):
        baseline(1)
    z=complex(.5,14.134725141734695)
    assert pair_correction(8,z)==pytest.approx(-2*(8**z/z).real)
    w,r=reconstruct(np.array([2.,8.,12.]),[z],[0,1])
    assert np.allclose(r[1]-r[0],w[0])


def test_small_dataset_independent_checks():
    s=dict(kind="riemann_v1",prime_limit=100,prime_samples=30,spiral_side=9,
           zero_count=3,zero_digits=30,reconstruction_max=12,reconstruction_samples=101,
           truncations=[0,1,3],path_samples=11,path_digits=25)
    a=generate_arrays(s)
    validate_arrays(a,s)
    a["reconstruction"][1,0]+=1
    with pytest.raises(ValueError):
        validate_arrays(a,s)
