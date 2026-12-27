#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""star_verify.py — verificación determinista de los resultados Star(n) (#778).

Chequeos (todos sonoros, sin LLM):
  1. n=3 debe ser Alice (prueba a mano: Alice siempre reclama 2 de las 3
     aristas de K3, que comparten vértice → Δ=2 > 1).
  2. Acuerdo prod-vs-naive para n=3..5 (naive obligatorio); n=6: acuerdo si
     el naive completó, si no WARN (el naive n=6 puede no caber en el cap).
  3. Consistencia con MaSp24 Prop. 9 (arXiv:2410.18304, formalizado en Lean
     como erdos_778.variants.star_succ): si Alice gana Star(n), n≥3, entonces
     Bob gana Star(n+1) y Star(n+2) — para todo n calculado aquí.
  4. Esquema: todo n con winner != null debe tener complete=true.

Exit 0 = VERIFY OK (o solo WARNs); exit 1 = VERIFY FAIL.
Uso: star_verify.py --prod results.jsonl --check check.jsonl
"""
import argparse
import json
import sys


def load(path):
    out = {}
    try:
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                r = json.loads(line)
                out[int(r["n"])] = r
    except (OSError, ValueError) as e:
        print("VERIFY FAIL: no puedo leer %s: %s" % (path, e))
        sys.exit(1)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prod", required=True)
    ap.add_argument("--check", required=True)
    args = ap.parse_args()
    prod = load(args.prod)
    check = load(args.check)
    fails = []
    warns = []

    # 1. n=3 = Alice (prueba a mano)
    r3 = prod.get(3)
    if not r3 or r3.get("winner") != "Alice":
        fails.append("n=3 debe ser Alice (prueba a mano), es %s"
                     % (r3 or {}).get("winner"))

    # 2. acuerdo prod-vs-naive
    for n in sorted(prod):
        p = prod[n]
        if not p.get("complete"):
            continue
        c = check.get(n)
        if n <= 5:
            if not c or not c.get("complete"):
                fails.append("n=%d: naive no completó (acuerdo imposible)" % n)
            elif c["winner"] != p["winner"]:
                fails.append("n=%d: desacuerdo prod=%s naive=%s"
                             % (n, p["winner"], c["winner"]))
        else:  # n=6: naive opcional bajo cap
            if not c or not c.get("complete"):
                warns.append("n=%d: naive incompleto, sin acuerdo independiente" % n)
            elif c["winner"] != p["winner"]:
                fails.append("n=%d: desacuerdo prod=%s naive=%s"
                             % (n, p["winner"], c["winner"]))

    # 3. MaSp24 Prop. 9: Alice en n => Bob en n+1 y n+2
    for n, p in sorted(prod.items()):
        if p.get("winner") != "Alice":
            continue
        for k in (n + 1, n + 2):
            q = prod.get(k)
            if q and q.get("complete") and q["winner"] != "Bob":
                fails.append("Prop.9 violada: Alice gana n=%d pero n=%d es %s"
                             % (n, k, q["winner"]))

    # 4. esquema
    for n, p in sorted(prod.items()):
        if p.get("winner") is not None and not p.get("complete"):
            fails.append("n=%d: winner=%s con complete=false" % (n, p["winner"]))

    for w in warns:
        print("WARN:", w)
    if fails:
        for f in fails:
            print("FAIL:", f)
        print("VERIFY FAIL")
        sys.exit(1)
    print("VERIFY OK (%d n verificados, %d warns)" % (len(prod), len(warns)))


if __name__ == "__main__":
    main()