# Solver — exact ex₃(n, K₄³) for Erdős problem #712

Exact ILP solver + independent certificate verifier for

    ex₃(n, K₄³) = maximum number of edges (triples) in a 3-uniform
                  hypergraph on n vertices with no K₄³
                  (no 4-subset spanned by 4 or more edges).

This is the code that produced the n = 10 certificate
(`ex₃(10, K₄³) = 75`, submitted as `5w7b9e`). That submission was labeled
PARTIAL only because the solver was not published at the time and reviewers
could not re-run the ILP; it is published here in full so every step is
independently reproducible.

## Files

- `exact_ex3_v4.py` — the ILP solver (HiGHS branch-and-cut).
  Model: one binary variable per triple, one constraint per 4-subset
  (sum of its 4 triples <= 3), plus *valid subset cuts* for m = 5..10 built
  from certified exact values ex₃(m, K₄³) for m < n (OEIS A140462 /
  Frohmader values 4, 7, 14, 23, 36, 54, 75 for m = 4..10).
  The model specification is in `../WRITEUP.md`.
- `verify_ex3.py` — independent verifier (stdlib only). Checks a result JSON
  for: structure, K₄³-freeness by brute force over all C(n,4) subsets,
  local maximality (adding any missing triple creates a K₄³), consistency.

## Requirements

- Python 3.10+ (results produced with Python 3.10.12)
- `numpy` (results produced with 2.2.6)
- `highspy` (results produced with 1.16.1)

    pip install numpy highspy

## Reproduce

n = 10 (fast; ~20-30 min on 4 threads) — must output `max_edges = 75`,
`dual_bound = 75`, `status = PROVEN`:

    python3 exact_ex3_v4.py 10 10 --threads 4

n = 11..13 (conjectured values 102 / 136 / 174; optimality proofs are
harder — hours, not minutes):

    python3 exact_ex3_v4.py 11 13 --threads 8

Useful flags:

- `--resume` — warm-start from a checkpoint file (`checkpoint_n<N>.jsonl`
  in the results directory) if present; checkpoints are optional.
- `--stop-file PATH` — graceful stop (writes `STOPPED_BY_USER`, keeps the
  best lower bound found).
- `--log` — append JSON event log next to the results.
- `--no-cuts`, `--lp-bound`, `--time-limit SECS` — ablation / quick modes.

Results are written to `$MM_RESULTS` (default `./results`) as
`ex3_k43_n<N>.json` containing the edge list, `max_edges`, `dual_bound`,
and `status`.

## Verify a result

    python3 verify_ex3.py results/ex3_k43_n10.json

The verifier is deliberately independent of the solver (no shared code,
stdlib only) — it re-derives K₄³-freeness and local maximality from the
edge list alone. The *global* optimality half is supplied by the ILP dual
bound, which is what re-running `exact_ex3_v4.py` confirms.

## Notes

- HiGHS branch-and-bound is deterministic for a fixed thread count and
  HiGHS version; dual bounds may differ slightly across versions.
- The solver never mutates inputs and writes only inside the results
  directory.