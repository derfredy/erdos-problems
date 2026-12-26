# `1107-sums-rfull/` — integers that are not a sum of at most r+1 r-full numbers (Erdős #1107)

**Open problem.** A number is *r-full* if every prime exponent in its factorization is ≥ r (1 is vacuously r-full). Let A_r(N) be the integers ≤ N that are **not** a sum of at most r+1 r-full numbers (repetitions allowed). The site's working report (`report/1107`) publishes per-r counts and bitset SHA-256 fingerprints for r = 3..8 at N = 10⁷/10⁸; the conjecture (A_r infinite for every r) is open.

## What this package contains

1. **`sumfull1107.c`** — deterministic C solver: bounded-cardinality bitset DP over the coin set {1} ∪ {r-full ≤ N}, dual bitsets, race-free. Build: `gcc -O2 -march=native -o sumfull1107 sumfull1107.c -lm`.
2. **`VERIFICATION.md`** — byte-exact reproduction of the site working report: all six published SHA-256 bitset fingerprints, per-layer counts and the full 45-number exception list for r = 3, N = 10⁷ (r = 3..8, N = 10⁷/10⁸). Also documents the large-N heap-metadata bug (`shift_or()` reading `A[-1]`) found and fixed during reproduction (commit `0d72214`).
3. **`results/`** — the r = 7..12 sweep at N = 4·10¹⁰ (`r*.out` TSV: `r N one levels ncoins count_nonrepr largest_nonrepr`) plus `progress.log`. This (a) independently verifies submission `pt3yxf` (backlands420) at its full stated bound — the stretch the site reviewer did not rerun — and (b) extends the r = 11/12 census beyond the 3·10¹⁰ frontier of `uhjxux` (2026-12-26).

## Results (N = 4·10¹⁰, exhaustive)

- r = 7: 274,426 misses, largest 41,892,928 — matches `pt3yxf` exactly
- r = 8: 1,887,714 misses, largest 240,831,313 — matches `pt3yxf` exactly
- r = 9: 13,078,977 misses, largest 1,916,236,298 — matches `pt3yxf` exactly
- r = 10: 82,882,032 misses, largest 11,751,393,370 — matches `pt3yxf` exactly
- r = 11: 655,017,082 misses, largest 39,977,391,783 — beyond the `uhjxux` 3·10¹⁰ checkpoint (655,011,983), strictly consistent
- r = 12: 4,132,688,048 misses, largest 39,999,999,718 — beyond the `uhjxux` 3·10¹⁰ checkpoint (4,071,307,740), strictly consistent

The compiled binary is not versioned (rebuild from `sumfull1107.c`). Full r = 7..12 sweep: ~55 min wall-clock on a 16-core container.

Claim label: PARTIAL (exact finite data; the conjecture remains open for every r).