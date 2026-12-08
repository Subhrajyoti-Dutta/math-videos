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



def critical_line_samples(zeros, *, step=.025, stop=27.0, digits=25):
    """Sample the actual continued zeta on Re(s)=1/2, including known zeros.

    Insert numerical zero ordinates as sample nodes; do not snap the output
    values to zero. The curve is a finite sampled image, not evidence that
    all zeros of the function occur on this line.
    """
    zeros=np.asarray(zeros,dtype=complex)
    if zeros.ndim!=1 or not len(zeros) or not np.isfinite(zeros).all():
        raise ValueError("Invalid zero table")
    if not np.allclose(zeros.real,.5,atol=1e-12,rtol=0) or not np.all(np.diff(zeros.imag)>0):
        raise ValueError("Expected ordered positive critical-line zeros")
    if not 0<step<=.1 or not 0<zeros.imag[0]<=zeros.imag[-1]<stop:
        raise ValueError("Invalid critical-line sampling range")
    ts=np.unique(np.r_[np.linspace(0,stop,int(np.ceil(stop/step))+1),zeros.imag])
    ws=np.asarray([continued_zeta(.5+1j*t,digits=digits) for t in ts])
    indices=np.searchsorted(ts,zeros.imag)
    if np.max(np.abs(ws[indices]))>1e-9:
        raise ValueError("Zero sample residual exceeds tolerance")
    return ts,ws,indices


def polyline_crossings(ts,ws,*,origin_radius=.045):
    """Detect transverse self-crossings of the sampled output polyline.

    Return (later traversal parameter, intersection) for visible non-origin
    crossings. Reject adjacent segments, parallel/tangent contacts and
    duplicate vertex hits. These are crossings of the rendered numerical
    polyline, not exact symbolic intersection claims.
    """
    ts=np.asarray(ts,float);ws=np.asarray(ws,complex)
    if ts.shape!=ws.shape or ts.ndim!=1 or len(ts)<2 or not np.all(np.diff(ts)>0):
        raise ValueError("Invalid sampled curve")
    a=ws[:-1];d=np.diff(ws);events=[]
    for j in range(2,len(d)):
        b=d[j];delta=a[j]-a[:j-1];v=d[:j-1]
        det=(v.conjugate()*b).imag
        valid=np.abs(det)>1e-8*np.abs(v)*abs(b)
        if not np.any(valid):
            continue
        ii=np.flatnonzero(valid)
        u=(delta[ii].conjugate()*b).imag/det[ii]
        k=(delta[ii].conjugate()*v[ii]).imag/det[ii]
        for i,kj in zip(ii[(u>=0)&(u<=1)&(k>=0)&(k<=1)],k[(u>=0)&(u<=1)&(k>=0)&(k<=1)]):
            z=a[j]+kj*b
            time=float(ts[j]+kj*(ts[j+1]-ts[j]))
            if abs(z)<=origin_radius:
                continue
            if events and abs(time-events[-1][0])<.055 and abs(z-events[-1][1])<.055:
                continue
            events.append((time,complex(z)))
    return sorted(events,key=lambda e:e[0])
