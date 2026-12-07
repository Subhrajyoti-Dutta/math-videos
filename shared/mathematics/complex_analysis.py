from mpmath import mp

def zeta_zero(index: int, *, digits: int = 30):
    """Numerical critical-line zero from mpmath; not a proof of RH."""
    if index < 1:
        raise ValueError("Index must be positive")
    with mp.workdps(digits):
        return mp.zetazero(index)


import numpy as np


def _finite_complex(s):
    s = complex(s)
    if not np.isfinite(s.real) or not np.isfinite(s.imag):
        raise ValueError("Non-finite complex input")
    return s


def dirichlet_terms(s, n):
    """n finite terms in the absolutely convergent half-plane only."""
    s = _finite_complex(s)
    if s.real <= 1 or type(n) is not int or n < 1:
        raise ValueError("Need Re(s)>1 and a positive term count")
    return np.exp(-s*np.log(np.arange(1, n+1, dtype=float)))


def partial_sum_path(s, n):
    return np.concatenate(([0j], np.cumsum(dirichlet_terms(s, n))))


def euler_partial_product(s, primes):
    from shared.mathematics.number_theory import primes_up_to
    s = _finite_complex(s)
    if s.real <= 1:
        raise ValueError("Euler product requires Re(s)>1")
    primes = list(primes)
    if any(type(p) is not int or p < 2 for p in primes) or len(set(primes)) != len(primes):
        raise ValueError("Expected distinct primes")
    if primes and not set(primes) <= set(primes_up_to(max(primes))):
        raise ValueError("Nonprime factor")
    return np.prod(1/(1-np.exp(-s*np.log(np.asarray(primes, dtype=float)))))


def continued_zeta(s, *, digits=30, pole_radius=0.0):
    """Evaluate the meromorphic continuation; never evaluate at or near an excluded pole."""
    s = _finite_complex(s)
    if pole_radius < 0 or abs(s-1) <= pole_radius:
        raise ValueError("Excluded zeta pole or pole neighborhood")
    with mp.workdps(digits):
        return complex(mp.zeta(mp.mpc(s.real, s.imag)))


def zeta_path(points, *, digits=30, pole_radius=.05):
    """Ordered input/output samples. Reject paths crossing the excluded pole disk."""
    points = np.asarray(points, dtype=np.complex128)
    if points.ndim != 1 or len(points) < 2 or not np.isfinite(points).all() or pole_radius <= 0:
        raise ValueError("Invalid zeta path")
    for a,b in zip(points[:-1], points[1:]):
        delta = b-a
        u = np.clip(((1-a)*delta.conjugate()).real/abs(delta)**2, 0, 1) if delta else 0
        if abs(a+u*delta-1) <= pole_radius:
            raise ValueError("Path crosses excluded zeta pole neighborhood")
    return np.asarray([continued_zeta(s, digits=digits, pole_radius=pole_radius) for s in points])
