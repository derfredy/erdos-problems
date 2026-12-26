#!/usr/bin/env python3
"""
reviewer.py — independent re-derivation of g(k) (Erdős #1095 / OEIS A003458).

Written blind from the CLAIM, not from g1095.c. Different theorem, different
code path:

  Lucas' theorem: C(n,k) mod p = prod_i C(n_i, k_i) mod p over base-p digits.
  Hence p | C(n,k)  <=>  some base-p digit of k EXCEEDS the matching digit
  of n. So:

  g(k) = least n > k+1 such that for every prime p <= k and every base-p
  digit position: digit_p(n) >= digit_p(k).

Unit tests:
  1. k=1..20 vs the first 20 OEIS A003458 terms (hardcoded, fetched
     2026-12-26 from https://oeis.org/A003458).
  2. Edge: g(1)=3, g(2)=6, g(4)=g(3)=7 (repeats allowed).
  3. If a results file is given (--table results/g_table.txt), every claimed
     (k, g) pair is re-verified: witness (no p<=k divides C(g,k)) and
     minimality (every n' in (k+1, g) has some p<=k dividing C(n',k)).
"""
import sys

OEIS_41 = [3, 6, 7, 7, 23, 62, 143, 44, 159, 46,
           47, 174, 2239, 239, 719, 241, 5849, 2098, 2099, 43196,
           14871, 19574, 35423, 193049, 2105, 36287, 1119, 284, 240479, 58782,
           341087, 371942, 6459, 69614, 37619, 152188, 152189, 487343, 767919, 85741,
           3017321]


def primes_upto(n):
    if n < 2:
        return []
    sieve = [True] * (n + 1)
    sieve[0] = sieve[1] = False
    for i in range(2, int(n ** 0.5) + 1):
        if sieve[i]:
            for j in range(i * i, n + 1, i):
                sieve[j] = False
    return [i for i in range(2, n + 1) if sieve[i]]


def digits_geq(n, k, p):
    """True iff every base-p digit of n is >= the matching digit of k."""
    while k:
        if n % p < k % p:
            return False
        n //= p
        k //= p
    return True


def g_lucas(k, nmax=10**12):
    """Least n > k+1 with no prime p <= k dividing C(n,k) (Lucas route)."""
    ps = primes_upto(k)
    n = k + 2
    while n <= nmax:
        if all(digits_geq(n, k, p) for p in ps):
            return n
        n += 1
    return -1


def verify_pair(k, g):
    """Witness + minimality for a claimed (k, g(k)) pair, Lucas route."""
    ps = primes_upto(k)
    # witness: no p <= k divides C(g,k), i.e. every digit of g >= digit of k
    if not all(digits_geq(g, k, p) for p in ps):
        return False, "witness fails: some p<=k divides C(g,k)"
    # minimality: every n' in (k+1, g) is rejected by some p<=k
    for n in range(k + 2, g):
        if all(digits_geq(n, k, p) for p in ps):
            return False, f"minimality fails: n={n} also qualifies"
    return True, "ok"


def main():
    fails = 0
    # test 1: k=1..20 vs OEIS
    for k in range(1, 21):
        got = g_lucas(k)
        exp = OEIS_41[k - 1]
        ok = got == exp
        fails += 0 if ok else 1
        print(f"k={k:2d} lucas={got:<10d} oeis={exp:<10d} {'OK' if ok else 'MISMATCH'}")
    # test 2: edge cases
    for k, exp in [(1, 3), (2, 6), (3, 7), (4, 7)]:
        got = g_lucas(k)
        ok = got == exp
        fails += 0 if ok else 1
        print(f"edge k={k}: {got} vs {exp} {'OK' if ok else 'MISMATCH'}")
    # test 3 (optional): verify a results table
    if "--table" in sys.argv:
        path = sys.argv[sys.argv.index("--table") + 1]
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                k, g = line.split()
                k, g = int(k), int(g)
                if g < 0:
                    print(f"table k={k}: NOTFOUND — skipped (negative)")
                    continue
                ok, why = verify_pair(k, g)
                fails += 0 if ok else 1
                print(f"table k={k} g={g}: {'OK' if ok else 'FAIL: ' + why}")
    print("REVIEWER PASS" if fails == 0 else f"REVIEWER FAIL ({fails})")
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    sys.exit(main())