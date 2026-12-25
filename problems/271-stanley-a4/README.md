# Erdős #271 — Stanley sequence S(0,4) = OEIS A005487: K = 1,000,000 terms

## Claim (computational-only, PARTIAL)

Exact first **1,000,000 terms** of the greedy Stanley sequence S(0,4)
(a_0 = 0, a_1 = 4; each next term is the least x > a_i completing no
3-term arithmetic progression with earlier terms), extending the
published certified frontier a_200000 (submissions dqkrq4 and dt5vlz,
both VERIFIED 2026-12-24/25) by 5×. No asymptotic claim: the site
working report (wave8p) already proves a sharp explicit formula in the
large-seed regime; this submission contributes certified data only.

## Method

Greedy marking in C (`a4_extend.c`, single file, no dependencies):
when a term x is accepted, every reflection 2x − a_j over earlier terms
a_j is forbidden (a candidate forms a 3-AP with earlier terms iff it is
marked when considered). Forbidden set kept as a word-at-a-time bitmap
with doubling growth; output flushed every 1000 terms (crash-safe
prefix). Total work Θ(K²) bit operations; K = 10^6 completed in 5373 s
(≈ 1.5 h) on one core of the compute container (16-core quota).

## Calibration (independent anchors)

- SHA256(le64(a_0..a_20000)) =
  `845d8b86c929fdeaa48d439f9f8db717cc572de98796d9b3b001d8615f2d7923`
  — reproduces the wave8p site certificate exactly (same anchor used by
  both VERIFIED frontier submissions).
- a_200000 = 1333042839 — matches the verified frontier submissions
  dqkrq4 (VERIFIED 2026-12-25, full 200,001-term list checked) and
  dt5vlz (VERIFIED 2026-12-25).
- The first 200,001 terms of `seq1m.bin` are the exact continuation of
  the VERIFIED frontier data: any checker that validated dqkrq4's file
  validates this prefix identically.
- Output size: 8,000,000 bytes = 10^6 × 8 (uint64 little-endian).

## Reproduction

    gcc -O2 -o a4_extend a4_extend.c
    ./a4_extend 1000000 seq1m.bin
    # post-run checks:
    stat -c %s seq1m.bin                      # expect 8000000
    dd if=seq1m.bin bs=8 skip=200000 count=1 | od -An -tu8   # expect 1333042839
    head -c 160008 seq1m.bin | sha256sum      # expect 845d8b86...

## Data

`seq1m.bin` — 10^6 terms, uint64 little-endian, a_0..a_999999.
SHA256(full file) =
`10b2e52d331e149405bf1217929bb597c06fc437075cf7fe43016e5797c02f8a`.
Last term a_999999 = 23403308398. `run_log.txt` — generator progress log
(term milestones, rates, DONE line).

## Files

- `a4_extend.c` — generator (source of the run)
- `seq1m.bin` — the 10^6-term sequence (8 MB)
- `README.md` — this file
- `MANIFEST_SHA256` — checksums of all files

## Verifiability

The generator is deterministic and self-contained; a reviewer can
reproduce the entire sequence from source in ≈ 2.2 h single-core, or
verify the shipped `seq1m.bin` against the calibration anchors above in
seconds.