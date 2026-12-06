from mpmath import mp

def zeta_zero(index: int, *, digits: int = 30):
    """Numerical critical-line zero from mpmath; not a proof of RH."""
    if index < 1:
        raise ValueError("Index must be positive")
    with mp.workdps(digits):
        return mp.zetazero(index)
