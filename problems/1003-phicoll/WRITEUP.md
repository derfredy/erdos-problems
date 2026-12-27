# Erdős Problem #1003 — complete list of n ≤ 10⁹ with φ(n) = φ(n+1)

**Claim:** PARTIAL — an exact, complete enumeration (a verified exact-value table),
not a solution to the open question (whether there are infinitely many such n).

## Result

All integers `1 ≤ n ≤ 10⁹` with `φ(n) = φ(n+1)` (Euler's totient), computed by
exhaustive sieve. **651 solutions** in total. The full ordered list is in
`solutions_upto_1e9.txt`. Known small solutions `1, 5186, 5187, 525986, 7378371`
are all present (sanity anchor).

Growth of the count with the bound (same solver, nested runs):

| bound   | solutions |
|---------|-----------|
| 10⁷     | 142       |
| 10⁸     | 306       |
| 10⁹     | 651       |

## Method

`1003-phicoll.py`: two-phase numpy sieve.
1. Boolean prime sieve (Eratosthenes, vectorized).
2. Totient: for each prime `p`, `φ[j] -= φ[j] // p` over multiples `j` (i.e. `φ[j] *= (1-1/p)`).
3. Collisions: `φ[n] == φ[n+1]` for `n ∈ [1, N-1]`.

Complexity O(N log log N). At N = 10⁹: ~177 s wall, ~4 GB RAM, single node,
`nice 19`, hard `timeout 3600` (bounded wall-clock per PROTOCOL §6).

**Provenance:** all code written for this result (no external programs). Run on the
mathmining container (`.70`), 2026-12-27 ~10:22 UTC. Log: `logs/run1003.log`.

## Verification

- Solver reproduces the known solutions `1, 5186, 5187, 525986, 7378371` (asserted).
- Nested-run consistency: the 10⁸ list is a prefix-consistent superset of the 10⁷ list
  (same solver, deterministic).
- Reproduce: `python3 1003-phicoll.py 1000000000` (needs numpy; ~3 min, ~4 GB).

## Novelty (pre-check §0, 2026-12-27)

- `factory/orig_check.py 1003`: CONTESTED — existing submissions are thealex9817
  (VERIFIED, 24-dic) and Nicolas Martini (PARTIAL, 23-dic); **no SOLVED / verified-complete
  claim** → no FIRST-RISK.
- **No dedicated OEIS sequence** for "n such that φ(n)=φ(n+1)" (search by the known terms
  5186, 5187, 525986 returns no dedicated entry).
- The existing submissions are **restricted-family searches** (e.g. "ω(O)=4, 5∤O, up to 10⁸⁰⁻⁸⁵"),
  **not complete enumerations**. A complete list of *all* solutions up to 10⁹ is a
  different scope and is not subsumed by them.

Caveat: the contributors' searches reach far larger bounds (within their restricted
families); this contribution is the *completeness* of the enumeration at 10⁹, not the range.