#!/usr/bin/env python3
"""f824_reviewer.py -- INDEPENDENT reviewer for the #824 h'(x) claim.

Written from the CLAIM (not from f824.c): h'(x) = #{a<b<=x : a,b squarefree,
sigma(a)=sigma(b)}. Deliberately different algorithm: sigma via trial-division
factorization (no sieve), grouping via dict. Cross-checks the C solver's
output at overlapping cutoffs.

Usage: python3 f824_reviewer.py N [N2 ...]   prints JSON {N: hp} per cutoff.
"""
import sys, json
from collections import defaultdict


def sigma_factor(n):
    """sigma(n) by trial-division factorization (independent of any sieve)."""
    s, m, d = 1, n, 2
    while d * d <= m:
        if m % d == 0:
            e = 0
            while m % d == 0:
                m //= d
                e += 1
            s *= (d ** (e + 1) - 1) // (d - 1)
        d += 1 if d == 2 else 2
    if m > 1:
        s *= (1 + m)
    return s


def is_squarefree(n):
    d = 2
    while d * d <= n:
        if n % (d * d) == 0:
            return False
        d += 1 if d == 2 else 2
    return True


def hp_at(x):
    """h'(x) by explicit grouping of squarefree n <= x by sigma value."""
    groups = defaultdict(list)
    for n in range(1, x + 1):
        # squarefree test via small prime squares (n <= x, x moderate)
        sq = True
        d = 2
        while d * d <= n:
            if n % (d * d) == 0:
                sq = False
                break
            d += 1 if d == 2 else 2
        if sq:
            groups[sigma_factor(n)].append(n)
    total = 0
    for v, lst in groups.items():
        k = len(lst)
        total += k * (k - 1) // 2
    return total


if __name__ == "__main__":
    args = [int(a) for a in sys.argv[1:]]
    if not args:
        print("usage: f824_reviewer.py N [N2 ...]", file=sys.stderr)
        sys.exit(2)
    out = {}
    for x in args:
        out[x] = hp_at(x)
        print(f"reviewer: h'({x}) = {out[x]}", file=sys.stderr)
    print(json.dumps(out))