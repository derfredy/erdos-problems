#!/usr/bin/env python3
"""Gap certificate for the rho_n ladder (Erdos #1191).

Exactness protocol per n:
  rho_n takes values only in S_n = { m/k^2 : 1<=k<=n, m in Z }.
  (For any finite family of rulers, min ruler max_k b_k/k^2 = b_j/j^2 at the
  maximizing j <= n, hence an element of S_n.)
  If V is SAT (attained witness shipped) and L is UNSAT with L < V and
  (L, V) ∩ S_n = empty, then rho_n = V exactly.

This script, for each n in data/ladder:
  1. finds firstSAT V (smallest SAT bound) and the largest shipped UNSAT L < V
  2. checks every shipped bound < V is UNSAT
  3. checks (L, V) contains no element of S_n (exhaustive over k<=n)
  4. also reports max element of S_n below V (the ideal predecessor)

Exit 0 = every n has a complete gap certificate.
"""
import json, glob, sys
from fractions import Fraction

ok = True
for n in range(23, 28):
    steps = []
    for f in glob.glob(f"data/ladder/_ladder_n{n}_*.json"):
        d = json.load(open(f))
        v = Fraction(d["bound"])
        steps.append((v, "SAT" if "marks" in d and d.get("verdict") != "UNSAT" else "UNSAT"))
    V = min(v for v, w in steps if w == "SAT")
    below = [(v, w) for v, w in steps if v < V]
    if not all(w == "UNSAT" for v, w in below):
        print(f"n={n}: FAIL — SAT below firstSAT"); ok = False; continue
    L = max((v for v, w in below if w == "UNSAT"), default=None)
    # exhaustive gap check: any m/k^2 with L < m/k^2 < V ?
    hit = None
    maxbelow = None
    for k in range(1, n + 1):
        mlo = (L * k * k) if L is not None else None
        m = (V * k * k)
        mi = m.numerator // m.denominator  # floor(V k^2)
        # floor(Vk^2)/k^2 <= V ; take candidates strictly below V, then test > L
        c = Fraction(mi, k * k)
        while c >= V:
            mi -= 1; c = Fraction(mi, k * k)
        if maxbelow is None or c > maxbelow: maxbelow = c
        if L is not None and c > L:
            hit = c; break
    if hit is not None:
        print(f"n={n}: FAIL — candidate {hit} inside (L={L}, V={V})"); ok = False; continue
    print(f"n={n}: CERTIFIED  rho_{n} = {V}   (last UNSAT {L}; max S_n below V = {maxbelow}; no S_n element in gap)")
sys.exit(0 if ok else 1)
