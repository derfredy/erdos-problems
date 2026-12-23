# README_VERIFY — reproduce the #302 verification run

Everything here is read-only with respect to the author's repository: you
download pinned copies of his files and run them. No modification of the
upstream repo is involved or needed.

## 0. Prerequisites

- Python 3.9+ (the scripts use `Fraction` with decimal strings; audited on
  Python 3.10 in an isolated Linux container).
- No third-party dependencies. Total runtime: ~10 seconds.

## 1. Pinned upstream files

Repository: `davidautentico/erdos_problems_from_jaen`, branch `main`,
commit `8b06c4e` (2026-12-22T21:49:35Z). The four proof `.md` files are
byte-identical to commit `d3018a0` (the version reviewed in submission
787j6q, VERIFIED) — confirm with the diff command below.

Raw URLs follow the pattern:
`https://raw.githubusercontent.com/davidautentico/erdos_problems_from_jaen/8b06c4e0346be0b50dea34adcc7bdf05ccc53617/problems/302/<dir>/<file>`

SHA-256 of the executed copies (verified identical to main at audit time):

| file | sha256 |
|---|---|
| `code/middle.py` | `55696e90e347d36055a3453fe2de0a6ffaf93c499261524d4f41e56ce4cb023c` |
| `code/odd.py` | `a99af191bb355fd7e1c4d01b7aae753479ac4bc6ebd7aeb00c5bf9fd60caef8a` |
| `code/check.py` | `a9732ae560b0cc7d070067e80ee90aad9f149bf13a81ae6c84be37f77fc2c7b9` |
| `code/paths.py` | `7d17b46636c970e730137152c5349b4037aa9050709868ba7e48cf065475bf8a` |

Proof files (for reading; not executed):

| file | sha256 |
|---|---|
| `proofs/odd.md` | `f77c350641a1839582cc37631e637633b068c0b4af17dc486a173c00cb302de3` |
| `proofs/lower.md` | `7fba21a30c58c5588ac12baafd69954fd0fc2f5a9699d1db22e618b0a08efe7a` |
| `proofs/middle.md` | `78ea8bc2c591688f9c91ab3909d380237a9dc46a453eb6f39276ef20507607e2` |
| `proofs/rate.md` | `3a7420e3ee47b8b140aa5bb6a93bd691eb3e55e50358aa89872a2b6a4b4ff932` |
| `proofs/frontier.md` | `741c9c2c6ce29dd899198546e0ed6822211cbe73bfd6ab9549d9751aedaade80` |

## 2. Download and verify hashes

    mkdir 302verify && cd 302verify
    BASE=https://raw.githubusercontent.com/davidautentico/erdos_problems_from_jaen/8b06c4e0346be0b50dea34adcc7bdf05ccc53617/problems/302
    for f in middle odd check paths; do curl -s "$BASE/code/$f.py" -o "$f.py"; done
    sha256sum -c <<'EOF'
    55696e90e347d36055a3453fe2de0a6ffaf93c499261524d4f41e56ce4cb023c  middle.py
    a99af191bb355fd7e1c4d01b7aae753479ac4bc6ebd7aeb00c5bf9fd60caef8a  odd.py
    a9732ae560b0cc7d070067e80ee90aad9f149bf13a81ae6c84be37f77fc2c7b9  check.py
    7d17b46636c970e730137152c5349b4037aa9050709868ba7e48cf065475bf8a  paths.py
    EOF

## 3. Run

    python3 middle.py   # bounds() + group() experiments, n up to 10^6
    python3 odd.py      # odd_test(n) for n in {10^3,...,10^6}
    python3 check.py    # exponents() + check(n) for n in 1..48

Expected output (full logs in `logs/`):

- `middle.py`: first line `Rational checks passed.`, then a table over
  n × z with columns `N Z additions triples middles multi_scale same_pairs
  cross_pairs retained` (e.g. for N=10⁶, z=31: `1000000 31 24857 10997218 ...`).
- `odd.py`: one row per n; the N=10⁶ row ends with `37 659042`
  (upper_removed, kept) — the same numbers the site review reports.
- `check.py`: `B+C, rare exponent (rounded)` then
  `1.0092302793544659 0.006928127543843555`, then `Done.`

## 4. Cross-checks against the site

- odd.py N=10⁶: `kept = 659042`, `upper_removed = 37` — site review of
  submission rh63r5: "at N = 10^6 it keeps 659042 numbers after 37 upper
  omissions". Exact match.
- middle.py bounds(): the exact-Fraction checks include
  `A − 0.825 − 1.1·0.37 > 1.006` and `55·811·log(1.015) − 0.825·900 < −77`;
  the site recomputed `A = 2.2392`, `A − 0.825 − 1.1·0.37 = 1.0072`. Match.
- check.py exponents: `b+c = 1.00923 > 1.0092`, `rare = 0.0069281 > 0.00692`
  (middle.md §3 constants, including `0.99·0.0069 > 1/150`).

## 5. Not covered by this run

- `paths.py::certificate()` requires the compiled C++ `band` binary and backs
  an "extra omission density" claim not used by the audited chain; it was not
  run. `band.cpp`/`band_test.py` are in the repo but out of scope.
- The explicit rate in rate.md and the Maier–Tenenbaum paper: out of scope
  (declared in WRITEUP.md §7).
