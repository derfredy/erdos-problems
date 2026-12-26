# Problem 78 — exact clique numbers of Paley graphs (Paley–Ramsey frontier extension)

**Claim**: exact values of ω(P_p) = α(P_p) for all primes p ≡ 1 (mod 4) with
1669 < p ≤ 10000 — 483 primes, every one strictly above the published
frontier (NOORIG-clean). PARTIAL claim type: exact finite data extension,
no asymptotic claim.

## Background

For p ≡ 1 (mod 4) the Paley graph P_p is self-complementary, so
ω(P_p) = α(P_p), and each exact value is a two-sided Ramsey certificate
R(ω+1, ω+1) > p.

Published frontier before this work:
- ω(P_1669) = α(P_1669) = 13 — wave5h report on erdosproblemaday.com
  (SHA-256 certified checker);
- OEIS A320757 — clique numbers of Paley graphs, 62 terms up to p = 733;
- Broere–Döman–Ridley (1988) — exact values up to p = 1601.

Everything with p > 1669 was unexplored (NOORIG-clean).

## Method

Exact, deterministic branch-and-bound maximum-clique search on the adjacency
bitset of P_p (vertex j adjacent to i iff i−j is a quadratic residue mod p):

1. Tomita-style saturated greedy coloring (ColorSort) as the upper bound at
   every branch point;
2. MCS vertex ordering (max-cardinality-search fallback for ties);
3. Suffix colour-count pruning: a prefix of k vertices with suffix bound ≤ k
   cannot beat the incumbent;
4. Per-depth snapshots of the colour order (ord2/suf arrays) — the fix that
   made deep recursion safe (see Calibration).

Since the search is exact and deterministic, ω is a theorem-grade value,
not a heuristic.

## Calibration (gate before any run)

`paley78 cal` recomputes all 63 published terms — the 62 values of OEIS
A320757 (p = 5 … 733) plus the anchor ω(P_1669) = 13 — and requires 63/63
PASS before the sweep is allowed to start. Record: `cal_results.txt`.

## Verification layers (per prime)

1. **Witness**: the solver prints an explicit clique witness for the claimed
   ω; before printing, every pair of the witness is re-verified directly
   against the quadratic-residue test (exit code 4 on any mismatch).
2. **Independent cross-check**: the entire search is repeated with the vertex
   order reversed (`run_paley.sh` phase 2). Forward and reversed ω must agree
   for every prime; `xcheck_fail.txt` must stay empty.
3. **Manifest**: SHA-256 of every result file in `MANIFEST_SHA256`.

## Data

- `RESULTS_SUMMARY.txt` — per-prime table (p, ω, witness size, nodes, ms) +
  aggregates (primes_computed, omega_min/max, mean/max nodes).
- `r_<p>.txt` / `rrev_<p>.txt` — raw forward/reversed solver output.
- `cal_results.txt` — the 63/63 calibration record.
- `paley78.c` — solver (single translation unit, C99 + math.h).
- `run_paley.sh` — 23-worker sweep driver (phase 1 forward, phase 2
  reversed, per-prime cross-check).

## Reproduction

```
gcc -O2 -static -o paley78 paley78.c -lm
./paley78 cal          # gate: 63/63 PASS required
sh run_paley.sh        # sweep: 483 primes × 2 phases, 23 workers
```

Runtime: see `RESULTS_SUMMARY.txt` (host: 24-core, sweep parallelism 23).