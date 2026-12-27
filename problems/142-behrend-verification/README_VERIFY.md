# Reproducing the #142 verification

## Requirements

- Python ≥ 3.10 (stdlib only; `threshold_check.py` uses `fractions.Fraction`, no third-party
  packages, no floating point in any decision).
- For the full pipeline replay: A. S. Donahue's repository at pinned commit `98925d2`
  (v1.0.2 + correction 2026-12-20), cloned read-only.

## 1. Threshold check (seconds, standalone)

    python3 -I -B threshold_check.py

Expected: `RESULT: ALL CHECKS PASS` (7 checks, including 4 discriminating controls).
Compare against `logs/thresholds.log` (22 Dec 2026 run) — output is deterministic; the
27 Dec 2026 re-run in `logs/thresholds_rerun_20261227.log` is byte-identical.

## 2. Full pipeline replay (~10 min)

    # layout expected by run_replay.sh:
    #   /opt/mathmining/problems/142/erdos-142-behrend-4c-signed-asymmetric/   (Donahue @ 98925d2)
    #   /opt/mathmining/problems/142/threshold_check.py                         (this directory)
    #   /opt/mathmining/results/142/                                            (output)
    bash run_replay.sh

Steps executed (each logged, exit codes recorded in `logs/run.log`):

1. `sha256sum -c CHECKSUMS.sha256` — Donahue's own checksums, verified first.
2. `verify.py --dump-witness w.json --controls` — witness n=49152 + 6 adversarial controls.
3. `verify_independent.py w.json --controls` — zero-shared-code blind verifier + 6 controls.
4. `correction/replay.py` — cross-check of both programs' exact rational output.
5. `checks/test_lean_core.py` — Lean-core unit tests (3 tests).
6. `threshold_check.py` — the exact-rational check from step 1.

Environment used for the reference run: isolated container `mathmining-erdos`
(Python 3.10.12, no runtime network, `python3 -I -B`), 22 December 2026 18:16–18:26 UTC.

## 3. What "pass" means here

- The witness pipeline verifies Donahue's certified construction (zero-float certificate,
  n=49152 discretisation) — reproduction of the author's programs.
- `threshold_check.py` independently confirms, in exact rational arithmetic, that
  B(λ) = √(8·log₂(1/λ)) lies in the claimed open interval for both the Donahue and the
  Lewis λ values, with controls that fail on perturbed inputs.
- No new bound is claimed; see `WRITEUP.md` §6 for scope and limits.

## Files

| File | Role |
|---|---|
| `WRITEUP.md` | statement, gap evidence, results vs source, honest limits |
| `threshold_check.py` | exact-rational threshold verification (ours) |
| `run_replay.sh` | pipeline replay runner (ours) |
| `logs/` | transcripts: `run.log`, `first.log`, `second.log`, `replay.log`, `thresholds.log`, `lean_core.log`, `thresholds_rerun_20261227.log` |
| `witness/w.json` | witness dump (n=49152), sha256 `5759f145…7448` |
| `MANIFEST_SHA256.txt` | checksums of all files |