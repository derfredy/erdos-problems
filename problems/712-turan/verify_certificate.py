#!/usr/bin/env python3
"""Independent verifier for ex3(n, K4^3) certificates (Erdos #712).

Checks, from the JSON certificate ONLY (no solver code reused):
  1. Structure: edges are distinct triples over {0..n-1}, count == max_edges.
  2. Freeness: every 4-subset of vertices spans <= 3 edges (K4^3-free).
     Brute force over all C(n,4) subsets.
  3. Maximality (local optimality): adding ANY missing triple creates a K4^3.
     (Necessary condition for global optimality; the ILP dual bound supplies
     the sufficient half, this catches construction bugs.)
  4. Consistency: max_edges == len(edges); if a dual_bound is present,
     dual_bound >= max_edges (sanity).

Usage: python3 verify_certificate.py certificate_n10.json
"""
import itertools
import json
import sys


def verify(path):
    with open(path) as f:
        rec = json.load(f)
    n = rec["n"]
    edges = [tuple(sorted(e)) for e in rec["edges"]]
    max_edges = rec.get("max_edges")
    fails = []

    # 1. Structure
    if len(set(edges)) != len(edges):
        fails.append("duplicate edges")
    for e in edges:
        if len(e) != 3 or min(e) < 0 or max(e) >= n:
            fails.append(f"bad triple {e}")
            break
    if max_edges is not None and max_edges != len(edges):
        fails.append(f"max_edges {max_edges} != len(edges) {len(edges)}")

    edge_set = set(edges)
    all_triples = set(itertools.combinations(range(n), 3))

    # 2. K4^3-freeness: every 4-set spans <= 3 edges
    for S in itertools.combinations(range(n), 4):
        cnt = sum(1 for t in itertools.combinations(S, 3) if t in edge_set)
        if cnt > 3:
            fails.append(f"K4^3 found on vertices {S} ({cnt} edges)")
            break

    # 3. Maximality: every missing triple closes a K4^3
    missing = sorted(all_triples - edge_set)
    non_maximal = []
    for t in missing:
        extended = edge_set | {t}
        found = False
        # 4-sets containing t = t + one extra vertex v
        for v in range(n):
            if v in t:
                continue
            S = tuple(sorted(t + (v,)))
            cnt = sum(1 for u in itertools.combinations(S, 3) if u in extended)
            if cnt >= 4:
                found = True
                break
        if found:
            non_maximal.append(t)
        else:
            fails.append(f"NOT maximal: triple {t} can be added without K4^3")
            break

    # 4. Dual bound sanity
    dual = rec.get("dual_bound")
    if dual is not None and dual < len(edges) - 1e-9:
        fails.append(f"dual_bound {dual} < edges {len(edges)}")

    status = rec.get("status", "?")
    print(f"file: {path}")
    print(f"  n={n} status={status!r} edges={len(edges)} max_edges={max_edges} dual={dual}")
    print(f"  freeness (all C({n},4) 4-sets): {'FAIL' if fails and 'K4^3' in str(fails[0]) else 'OK'}")
    print(f"  maximality: {len(missing)} missing triples tested -> "
          f"{'OK (all close a K4^3)' if not any('maximal' in f for f in fails) else 'FAIL'}")
    if fails:
        print("RESULT: FAIL")
        for f_ in fails:
            print("  -", f_)
        return False
    print("RESULT: PASS — certificate independently verified")
    return True


if __name__ == "__main__":
    ok = all(verify(p) for p in sys.argv[1:])
    sys.exit(0 if ok else 1)
