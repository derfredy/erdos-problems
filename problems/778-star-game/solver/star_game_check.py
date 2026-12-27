#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""star_game_check.py — verificador NAIVE e independiente del juego Star(n).

Implementación deliberadamente simple (segunda implementación para doble
verificación, estándar de la fábrica):
  - minimax puro con memoización; SIN cortes de sello, SIN orden de jugadas,
    SIN simetría de raíz, SIN deadline.
  - mismo juego: P1 reclama una arista libre por turno (empieza); Alice gana
    iff Δ(G_Alice) > Δ(G_Bob) al final; empate gana Bob.

Coste: explora todas las posiciomes alcanzables (~3^C(n,2) acotado por
balance de turnos) — viable para n ≤ 6, no para n ≥ 7.

Salida: mismas líneas STAR n=... que star_game.py (mismo formato JSONL).
Uso: star_game_check.py --from 3 --to 6 --json check.jsonl
"""
import argparse
import json
import sys
import time
from itertools import combinations


def solve_one(n):
    edges = list(combinations(range(n), 2))
    m = len(edges)
    labels = bytearray(m)
    deg1 = [0] * n
    deg2 = [0] * n
    free = m
    memo = {}
    nodes = 0
    t0 = time.time()
    sys.setrecursionlimit(10000)

    def rec(turn):
        nonlocal nodes, free
        nodes += 1
        key = bytes(labels)
        r = memo.get(key)
        if r is not None:
            return r
        if free == 0:
            res = max(deg1) > max(deg2)
            memo[key] = res
            return res
        if turn == 1:
            for i in range(m):
                if labels[i]:
                    continue
                u, v = edges[i]
                labels[i] = 1
                deg1[u] += 1
                deg1[v] += 1
                free -= 1
                r = rec(2)
                free += 1
                deg1[u] -= 1
                deg1[v] -= 1
                labels[i] = 0
                if r:
                    memo[key] = True
                    return True
            memo[key] = False
            return False
        for i in range(m):
            if labels[i]:
                continue
            u, v = edges[i]
            labels[i] = 2
            deg2[u] += 1
            deg2[v] += 1
            free -= 1
            r = rec(1)
            free += 1
            deg2[u] -= 1
            deg2[v] -= 1
            labels[i] = 0
            if not r:
                memo[key] = False
                return False
        memo[key] = True
        return True

    alice_wins = rec(1)
    return {"n": n, "winner": "Alice" if alice_wins else "Bob",
            "nodes": nodes, "seconds": round(time.time() - t0, 1),
            "complete": True, "reason": ""}


def main():
    ap = argparse.ArgumentParser(description="Star(n) naive cross-checker (#778)")
    ap.add_argument("--from", dest="a", type=int, default=3)
    ap.add_argument("--to", dest="b", type=int, default=6)
    ap.add_argument("--json", dest="json_out", default="check.jsonl")
    args = ap.parse_args()

    with open(args.json_out, "w") as jf:
        for n in range(args.a, args.b + 1):
            res = solve_one(n)
            jf.write(json.dumps(res) + "\n")
            jf.flush()
            print("STAR n=%d winner=%s nodes=%d seconds=%.1f complete=True reason=-"
                  % (n, res["winner"], res["nodes"], res["seconds"]), flush=True)


if __name__ == "__main__":
    main()