#!/usr/bin/env python3
"""Reviewer check for erdos-852 — INDEPENDENT implementation (blind re-verification).

Written from the claim only, different language + different algorithm:
  - primes via a pure-Python sieve (not the C segmented sieve)
  - run lengths via naive per-start rescan with a set (not stamp arrays)
Compares against the C solver output for the same limit.

Usage: python3 f852_reviewer.py <limit> <c_solver_output_file>
"""
import sys

def sieve(limit):
    if limit < 2:
        return []
    s = bytearray([1]) * limit
    s[0] = s[1] = 0
    i = 2
    while i * i < limit:
        if s[i]:
            s[i*i:limit:i] = bytearray(len(range(i*i, limit, i)))
        i += 1
    return [i for i in range(2, limit) if s[i]]

def run(limit):
    primes = sieve(limit)
    gaps = [primes[i+1] - primes[i] for i in range(len(primes)-1)]
    ng = len(gaps)
    first_ge = {}
    count_ge = {}
    max_run = 0
    for n in range(ng):
        seen = set()
        rl = 0
        for m in range(n, ng):
            g = gaps[m]
            if g in seen:
                break
            seen.add(g)
            rl += 1
        if rl > max_run:
            max_run = rl
        for k in range(1, rl+1):
            count_ge[k] = count_ge.get(k, 0) + 1
            if k not in first_ge:
                first_ge[k] = n
    return max_run, first_ge, count_ge

def parse_c(path):
    max_run = None
    rows = {}
    with open(path) as f:
        for line in f:
            t = line.split()
            if not t:
                continue
            if t[0] == "max_run:":
                max_run = int(t[1])
            elif len(t) == 3 and t[0].isdigit():
                rows[int(t[0])] = (int(t[1]), int(t[2]))
    return max_run, rows

def main():
    limit = int(sys.argv[1])
    c_out = sys.argv[2]
    max_run, first_ge, count_ge = run(limit)
    c_max, c_rows = parse_c(c_out)
    ok = True
    if c_max != max_run:
        print(f"MISMATCH max_run: C={c_max} reviewer={max_run}")
        ok = False
    for k in range(1, (max_run or 0)+1):
        c_first, c_count = c_rows.get(k, (None, None))
        if c_first != first_ge.get(k) or c_count != count_ge.get(k):
            print(f"MISMATCH k={k}: C=({c_first},{c_count}) reviewer=({first_ge.get(k)},{count_ge.get(k)})")
            ok = False
    print("REVIEWER_OK" if ok else "REVIEWER_FAIL", f"(limit={limit}, max_run={max_run})")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()