# Reproduction guide — Erdős #64, k = 7 witnesses

Every step below was executed by this submission (2026-12-21 runs; 2026-12-22 Instrument A
re-run) in a Linux container (python:3.12-slim base, 16 CPU, 123 GB RAM). Inputs are Kawane
v7.0 from Zenodo. Kawane's own `README_VERIFY.txt` (inside the archive) covers the archive
contents; this guide covers the full reproduction, both instruments, and the receipt
cross-check. All SHA-256 values are given for checking.

## 0. Inputs (Kawane v7.0, Zenodo)

Zenodo record: https://doi.org/10.5281/zenodo.25365292 (Reid Ryo Kawane, 18 Dec 2026)

| artifact | bytes | SHA-256 |
|---|---|---|
| `archive_v4.zip` — witness data + Python verifier + edge-hash manifest + DRAT obstruction files | 133,580,765 | `1566d8fa941f3ba916ab9da072f0f8ddd9bc0019e1b00a2f35a9d2bca26f528f` |
| `checker_v7.zip` — clean-room C99 checker + receipts | 23,974 | `44f88b5f766bff18fe3d1822b96220733a9bfe68aba4a3eedf7861eccd435448` |

Inside `checker_v7.zip` (his `SHA256SUMS_V7_CHECKER.txt`):

| file | SHA-256 |
|---|---|
| `verify_h7_bfs_quotient_indep.c` | `36390F539044B0DD6E062854310E0E8F466D4A992BCF5614C7874A83ACBB0CE8` |
| `receipts/receipt_S313_cubic_H7_n18513950.txt` | `68501452365AC448C8F3D925B13F5D12B14345FD888C75A16CF411EC6F8637E4` |
| `receipts/receipt_S313_mindeg3_H8star_n18509881.txt` | `7271E5569ACAD316D0B22F0819F79DACC8FDDA6E182E4B9149781B9AB72C760B` |
| `README_V7_INDEP_CHECKER.txt` | `A8F5A95441E29E07964A2675CA891F50FBF6EE2E0F91BF42CE161BBA9877CA1B` |

## 1. Unpack and verify

```sh
sha256sum archive_v4.zip checker_v7.zip     # must equal the table above
unzip -q archive_v4.zip                     # → witnesses_k7_sextet/, scripts/, MANIFEST_SHA256.txt, ...
unzip -q checker_v7.zip -d checker_v7/      # → verify_h7_bfs_quotient_indep.c, receipts/
cd checker_v7 && sha256sum -c SHA256SUMS_V7_CHECKER.txt && cd ..
```

## 2. Instrument A — orbit-level verifier (Kawane's Python, all five witnesses)

```sh
for w in witnesses_k7_sextet/witness_k7_*.json; do
  python3 -B scripts/k7_sextet_verify.py "$w" --tamper-test
done
```

Expected: `RESULT: ALL CHECKS PASSED`, exit 0, per witness (n_exp / min expanded cycle length):

| witness | n_exp | min_exp |
|---|---|---|
| `witness_k7_S313_cubic_H7_n18513950.json` | 18,513,950 | 129 |
| `witness_k7_S313_mindeg3_H8star_n18509881.json` | 18,509,881 | 129 |
| `witness_k7_S313_uniform_H15_n19164990.json` | 19,164,990 | 130 |
| `witness_k7_S401_uniform_H15_n20150250.json` | 20,150,250 | 130 |
| `witness_k7_S593_uniform_H15_n65164770.json` | 65,164,770 | 134 (base girth 32) |

The verifier prints the canonical edge-stream SHA-256 per witness; for the two main witnesses
these must equal the export hashes of step 3. Transcripts: `logs/verify_k7_all5_2026-12-22.log`
(5/5) and `logs/verify_k7_2026-12-21.log` (original run, two main witnesses). Runtime ~1 min
per S313/S401 witness; S593 (65 M vertices) takes longer.

Note: the S593 witness (girth 32) carries `tamper.orbit = -1`; the verifier logs
`Tamper Test: tamper.orbit == -1 (girth 32, no tight <=130 cycle)` and skips the orbit tamper —
it needs a tight L=30 cycle to break. The uniform-H₁₅ Stage-4 bound covers it instead
(L ≥ 33 ⇒ 4L ≥ 132 > 128). The other four witnesses run the full orbit tamper
(explicit C₁₂₈ constructed + loud rejection, PASS).

## 3. Export the canonical edge streams (hash-pinned)

```sh
python3 -B scripts/k7_sextet_verify.py \
    witnesses_k7_sextet/witness_k7_S313_cubic_H7_n18513950.json \
    --write-edges S313_cubic_H7.edges
python3 -B scripts/k7_sextet_verify.py \
    witnesses_k7_sextet/witness_k7_S313_mindeg3_H8star_n18509881.json \
    --write-edges S313_mindeg3_H8star.edges
sha256sum S313_cubic_H7.edges S313_mindeg3_H8star.edges
```

Expected (also pinned in the archive's `scripts/k7_expanded_edge_hashes.json`):

| file | bytes | SHA-256 |
|---|---|---|
| `S313_cubic_H7.edges` | 466,543,320 | `CD0D1607F413F3C21E4DCD8FF09563CC5BFB03C32B1EC61E01B232F5E5B4DF09` |
| `S313_mindeg3_H8star.edges` | 467,222,843 | `72641B5CD325A338686BDC57CDA0A60E1200024208CEE01081D540B0C323B03C` |

## 4. Instrument B — clean-room C99 checker (independent of Instrument A)

```sh
gcc -O3 -fopenmp -std=c99 -Wall -Wextra -Werror \
    checker_v7/verify_h7_bfs_quotient_indep.c -o verify_indep_static
./verify_indep_static S313_cubic_H7.edges --threads 16 --tamper-test
./verify_indep_static S313_mindeg3_H8star.edges --threads 16 --tamper-test
```

Expected: `VERDICT: ALL INDEPENDENT CHECKS PASSED` with **0 cycles in {4, 8, 16, 32, 64, 128}**,
and every load-bearing number equal to the corresponding receipt in `checker_v7/receipts/`
(cross-check table: WRITEUP.md §5). Our transcript: `logs/pipeline_indep_2026-12-21.log`
(VERDICT 499.97 s / 505.09 s on 16 threads; Kawane's receipts: 146.42 s / 141.50 s on 20
threads — runtime scales with machine and thread count; all check numbers are deterministic).

The `--tamper-test` flag runs the hostile controls (single-block port flip → C_128 caught;
internal 2-switch → C_4 caught) and writes nothing to disk.

## 5. What to compare

1. `sha256sum` of both zips, the checker source, the receipts, and both edge exports — all
   listed above.
2. Every number in WRITEUP.md §5 against `logs/pipeline_indep_2026-12-21.log` and the receipts.
3. The five `RESULT: ALL CHECKS PASSED` lines in `logs/verify_k7_all5_2026-12-22.log`.