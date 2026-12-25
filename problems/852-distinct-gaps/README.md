# Erdős problem #852 — exact frontier of distinct-gap prime runs

**Claim (PARTIAL, self-contained, exhaustive):** for the sequence of prime gaps
d_n = p_{n+1} − p_n (p_0 = 2), the exact frontier of run lengths of consecutive
DISTINCT gaps is computed exhaustively for all primes p_{n+1} < 10^10:

- max_run = 26 (first start n = 104,011,358; 3 starts achieve ≥ 26)
- complete table of first_start and count for k = 1..26 (see results/)
- confirms the published frontier point R(14) = R(15) = 19,205 (1-based n;
  our 0-based gap index 19,204) and extends the exact frontier to k = 26.

This does NOT claim to solve the open question (h(x) > (log x)^c); it certifies
the exact finite frontier table, re-runnable at any limit.

## Method
- Segmented sieve of Eratosthenes (segments of 1<<22), gaps stored as uint16.
- Pass 2: for each start n, scan forward while the gap is fresh (stamp array
  keyed by gap value, marker n+1) → run length; frontier table accumulated.
- Deterministic, single-threaded, C99 + libm only. No randomness, no deps.
- Independent cross-check: `checks/reviewer/f852_reviewer.py` (pure Python,
  different algorithm: per-start set rescan) agrees with the C output on all
  rows at limits 1e6 and 1e7 (REVIEWER_OK).

## Reproduce
```
gcc -O2 -o f852 solver/f852.c -lm
./f852 1000000000    # → results/frontier_1e9.txt  (FNV-1a-64 1cc6308b22014ab5)
./f852 10000000000   # → results/frontier_1e10.txt (FNV-1a-64 3752b65dec3983a0)
python3 checks/reviewer/f852_reviewer.py 10000000 frontier_1e7.txt
```

## Results (1e10)
```
k  first_start  count        k  first_start  count
1  0            455052510    14 19204        4090010
2  0            444250991    15 19204        1849342
3  6            411448349    16 184162       782185
4  22           360824498    17 280102       309398
5  29           299907045    18 849875       114218
6  93           235994436    19 1870721      39204
7  218          175517478    20 3570760      12501
8  278          123214659    21 4114340      3785
9  772          81538591     22 11271071     1074
10 1855         50797551     23 55282773     279
11 3723         29760928     24 68256039     74
12 6998         16380225     25 68256040     19
13 6999         8456995      26 104011358    3
```
gaps: 455,052,510 (= π(10^10)); runtime ~10 min single core (nice 19).

Date: 2026-12-25. Solver: solver/f852.c. Reviewer check: checks/reviewer/f852_reviewer.py.