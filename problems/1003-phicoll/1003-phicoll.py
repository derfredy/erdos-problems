#!/usr/bin/env python3
"""
1003-phicoll.py — Erdős #1003: lista COMPLETA de n <= N con phi(n) = phi(n+1).

Dos fases numpy:
  1. criba de primos booleana (Eratóstenes vectorizado),
  2. totiente: phi[j] *= (1-1/p) para cada primo p y cada múltiplo j.
Luego colisiones phi(n)==phi(n+1).

Para N >= 10^9 usar variante C / segmentada (ver receta AUTO_QUEUE).

Uso:  python3 1003-phicoll.py <N>
"""
import sys, time
import numpy as np

def prime_sieve(N):
    """booleanos is_prime[0..N] (Eratóstenes vectorizado)."""
    is_p = np.ones(N + 1, dtype=bool)
    is_p[0:2] = False
    for i in range(2, int(N**0.5) + 1):
        if is_p[i]:
            is_p[i*i::i] = False
    return is_p

def phi_sieve(N):
    is_p = prime_sieve(N)
    phi = np.arange(N + 1, dtype=np.uint32)
    primes = np.nonzero(is_p)[0]
    for p in primes:
        p = int(p)
        phi[p::p] -= phi[p::p] // p      # phi[j] *= (1 - 1/p)
    return phi

def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 10**8
    t0 = time.time()
    phi = phi_sieve(N)
    t_sieve = time.time() - t0
    eq = phi[1:N] == phi[2:N + 1]
    sols = (np.nonzero(eq)[0] + 1).tolist()
    t_total = time.time() - t0
    print(f"N={N}  sieve={t_sieve:.1f}s  total={t_total:.1f}s")
    print(f"count={len(sols)}")
    print("solutions:", sols)
    known = [1, 5186, 5187, 525986, 7378371]
    missing = [k for k in known if k not in sols and k <= N - 1]
    print("WARNING: known missing: %s" % missing if missing else "OK: all known solutions present")

if __name__ == '__main__':
    main()