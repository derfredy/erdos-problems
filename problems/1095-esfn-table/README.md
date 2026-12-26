# `1095-esfn-table/` — exact values of the Erdős–Selfridge function g(k) for k = 42..70 (Erdős #1095, OEIS A003458)

**Open problem.** g(k) is the least n > k+1 such that every prime factor of the binomial coefficient C(n, k) is greater than k. OEIS A003458 publishes the values for k = 1..41 only (frontier fetched 2026-12-26, 41 terms). The only site submission for #1095 (Colby J, 15-dic) is an exposition of Yang's upper bound g(k) < lcm(1..k) — no computed values. The extension beyond k = 41 is therefore novel exact data.

## What this package contains

1. **`solver/g1095.c`** — deterministic C99 solver, zero dependencies (no libm): Kummer's theorem — p | C(n,k) iff adding k + (n−k) in base p produces a carry. g(k) = least n > k+1 with no carry for any prime p ≤ k; p=2 via a single AND, odd primes via digit walk. FNV-1a-64 fingerprint over the anchor block.
2. **`checks/reviewer/reviewer.py`** — independent stdlib-Python reviewer written blind from the claim, different theorem and code path: Lucas' theorem (p | C(n,k) iff some base-p digit of k exceeds that of n). Verifies the 41 hardcoded OEIS terms + edge cases, and with `--table` re-derives witness AND minimality of every claimed (k, g) pair.
3. **`run1095.sh`** — pipeline with fail-fast anchor gate: the solver must reproduce all 41 OEIS A003458 terms before any sweep runs. Contract: stop-file `/tmp/STOP_1095`, per-k checkpoint `results/g_table.txt` (atomic rewrite), wall-clock cap (3.5 h) → `STOPPED_BY_CAP`.
4. **`results/g_table.txt`** — the full table: exact g(k) for k = 42..70 (29 values, from g(42)=96622 to g(70)=549177974). k=61 = 2237874623 required nmax = 2·10¹⁰ (the 2·10⁹ default returned NOTFOUND; the value sits just above it).
5. **Evidence** — `anchor.log` (`ANCHOR PASS 41/41`, k=41 computed 3017321 = OEIS), `reviewer.log` (independent anchor + probe PASS), `run1095.log` (full sweep k=42..70, 2026-12-26T14:37:36Z), `run1095-k61.log` (k=61 fix rerun, 15.2 s), `reviewer-table.log` (full-table reviewer re-derivation: witness + minimality for all 29 pairs).

## Honest limits

PARTIAL label: new exact finite values beyond the published OEIS/site frontier. The asymptotic question (Yang's bound, finiteness-type results) is untouched; this is data, not theory.

Reproduction: `sh run1095.sh` (anchor gate + sweep), or `gcc -O2 -o g1095 solver/g1095.c && ./g1095 sweep --from 42 --to 70 --cap 3.5 --nmax 20000000000 --outdir results`.
