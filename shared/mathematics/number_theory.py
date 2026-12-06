from math import isqrt

def primes_up_to(n: int) -> list[int]:
    """Inclusive Sieve of Eratosthenes."""
    if n < 2:
        return []
    flags = bytearray(b"\x01") * (n + 1)
    flags[0:2] = b"\x00\x00"
    for p in range(2, isqrt(n) + 1):
        if flags[p]:
            flags[p*p:n+1:p] = b"\x00" * (((n-p*p)//p)+1)
    return [i for i, flag in enumerate(flags) if flag]

def prime_count(n: int) -> int:
    return len(primes_up_to(n))
