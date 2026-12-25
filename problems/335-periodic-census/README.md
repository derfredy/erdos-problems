# #335 — Exhaustive census of purely periodic sumset-equality pairs (q ≤ 20)

Extends the finite census published at erdosproblemaday.com/problem/335
(working report wave 5v, July 2026: exhaustive through q=12) to **q = 13..20**,
with identical definitions and identical columns.

## Definitions

For each modulus q: every ordered pair of NONEMPTY residue subsets S,T of Z/qZ
with |S|+|T| ≤ q (ordered, residue-labelled, no quotienting), testing the cyclic
sumset equality |S+T| = |S|+|T| (mod q). Per q, five counts:

- c1 — all equality pairs
- c2 — ... with density sum < 1 (|S|+|T| < q)
- c3 — ... with density sum = 1 (|S|+|T| = q)
- c4 — ... with Stab(S) ∩ Stab(T) = {0} (no nonzero common period shift)
- c5 — ... with Stab(S+T) = {0} (aperiodic sum support)

where Stab(X) = {g in 1..q-1 : X+g = X mod q}.

## Results

Full table (q=1..20, all five columns) in `results.json`; q=1..12 rows are the
calibration block (must equal the published table), q=13..20 the extension:

    q=13: 11388572 / 1094444 / 10294128 / 11388572 / 1094444
    q=14: 42268184 / 2380028 / 39888156 / 42262892 / 2234792
    q=15: 159540900 / 4914500 / 154626400 / 159540750 / 4774950
    q=16: 610697168 / 10663232 / 600033936 / 610675968 / 10131456
    q=17: 2353297522 / 21919494 / 2331378028 / 2353297522 / 21919494
    q=18: 9119278512 / 48856464 / 9070422048 / 9119199996 / 46708488
    q=19: 35436453120 / 101150756 / 35335302364 / 35436453120 / 101150756
    q=20: 138050272966 / 224705050 / 137825567916 / 138050008400 / 218858400

## Method

`q335_enum.c` — static C, no dependencies. Subsets as q-bit masks (uint64,
q ≤ 20); cyclic sumset = OR of rotations of T over the elements of S; equality
test = popcount. Stab masks precomputed for all 2^q masks (O(2^q · q)).
Fork-parallel over contiguous S ranges: 14 workers, parent aggregates.
q=13..20 completed in 14m51s wall on a 16-core container (~250 billion pairs).

## Verification

1. **Calibration** — the same binary reproduces the published q=1..12 table
   exactly: all 60 values (12 moduli × 5 columns). Definitions were first
   validated independently in Python (q=4..8, column c1) before the C port.
2. **Serial == parallel** — q=13 gives identical counts with 1 worker and
   with 14 workers.
3. **Prime-q closed form** (site report, independent check #3):
   c3(q) = Σ_{k=1}^{q-1} (C(q,k)² − q·C(q,k)) — matched exactly for
   q = 13, 17, 19.
4. **Prime-q structure** — for prime q the only shift-invariant subsets are
   ∅ and Z/qZ, both excluded by |S|+|T| ≤ q, hence c4 = c1 and c5 = c2 must
   hold; verified for q = 13, 17, 19.
5. **Growth consistency** — c1(q+1)/c1(q) → 4 (3.71 at q=14 ... 3.90 at q=20),
   consistent with the 4^q scale of the full pair space.

## Reproduction

    gcc -O2 -static -o q335_enum q335_enum.c
    ./q335_enum cal                     # q=1..12 — must match the published table
    ./q335_enum run 13 20 14 <outdir>   # extension (nw=1 for serial)

## Scope

Finite-data extension only (claim type: PARTIAL). The open problem — the
uniform density criterion for eventually periodic pairs — is untouched,
exactly as in the published report.