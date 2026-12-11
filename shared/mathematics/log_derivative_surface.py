"""Numerical modulus of the meromorphically continued logarithmic derivative."""
from functools import lru_cache
import numpy as np
from mpmath import mp

HEIGHT_CAP=12.
SIGMA_RANGE=(-7.,2.)
T_RANGE=(-24.,24.)


def pole_locations(rho):
    rho=complex(rho)
    if not (SIGMA_RANGE[0]<rho.real<SIGMA_RANGE[1] and 0<rho.imag<T_RANGE[1]):
        raise ValueError("Expected first positive zeta zero inside the viewport")
    from shared.mathematics.complex_analysis import zeta_zero
    rho2=complex(zeta_zero(2))
    return (-6+0j,-4+0j,-2+0j,1+0j,rho,rho.conjugate(),rho2,rho2.conjugate())


def log_derivative_modulus(s):
    """Actual zeta and its derivative, not a sum of synthetic peak functions."""
    s=complex(s)
    with mp.workdps(24):
        z=mp.mpc(s.real,s.imag)
        return float(abs(mp.zeta(z,derivative=1)/mp.zeta(z)))


@lru_cache(maxsize=2)
def sample_surface(rho):
    """Adaptive rectangular grid; singular nodes are display caps, not values.

    Evaluate only the upper half and reflect using conjugation symmetry.
    The exact pole coordinates are masked before evaluation. No interpolation
    is used to invent peaks at the origin or negative odd integers.
    """
    poles=pole_locations(rho)
    xs=np.unique(np.r_[np.linspace(*SIGMA_RANGE,37),0.,
                       [p.real+d for p in poles for d in (-.24,-.09,0.,.09,.24)]])
    positive=np.unique(np.r_[np.linspace(0,T_RANGE[1],35),.09,.24,
                             [p.imag+d for p in poles if p.imag>0 for d in (-.36,-.16,-.06,0.,.06,.16,.36)]])
    ts=np.r_[-positive[:0:-1],positive]
    raw=np.empty((len(positive),len(xs)))
    for j,t in enumerate(positive):
        for i,sigma in enumerate(xs):
            s=complex(sigma,t)
            raw[j,i]=np.inf if any(abs(s-p)<1e-12 for p in poles) else log_derivative_modulus(s)
    heights=np.minimum(np.vstack((raw[:0:-1],raw)),HEIGHT_CAP)
    for arr in (xs,ts,heights):
        arr.setflags(write=False)
    return xs,ts,heights
