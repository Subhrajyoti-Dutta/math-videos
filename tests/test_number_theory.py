from shared.mathematics.number_theory import primes_up_to, prime_count

def test_prime_boundaries():
    assert primes_up_to(-1) == []
    assert primes_up_to(1) == []
    assert primes_up_to(2) == [2]
    assert primes_up_to(10) == [2, 3, 5, 7]

def test_prime_counts():
    assert prime_count(100) == 25
    assert prime_count(1000) == 168
