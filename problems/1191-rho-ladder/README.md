# Erdős #1191 — exact values ρ₂₂ … ρ₂₇ of the finite quadratic Golomb profile

**Submitted to:** erdosproblemaday.com, problem #1191 (claim = PARTIAL).
**Author:** DerFredy (l13ndr3@gmail.com).
**Date:** 2026-12-23.

## Claim

For the quadratic profile of Erdős–Rényi / Sidon-type problem #1191,

> ρₙ = min over Golomb rulers 0 = b₀ < b₁ < … < bₙ of max₁≤ₖ≤ₙ bₖ / k²

the following exact values are certified by exhaustive search:

| n | ρₙ | first SAT (nodes) | last UNSAT below V (nodes) |
|---|--------|-----------|--------------------------|
| 22 | 147/128 | monotonicity + witness (no search) | — |
| 23 | 94/81 | 393,290 | 297/256 (675,613) |
| 24 | 341/288 | 1,701,857 | 573/484 (2,320,413) |
| 25 | 695/576 | 4,587,889 | 754/625 (8,249,958) |
| 26 | 206/169 | 9,831,197 | 440/361 (16,236,206) |
| 27 | 149/121 | 28,203,382 | 543/441 (40,119,674) |

Node counts are from the shipped deterministic engine (see "Engine trust").
Exactness is not "SAT at V, UNSAT at some L below": it additionally requires
that **no element of Sₙ = {m/k² : k ≤ n} lies in (L, V)** — ρₙ can only take
values in Sₙ (the min-max is attained as b_j/j² at the maximizing tick).
`scripts/verify_gap.py` checks this certificate mechanically for every n:
for all n = 23..27 the last shipped UNSAT equals max{Sₙ : s < V}, so the
gap is empty and ρₙ = V exactly.

Each claim is one exact value ρₙ; each is independently verifiable from the
shipped witnesses and replayable to the node from the shipped code.

## What was known

- The site's own working report (wave 8j, 2026-07-28) reduced both #1191
  questions to finite Golomb-ruler profiles and certified the exact table
  ρ₁ … ρ₂₁ (ρ₁..₁₂ = 1; ρ₁₃ = 145/144; … ; ρ₂₁ = 147/128), with published
  exhaustive-run node counts.
- Live board of #1191 as of 2026-12-23: one public submission (2026-12-21,
  claim PARTIAL, about k²·log₂(2k) envelope rulers verified through n = 680 —
  a different profile). No prior public extension of the exact quadratic
  table beyond n = 21 (checked on the live problem page, 2026-12-23).

## Method

For each n, binary search over candidate bounds V = m/k² (successor/predecessor
walk in the Farey-like lattice of bounds):

- `rho_dfs.py --mode sat` — find a ruler with bₖ ≤ ⌊V·k²⌋ ∀k (first solution);
- `rho_dfs.py --mode unsat` — exhaustive proof that none exists.

If V is SAT and every in-order predecessor bound is UNSAT, then ρₙ = V exactly
(monotone in V). All decision steps shipped: `data/ladder/_ladder_n*_<m>_<k>.json`
(one file per step: verdict, node count, time). `data/exact/rho_n*_EXACT.json`
carries the attaining witness. n = 22 needs no search: the site's n = 21
witness extends greedily (b₂₂ = 546) giving ρ₂₂ ≤ 147/128, and monotonicity
(⊆-sub-rulers) gives ρ₂₂ ≥ ρ₂₁ = 147/128.

## Engine trust: bit-exact replication of the site's own certification

Before trusting the engine past n = 21, it was run against the site's
published table. It reproduces **all 9 published UNSAT node counts** for
n = 13..21 exactly (620, 699, 2037, 3967, 4198, 27010, 39537, 128630, 350810)
and finds witnesses at all 9 published ρₙ values. It is a set-based replica
of the site's engine; single-threaded and deterministic (replays give
identical node counts). Reviewer self-test (1 second, uses only site data):

```
python3 scripts/rho_dfs.py --n 13 --bound 145/144 --mode unsat   # → UNSAT, 620 nodes
```

## Reproduction

```
bash scripts/verify.sh
```

1. witness check (`scripts/check_witness.py`, seconds, exact fractions —
   no trust in our logs; also ships a negative-control note);
2. cheap exhaustive replays of the three cheapest boundary UNSAT steps
   (n=24: 716,342 nodes; n=25: 2,320,414; n=26: 8,215,026 — verdict and node
   count must match the shipped JSONs);
3. optional full ladder replay (hours on one core): every step of every n,
   command per file given in verify.sh.

## Honest scope

- Exhaustivity relies on the shipped DFS only (one implementation past n=21);
  the bit-exact match with the site's published counts at n≤21 is offered as
  external calibration, not as an independent second proof.
- Node counts are deterministic per single-threaded run; machine-independent
  (pure Python integer arithmetic, no floats).
- n=22 equality uses the site's certified ρ₂₁ as base (monotonicity argument
  in ~5 lines; witness shipped).
- Nothing here addresses the log-envelope profile Λₙ(1) or the general
  liminf question; #1191 remains open.

## Files

```
data/exact/rho_n{22..27}_EXACT.json   claimed value + attaining witness
data/ladder/_ladder_n{23..27}_*.json  one JSON per SAT/UNSAT decision step
data/tests/                           early gap-closing probes (n=23..26)
logs/_bisect_n*_r*.log                operator logs (timestamps, progress)
scripts/rho_dfs.py                    exact DFS (sat/unsat), deterministic
scripts/rho_ladder.py                 ladder/bisect driver (resume-capable)
scripts/extend_witness.py             n=22 monotonicity witness
scripts/check_witness.py              independent witness checker
scripts/verify_gap.py                 exactness gap certificate (S_n density check)
scripts/verify.sh                     reproduction guide (fast → full)
```
