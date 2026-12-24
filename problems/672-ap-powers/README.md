# Erdős #672 — bounded nonexistence for k = 35..38 pushed to M ≤ 10^9

**Claim (verified, computational):** for progression lengths k = 35, 36, 37, 38
there is **no primitive arithmetic progression of positive integers whose
product is a perfect power** with largest term M ≤ 1,000,000,000.
Engine + independent checker, both `found=0` for all four k
(logs in `logs/` and `logs/1e9/`).

The M ≤ 5×10^8 version was submitted as **gjjb3t** and returned **VERIFIED**
(2026-12-24). This follow-up doubles the bound with the same two instruments
(run 2026-12-24): smooth-set sizes at 10^9 are 270,648 (k=35..37) and 361,173
(k=38); engine 67–85 s wall per k (24 threads), checker 6.3–10.3 min per k
(single-threaded). Note the site's 2026-12-24 correction: for k = 35..38 and
l ≥ 7, Shorey–Tijdeman (1990) already forces any counterexample to have a term
≥ 37^7 ≈ 9.5×10^10 (k=35,36) or 41^7 ≈ 1.9×10^11 (k=37,38) — both bounds of
this package are computational confirmations inside a range the 1990 theorem
excludes, not new theoretical frontiers.

This improves the site's July-2026 certified bounds
([erdosproblemaday.com/report/672](https://erdosproblemaday.com/report/672)):

| k | previous (site, Jul-2026) | gjjb3t (VERIFIED) | this package (follow-up) |
|---|---|---|---|
| 35 | 13,357,343 | 500,000,000 | **1,000,000,000** (74.9×) |
| 36 | 13,750,206 | 500,000,000 | **1,000,000,000** (72.8×) |
| 37 | 47,045,881 | 500,000,000 | **1,000,000,000** (21.3×) |
| 38 | 47,045,881 | 500,000,000 | **1,000,000,000** (21.3×) |

## Problem (#672)

Erdős: if a_i = n + i·d (i = 0..k−1), gcd(n, d) = 1, n ≥ 1, is a primitive AP
of positive integers, must the product P = ∏ a_i fail to be a perfect power
(y^l, l ≥ 2)? Known: no solutions for all 3 < k < 35 (Győry–Hajdu–Pintér,
*Compositio Math.* 145 (2009), Thm 1.1). Lengths k = 35..38 remained open
universally; longer k are handled by Xu (arXiv:2612.26206, Dec 2026) for
k ≥ k₀ with k₀ effectively computable (astronomically large).

## What was previously verified (site report, 2026-07-27)

Modulo the exponent-by-exponent theorems below, a certified exhaustive search
excluded counterexamples with max term at least 13,357,343 (k=35), 13,750,206
(k=36), 47,045,881 (k=37), 47,045,881 (k=38). Any counterexample at these
lengths has prime exponent q ≥ 7. The report also noted the naive (n,d) scan
would need ~5,053 core-hours already at 47M and that "a modular/ternary sieve
is required".

Exponent coverage cited by the site and used here (literature, not re-proven
in this package):

| prime exponent l | theorem covering k = 35..38 |
|---|---|
| l = 2 | Győry–Hajdu–Pintér, Thm B: no square products for 5 ≤ k ≤ 109 |
| l = 3 | Hajdu–Tengely–Tijdeman: no cube products for 2 < k < 39 |
| l = 5 | Hajdu–Kovács: no fifth-power products for 3 ≤ k ≤ 54 |
| l ≥ 7 | this computation (bounded M), see below |

## Method

Key lemma (primitive AP): gcd(n+i·d, n+j·d) | (i − j). Hence any prime
p > k−1 divides at most one term. If P = y^l with l prime, every term equals
a · b^l with a (k−1)-smooth. For l ≥ 7 and X < 37^7 ≈ 5.2×10^10, the set S_l
of such terms **is exactly the (k−1)-smooth set** (any b ≥ 2 with a prime
factor > k−1 would exceed X), so one enumerates APs whose endpoints lie in the
sparse smooth set (d determined by (v_j − v_i)/(k−1)) and requires all
interior terms in the set; survivors get an exact valuation check.
ψ₃₄(5×10^8) = 212,575 smooth numbers → ~2.3×10^10 endpoint pairs,
~6.6×10^8 AP walks. That structure reduces the whole k=35..38, l≥7 case to
~20 core-minutes per k at X = 5×10^8 — the sieve the site's report called for.

Prime exponents l ≤ 6 are excluded by the theorems cited above, not by this
search. Exponents l > 1024 are impossible for X ≤ 10^9, k ≤ 38: y^l ≤ X^k ≤
10^342 < 3^1025 forces y = 2, i.e. every term a power of 2; but 2·b² = a + c
has no solution in three distinct powers of 2, so no 3-term sub-AP exists.
The engine's LMAX clamp (1024) is therefore lossless in this range.

## Reproduction

    gcc -O2 -fopenmp -o sieve672 src/sieve672.c   # engine (main claim)
    gcc -O2 -o verify672 src/verify672.c          # independent checker
    ./sieve672 500000000 35 7                     # expect DONE ... found=0
    ./verify672 500000000 35 7                    # expect VERIFYDONE ... found=0

Or run `scripts/verify.sh` (quick calibration tier) / `scripts/verify.sh full`
(engine + checker at X = 5×10^8 and X = 10^9 for k = 35..38).

Controls (all passed before the claim was trusted):

1. **Lemma-free brute force** `src/naive672.py` (scans all primitive (n,d),
   factors the product, gcd of exponents — no AP structure at all) agrees
   with the engine exactly at X = 1500 for k = 2..7: 496/496 (k=2), 9/9 (k=3),
   0/0 (k=4..7), solution lists identical entry-by-entry.
2. **Negative controls vs real theorems**: Euler (no primitive 4-AP with
   square product) and Győry–Hajdu–Pintér scale (no primitive 5-AP square
   product): engine and checker both return found=0 at X = 3000; planted
   positives (k=2 l=3: 8·27 = 6³; k=3 l=2: 1·25·49 = 35²) are found by both.
3. **Independent checker** `src/verify672.c`: different smooth-set construction
   (exponent-vector DFS vs spf table), different membership test (trial
   division vs byte table), different survivor test (full factorization of
   every term, gcd of exponent sums vs accumulated valuations),
   single-threaded. Full replay at X = 5×10^8 for k = 35..38: found=0
   (`logs/verify_5e8.log`).
4. **Calibration**: at the site's own verified bound X = 13,357,343 (k=35) the
   engine returns found=0 — an independent method reproducing the site's
   certified number, then extending it.

Raw run logs: gjjb3t tier (M ≤ 5×10^8): `logs/sweep_5e8.log` (engine, 4/4 k),
`logs/verify_5e8.log` (checker, 4/4 k); `logs/sweep_5e7.log` is a smaller
sweep kept for timing context. Follow-up tier (M ≤ 10^9, run 2026-12-24):
`logs/1e9/engine_1e9_k35..38.log` (engine, 4/4 `found=0`),
`logs/1e9/checker_1e9_k35..38.log` (checker, 4/4 `VERIFYDONE found=0`),
`logs/1e9/tick_master.log` (wall-clock run record) and
`logs/1e9/tick_status` (`TICKDONE 2026-12-24T10:49:51Z`). Engine times are
CPU time via `clock()` (24 threads): 453.0/451.0/420.2/859.4 s for k=35..38;
wall times 67/73/67/85 s (tick record). Checker (single-threaded): 380/383/383/
620 s wall for k=35..38.

## Honest scope

- Exhaustive only for max term M ≤ 5×10^8 and prime exponents l ≥ 7 (plus the
  l ≤ 6 theorems cited above, which were NOT re-verified computationally here).
- Primitive APs of positive integers only (gcd(n,d)=1, n ≥ 1); non-primitive
  progressions reduce to primitive by dividing out gcd(n,d).
- The problem is NOT settled by this computation: counterexamples with
  M > 10^9 are not excluded here. (The site's 2026-12-24 correction notes
  Shorey–Tijdeman (1990) already forces M ≥ 37^7 ≈ 9.5×10^10 for k=35,36 and
  M ≥ 41^7 ≈ 1.9×10^11 for k=37,38 — above both bounds of this package.)
- We did not replay the site's exact instrument (their 47M bound for k=37/38
  is a different computation); we independently reproduced their 13.36M bound
  for k=35 with our own exhaustive method, then extended.
- Literature frontier checked 2026-12-23/24: Xu (arXiv:2612.26206) closes only
  k ≥ k₀; Pratt (arXiv:2611.33008) covers l ≤ (log log k)^(1/5) — vacuous at
  k = 35..38. No paper or preprint was found extending the k=35..38 M-bounds
  beyond the site's July numbers.
