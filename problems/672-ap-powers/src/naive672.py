#!/usr/bin/env python3
"""naive672.py — lemma-free brute force for cross-validating sieve672/verify672.
Scans ALL (n,d) with n+(k-1)d <= X, gcd(n,d)=1, factors every term,
product is a perfect power iff gcd of total prime exponents > 1.
No smoothness lemma, no AP structure. Prints sorted solution list.
Usage: naive672.py X k
"""
import sys, math
from collections import Counter

def factor(v):
    c = Counter()
    p = 2
    while p * p <= v:
        while v % p == 0:
            c[p] += 1; v //= p
        p += 1
    if v > 1: c[v] += 1
    return c

def main():
    X, k = int(sys.argv[1]), int(sys.argv[2])
    sols = []
    facs = [factor(v) for v in range(1, X + 1)]
    for d in range(1, (X - 1) // (k - 1) + 1):
        for n in range(1, X - (k - 1) * d + 1):
            if math.gcd(n, d) != 1:
                continue
            tot = Counter()
            for t in range(k):
                tot.update(facs[n + t * d - 1])
            g = 0
            for e in tot.values():
                g = math.gcd(g, e)
                if g == 1:
                    break
            if g > 1:
                ls = [l for l in range(2, g + 1) if g % l == 0 and all(l % q for q in range(2, l))]
                for l in ls:
                    sols.append((k, l, n, d, n + (k - 1) * d))
    for s in sorted(sols):
        print("SOLUTION k=%d l=%d n=%d d=%d M=%d" % s)
    print("NAIVEDONE X=%d k=%d found=%d" % (X, k, len(sols)))

if __name__ == "__main__":
    main()
