# #791 — exact table g(n) extended to n=70

**Problem**: Erdős #791 (erdosproblemaday.com/problem/791) — g(n) = size of the
smallest additive 2-basis of [0..n]: the smallest set S such that every integer
in 0..n is a sum of at most two elements of S.

**Published frontier**: OEIS A066063 lists g(n) only through n=50. The site's
wave-7m report (July 2026) verified the exact table through n=65
(R(13)=64, g(65)=14).

## New result (this submission)

**g(66) = g(67) = g(68) = g(69) = g(70) = 14** (exact, exhaustively proved).
Hence **R(14) >= 70**: g(n) = 14 at least through n=70.

### Witnesses (14 elements; every integer 0..n is a sum of at most two elements)

- A = {0, 1, 3, 5, 7, 9, 11, 13, 15, 16, 33, 34, 51, 52} — covers 0..68
- B = {0, 1, 3, 5, 7, 8, 17, 18, 27, 28, 30, 32, 34, 35} — covers 0..70

### Lower bounds (g(n) >= 14 for n = 66..70)

Exhaustive DFS proving no 13-element subset of [0..n] covers 0..n. The search
is complete (no sampling): at each state pick the lowest uncovered target s;
any completion must contain a pair {a,b} with a+b = s; branch over all such
pairs fitting the remaining budget; prune by the pair-count bound
r*c + C(r+1, 2) (c = |S|, r = remaining slots); memoize failed masks (the
sumset is determined by the mask alone).

**Method**: independent reimplementation from the methodology documented in the
wave-7m report. Single-core Python; ~6.5 minutes total for the whole extension.

## Verification

1. Brute-force cross-check of g(n) for n = 1..12 — exact match (`g791.py validate`).
2. All 9 published R(k) boundaries reproduced exactly:
   n = 16, 20, 26, 32, 40, 46, 54, 64, 65 → g = 6, 7, 8, 9, 10, 11, 12, 13, 14 (`run791.py`).
3. Witness coverage checked independently via pairwise sums.

## Files

- `g791.py` — DFS solver + brute-force validator
- `run791.py` — boundary verification + table extension runner
- `results.json` — full run output (per-n values, witnesses, proofs, timings)

## Reproduction

```
python3 g791.py validate   # brute-force cross-check n=1..12 (seconds)
python3 run791.py          # boundaries + extension 66..70 (single core, ~7 min)
```

**Claim type**: PARTIAL — exact finite table extension; the asymptotic question
(Yu/Kohonen constants, Rohrbach conjecture 2*sqrt(n)) is untouched.