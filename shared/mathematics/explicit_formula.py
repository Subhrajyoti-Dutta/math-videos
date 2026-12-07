"""Riemann-von Mangoldt explicit formula, finite conjugate-pair truncations.

Sources: Tao (2021), NIST DLMF 25.10; project B6/B3.
Finite numerical zeros are not a proof of RH. No fabricated zero points.
"""
import numpy as np
from mpmath import mp
from shared.mathematics.complex_analysis import zeta_zero


def zero_table(count, *, digits=35):
    """Decimal-string coordinates, checked by zeta residual at higher precision."""
    if type(count) is not int or count < 1 or type(digits) is not int or digits < 25:
        raise ValueError("Positive zero count and at least 25 decimal digits required")
    result = []
    with mp.workdps(digits+10):
        for i in range(1, count+1):
            rho = zeta_zero(i, digits=digits)
            beta = mp.nstr(rho.real, digits)
            gamma = mp.nstr(rho.imag, digits)
            residual = abs(mp.zeta(mp.mpc(beta, gamma)))
            if residual >= mp.power(10, -(digits-8)):
                raise ValueError(f"Zero {i} failed residual check")
            result.append((beta, gamma))
    return result


def _domain(x):
    x = np.asarray(x, dtype=float)
    if not np.isfinite(x).all() or np.any(x <= 1):
        raise ValueError("Explicit formula requires finite x>1")
    return x


def baseline(x):
    x = _domain(x)
    return x-np.log(2*np.pi)-.5*np.log1p(-x**(-2))


def pair_correction(x, rho):
    x = _domain(x)
    rho = complex(rho)
    if not np.isfinite(rho) or not 0 < rho.real < 1 or rho.imag <= 0:
        raise ValueError("Expected positive-ordinate nontrivial zero coordinate")
    return -2*np.real(np.exp(rho*np.log(x))/rho)


def reconstruct(x, zeros, counts):
    """Rows for each finite truncation, using the same baseline and x samples."""
    x = _domain(x)
    zeros, counts = list(zeros), list(counts)
    if x.ndim != 1 or not counts or any(type(k) is not int or k < 0 or k > len(zeros) for k in counts):
        raise ValueError("Invalid truncation counts or sample grid")
    if any(complex(a).imag >= complex(b).imag for a,b in zip(zeros,zeros[1:])):
        raise ValueError("Zero coordinates must have strictly increasing positive ordinates")
    waves = np.asarray([pair_correction(x, rho) for rho in zeros], dtype=float).reshape(len(zeros), len(x))
    cumulative = np.vstack((np.zeros(len(x)), np.cumsum(waves, axis=0)))
    return waves, baseline(x)[None,:]+cumulative[counts]


def normalized_gaps(zeros):
    """Leading-density unfolding: integrate log(t/(2π))/(2π) between ordinates."""
    t = np.imag(np.asarray(zeros, dtype=complex))
    if t.ndim != 1 or len(t)<2 or not np.isfinite(t).all() or np.any(t <= 2*np.pi) or np.any(np.diff(t)<=0):
        raise ValueError("Invalid positive zero ordinates for unfolding")
    smooth = t/(2*np.pi)*(np.log(t/(2*np.pi))-1)
    return np.diff(smooth)


def gue_example(size=64, seed=1729):
    """Seeded illustrative Hermitian GUE sample, central half spacings / sample mean.
    
    This is not a prediction or fit to the actual zeta-zero data.
    """
    if type(size) is not int or size < 8:
        raise ValueError("Matrix size must be at least 8")
    rng = np.random.default_rng(seed)
    a = rng.normal(size=(size,size))+1j*rng.normal(size=(size,size))
    eig = np.linalg.eigvalsh((a+a.conj().T)/2)
    gaps = np.diff(eig[size//4:3*size//4])
    return gaps/gaps.mean()
