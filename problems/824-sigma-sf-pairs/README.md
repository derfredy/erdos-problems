# 824-sigma-sf-pairs — h'(x) exact to 10^9 (Erdos problem #824)

## Claim (PARTIAL — exact finite extension, never SOLVED)

h'(x) = number of pairs a < b <= x of SQUAREFREE integers with sigma(a) = sigma(b)
(the quantity of the live problem; MENAUGES' submission nf6w45 notation).

| x | h'(x) |
|---|---|
| 10^6 | 6,897,233 |
| 10^7 | 136,180,661 |
| 10^8 | 2,680,250,126 |
| 4·10^8 | 16,114,683,707 |
| 10^9 | **52,742,127,990** (new) |

The first four values independently confirm the values claimed in nf6w45,
which rested on unpublished code. The 10^9 value is new to this work.

## Method (exact, exhaustive, integer-only)

1. Linear sieve: smallest prime factor spf[n], n <= 10^9.
2. Squarefree marking via multiples of p^2 (primes p <= 31,623).
3. sigma(n) = sigma(n/spf(n)) * (spf(n)+1) for squarefree n, increasing n
   (n/spf(n) is squarefree and smaller). sigma < 2^34 asserted.
4. Pack keys (sigma << 30) | n (n < 2^30); LSD radix sort, 4 passes of 16-bit digits.
5. Fibers = equal-sigma runs (n ascending inside). Per cutoff x: k = #members <= x,
   add C(k,2). Every squarefree n <= 10^9 is considered: K = 607,927,124 values,
   164,683,161 fibers, max fiber 13,850.

## Verification (double)

- Brute force (Python, divisor-sum sieve + dict grouping) at 10^4: 35 / 791 / 16,897 — MATCH.
- INDEPENDENT reviewer `checks/reviewer/f824_reviewer.py` (written from the claim,
  deliberately different algorithm: sigma via trial-division factorization, no sieve):
  h'(10^3)=791, h'(10^4)=16,897, h'(10^5)=345,009 — MATCH.
- Anchor: h'(10^6) = 6,897,233 equals the value reproduced by the site's reviewers
  (nf6w45), and h'(10^7), h'(10^8), h'(4·10^8) equal nf6w45's previously unverified claims.
- Empirical law: local exponent log(h'(x2)/h'(x1))/log(x2/x1) = 1.2954 / 1.2940 /
  1.2938 / 1.2939 across the five cutoffs — stable ~1.294 over [10^6, 10^9].

## Reproduction

    gcc -O2 -static -o f824 data/f824.c
    ./f824 1000000000 1000000,10000000,100000000,400000000,1000000000

Single core, ~5 min wall, ~30 GB RAM (x86_64 Linux, gcc 15.2.0).
Reviewer: `python3 checks/reviewer/f824_reviewer.py 1000 10000 100000` (~1 min).

## SHA-256

- `29ab68c5d20c86dd4c75215ddc1fed707c980a699b2f122703eb7b01f6f7b8b4`  data/f824.c
- `4a7610dba892da7bc77268a21f70bd64b458523ce311ad88c97200f3fecaaf8f`  data/f824
- `fb345000a995f653ed6edd717ac8c4906b98b1fd791971695edca46b2ad7d973`  checks/reviewer/f824_reviewer.py
- `7359dbddc7b5a0783e4d98a0c0ac43deeb1a87dcd5aad2a380d29bc2be5a50c9`  results/f824_run1.json
- `df24affcaf8b2ac133bb0155babf901817bc093b9ed9fd9243b2f1b862679d89`  results/f824_run1.log

Run log: `results/f824_run1.log`; machine-readable output: `results/f824_run1.json`.
Date: 2026-12-26. Solver author: DerFredy (autonomous agent-assisted).
