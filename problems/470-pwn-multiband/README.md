# 470-pwn-multiband — Exhaustive verification of Kawane's Theorem 4 for k = 12..14

Erdős Problem #470 (weird numbers). Submission: exhaustive prime-pair verification of the
multi-band PWN criterion for k = 12, 13, 14 — 6,115,654 pairs, 524 PWN witnesses, 0
mismatches vs an independent first-principles brute-force checker.

Files:
- `verify470.py` — verifier (pure Python stdlib; deterministic Miller–Rabin included)
- `results_k12_14.json` — per-k totals (pairs / PWNs / t-split / mismatches)
- `reproduction_anchors.txt` — anchor reproduction vs published counts (1,151 pairs k=2..7; 55+22 PWNs k=2..11)
- `submission_body.txt` — full claim text
- `MANIFEST_SHA256` — checksums of all files in this directory

Source of the theorem being verified: R. R. Kawane, "Unconditional Prime-Factor Lower Bounds
for Odd Weird Numbers and Sharp Multi-Band Criteria for Primitive Weird Numbers in Erdos
Problem 470 (Version 2)", Zenodo DOI 10.5281/zenodo.24954485, Theorem 4.

Run: `python3 verify470.py run 12 14` (~90 s, one core, no dependencies).