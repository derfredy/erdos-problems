# `778-star-game/` — exact values of the maximum-degree game on K_n (Erdős #778, part iii)

**The game (erdosproblemaday #778, game 3 / erdosproblems.com/778, third question).** On K_n the
players alternately claim unclaimed edges; Alice takes one per move, Bob takes one per move
(Alice first). At the end Alice wins **only if** Δ(red subgraph) > Δ(blue subgraph); ties go to
Bob. Question: who wins? Erdős-style prior art: MaSp24 (arXiv:2410.18304) prove the Bob-winning
orders have density ≥ 2/3 and that if Alice wins at n then Bob wins at n+1 and n+2
(Prop. 9; Lean `erdos_778.variants.star_succ`). No exact small-n values for this game were
published that we could find — the verified submissions on #778 concern the one-edge clique game
(part i, JVMAI `fcky4z`), the biased 1:2 clique game (part ii, `n3hup7`/`phfv2e`, Oct 13 report),
or structural results on the degree game (Perez-Valseca `star_strong_iff`; Fahd AfwAllah's
m→m+5 gap theorem `qpqjxx`).

## What this package contains

1. **`solver/star_game.py`** — exact minimax solver, stdlib only. Memoization over edge-label
   byte strings; sound sealing cut (a player owning all n−1 edges at a vertex v has Δ ≥ n−1 while
   the opponent has Δ ≤ n−2, since every edge at any other vertex is bounded by n−2 once the v-edge
   is owned — so the position is won immediately); degree-greedy move ordering; root vertex
   symmetry (WLOG first edge (0,1)); node cap, stop-file and per-n deadline; incremental JSONL.
2. **`solver/star_game_check.py`** — second, **independent naive implementation** (pure minimax,
   no cuts, no symmetry, no ordering) used as the cross-check.
3. **`solver/star_verify.py`** — deterministic verifier (exit 0 only if all pass):
   n=3 must be Alice (hand-computable); prod-vs-naive agreement for every n present; consistency
   with MaSp24 Prop. 9 (if Alice wins Star(n), n≥3 ⇒ Bob wins Star(n+1), Star(n+2)); schema check.
4. **`results/`** — `results.jsonl` (prod, n=3..7), `check.jsonl` + `check7.jsonl` (naive,
   n=3..6 and n=7), `run_star.log` (full factory run on a 16-core container, 2026-12-27).
5. **`checks/check_all.jsonl`** — merged naive output (n=3..7) used for the final verification.

## Results (exact game value; Alice wins only if Δ(red) > Δ(blue), ties to Bob)

| n | winner | prod nodes | naive nodes | naive seconds |
|---|--------|-----------:|------------:|--------------:|
| 3 | Alice | 6 | 6 | 0.0 |
| 4 | Bob | 32 | 133 | 0.0 |
| 5 | Bob | 511 | 2,286 | 0.0 |
| 6 | Bob | 80,952 | 316,224 | 0.4 |
| 7 | Bob | 11,882,787 | 146,955,873 | 157.8 |

Both implementations are exhaustive within their search (node caps never hit: 11.9M < 150M cap for
prod n=7; naive n=7 completed in 158 s), so the values are exact, not heuristic. Consistency with
MaSp24 Prop. 9: Star(3)=Alice ⇒ Bob at 4, 5 ✓ (verified programmatically).

## Verification chain

- Factory run on `.70` (2026-12-27 00:46:05→00:46:16Z): naive phase RC 0, prod phase RC 0,
  verifier RC 0, `STAR_DONE` marker (full log in `results/run_star.log`).
- Naive n=7 cross-check run separately (146,955,873 nodes, complete=true, winner=Bob).
- Local re-verification on the packaged files: `VERIFY OK (5 n verificados, 0 warns)`
  (2026-12-27, this machine).

## Honest limits

PARTIAL: exact values for n = 3..7 only. An n=8 attempt (28 edges) exceeded our node budget —
120,061,952 nodes explored, incomplete (reason=node_cap, 334 s; `results/results_n8.jsonl`) —
so exact Star(8) remains open. The general question (who wins Star(n) for all n) stays open;
our data is consistent with MaSp24's density and propagation results but proves nothing about
them. The sealing cut and root symmetry are argued sound in the solver docstring and were
validated against the naive implementation for every n ≤ 7.

Reproduction (stdlib Python, ~30 s for n=3..7 prod, ~3 min naive):

```
python3 solver/star_game.py --from 3 --to 7 --json results.jsonl
python3 solver/star_game_check.py --from 3 --to 7 --json checks/check_all.jsonl
python3 solver/star_verify.py --prod results.jsonl --check checks/check_all.jsonl
```