#!/usr/bin/env python3
"""Erdos #1191 — extend the site's certified n=21 witness via monotonicity.

rho_n = min over Golomb rulers of max_k b_k/k^2 is MONOTONE in n (a length
n+1 ruler restricts to a length-n ruler). The site certified rho_21 = 147/128
with witness W (report/1191 eq 3.2). If W extends by marks b_k with
b_k/k^2 <= 147/128 (i.e. b_k <= floor(147*k^2/128)) and all differences
distinct, then rho_n = 147/128 EXACTLY for the whole extended range — proved
by monotonicity + one witness, zero exhaustive search.

When the greedy extension is blocked (no admissible mark inside the bound),
we report the upper bound achieved and stop; exact values beyond need the
report's predecessor-UNSAT machinery.

Usage: python3 extend_witness.py [--n 40]
"""
import argparse
import json
from fractions import Fraction

# Site's certified optimal n=21 witness (report/1191 wave 8j, eq 3.2)
W21 = [0, 1, 3, 8, 12, 28, 34, 51, 69, 83, 98, 136, 157, 176, 213, 249,
       294, 307, 359, 383, 446, 500]
RHO21 = Fraction(147, 128)


def max_ratio(marks):
    return max(Fraction(marks[k], k * k) for k in range(1, len(marks)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=40)
    args = ap.parse_args()

    marks = list(W21)
    diffs = set()
    for i in range(len(marks)):
        for j in range(i + 1, len(marks)):
            diffs.add(marks[j] - marks[i])
    assert max_ratio(marks) == RHO21, f"sanity: witness rho = {max_ratio(marks)}"

    exact_to = 21  # rho_n = RHO21 proven for all n <= exact_to (monotonicity)
    blocked_at = None
    for k in range(22, args.n + 1):
        bound = (RHO21 * k * k).__floor__()
        lo = marks[-1] + 1
        x = None
        for c in range(lo, bound + 1):
            if all((c - y) not in diffs for y in marks):
                x = c
                break
        if x is None:
            blocked_at = k
            print(f"BLOCKED at k={k}: no admissible mark in [{lo}, {bound}] "
                  f"(greedy-from-witness cannot stay at rho_21)")
            break
        marks.append(x)
        for y in marks[:-1]:
            diffs.add(x - y)
        exact_to = k
        print(f"  k={k}: b={x} (ratio {Fraction(x, k*k)}), plateau continues")

    print(f"\nrho_n = 147/128 EXACT for n = 21..{exact_to} (monotonicity + witness)")
    if blocked_at:
        print(f"first blocked depth: {blocked_at} — exact values beyond need exhaustive work")
    out = {"marks": marks, "exact_rho_value": "147/128", "exact_through": exact_to,
           "blocked_at": blocked_at}
    with open(f"extend_witness_n{args.n}.json", "w") as f:
        json.dump(out, f, default=str)
    print(f"written extend_witness_n{args.n}.json (n_marks={len(marks)})")


if __name__ == "__main__":
    main()