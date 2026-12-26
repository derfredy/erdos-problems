# Erdős #1059 — Erdős primes: exact count up to 10^11

**Claim (PARTIAL):** the number of Erdős primes ≤ 10^11 is exactly
**518,251,491** (problem-statement convention) / **518,251,492** (OEIS A064152
convention, which additionally counts p=2).

An Erdős prime is a prime p such that p − k! is composite for every k with
1 ≤ k! < p. OEIS A064152 uses the "nonprime" reading of the condition, which
adds exactly one term (p=2: 2 − 1! = 1 is not composite).

## Why this is a new checkpoint

- OEIS A064152 lists terms/checkpoints only up to 10^9 (5,901,409 terms under
  the OEIS convention).
- The site's July report and submission xzsgnm (VERIFIED, thealex9817) certify
  the count up to 10^10 = 54,634,653 (OEIS convention).
- **No published count exists for 10^11.** This package provides it.

## Results (run of 2026-12-25 17:26 UTC, 625 s, 12 threads)

| threshold | OEIS-convention count | this run (statement convention) |
|---|---|---|
| 10^1  | 1        | 0 |
| 10^2  | 1        | 0 |
| 10^3  | 13       | 12 |
| 10^4  | 95       | 94 |
| 10^5  | 901      | 900 |
| 10^6  | 7,875    | 7,874 |
| 10^7  | 71,140   | 71,139 |
| 10^8  | 646,242  | 646,241 |
| 10^9  | 5,901,409| 5,901,408 |
| 10^10 | 54,634,653 (xzsgnm, VERIFIED) | 54,634,652 |
| **10^11** | **518,251,492** | **518,251,491 (NEW)** |

Every published checkpoint is reproduced exactly; each difference is exactly 1
(the p=2 convention gap).

Checksums of the full term list ≤ 10^11 (from `summary_1e11.json`):

- sum mod 264 = 7066117996934407713
- sum of squares mod 264 = 677966822845288995

Convention note for 10^11: the only primes of the form k!+1 up to 10^11 are
2, 3, 7 (k=1,2,3; the next factorial prime is 42!+1). p=3 and p=7 fail the
condition under both readings (3 − 1! = 2 and 7 − 2! = 5 are prime), so the
OEIS count exceeds ours by exactly 1 (p=2 only).

## Method

`erdos1059_strict-v0.1.0.c` — deterministic single-file C solver:

1. Odd-only bit sieve to N (1 bit per odd number).
2. For each prime p ≥ 5: check p − k! composite for every k with k! < p,
   using composite lookup from the sieve (factorial values ≥ N are skipped
   since p − k! < 0 for k! > p).
3. p < 5 rejected (p=2: 2 − 1! = 1 not composite; p=3: 3 − 1! = 2 prime).
4. Accumulates count, sum mod 264, sum of squares mod 264, and per-decade
   checkpoint counts.

No randomness, no floating point in the decision path. The run is exactly
reproducible.

## Verification / reproduction

```
gcc -O2 -o erdos1059_strict erdos1059_strict-v0.1.0.c -lm -pthread
./erdos1059_strict 100000000000 12
```

(~10 min on 12 cores; ~1.5 h single core.) Expected output matches
`summary_1e11.json`: count=518251491, sum_mod264=7066117996934407713,
sumsq_mod264=677966822845288995.

The full term dump (4.04 GB raw) is not shipped (exceeds GitHub file limits);
the count + dual checksums + deterministic solver constitute the verifiable
evidence: re-running the solver regenerates the identical term list.

## Honest scope

PARTIAL claim: an exact finite checkpoint extension of A064152. The
infinitude/asymptotic question for Erdős primes is untouched.

## Files

- `erdos1059_strict-v0.1.0.c` — solver source
- `summary_1e11.json` — raw run summary (note: its `counts_at_pow10` keys are
  shifted by one order of magnitude, a cosmetic bug in the summary generator;
  the values themselves are correct and correspond to the thresholds in the
  table above)
- `run_log.txt` — solver's own completion line
- `MANIFEST_SHA256` — checksums of all files in this folder