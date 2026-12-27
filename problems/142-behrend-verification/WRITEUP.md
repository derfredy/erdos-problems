# Erdős #142 — Independent exact-rational verification of the two lowest certified Behrend-type constants

> **Provenance box.** Claim = **PARTIAL** (verification of certified values; no new bound is
> claimed). `verify.py`, `verify_independent.py`, `correction/replay.py` and
> `checks/test_lean_core.py` are **A. S. Donahue's programs** (repo
> [0thernes/erdos-142-behrend-4c-signed-asymmetric](https://github.com/0thernes/erdos-142-behrend-4c-signed-asymmetric),
> pinned commit `98925d2`, v1.0.2 + correction 2026-12-20, checksums verified before the run):
> re-running them is a **reproduction**. `threshold_check.py` and `run_replay.sh` in this
> directory are **ours**: an independent exact-rational implementation of the certified
> threshold computation, and the replay runner. The Lewis constant is verified at the
> threshold level using the value as transcribed in Donahue's comparison table; Lewis's own
> verifier was not re-run (scope, §6). AI-assisted work under human supervision (F. D.).

## 1. Statement (exact)

For three-term arithmetic-progression-free sets, the site's problem
([erdosproblemaday.com/problem/142](https://erdosproblemaday.com/problem/142), prize $10,000)
tracks the Behrend-type constant C in

    r₃(N) ≥ N · 2^(−(C+o(1))·√log₂N).

Two certified constants below the site-verified values are the subject of this submission:

| Source | Constant C | λ (threshold input) | Claimed open interval for B(λ)=√(8·log₂(1/λ)) |
|---|---|---|---|
| A. S. Donahue, signed asymmetric construction, v1.0.2 + correction 2026-12-20 | **2.505332346** (strict grid bound) | 145129603/250000000 = 0.580518412 | (2.505332345001703, 2.505332345001704) |
| Z. Lewis, tower interpolation | **2.505331884337** | 5805185281/10¹⁰ = 0.580518528100 | (2.505331884336506, 2.505331884336507) |

Lewis's constant is the **lowest certified constant on the public record**; it is cited in
Donahue's `CLAIMS.md` comparison table, which pins Lewis's value at commit `51801158` of
[ZachL111/erdos-142](https://github.com/ZachL111/erdos-142).

## 2. The gap this submission fills (verbatim, site)

The site's own note of 16 December 2026 on problem #142:

> "Gu's 2.505333822 (14 December) and R. R. Kawane's 2.505332492 (15 December) both have
> their headline values replayed by our own exact evaluator. **A. S. Donahue's 2.505332346
> (16 December), which builds on Kawane's construction, we have not checked.**"

As of 27 December 2026 the note is unchanged, and the site's verification bundle
([pw/erdosproblemaday-verification](https://github.com/pw/erdosproblemaday-verification),
directory `142/`) contains only `kawane-v4-depth-four-tower` — no Donahue, no Lewis. No
submission on the problem page replays either constant (the 28 partial submissions cover
other directions: entropy equivalences, r₆(180) lower bounds, further constructions).
Donahue's repository HEAD is unchanged (`98925d2`, 2026-12-20) since our replay; Lewis's
repository gained new commits 24–25 December 2026 (weighted-sampling upper bounds — a
different result) but the tower-interpolation constant is unchanged (README checked
27 December 2026, commit `c016302`).

## 3. What this submission adds

1. **Exact-rational threshold verification** (`threshold_check.py`, ours): for both λ values,
   B(λ)² = 8·ln(1/λ)/ln 2 is computed with `fractions.Fraction` interval arithmetic — no
   floating point enters any decision — following the correction's recipe (z-series
   Σ zʲ/j to N=84 terms, positive remainder bounded by the geometric comparison bound
   z^(N+1)/((N+1)(1−z)); ln 2 by the same series at x=2). The rigorous interval for B² is
   checked for containment in the squared claimed endpoints.
2. **Full replay of Donahue's verification pipeline** (his programs, ours the runner):
   checksums verified; `verify.py --dump-witness --controls` (witness n=49152, 83.22 s);
   `verify_independent.py --controls` (zero-shared-code, zero-`math`, zero-float, 15.09 s);
   `correction/replay.py` (both programs agree on the 330-digit exact rational
   `3367…605877758481050157668761/9775…359360000`; "Old < 33 millionths < corrected");
   `checks/test_lean_core.py` (3 tests OK). Run 22 December 2026 in the isolated container
   `mathmining-erdos` (Python 3.10.12, `python3 -I -B`); witness dump
   `5759f145…7448` (sha256) included in `witness/w.json`.
3. **Determinism re-run** (27 December 2026): `threshold_check.py` re-executed on the same
   host; output byte-identical to the 22 December run (`logs/thresholds_rerun_20261227.log`
   vs `logs/thresholds.log`, `diff` empty).

## 4. Results vs source

| Check | Source claim | Our result | Verdict |
|---|---|---|---|
| Donahue B(λ) interval containment | (2.505332345001703, 2.505332345001704) | B² ∈ [6.276690158911733, 6.276690158911733] | PASS |
| Donahue strict grid bound | C < 2.505332346 | B < 2.505332346 (rigorous) | PASS |
| Lewis B(λ) interval containment | (2.505331884336506, 2.505331884336507) | B² ∈ [6.276687850673111, 6.276687850673111] | PASS |
| Lewis rounded value note | 2.5053318843 lies below B | confirmed rigorously | PASS |
| Ordering | Lewis B < Donahue B (stronger bound) | rigorous | PASS |
| Donahue witness pipeline | verify.py / verify_independent.py / replay.py / lean core | all exit 0; 6/6 + 6/6 negative controls rejected | PASS |

## 5. Negative controls (the checks discriminate)

- `threshold_check.py` (ours): λ+10⁻⁹ falls **outside** the claimed Donahue interval (PASS);
  the grid bound one step below (2.505332345) is **rejected** as a strict upper bound (PASS).
- Donahue's `verify.py`: 6/6 adversarial negative controls rejected (unreachable λ, tampered
  witness node, invalid affine slope, violated signed ε₊, χ out of H-range, invalid negative d₀).
- Donahue's `verify_independent.py`: 6/6 blind negative controls rejected (zero shared code).

## 6. Honest limits

- This is a **verification** submission: the certified threshold computations and the witness
  pipeline of two published constructions. No new bound, construction, or asymptotic result
  is claimed; the asymptotic constant for r₃(N) remains open.
- Lewis's own verifier (his repo is a preprint collection with per-paper checks) was **not**
  re-run; his tower-interpolation constant is verified here at the threshold level, using the
  value as transcribed in Donahue's pinned comparison table. A full replay of Lewis's paper
  checks would be a separate, larger effort.
- The replay covers Donahue v1.0.2 **including the 2026-12-20 correction** (the corrected
  comparison); the pre-correction values are superseded by the author's own correction.
- Donahue's programs are attributed above; re-running them is reproduction, not independent
  verification. The independent component is `threshold_check.py` (exact rational, our
  implementation of the correction's published recipe).

## 7. Reproduction

See `README_VERIFY.md`. One-command path: `bash run_replay.sh` (requires Donahue's repo at
`98925d2` and Python ≥ 3.10; ~10 min). Standalone threshold check (seconds, no dependencies):
`python3 -I -B threshold_check.py`.

## 8. AI disclosure

Analysis, the exact-rational implementation and the audit trail were produced with AI
assistance under human supervision (F. D., DerFredy); all mathematical claims are the cited
authors' (Elsholtz–Roth framework; Donahue; Lewis), and every check above was executed and
its transcript included (`logs/`).

## Files

- `threshold_check.py` — exact-rational threshold verification (ours).
- `run_replay.sh` — replay runner for Donahue's pipeline (ours).
- `logs/` — transcripts of the 22 December 2026 run + 27 December 2026 determinism re-run.
- `witness/w.json` — witness dump (n=49152) for `verify_independent.py`.
- `MANIFEST_SHA256.txt` — checksums of everything above.