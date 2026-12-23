# Erdős #302 — Independent verification of the lower-bound proof (audit trail)

**Label: independent audit trail + second read. No new bound is claimed.**
Date: 2026-12-23 · Author: DerFredy (l13ndr3@gmail.com) · via Hermes Agent.

## 1. Exact statement verified

Let g(N) be the largest subset of the odd numbers and (N/2, N] with no distinct
a, b, c and 1/a = 1/b + 1/c, and g_I(N) the same with odd numbers in NI forbidden,
for an interval I inside (1/4, 1/2). Then

    g(N) − g_I(N) ≥ exp(−37)·|I|^(5/4)·N   for all large N.

Source of the proof: github.com/davidautentico/erdos_problems_from_jaen,
main = `8b06c4e` (2026-12-22T21:49:35Z), files `problems/302/proofs/{odd,lower,middle,rate}.md`
and `problems/302/code/{middle,odd,check,paths}.py`. The four proof files are
**byte-identical to `d3018a0`**, the commit reviewed in submission 787j6q
(VERIFIED 2026-12-23); verified by diff at audit time.

## 2. What was already known (open references)

- Submission `rh63r5` (PARTIAL, reviewed 2026-12-22 at `0dd6606`): the site
  checked the reduction, the prime-count profile, the early/late-pair bounds
  ("we get 0.294, under the stated 0.30"; "A = 2.2392 and
  A − 0.825 − 1.1·0.37 = 1.0072"), the two-variable sieve "including its error
  term 2J^(−1/7)", and ran odd.py. Its **"Not checked"** list, verbatim:
  "Khanukov's proof; the author's alternative route through rate.md; the
  Mertens-type bound log z ≤ P(z) ≤ e^6·log z as proved in rate.md (it agrees
  with standard estimates); **middle.py**."
- Submission `787j6q` (VERIFIED, reviewed 2026-12-23 at `d3018a0`): the added
  appendix (uniform tail cover) removes the dependence on the unrefereed
  truncation theorem; the appendix was checked "line by line ... We found no
  gap", including "D·log D = 0.05123 > D − 1" and "B = 0.694, C = 0.379,
  B + C = 1.073 > 1". Its **"Not checked"** list, verbatim: "Sections 2 to 4
  were not re-derived again; our 22 December review did that and found no gap.
  The second conclusion (omitted even numbers) cites the Maier–Tenenbaum
  close-divisor theorem; we did not open the paper. The explicit rate in
  rate.md was not checked."

## 3. What this submission adds

1. **middle.py executed** — the item the 22 December review left unchecked.
   `bounds()` prints "Rational checks passed." (exact `Fraction` arithmetic),
   covering the two inequalities cited in middle.md §4:
   `A − 0.825 − 1.1·0.37 > 1.006` and `55·811·log(1.015) − 0.825·900 < −77`.
   `group()` experiments hold for n ∈ {10⁴, 10⁵, 10⁶} × z ∈ {2, 7, 31},
   including the independent divisor-pair reconstruction assertion.
2. **odd.py re-run** — exact match with the site's numbers: at N = 10⁶,
   `retained = 659042`, `upper_removed = 37` (site: "keeps 659042 numbers
   after 37 upper omissions").
3. **check.py executed** — `exponents()`: b+c = 1.0092302… > 1.0092 and
   rare = 0.0069281… > 0.00692 (supports middle.md §3); `check(n)` for
   n = 1..48 passes, including the inclusion–exclusion encoding for n ≤ 24
   (`base**optimum ≤ z < base**(optimum+1)`).
4. **lower.md §5–§6 and middle.md §4 re-derived** (the sections the 23
   December review did not re-derive): sieve structure, summation arithmetic,
   martingale interface, late-witness chain. All constants independently
   recomputed at 60-digit precision before any verdict.
5. **Three implicit constants of lower.md §5 derived explicitly** (new;
   stated in neither review):
   - `126/192 = 3·6·7/192`: G = P(d ≤ D₀)/V with d = ∏_{p∈S} p, S the
     independent inclusion set; E[log d] ≤ 3Σ log p/p ≤ 18 log Y (§2);
     Markov with threshold log D₀ = (log J)/7 (D₀ = J^{1/7}) and
     log Y = (log J)/192 (Y = J^{1/192}, §3) gives P(d ≥ D₀) ≤ 126/192,
     hence G ≥ (11/32)/V.
   - The factor `4` in V ≤ 4P(min(Y,Z))^{−2}exp(...): the sieve runs over odd
     primes; ∏_{odd p≤Z}(1−1/p)² = (P(Z)/2)^{−2} = 4P(Z)^{−2}, i.e. 4 =
     (1−1/2)^{−2} from excluding p = 2.
   - The implicit condition `J ≥ 2⁴² = 4398046511104`:
     (1+2J^{−1/7})·(32/11) ≤ 3 ⟺ J ≥ 64⁷. Asymptotically harmless.
     Note: §5's closing sentence cites "Since G ≥ 1"; the bound actually used
     is G ≥ (11/32)/V — true but insufficient alone; flagged as a wording
     clarification, not an error.
6. **Appendix A independently verified line by line** (first audit pass),
   corroborating the site's 23 December check: B + C = 1.0732 > 1,
   D·log D − (D−1) = 0.00123 > 0 (D = 21/20).

## 4. Results vs source (row by row)

| Check | Site review (source) | This audit | Match |
|---|---|---|---|
| odd.py N=10⁶ | "keeps 659042 numbers after 37 upper omissions" | retained=659042, upper_removed=37 | exact |
| A − 0.825 − 1.1·0.37 | "We recomputed A = 2.2392 and ... = 1.0072" | 1.0072 (60-digit) + bounds() Fractions | exact |
| Early-pair sum | "we get 0.294, under the stated 0.30" | 0.2907 < 0.30 (60-digit) | consistent (both < 0.30) |
| D·log D vs D−1 (D=21/20) | "D·log D = 0.05123 > D − 1" | 0.05123 − 0.05 = 0.00123 > 0 | exact |
| Appendix B+C | "B = 0.694, C = 0.379, B + C = 1.073 > 1" | B+C = 1.0732 > 1 | exact |
| middle.py | "Not checked" (22 Dec review) | bounds() passes; group() to 10⁶ | new coverage |
| Sieve constants | sieve checked "including its error term 2J^(−1/7)" | 126/192, 4, J ≥ 2⁴² derived | new clarification |

## 5. Negative controls

The author's scripts carry built-in assertions that act as tamper controls:
`group()`'s independent divisor-pair reconstruction must reproduce the triple
enumeration exactly; `odd_test` requires kept ≥ baseline and no surviving
triple; `check()` pins the inclusion–exclusion encoding against the exact
cover optimum. All passed. Version pinning: every executed file is
sha256-pinned (see MANIFEST_SHA256.txt); the executed copies were diffed
against the current main at audit time (byte-identical).

## 6. What is ours and what is not (attribution)

- The proof, the code, and the finite experiments are **David Rosa's**
  (declared on his submission pages: developed with OpenAI Codex (GPT-6);
  "No personal verification by David Rosa or human peer review is claimed").
- The site reviews (rh63r5, 787j6q) are by the site's referee seat.
- **This submission is an audit trail**: we re-derived the quantitative chain,
  executed the author's code, and derived three implicit constants. We claim
  no new bound, no new result, and no priority.

## 7. Honest limits (out of scope, declared)

- The **explicit rate in rate.md** was not checked (nor requested by the
  author: "no verification of the quantitative rate in kh2gmh is requested").
  We verified only that the main chain does not depend on rate.md.
- The **Maier–Tenenbaum (1984) paper** was not opened; it is used only for
  the second conclusion (omitted even numbers) and is peripheral.
- The **Mertens-type bound** log z ≤ P(z) ≤ e⁶·log z: agrees with the standard
  Mertens estimates; we did not audit rate.md's proof of it.
- Standard probabilistic lemmas (martingale/Ville, Poisson coupling) were
  checked in their application and constants, not re-proven line by line.
- No formal verification (Lean/Coq): written proof + machine-checked
  arithmetic and finite experiments only.
- `frontier.md` (upper-bound direction, submission hkw8dj) is a separate
  conditional claim and is not verified here.

## 8. How to check

See `README_VERIFY.md`: download the pinned files, run the three scripts,
compare against `logs/`. Execution environment used for the audit: isolated
container (Linux, Python 3), ~10 s total.

## 9. AI disclosure

Audit conducted with the Hermes Agent framework (open-source agent framework),
model qwen4 via custom provider. The verification scripts executed are the
author's (sha256-pinned above); the audit reports in our working repository
were drafted with AI assistance and reviewed arithmetically at 60-digit
precision before any verdict was recorded.
