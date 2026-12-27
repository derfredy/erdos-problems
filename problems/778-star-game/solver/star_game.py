#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""star_game.py — Solución exacta del juego de grados Star(n) (Erdős #778, pregunta iii).

Juego: P1 (Alice) y P2 (Bob) reclaman alternadamente una arista libre de K_n;
Alice empieza. Al final (todas las C(n,2) aristas reclamas), Alice gana iff
Δ(G_Alice) > Δ(G_Bob); empate gana Bob. Este programa decide, por n, quién
tiene estrategia ganadora mediante minimax exacto con:

  - memoización de la posición completa (bytes de etiquetas de aristas),
  - corte de sello: si algún vértice alcanzó grado n-1 con aristas de un solo
    jugador, ese jugador gana YA (Δ = n-1 > Δ(rival) ≤ n-2) — corte sonoro,
  - orden de jugadas degree-greedy (nunca altera el resultado, solo velocidad),
  - simetría en la raíz: WLOG la primera arista de Alice es (0,1)
    (transitividad vértice-a-vértice),
  - node cap + stop file + deadline por n + salida JSONL incremental.

Chequeo de consistencia externo (star_verify.py): MaSp24 (arXiv:2410.18304)
Prop. 9 — si Alice gana Star(n) con n≥3, Bob gana Star(n+1) y Star(n+2)
(formalizado en Lean como erdos_778.variants.star_succ).

Solo stdlib. Salida por línea (la grep-el vigilante): STAR n=N winner=... ...
Uso:
  star_game.py --from 3 --to 7 --json results.jsonl --node-cap 50000000 \
               --stop-file STOP --per-n-timeout 2400
"""
import argparse
import json
import os
import sys
import time
from itertools import combinations


class _Abort(Exception):
    pass


def solve_one(n, node_cap, stop_file=None, per_n_timeout=0):
    """Devuelve dict(n, winner, nodes, seconds, complete, reason)."""
    edges = list(combinations(range(n), 2))
    m = len(edges)
    need = n - 1  # aristas incidentes a un vértice

    labels = bytearray(m)   # 0 libre, 1 Alice, 2 Bob
    deg1 = [0] * n
    deg2 = [0] * n
    free = m
    memo = {}
    nodes = 0
    t0 = time.time()
    deadline = (t0 + per_n_timeout) if per_n_timeout > 0 else None
    capped = False
    stopped = False
    sys.setrecursionlimit(10000)

    def rec(turn, depth):
        """True iff Alice (P1) puede forzar victoria desde esta posición."""
        nonlocal nodes, free, capped, stopped
        nodes += 1
        if (nodes & 0xFFFF) == 0:
            if deadline is not None and time.time() > deadline:
                stopped = True
            if stop_file and os.path.exists(stop_file):
                stopped = True
            if nodes > node_cap:
                capped = True
        if stopped or capped:
            raise _Abort()

        key = bytes(labels)
        r = memo.get(key)
        if r is not None:
            return r

        # sello: grado n-1 completo => victoria inmediata (sonoro, ver doc)
        d1 = max(deg1)
        if d1 == need:
            memo[key] = True
            return True
        if max(deg2) == need:
            memo[key] = False
            return False

        if free == 0:  # terminal: comparación de grados máximos
            res = d1 > max(deg2)
            memo[key] = res
            return res

        avail = [i for i in range(m) if labels[i] == 0]
        if turn == 1:
            if depth == 0:
                avail = [0]  # simetría de raíz: WLOG arista (0,1)
            else:
                avail.sort(key=lambda i: -(deg1[edges[i][0]] + deg1[edges[i][1]]))
            for i in avail:
                u, v = edges[i]
                labels[i] = 1
                deg1[u] += 1
                deg1[v] += 1
                free -= 1
                r = rec(2, depth + 1)
                free += 1
                deg1[u] -= 1
                deg1[v] -= 1
                labels[i] = 0
                if r:
                    memo[key] = True
                    return True
            memo[key] = False
            return False
        else:
            avail.sort(key=lambda i: -(deg2[edges[i][0]] + deg2[edges[i][1]]))
            for i in avail:
                u, v = edges[i]
                labels[i] = 2
                deg2[u] += 1
                deg2[v] += 1
                free -= 1
                r = rec(1, depth + 1)
                free += 1
                deg2[u] -= 1
                deg2[v] -= 1
                labels[i] = 0
                if not r:
                    memo[key] = False
                    return False
            memo[key] = True
            return True

    try:
        alice_wins = rec(1, 0)
        winner = "Alice" if alice_wins else "Bob"
        complete = True
        reason = ""
    except _Abort:
        winner = None
        complete = False
        reason = "stop_file" if stopped else ("node_cap" if capped else "deadline")
    except RecursionError:
        winner = None
        complete = False
        reason = "recursion"

    return {"n": n, "winner": winner, "nodes": nodes,
            "seconds": round(time.time() - t0, 1),
            "complete": complete, "reason": reason}


def main():
    ap = argparse.ArgumentParser(description="Star(n) degree game exact solver (#778)")
    ap.add_argument("--from", dest="a", type=int, default=3)
    ap.add_argument("--to", dest="b", type=int, default=7)
    ap.add_argument("--json", dest="json_out", default="results.jsonl")
    ap.add_argument("--node-cap", dest="cap", type=int, default=50_000_000)
    ap.add_argument("--stop-file", dest="stop", default=None)
    ap.add_argument("--per-n-timeout", dest="pto", type=int, default=0,
                    help="segundos de deadline por n (0 = sin deadline interno)")
    args = ap.parse_args()

    with open(args.json_out, "w") as jf:
        for n in range(args.a, args.b + 1):
            res = solve_one(n, args.cap, args.stop, args.pto)
            jf.write(json.dumps(res) + "\n")
            jf.flush()
            print("STAR n=%d winner=%s nodes=%d seconds=%.1f complete=%s reason=%s"
                  % (n, res["winner"], res["nodes"], res["seconds"],
                     res["complete"], res["reason"] or "-"), flush=True)
            if res["winner"] is None:
                print("STAR n=%d incompleto (%s) — sigo con los demás n"
                      % (n, res["reason"]), flush=True)


if __name__ == "__main__":
    main()