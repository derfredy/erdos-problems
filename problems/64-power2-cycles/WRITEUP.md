# Erdős #64 — Independent reconstruction and verification of the k = 7 upper-bound witnesses

**The bounds f(7) ≤ 18,513,950 (cubic) and f_{δ≥3}(7) ≤ 18,509,881 (minimum degree ≥ 3) are
Kawane's** (Zenodo v7.0, DOI [10.5281/zenodo.25365292](https://doi.org/10.5281/zenodo.25365292);
site submission [2pve3s](https://erdosproblemaday.com/submission/2pve3s), 18 Dec 2026, verdict
PARTIAL). **The reconstruction, the 466/467 MB edge export, the dual-instrument verification and
the audit trail presented here are this submission's** — a first third-party reconstruction of the
k = 7 witnesses, which the site's own reviews state it had not run:

> "We did not run it. That needs the 133 MB archive and an export of an 18.5-million-vertex
> graph." — review of 2pve3s, 18 Dec 2026
>
> "…group-orbit data that we have not rebuilt." — review of 7 Dec 2026

This submission runs exactly that reconstruction, end to end, and publishes the receipts.

---

## 1. Statement (exact)

Erdős–Gyárfás conjecture ([erdosproblems.com/64](https://www.erdosproblems.com/64)): every graph
in which each vertex has at least three neighbours has a cycle whose length is a power of 2.

The site's yardstick version (full write-up, 29 Nov 2026): the smallest minimum-degree-3 graph
avoiding cycle lengths {4, 8, 16} — Tušar's 72-vertex graph, against Marszałek's 73.

What this submission addresses is the parameterised upper-bound witnesses for k = 7. For
k ≥ 2 let L_k = {4, 8, 16, …, 2^k}; here L_7 = {4, 8, 16, 32, 64, 128}. Define

- f(k) = the least order of a **cubic** graph with no cycle of length in L_k;
- f_{δ≥3}(k) = the least order of a graph with **minimum degree ≥ 3** with no cycle of length in L_k.

Kawane's k = 7 witnesses (base graph S(313) over PGL(2,313), orbit data):

| witness | quantity | n (order) | min cycle length in expanded graph |
|---|---|---|---|
| S(313) cubic, gadget H_7 | f(7) ≤ | 18,513,950 | 129 (> 128) |
| S(313) min-deg-3, gadget H_8* | f_{δ≥3}(7) ≤ | 18,509,881 | 129 (> 128) |

plus three further cubic witnesses at larger orders (19,164,990 / 20,150,250 / 65,164,770) that
do not carry the bounds. **Relation to the problem as posed: none of these is a solution.**
They are upper-bound witnesses; the conjecture itself is untouched (a counterexample would still
have to avoid *every* power of 2, not just L_7).

## 2. What was already known (references opened)

- Kawane v7.0 (Zenodo, 18 Dec 2026): 133 MB witness archive (SHA-256
  `1566d8fa941f3ba916ab9da072f0f8ddd9bc0019e1b00a2f35a9d2bca26f528f`, matches his manifest),
  Python orbit-level verifier, and a clean-room C99 BFS/quotient checker
  (`verify_h7_bfs_quotient_indep.c`, SHA-256 `36390F53…`, written by Google Antigravity (Gemini)
  per the submitter's declaration in 2pve3s) with run receipts for the two main witnesses.
- Site review of 2pve3s (18 Dec 2026): PARTIAL — verdict line: "We read the new checker but did
  not run it." Not-checked list: running it ("That needs the 133 MB archive and an export of an
  18.5-million-vertex graph") and "the pairwise-distance-≥-5 step that rules out quotient cycles
  of length 34 or more". Conclusion: "The k = 7 figures remain the author's computation, now with
  a second, separately written program."
- Site frontier (board, checked live 22 Dec 2026): f(5) ≤ 370 (cubic) / f_{δ≥3}(5) ≤ 345
  (Kawane, `esrtte` — both graphs rebuilt and checked by the site, bundle directory
  `64/kawane-k5-graphs-checked`); f(6) ≤ 8,450 (cubic) / f_{δ≥3}(6) ≤ 8,016 (min-degree 3)
  (Martínez, `5ezk56`, VERIFIED 20 Dec); f(7) witnesses = orbit data, **not reconstructed by
  the site**.
- The site's verification bundle (`pw/erdosproblemaday-verification`, directory `64/`) contains
  the checked k = 5 graphs, the checked k = 6 graphs and Tušar's 72-vertex graph — and states
  verbatim (`64/kawane-k6-graphs-checked/README.md`, 7 Dec 2026): *"Not checked: the k = 7
  witnesses (orbit data on S(313), ~18.5M vertices), the identity of the base graph as S(31)."*
  No other submission touches k = 7 (live check 22 Dec 2026: board + submissions list).
- Devine, Zenodo 25376671 v3.0 (18 Dec 2026): every min-degree-3 graph of order ≤ 65 contains a
  cycle of length 4, 8, 16, 32 or 64 — so a counterexample needs ≥ 66 vertices. Different regime;
  does not touch the k = 7 bounds.

## 3. What this submission adds — label: **computed and certified**

The first independent, third-party reconstruction of the k = 7 witnesses:

1. **Archive integrity**: Kawane v7 archive downloaded from Zenodo; SHA-256 matches his manifest.
2. **Export**: canonical edge streams exported from the orbit data with Kawane's verifier
   (`--write-edges`): `S313_cubic_H7.edges` = 466,543,320 bytes, SHA-256
   `CD0D1607F413F3C21E4DCD8FF09563CC5BFB03C32B1EC61E01B232F5E5B4DF09`;
   `S313_mindeg3_H8star.edges` = 467,222,843 bytes, SHA-256
   `72641B5CD325A338686BDC57CDA0A60E1200024208CEE01081D540B0C323B03C`.
   Both equal the canonical-stream hashes Kawane's verifier prints and his manifest pins.
3. **Instrument A** (Kawane's Python orbit-level verifier, `--tamper-test`): run on **all five**
   k = 7 witnesses — 5/5 PASS. Full transcript: `logs/verify_k7_all5_2026-12-22.log` (re-run for
   the record; every check line of the two main witnesses is identical to the original 21 Dec run
   — only the timing line differs, machine load — which is kept as
   `logs/verify_k7_2026-12-21.log`).
4. **Instrument B** (Kawane's clean-room C99 BFS/quotient verifier — zero shared code with A,
   blind block discovery + exhaustive all-vertex quotient BFS, no symmetry assumptions): run on
   both exported edge lists — ALL INDEPENDENT CHECKS PASSED, 0 cycles in {4, 8, 16, 32, 64, 128}.
   Full transcript: `logs/pipeline_indep_2026-12-21.log`.
5. **Cross-check against the author's receipts**: every load-bearing number from our Instrument B
   run equals the corresponding receipt inside Kawane's `checker_v7.zip` (see §5).
6. **Negative controls**: hostile tamper tests caught 2/2 on both instruments (§6).

The k = 7 figures therefore no longer "remain the author's computation": they are now a third
party's computation as well, reproduced through two separately written programs, with hashes,
transcripts and receipts published.

## 4. Method

See `README_VERIFY.md` for the exact reproduction commands and hashes. Summary: Zenodo download →
archive hash check → `k7_sextet_verify.py --tamper-test` (5 witnesses) → `--write-edges` export
(hash check) → compile `verify_h7_bfs_quotient_indep.c` (`-O3 -fopenmp -Wall -Wextra -Werror`) →
run on both edge lists (`--threads 16 --tamper-test`) → compare against receipts.

## 5. Results (our run vs Kawane's receipts — exact match)

| quantity | our Instrument B run | Kawane receipt (checker_v7.zip) |
|---|---|---|
| H_7: n / m | 18,513,950 / 27,770,925 | same |
| H_7: edge-list SHA-256 | `CD0D1607…4DF09` | same |
| H_7: girth of G_exp / of quotient Q | 3 / 30 | same |
| H_7: shortest inter-block cycle | 129 (> 128) | same |
| H_7: quotient blocks | 1,277,666 (all verified 3-port cut) | same |
| H_7: simple 30-cycles in Q / min expanded | 45,995,976 / 129 | same |
| H_7: simple 32-cycles in Q / min expanded | 168,651,912 / **133** | same |
| H_7: cycles in {4,8,16,32,64,128} | **0** | **0** |
| H_8*: n / m | 18,509,881 / 27,811,615 | same |
| H_8*: edge-list SHA-256 | `72641B5C…B03C` | same |
| H_8*: degree histogram | {3: 18,416,294, 4: 93,587} | same |
| H_8*: simple 30-/32-cycles, min expanded | 45,995,976 / 129; 168,651,912 / **131** | same |
| H_8*: cycles in {4,8,16,32,64,128} | **0** | **0** |
| Q min pairwise distance (both witnesses) | ≥ 5, exact — "exact min pairwise distance in Q >= 5 (0 pairs at distance <= 4)" — closes the second "not checked" item of 2pve3s | same exact line |
| shortest inter-block cycle (both) | 129 (> 128) | same |

Note on the first row: G_exp has girth 3 because the gadgets contain *internal* triangles —
3 is not in L_7, so triangles are permitted; the forbidden lengths are exactly the powers of 2
in L_7 = {4, 8, 16, 32, 64, 128}. The load-bearing quantities are the quotient girth
g(Q) = 30 and the shortest inter-block cycle 129 > 128 (the receipt's Stage 4 lists all
internal block cycle lengths — {3, 5, 6, 7, 9, …} — with ZERO hits in L_7).

Runtime: our run VERDICT 499.97 s / 505.09 s (all-vertex BFS stage 492.89 s / 497.51 s;
16 threads, Linux container, 123 GB RAM) vs Kawane's receipts 146.42 s / 141.50 s
(20 threads) — different machines, identical numbers.

## 6. Negative controls (tamper tests)

A checker that has never said no is decoration. Both instruments were given hostile tamper tests
and rejected both, on both witnesses:

- **Orbit flip** (Instrument A): flipping one orbit's connection pattern produces an explicit
  C_128 — rejected loudly (witness rejected, as designed).
- **Single-block port flip** (Instrument B): mutating 1 of 1,277,666 blocks (breaking the
  symmetry) → forbidden C_128 found and edge-verified in the tampered graph — CAUGHT.
  Our run: cubic witness block 48347 (ports 2↔0), min-deg-3 witness block 16054 (ports 1↔0);
  Kawane's receipts: blocks 401578 (1↔0) and 78592 (2↔0). Tamper targets are chosen per run;
  both runs caught the same forbidden length.
- **Internal degree-preserving 2-switch** (Instrument B): → internal C_4 in block 0 caught
  immediately on both witnesses — CAUGHT.

## 7. What is ours and what is not

- **Kawane's** (Zenodo DOI 10.5281/zenodo.25365292, v7.0): the construction, the base graph
  S(313), the orbit data, the witness JSONs, the Python verifier, the C99 checker, the run
  receipts, the bounds themselves.
- **This submission's**: the independent reconstruction campaign — archive download + hash
  verification, the 466/467 MB edge export, running both instruments (5/5 witnesses on A;
  2/2 main witnesses on B), the receipt cross-check, the tamper controls, and the published
  audit trail (hashes, transcripts, manifest, reproduction steps).

No new bound, no minimality argument, no conjecture progress is claimed. PARTIAL is the correct
label for this contribution, and we claim it as such.

## 8. Honest limits

- The witnesses avoid only L_7 = {4, …, 128}; the Erdős–Gyárfás conjecture concerns *every*
  power of 2. Nothing here constrains the conjecture.
- Both verification instruments are Kawane's code (A: Python orbit-level; B: clean-room C99,
  written by Google Antigravity (Gemini) per the original submitter's declaration). They share no
  code with each other, but neither was written by this submission. Our contribution is the
  reconstruction and audit trail, not a new checker.
- The three additional witnesses (n = 19,164,990 / 20,150,250 / 65,164,770) were verified with
  Instrument A only; Instrument B was run on the two bound-carrying witnesses, matching the
  scope of Kawane's own receipts.

## 9. How to check

- `README_VERIFY.md` — exact reproduction commands + every SHA-256 to check.
- `logs/verify_k7_all5_2026-12-22.log` — full transcript, Instrument A, all five witnesses.
- `logs/verify_k7_2026-12-21.log` — original run, Instrument A, two main witnesses.
- `logs/pipeline_indep_2026-12-21.log` — full transcript, Instrument B, both main witnesses.
- `MANIFEST_SHA256.txt` — hashes of this package and of every pinned upstream artifact.

## 10. AI disclosure

Pipeline executed by an AI agent (Hermes agent framework, model Qwen4) on Fredy's instruction and
approval; all verification code and data are Kawane's (see §7). Checked independently by the
submitter before submission: archive SHA-256 against Kawane's manifest; both edge-list SHA-256
against the canonical-stream hashes; full transcripts of both instruments; tamper controls; and a
line-by-line cross-check of our Instrument B numbers against the receipts inside Kawane's
`checker_v7.zip` (table in §5). Verdict label claimed: PARTIAL.