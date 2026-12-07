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


def prime_factors(n: int) -> list[int]:
    """Prime factors with multiplicities; 1 has the empty factorization."""
    if type(n) is not int or n < 1:
        raise ValueError("Expected a positive integer")
    factors = []
    p = 2
    while p*p <= n:
        while n % p == 0:
            factors.append(p)
            n //= p
        p += 1
    if n > 1:
        factors.append(n)
    return factors


def prime_power_events(limit):
    """Sorted (p^k, p, k) events. Each weight is log(p), not log(p^k)."""
    if type(limit) is not int or limit < 1:
        raise ValueError("Expected positive integer limit")
    events = []
    for p in primes_up_to(limit):
        q, k = p, 1
        while q <= limit:
            events.append((q, p, k))
            q *= p
            k += 1
    return sorted(events)


def ulam_coordinates(count):
    """Integer 1 at origin, 2 to its right, then counterclockwise square spiral."""
    if type(count) is not int or count < 1:
        raise ValueError("Expected positive integer count")
    result = [(0, 0)]
    x = y = 0
    length = 1
    while len(result) < count:
        for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            for _ in range(length):
                if len(result) == count:
                    return result
                x, y = x+dx, y+dy
                result.append((x, y))
            if dy:
                length += 1
    return result
