#!/usr/bin/env python3
"""reviewer_853.py — chequeo independiente del solver #853 (pure-Python stdlib,
sin numpy, criba odd-only distinta de la segmentada del solver).
Reproduce r(10^3)=36, r(10^4)=66, r(10^5)=102 sobre el solape pequeño."""
import sys

def r_table(N, xs):
    sieve = bytearray([1]) * (N + 1)
    sieve[0] = sieve[1] = 0
    i = 2
    while i * i <= N:
        if sieve[i]:
            sieve[i*i::i] = bytearray(len(sieve[i*i::i]))
        i += 1
    primes = [i for i in range(2, N + 1) if sieve[i]]
    gaps = [primes[k+1] - primes[k] for k in range(len(primes) - 1)]
    out = {}
    for x in xs:
        seen = set(g for g in gaps[:x] if g % 2 == 0)
        out[x] = next(k for k in range(2, 99998, 2) if k not in seen)
    return out

if __name__ == '__main__':
    res = r_table(1_400_000, (1000, 10000, 100000))
    expected = {1000: 36, 10000: 66, 100000: 102}
    ok = all(res[k] == expected[k] for k in expected)
    print(res)
    print('CROSS_CHECK', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)
