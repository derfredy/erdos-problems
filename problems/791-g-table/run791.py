#!/usr/bin/env python3
"""
run791.py — verify the published #791 frontier (R(k) boundaries) and extend
the exact g(n) table to n=66..70 with exhaustive lower-bound proofs.

Outputs JSON to stdout + progress to stderr. Run on .70 (16c container).
"""
import sys, json, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from g791 import solve

# Published boundaries from report/791 wave 7m: g(n)=k for n in (R(k-1),R(k)]
# R = (0,2,4,8,12,16,20,26,32,40,46,54,64); g(65)=14.
BOUNDARIES = [(16,6),(20,7),(26,8),(32,9),(40,10),(46,11),(54,12),(64,13),(65,14)]
EXTEND = list(range(66, 71))

def g_of(n, kmax=20, tlimit=7200):
    """Smallest k with a covering k-set; also returns exhausted-lower proof."""
    for k in range(1, kmax+1):
        w, ex = solve(n, k, time_limit=tlimit)
        if w is not None:
            # lower bound: prove no (k-1)-set covers 0..n (exhaustion)
            if k == 1:
                return 1, sorted(w), True
            lw, lex = solve(n, k-1, time_limit=tlimit)
            lower_ok = (lw is None and lex)  # exhausted, no witness
            return k, sorted(w), lower_ok
    return None, None, False

def main():
    results = {}
    print("=== VERIFY published frontier ===", file=sys.stderr)
    for (n, expected) in BOUNDARIES:
        t = time.time()
        g, w, lower_ok = g_of(n)
        dt = time.time() - t
        ok = (g == expected and lower_ok)
        results[f"verify_{n}"] = {"g": g, "expected": expected, "ok": ok, "secs": round(dt,1)}
        print(f"n={n:>3}: g={g} expected={expected} {'OK' if ok else 'MISMATCH'} lower_proof={lower_ok} [{dt:.1f}s]", file=sys.stderr)
    print("=== EXTEND table (novel values) ===", file=sys.stderr)
    for n in EXTEND:
        t = time.time()
        g, w, lower_ok = g_of(n)
        dt = time.time() - t
        results[f"extend_{n}"] = {"g": g, "witness": w, "lower_proof": lower_ok, "secs": round(dt,1)}
        print(f"n={n:>3}: g={g} lower_proof={lower_ok} witness={w} [{dt:.1f}s]", file=sys.stderr)
    print(json.dumps(results, indent=1))

if __name__ == '__main__':
    main()