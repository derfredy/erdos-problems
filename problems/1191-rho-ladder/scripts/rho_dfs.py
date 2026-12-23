#!/usr/bin/env python3
"""Erdos #1191 — exact rho_n ladder: DFS feasibility for bounded Golomb rulers.

rho_n = min over Golomb rulers 0=b_0<...<b_n of max_k b_k/k^2 (site report
wave 8j certified it through n=21). rho is monotone in n, and the site's
n=21 witness extends to rho_22 = 147/128 by monotonicity (extend_witness.py).

Depth 23+ needs exhaustive answers:

  mode=sat   : find ANY ruler with b_k <= B_k = floor(V*k^2) for all k (first
              solution; V = bound fraction, e.g. 147/128).
  mode=unsat : prove NONE exists (exhaustive).

Protocol for the exact value at depth n (mirrors the site's predecessor
machinery): if SAT at V with witness, and the predecessor fraction
P = max{m/k^2 : k<=n, m/k^2 < V} is UNSAT, then rho_n = V exactly.

DFS with set-based difference membership; bounds B_k = floor(V*k^2);
prunes: x <= B[n] - (n-k) (remaining marks need room), sequential marks.

Usage:
    python3 rho_dfs.py --n 23 --bound 147/128 --mode sat [--node-cap 50000000]
"""
import argparse
import json
import sys
import time
from fractions import Fraction


def build_bounds(n, V):
    return [0] + [int((V * k * k).__floor__()) for k in range(1, n + 1)]


def dfs(n, B, node_cap=None):
    """Returns (solution_marks or None, nodes, exhausted). exhausted=False => node cap hit."""
    nodes = 0
    marks = [0]
    diffs = set()
    deadline_room = B[n]

    def rec(k):
        nonlocal nodes
        if k == n + 1:
            return list(marks)
        nodes += 1
        if node_cap and nodes > node_cap:
            raise RuntimeError(f"node cap {node_cap} exceeded at depth {k}")
        lo = marks[-1] + 1
        # remaining marks k..n need (n-k+1) values strictly increasing >= lo:
        # b_n >= lo + (n-k) -> prune if lo + (n-k) > B[n]
        hi = min(B[k], deadline_room - (n - k))
        for x in range(lo, hi + 1):
            if any((x - y) in diffs for y in marks):
                continue
            marks.append(x)
            for y in marks[:-1]:
                diffs.add(x - y)
            sol = rec(k + 1)
            if sol is not None:
                return sol
            diffs.difference_update(x - y for y in marks[:-1])
            marks.pop()
        return None

    try:
        sol = rec(1)
    except RuntimeError as e:
        print(f"STOP: {e}", file=sys.stderr)
        return None, nodes, False
    return sol, nodes, True


def verify(marks):
    diffs = set()
    for i in range(len(marks)):
        for j in range(i + 1, len(marks)):
            d = marks[j] - marks[i]
            if d in diffs:
                return False
            diffs.add(d)
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--bound", type=str, required=True, help="fraction, e.g. 147/128")
    ap.add_argument("--mode", choices=["sat", "unsat"], default="sat")
    ap.add_argument("--node-cap", type=int, default=200_000_000)
    ap.add_argument("--json", default=None)
    args = ap.parse_args()

    V = Fraction(args.bound)
    B = build_bounds(args.n, V)
    print(f"n={args.n} bound={V}={float(V):.6f} B[{args.n}]={B[args.n]} mode={args.mode}")
    t0 = time.time()
    sol, nodes, exhausted = dfs(args.n, B, args.node_cap)
    dt = time.time() - t0
    if not exhausted:
        print(f"INCONCLUSIVE (node cap hit): {nodes} nodes ({dt:.1f}s)")
        sys.exit(1)
    if sol is not None and args.mode == "sat":
        ratios = [Fraction(sol[k], k * k) for k in range(1, args.n + 1)]
        mx = max(ratios)
        assert verify(sol) and mx <= V
        print(f"SAT in {nodes} nodes ({dt:.1f}s): max_ratio={mx}={float(mx):.6f}")
        print("marks:", sol)
        if args.json:
            json.dump({"n": args.n, "bound": args.bound, "marks": sol,
                       "max_ratio": str(mx), "nodes": nodes, "seconds": dt},
                      open(args.json, "w"))
    elif args.mode == "unsat" and sol is None:
        print(f"UNSAT (exhaustive): no ruler with max b_k/k^2 <= {V}; {nodes} nodes ({dt:.1f}s)")
        if args.json:
            json.dump({"n": args.n, "bound": args.bound, "verdict": "UNSAT",
                       "nodes": nodes, "seconds": dt}, open(args.json, "w"))
    elif args.mode == "unsat" and sol is not None:
        print(f"UNSAT claim REFUTED — found counterexample in {nodes} nodes: {sol}", file=sys.stderr)
        sys.exit(2)
    else:
        # exhausted=True, sol=None, mode=sat => exhaustive UNSAT (no ruler at this bound)
        print(f"UNSAT (exhaustive, mode=sat): no ruler with max b_k/k^2 <= {V}; {nodes} nodes ({dt:.1f}s)")
        if args.json:
            json.dump({"n": args.n, "bound": args.bound, "verdict": "UNSAT",
                       "nodes": nodes, "seconds": dt}, open(args.json, "w"))
        sys.exit(1)


if __name__ == "__main__":
    main()