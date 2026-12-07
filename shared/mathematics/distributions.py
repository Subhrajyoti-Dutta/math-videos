"""Numerical plot data independent of Manim. NIST DLMF 25.16; source B6."""
import math
import numpy as np
from mpmath import mp
from shared.mathematics.number_theory import primes_up_to, prime_power_events


def prime_counts(x, primes):
    x = np.asarray(x, dtype=float)
    if not np.isfinite(x).all():
        raise ValueError("Non-finite prime-count input")
    return np.searchsorted(primes, x, side="right")


def chebyshev_values(x, events, *, midpoint=False):
    """ψ right-continuous or ψ₀ midpoint. Exact jump locations, float log weights."""
    x = np.asarray(x, dtype=float)
    if not np.isfinite(x).all() or np.any(x < 0):
        raise ValueError("Invalid Chebyshev input")
    q = np.asarray([e[0] for e in events], dtype=np.int64)
    weights = np.log(np.asarray([e[1] for e in events], dtype=float))
    cumulative = np.concatenate(([0.], np.cumsum(weights)))
    left = np.searchsorted(q, x, side="left")
    right = np.searchsorted(q, x, side="right")
    return (cumulative[left]+cumulative[right])/2 if midpoint else cumulative[right]


def step_vertices(events, *, start, end):
    """Exact vertical jump geometry, including left and right limits.
    
    Events are (location, weight); use gold markers separately for midpoint values.
    """
    if not math.isfinite(start) or not math.isfinite(end) or start >= end:
        raise ValueError("Invalid step interval")
    events = list(events)
    if any(not math.isfinite(q) or not math.isfinite(w) or w <= 0 for q,w in events):
        raise ValueError("Invalid step event")
    if any(a[0] >= b[0] for a,b in zip(events, events[1:])):
        raise ValueError("Step events must be strictly increasing")
    total = math.fsum(w for q,w in events if q < start)
    points = [(start, total)]
    for q,w in events:
        if start <= q <= end:
            points.extend(((q, total), (q, total+w)))
            total += w
    points.append((end, total))
    return np.asarray(points, dtype=float)


def logarithmic_integral(x, *, from_two=False, digits=30):
    """Conventional li(x)=Ei(log x), or integral starting at 2; x>1."""
    values = np.asarray(x, dtype=float)
    if not np.isfinite(values).all() or np.any(values <= 1):
        raise ValueError("Logarithmic integral requires x>1 for these plots")
    with mp.workdps(digits):
        offset = mp.li(2) if from_two else mp.mpf(0)
        return np.asarray([float(mp.li(float(v))-offset) for v in values.flat]).reshape(values.shape)


def schoenfeld_bound(x):
    """RH-dependent explicit π-li bound, x>=2657; B7/B13."""
    x = np.asarray(x, dtype=float)
    if not np.isfinite(x).all() or np.any(x < 2657):
        raise ValueError("Schoenfeld bound is used only for x>=2657")
    return np.sqrt(x)*np.log(x)/(8*np.pi)
