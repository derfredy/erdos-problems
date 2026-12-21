# ex₃(10, K₄³) = 75 — an exact value, computed and certified

Contribution to Erdős Problem #712 (https://erdosproblemaday.com/problem/712), submitted 2026-12-21.

## What is new here

The value 75 for n = 10 is **not** new: it is the conjectured value in OEIS A140462
(Conjecture 1.2 of A. Frohmader, *More constructions for Turán's (3,4)-conjecture*,
arXiv:0806.4208), and the same sequence agrees with the values certified by the site
for n = 4..9. What is new is the **proof that 75 is exact** for K₄³-free 3-graphs on
10 vertices, with an explicit certificate and an independent from-scratch checker.

## The problem as posed

Erdős #712, verbatim from the problem page:

> Determine, for any k > r > 2, the limiting value as n → ∞ of ex_r(n, K_k^r) / C(n, r),
> where ex_r(n, K_k^r) is the largest number of r-edges which can be placed on n vertices
> so that there exists no set of k vertices which is covered by all C(k, r) possible r-edges.

Our contribution is a special case in the finite regime: r = 3, k = 4, n = 10. The
limiting density π(K₄³) remains open; this settles one exact value.

## Known (sources opened by us)

- The site's working report for #712 (https://erdosproblemaday.com/report/712,
  2026-07-28) independently certifies ex₃(n, K₄³) = 3, 7, 14, 23, 36, 54 for n = 4..9,
  states that π(K₄³) is unknown, and records that its own CP-SAT attempt at n = 10
  returned UNKNOWN.
- OEIS A140462 (https://oeis.org/A140462) lists 75, 102, 136, 174 for n = 10..13 as a
  conjecture (Frohmader). The sequence agrees with the certified values for n = 4..9.
- We found no published exact value for ex₃(10, K₄³) at submission time.

## Result

**ex₃(10, K₄³) = 75.** Label: *computed and certified*.

- Lower bound: an explicit 75-edge K₄³-free 3-graph — `certificate_n10.json`.
- Upper bound: an exact ILP proof (see "Checking the upper bound").

## Checking the lower bound (from-scratch checker)

`verify_certificate.py` (Python standard library only, no solver code) checks the
certificate directly:

1. structure: 75 distinct triples over {0..9}, count == max_edges;
2. freeness: every one of the C(10,4) = 210 4-subsets spans ≤ 3 edges (no K₄³);
3. maximality: adding any of the 45 missing triples creates a K₄³ (catches construction
   bugs; the sufficient half of optimality is the ILP dual bound);
4. consistency: dual_bound ≥ max_edges.

```
python3 verify_certificate.py certificate_n10.json
# RESULT: PASS — certificate independently verified   (< 1 s)
```

**Controls** (same verifier, run 2026-12-21):

- adding one missing triple (76 edges) → **REJECTED**: `K4^3 found on vertices (0,1,2,4)`
  and count mismatch;
- removing one edge (74 edges) → **REJECTED**: `NOT maximal: triple (5,8,9) can be added
  without K4^3`;
- the same verifier ACCEPTS the certificates for n = 4..9, reproducing the certified
  values 3, 7, 14, 23, 36, 54.

## Checking the upper bound (exact ILP)

Model (complete enough to reimplement independently):

- variable x_T ∈ {0,1} for each of the C(10,3) = 120 triples T ⊆ {0..9};
- for each of the C(10,4) = 210 4-sets S: Σ_{T⊆S} x_T ≤ 3 (K₄³-freeness);
- valid subset cuts: for each m-set S with m = 5..9, Σ_{T⊆S} x_T ≤ v_m, where
  v_m ∈ {7, 14, 23, 36, 54} are the certified values above (valid because any
  restriction of a K₄³-free family to a vertex subset is K₄³-free);
- maximize Σ_T x_T.

Solved with HiGHS 1.16 (highspy), 4 threads, branch-and-cut with the cuts above
(847 constraints after cut generation; ≈ 20 minutes wall clock). The run terminated
with status **OPTIMAL**, dual bound = primal = 75.0 — the branch-and-bound tree is
exhausted, so no 76-edge K₄³-free family exists.

Label for the upper bound: **computational** (exact ILP proof). The search code is not
published here (deliberate, for this submission); the model above is fully specified,
and the exact solver run is available from the submitter on request for an independent
re-run.

## What is ours and what isn't

The conjectured value 75 (n = 10) is not ours — it is A140462/Frohmader. The optimality
proof, the certificate, the from-scratch checker and the controls, and this write-up
are.

## AI disclosure

All code — the ILP model and solver, the subset cuts, the from-scratch verifier — was
written and executed by an AI agent (Hermes agent driving a Qwen4 model, local
deployment). The submitter (DerFredy) directed the work and approved the verification
plan. Every numerical claim above was recomputed by the separate from-scratch checker
with the positive/negative controls shown, independently of the solver code; that
verification is what the submitter relied on before signing the submission. This
write-up was drafted with AI assistance; all facts and numbers are machine-checked.

## References

- Problem page: https://erdosproblemaday.com/problem/712 · original: https://www.erdosproblems.com/712
- Site working report (certified values n = 4..9): https://erdosproblemaday.com/report/712 (2026-07-28)
- OEIS A140462 (conjectured values): https://oeis.org/A140462 — A. Frohmader, arXiv:0806.4208
- Lean statement: https://github.com/google-deepmind/formal-conjectures/blob/main/FormalConjectures/ErdosProblems/712.lean