# ADDENDUM — Erdős Problem #64 (k = 7): completion of the independent reconstruction

**Date:** 2026-12-27 (UTC)
**Builds on:** `WRITEUP.md` + `README_VERIFY.md` (2026-12-22, commit `038c9a0`)
**Problem:** https://erdosproblemaday.com/problem/64
**Source being reconstructed:** R. R. Kawane, *On the number of vertices of power-of-two
cycles in the positive integers*, v4 archive, Zenodo DOI 10.5281/zenodo.25365292
(independently re-downloaded and SHA-256 verified on 2026-12-21, see `MANIFEST_SHA256.txt`).
**Claim type:** independent reconstruction / verification — **PARTIAL** (no new bound).

---

## 1. What this addendum adds

The 22-dic package ran Kawane's two independent instruments on the k = 7 witnesses:

- **Instrument A** — orbit verifier `scripts/k7_sextet_verify.py`: run on **all five**
  witnesses, 5/5 PASS (`WRITEUP.md` §3 item 3).
- **Instrument B** — clean-room C99 BFS/quotient verifier
  `verify_h7_bfs_quotient_indep.c` (blind block discovery + exact per-block DFS +
  all-vertex zero-symmetry quotient BFS): run only on the **two bound-carrying
  witnesses** — S313 cubic H7 (n = 18,513,950) and S313 mindeg3 H8star (n = 18,509,881)
  (`WRITEUP.md` §3 item 4, §8).

The three remaining k = 7 witnesses — the uniform-H15 witnesses S313 / S401 / S593 —
had **Instrument A only** (`WRITEUP.md` §8: "The three additional witnesses … were
verified with Instrument A only"). This addendum closes that gap: **Instrument B was run
independently on all three, all PASS.** The independent reconstruction is now
**Instrument-B-complete on 5/5 witnesses**.

## 2. The three witnesses verified here (Instrument B, clean-room C99)

Run 2026-12-27T13:20–13:43 UTC on the `.70` container, 8 threads. Full log:
`logs/run_remaining3_2026-12-27.log`; machine-readable results:
`logs/results_remaining3_2026-12-27.jsonl`.

| witness | base S | n_exp | m_exp | girth(Q) | bipartite | shortest inter-block cycle | forbidden {4,8,16,32,64,128} | tamper | verdict | secs |
|---|---|---:|---:|---:|---|---:|---|---|---|---:|
| S313_uniform_H15 n=19,164,990 | S(313): g_in_psl=0, d_borel=13, \|H_B\|=4069, K=314 | 19,164,990 | 28,747,485 | 30 | yes | 130 (>128) | **0 hits** | 2/2 caught | PASS | 664 |
| S401_uniform_H15 n=20,150,250 | S(401): g_in_psl=1, d_borel=25, \|H_B\|=10025, K=134 | 20,150,250 | 30,225,375 | 30 | no | 130 (>128) | **0 hits** | 2/2 caught | PASS | 718 |
| S593_uniform_H15 n=65,164,770 | S(593): g_in_psl=1, d_borel=37, \|H_B\|=21941, K=198 | 65,164,770 | 97,747,155 | 32 | no | 132 (>128) | **0 hits** | 2/2 caught | PASS | 1834 |

Every witness: connected, 3-regular, every quotient block a verified 3-port cut,
**zero cycles of length 4, 8, 16, 32, 64 or 128**, hostile tamper controls caught
(2/2), verdict `ALL INDEPENDENT CHECKS PASSED`. The S593 witness has quotient girth 32
(no 30-cycles); its shortest inter-block cycle is 132, still > 128.

## 3. Receipts (SHA-256)

Canonical edge-stream hashes (the expanded edge lists actually fed to Instrument B;
the 484–1726 MB `.edges` exports are **not** published here — regenerate per
`README_VERIFY.md` §3):

```
FFC3798E6645254EBF47298F2882FEB598FAEAA2BFD6BBF2877934C38A3C18F4  S313_uniform_H15 n=19164990.edges  (484,121,400 bytes)
E03D980C2B1361B2C9EBF77477EDB6425773B40039DF63AB830EC812808B60A2  S401_uniform_H15 n=20150250.edges  (510,723,420 bytes)
DF4267262B1C8112C1C3C7EF62DB87B8ECA7F499268EC167902BC3B726D81CB1  S593_uniform_H15 n=65164770.edges  (1,726,115,460 bytes)
```

Witness orbit definitions (small JSON, included in `witnesses_k7_sextet/`; hashes match
the verified `manifest_v4_verified.json`):

```
fb17d36f741f9f120a5a6e59b10438e757d680df9730152bebfe6bd1c2722ee3  witness_k7_S313_uniform_H15_n19164990.json
28646356a72fb823ad4374bdfded61f817c830ea3e92d81416f2898e918129d1  witness_k7_S401_uniform_H15_n20150250.json
ea6e3c5f00218b402ad77b1c205fcd95babce820ac5d28bd9d5413ecf35dc11a  witness_k7_S593_uniform_H15_n65164770.json
```

Upstream artifacts pinned by this addendum (reference section — not redistributed):

```
741a26c33cbdb519d46de236fd8394803892d2c4c9f13656edc4efd52a83e853  manifest_v4_verified.json  (Kawane v4 manifest, verified)
D178E761B7C235BFD4AE0873B85EE82C6303D4DD347F9AB6DE06ECE5E6D8CE1D  scripts/k7_sextet_verify.py  (Instrument A)
```

## 4. Honest scope — no new bound

These three witnesses are the *additional* witnesses listed in the archive; per
`WRITEUP.md` (table in §1) they sit at **larger orders** than the two bound-carrying
witnesses, so they **do not improve the upper bounds**. The bounds

```
f(7)           <= 18,513,950   (cubic witness S(313), gadget H_7)
f_delta>=3(7)  <= 18,509,881   (min-degree-3 witness S(313), gadget H_8*)
```

are Kawane's, carried by the two smallest (bound-carrying) witnesses at orders
18,513,950 and 18,509,881. **This addendum verifies the reconstruction; it does not
improve the bound.** Verdict label: **PARTIAL** (verification / reconstruction of an
existing result, not a new theorem).

## 5. Reproduction

1. Obtain the v4 archive from Zenodo (DOI above) and verify `archive_v4.zip` /
   `checker_v7.zip` against the hashes in `MANIFEST_SHA256.txt`.
2. Expand each witness JSON to its canonical edge stream with Kawane's
   `scripts/k7_sextet_verify.py` (Instrument A) — hashes must match §3.
3. Run the clean-room C99 verifier `verify_h7_bfs_quotient_indep.c` (from
   `checker_v7.zip`) on each edge stream. Expected: girth/forbidden-cycle/tamper
   results as in §2, verdict `ALL INDEPENDENT CHECKS PASSED`.

The exact runner used here is `scripts/run_remaining3_witnesses.sh` (on `.70`,
`/opt/mathmining/data64/`); its full output is `logs/run_remaining3_2026-12-27.log`.

## 6. Honest limits

- Instrument B was run on the canonical edge streams pinned by SHA-256 in §3; the large
  `.edges` exports are not published here (regeneration in `README_VERIFY.md` §3).
- The witness orbit definitions are included (small) for reproducibility; the expansion
  to the canonical edge stream uses Kawane's verifier, whose hash is pinned in §3.
- No independent *re-derivation* of the sextet/gadget cycle-freeness theorems is claimed
  here; this addendum verifies the compiled witnesses end-to-end, exactly as the
  22-dic package did for the two bound-carrying witnesses.