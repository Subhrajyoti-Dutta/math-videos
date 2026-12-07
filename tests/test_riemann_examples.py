"""Regression checks for numerical examples in the RH narration; not a proof of RH."""
import math
import mpmath as mp
import pytest
from shared.mathematics.number_theory import prime_count
from shared.mathematics.complex_analysis import zeta_zero


def test_prime_distribution_example():
    x = 1_000_000
    assert prime_count(x) == 78498
    li = float(mp.li(x))
    assert li == pytest.approx(78627.54915946218)
    assert abs(prime_count(x) - li) == pytest.approx(129.54915946218)
    assert math.sqrt(x)*math.log(x)/(8*math.pi) == pytest.approx(549.70169915957)


def test_complex_and_divisor_examples():
    s = 2 + 1j * math.pi/(2*math.log(2))
    assert 2 ** (-s) == pytest.approx(-0.25j)
    h = sum(1/k for k in range(1,13))
    assert sum(k for k in range(1,13) if 12 % k == 0) == 28
    assert h + math.exp(h)*math.log(h) == pytest.approx(28.321837259645406)


def test_first_zeta_ordinates():
    with mp.workdps(30):
        for i, ordinate in enumerate((14.134725, 21.022040, 25.010858), 1):
            rho = zeta_zero(i)
            assert float(rho.real) == pytest.approx(.5)
            assert float(rho.imag) == pytest.approx(ordinate, abs=1e-6)
            assert abs(mp.zeta(rho)) < mp.mpf("1e-24")
