# `938-pow3ap/` — 3-term arithmetic progressions among consecutive powerful numbers (Erdős #938)

**Open problem.** Are there only finitely many 3-term arithmetic progressions (a, b, c with a < b < c, b − a = c − b) among **consecutive** powerful numbers (A001694: n = a²b³)? Friedrich Eibl's submission `rbk3h7` (VERIFIED) proves counting bounds O(X^{9/20}) for all such progressions and O(X^{2/5}) for reduced ones; the site reviewer's independent enumeration to 10¹⁴ found the same 18 progressions and left "the progressions above 10¹⁴ by an independent route" **UNCHECKED**.

## What this package contains

1. **`solver/pow3ap.c`** — deterministic C99 solver, zero dependencies, single-threaded: generate all powerful numbers ≤ X via n = a²b³, radix-sort (LSD, 8-bit, 8 passes), deduplicate, scan consecutive triples for the AP condition. `isqrt_u64` without libm; FNV-1a-64 fingerprint over the progression lines. Exit codes: 0 ok / 2 OOM / 3 bad arg.
2. **`checks/reviewer/verify938.py`** — independent stdlib-Python reviewer written blind from the claim: `anchor` mode re-derives the full enumeration to 10¹⁴; `check` mode re-validates every reported progression (powerfulness by trial division by all primes ≤ 10⁶ + perfect-square test on the residual; AP condition on consecutive triples).
3. **`run938.sh` / `run938.log`** — pipeline: anchor gate (fail-fast on `progressions=18`) → reviewer → extensions at 10¹⁷ and 10¹⁸. Full pipeline ~3.5 min on a 16-core container.
4. **Results** — `anchor-1e14.txt` (18 progressions, fingerprint `7f260e9d8e5126ec` — reproduces the published frontier and the reviewer's independent count term-by-term), `ext-1e17.txt` (62 progressions, fingerprint `547837b86f5ca7a0`, over 686,552,743 powerful numbers), `ext-1e18.txt` (152 progressions, fingerprint `3ab183772e34dbd9`, over 2,171,766,332 powerful numbers). `.err` files are the solver's stderr progress transcripts.
5. **`logs/verify938-local-rerun.txt`** — second-machine re-run of the reviewer (2026-12-26): anchor PASS (18), check PASS (62), check PASS (152).

## Honest limits

PARTIAL label: new exact finite data beyond the published 10¹⁴ frontier, closing the reviewer's stated unchecked item. The finiteness question itself remains open; the data is consistent with Eibl's bounds but proves nothing new about them.

Reproduction: `sh run938.sh`, or `gcc -O2 -o pow3ap solver/pow3ap.c && ./pow3ap 1000000000000000000`.