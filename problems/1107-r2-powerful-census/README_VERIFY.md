# README_VERIFY — reproduce the r = 2 census for Erdős #1107

Everything is stdlib-only (C via gcc, Python 3 with no packages). Expected
outputs are exact. Times measured on a 16-core Linux container (single core).

## Inputs (SHA-256)

| File | SHA-256 |
|------|---------|
| sumfull1107.c | see MANIFEST_SHA256.txt |
| r2_checks.py | see MANIFEST_SHA256.txt |
| exc_1e8.txt | see MANIFEST_SHA256.txt |
| exc_1e9.txt | see MANIFEST_SHA256.txt |
| layers_1e8.txt | see MANIFEST_SHA256.txt |
| layers_1e9.txt | see MANIFEST_SHA256.txt |

`sha256sum -c MANIFEST_SHA256.txt` must pass.

## Step 1 — build

    gcc -O2 -march=native -o sumfull1107 sumfull1107.c -lm

## Step 2 — full census at r = 2 (≈ 45 min, ≈ 250 MB)

    ./sumfull1107 2 1000000000 --one=1 --list=exc_1e9_mine.txt

Expected stdout (TSV):

    2	1000000000	1	3	67231	6	119

and `diff exc_1e9_mine.txt exc_1e9.txt` must be empty (contents: 7, 15, 23,
87, 111, 119 — one per line).

## Step 3 — anchors and cross-checks (≈ 5 min)

    python3 r2_checks.py

Expected (exact values, see logs/checks_transcript.txt):

    ANCHOR_A_powerful_count_1e8_python = 21044
    SOLVER_1e8 = 2	100000000	1	3	21044	6	119
    BRUTE_ncoins_20000 = 267
    BRUTE_exc_20000 = [7, 15, 23, 87, 111, 119]
    SOLVER_20000 = 2	20000	1	3	267	6	119
    SOLVER_exc_20000 = ['7', '15', '23', '87', '111', '119']
    NEGCTRL_one0_20000 = 2	20000	0	3	266	18	119
    SOLVER_4e7 = 2	40000000	1	3	13237	6	119

Reading: ANCHOR_A (independent Python a²b³ count) equals the solver's coin
count; BRUTE (independent Python bitset brute) equals the solver's exception
list at 2·10⁴; SOLVER_4e7 reproduces the OEIS A056828 frontier (6 terms,
largest 119); NEGCTRL shows the run is sensitive to the convention (dropping
the coin 1 changes the answer — no silent degeneracy).

## Step 4 — determinism re-run

A fresh full re-run of Step 2 on a separate invocation produced
`logs/rerun_1e9.log` (same stdout TSV line) and `logs/rerun_exc_1e9.txt`
(byte-identical to `exc_1e9.txt`; `diff` empty). Repeating Step 2 must
reproduce both exactly.

## Cross-check table (published source → ours)

| Quantity | Published source | Ours | Match |
|---|---|---|---|
| Exceptions ≤ 4·10⁷ | OEIS A056828 (Jobling 2001) | 6 / largest 119 | exact |
| Exceptions ≤ 10⁹ | (frontier was 4·10⁷) | 6 / largest 119 | extension ×25 |
| Powerful count ≤ 10⁸ | solver DFS = 21,044 | Python a²b³ = 21,044 | exact |
| Powerful count ≤ 10⁹ | solver DFS = 67,231 | Python a²b³ = 67,231 | exact |
| Exceptions ≤ 2·10⁴ | Python brute | C solver | exact (list + counts) |
