# Problem 1108 — perfect powers that are subset-sums of distinct factorials

**Problem (erdosproblems.com/1108):** Let A = { Σ_{n∈S} n! : S ⊂ ℕ finite } (0! included;
OEIS A051761 confirms the convention "0! and 1! are treated as distinct").
For k ≥ 2, does A contain only finitely many k-th powers? Only finitely many powerful numbers?
(open)

**Contribution (PARTIAL, exact finite data):** exhaustive enumeration of *all* 2^(N+1)
subset-sums of {0!, 1!, …, N!} for N = 30, testing every one for being a perfect power.

- Result: exactly **21 perfect powers**, identical term-by-term to OEIS A051761
  (which carries keyword `more`, i.e. not proven complete; published frontier N=15,
  max term 1401602635449).
- **No new perfect power appears anywhere below S(30) = 274410818470142134209703780940314
  (≈ 2.74·10^32)** — the verified range extends from 15! to 30!, far beyond the OEIS frontier.
- Complete witness list (subset of factorials realizing each term) in `results_n30.tsv`.

## Method (deterministic, no heuristics)
`factorial_powers-v0.1.0.c` — C, `__int128` (valid up to N=33 since S(33) ≈ 8.7·10^36 < 1.8·10^38), OpenMP.

- **Pass A:** DFS over all 2^(N+1) subset-sums; each sum tested for squareness by
  bit-by-bit integer square root (u128, no floating point).
- **Pass B:** for every perfect power a^b ≤ S(N) with b ≥ 3, exact subset-sum test via
  greedy descent over factorials. Factorials are super-increasing (i! > Σ_{j<i} j! for i ≥ 3),
  so greedy is exact; the final remainder ∈ {0,1,2} is covered by 0!/1! (0!+1! = 2).
  b runs until 2^b > S(N), so all exponents are covered (including 2^68…2^97 at N=28).
- Union of both passes = complete list of perfect powers among subset-sums. No duplicates
  across passes are double-counted.

## Validation
- Smoke test N=15 reproduces OEIS A051761 exactly: 21/21 terms, and A025494 (squares) 16/16.
- N=20, 24, 28: same 21 terms, no new ones.
- Witnesses hand-verified, e.g. 1401602635449 = 0!+2!+3!+7!+8!+9!+10!+11!+12!+13!+14!+15! (= 1183893²).

## Reproduction
```
gcc -O2 -fopenmp -o fp factorial_powers-v0.1.0.c -lm
./fp 30 --jobs 24        # ~8 min on 24 cores (pass A 16s + pass B 479s); output: TSV value/form/factorials/pass
```
Run log: `run_log.txt`. Results: `results_n30.tsv`.

## Scope note
This addresses the k-th powers question with exhaustive finite data up to N=30. The
powerful-numbers question (A115645, 26 known terms, same frontier) requires factoring each
subset-sum — tractable exhaustively only for N ≤ 15; left for future work. The infinitude
question itself remains open; our data is consistent with "finitely many" but does not prove it.