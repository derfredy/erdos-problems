#!/usr/bin/env python3
"""Independent checker for the rho_n ladder claims (Erdos #1191), no search.

For each data/exact/rho_n*_EXACT.json:
  1. marks[0]==0, strictly increasing, len == n+1
  2. Golomb: all C(n+1,2) pairwise differences distinct
  3. max_{1<=k<=n} Fraction(marks[k], k^2) == claimed rho (exact fractions)
Exit 0 = all witnesses consistent with their claimed exact values.
"""
import json, glob, re, sys
from fractions import Fraction
from itertools import combinations

def parse_rho(s):
    m = re.search(r"Fraction\((\d+),\s*(\d+)\)", s)
    if m: return Fraction(int(m.group(1)), int(m.group(2)))
    m = re.match(r"^(\d+)/(\d+)$", s.strip())
    if m: return Fraction(int(m.group(1)), int(m.group(2)))
    raise ValueError(s)

ok = True
for f in sorted(glob.glob("data/exact/rho_n*_EXACT.json")):
    d = json.load(open(f)); n, marks = d["n"], d["marks"]; rho = parse_rho(d["rho"])
    errs = []
    if len(marks) != n + 1: errs.append("len(marks)!=n+1")
    if marks[0] != 0: errs.append("marks[0]!=0")
    if any(b <= a for a, b in zip(marks, marks[1:])): errs.append("not increasing")
    diffs = [b - a for a, b in combinations(marks, 2)]
    if len(set(diffs)) != len(diffs): errs.append("not Golomb")
    mx = max(Fraction(marks[k], k * k) for k in range(1, n + 1))
    if mx != rho: errs.append("max=%s != claim %s" % (mx, rho))
    print("  n=%2d  rho=%8s  %s" % (n, str(rho), mx if not errs else errs))
    ok &= not errs
sys.exit(0 if ok else 1)
