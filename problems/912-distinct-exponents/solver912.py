#!/usr/bin/env python3
"""Erdős #912 — data-play: a(n) = nº de EXPONENTES DISTINTOS en n!.

Frontera publicada: el b-file de A071626 llega a n=10000 (D. A. Corneth).
Este solver la extiende hasta N (carril profundo, Fredy 28-dic). Novelty
garantizada (lección #500): todo a(n) con n>10000 es dato nuevo más allá de
la frontera OEIS — no se IGUALA nada publicado, se EXTIPDE la tabla.

Método incremental (Legendre): E[p] = e_p(n!). Al pasar de (n-1)! a n! se suma
la factorización de n. freq[valor] = nº de primos con ese exponente; a(n)=len(freq).
O(N log log N) con criba de menor factor primo (array('i'), memory-safe).

Deep lane: checkpoint cada K pasos + resume + stop-file. 
Uso:
  solver912.py N [out.txt] [ckpt.json] [stop_file]
  solver912.py --verify K        # comprueba incremental vs Legendre directo n<=K
"""
import sys
import os
import json
import time
from array import array


def spf_sieve(N):
    """Menor factor primo de cada 0..N (array('i'), 0 = no cribado/primo)."""
    spf = array('i', [0]) * (N + 1)
    i = 2
    while i <= N:
        if spf[i] == 0:            # i es primo
            for j in range(i, N + 1, i):
                if spf[j] == 0:
                    spf[j] = i
        i += 1
    return spf


def legendre(n, p):
    """e_p(n!) por fórmula directa (referencia para --verify)."""
    s = 0
    pk = p
    while pk <= n:
        s += n // pk
        pk *= p
    return s


def verify(K):
    """Incremental vs Legendre directo para n=2..K. Devuelve True si coincide."""
    spf = spf_sieve(K)
    E, freq = {}, {}
    bad = 0
    for n in range(2, K + 1):
        m = n
        while m > 1:
            p = spf[m]
            c = 0
            while m % p == 0:
                m //= p
                c += 1
            old = E.get(p, 0)
            if old:
                freq[old] -= 1
                if freq[old] == 0:
                    del freq[old]
            E[p] = old + c
            freq[old + c] = freq.get(old + c, 0) + 1
        inc = len(freq)
        # directo
        d = set()
        for p in range(2, n + 1):
            if spf[p] == p:                    # p primo
                e = legendre(n, p)
                if e:
                    d.add(e)
        if inc != len(d):
            bad += 1
            print("MISMATCH n=%d: incremental=%d directo=%d" % (n, inc, len(d)))
    print("verify n=2..%d: %s" % (K, "OK (0 mismatch)" if bad == 0 else "%d MISMATCH" % bad))
    return bad == 0


def run(N, out, ckpt, stop):
    done_upto = 0
    if os.path.exists(ckpt):
        try:
            done_upto = int(json.load(open(ckpt)).get("done_upto", 0))
        except (ValueError, OSError):
            done_upto = 0
    t0 = time.time()
    sys.stderr.write("[912] sieve N=%d (resume=%d)...\n" % (N, done_upto))
    spf = spf_sieve(N)
    sys.stderr.write("[912] sieve listo en %.1fs\n" % (time.time() - t0))
    E, freq = {}, {}
    mode = "a" if done_upto > 0 else "w"
    K_CKPT = 100000

    def factor_update(n):
        m = n
        while m > 1:
            p = spf[m]
            c = 0
            while m % p == 0:
                m //= p
                c += 1
            old = E.get(p, 0)
            if old:
                freq[old] -= 1
                if freq[old] == 0:
                    del freq[old]
            E[p] = old + c
            freq[old + c] = freq.get(old + c, 0) + 1

    with open(out, mode) as f:
        if done_upto == 0:
            f.write("1 0\n")                   # a(1)=0 (1!=1, sin primos)
        # replay para reconstruir E/freq hasta done_upto (no reescribe)
        for n in range(2, done_upto + 1):
            factor_update(n)
        sys.stderr.write("[912] loop principal n=%d..%d\n" % (done_upto + 1, N))
        for n in range(max(2, done_upto + 1), N + 1):
            if os.path.exists(stop):
                json.dump({"done_upto": n - 1, "ts": time.time(),
                           "stopped": True}, open(ckpt, "w"))
                sys.stderr.write("[912] STOP en n=%d — checkpoint guardado\n" % (n - 1))
                return 0
            factor_update(n)
            f.write("%d %d\n" % (n, len(freq)))
            if n % K_CKPT == 0:
                f.flush()
                json.dump({"done_upto": n, "ts": time.time(),
                           "elapsed": time.time() - t0}, open(ckpt, "w"))
    json.dump({"done_upto": N, "ts": time.time(),
               "elapsed": time.time() - t0, "complete": True}, open(ckpt, "w"))
    sys.stderr.write("[912] COMPLETO n=1..%d en %.1fs -> %s\n"
                     % (N, time.time() - t0, out))
    return 0


def main():
    args = sys.argv[1:]
    if not args:
        sys.stderr.write(__doc__)
        return 2
    if args[0] == "--verify":
        return 0 if verify(int(args[1]) if len(args) > 1 else 300) else 1
    N = int(args[0])
    out = args[1] if len(args) > 1 else "a912.txt"
    ckpt = args[2] if len(args) > 2 else "a912_ckpt.json"
    stop = args[3] if len(args) > 3 else "/tmp/STOP_912"
    return run(N, out, ckpt, stop)


if __name__ == "__main__":
    sys.exit(main())