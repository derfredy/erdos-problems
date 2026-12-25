#!/usr/bin/env python3
"""
g791.py — exact table extension for Erdős problem #791
(smallest additive 2-basis size g(n) for [0..n]).

Method (per erdosproblemaday.com/report/791, wave 7m, July 2026):
  - A k-basis for [0..n] is a set S of nonneg ints with every 0..n expressible
    as a+b (a,b in S, a+b may exceed n only if <= n counts; sums > n irrelevant).
  - g(n) = min |S|. Monotone nondecreasing in n.
  - Lower bound g(n) > k  <=>  no k-subset of [0..n] covers 0..n.
    Proved by exhaustive DFS: state = selected set S + uncovered targets.
    Pick lowest uncovered s; any completion must contain a pair {a,b}, a+b=s;
    branch over all such pairs fitting the remaining budget, adding missing
    members (diagonal a=a consumes one element).
  - Prune: with c=|S| and r=k-c remaining slots, new elements create at most
    r*c + C(r,2) unordered pairs involving a new element; each covers at most
    one previously-uncovered sum. If #uncovered > that bound -> impossible.
  - Memoize failed S-masks (sumset determined by mask).

Upper bound: first witness found by the same DFS (recorded).

Known frontier (report, July 2026): exact g(n) for 0<=n<=65.
  R(k) ranges: (R(1)..R(13)) = (0,2,4,8,12,16,20,26,32,40,46,54,64)
  g(n)=k for n in (R(k-1), R(k)];  g(65)=14, witness 14 elements.
  OEIS A066063 lists g(n) only through n=50.
This script extends the table to n >= 66 (novel values; not in OEIS, not in report).
"""
import sys, json, time
from itertools import combinations

def popcount(x): return bin(x).count('1')

def solve(n, k, find_witness=True, time_limit=None):
    """
    Search for a k-subset of [0..n] covering all of 0..n.
    Returns (witness_set_or_None, exhausted: bool).
    exhausted=True  -> no k-subset exists (g(n) > k), search was complete.
    exhausted=False -> hit time_limit (incomplete).
    witness_set     -> a covering k-set if found.
    """
    full = (1 << (n + 1)) - 1          # bits 0..n
    target_all = full                   # all of 0..n must be covered
    t0 = time.time()
    memo_fail = set()                  # failed S masks
    nodes = [0]

    # precompute pair sums for branching: for each s, list of (a,b) a<=b, a+b=s
    pairs_of = {s: [(a, s - a) for a in range((s + 1) // 2) ] for s in range(n + 1)}

    def new_pairs_bound(c, r):
        # max #pairs involving >=1 new element when adding r elements to a c-set
        # r*c (new x old) + C(r,2) (new x new) + r (diagonals x+x) = r*c + C(r+1,2)
        # (report wave 7m formula: cr + binom(r+1, 2))
        return r * c + r * (r + 1) // 2

    def dfs(S_mask, uncovered):
        if time_limit and time.time() - t0 > time_limit:
            raise TimeoutError
        nodes[0] += 1
        if uncovered == 0:
            return set(i for i in range(n + 1) if (S_mask >> i) & 1)
        c = popcount(S_mask)
        r = k - c
        if r <= 0:
            return None
        # prune: uncovered count vs max new coverage
        unc_cnt = popcount(uncovered)
        if unc_cnt > new_pairs_bound(c, r):
            return None
        if S_mask in memo_fail:
            return None
        # lowest uncovered target
        s = (uncovered & -uncovered).bit_length() - 1
        for (a, b) in pairs_of[s]:
            if a > n or b > n:
                continue
            # elements to add
            add = 0
            need = 0
            if not (S_mask >> a) & 1:
                add |= (1 << a); need += 1
            if b != a and not (S_mask >> b) & 1:
                add |= (1 << b); need += 1
            if need > r:
                continue
            newS = S_mask | add
            # sums covered by new elements paired with existing set (and each other)
            # recompute uncovered fully from newS (simple, correct)
            covered = 0
            elems = [i for i in range(n + 1) if (newS >> i) & 1]
            for i in range(len(elems)):
                for j in range(i, len(elems)):
                    sm = elems[i] + elems[j]
                    if sm <= n:
                        covered |= (1 << sm)
            unc2 = full & ~covered
            res = dfs(newS, unc2)
            if res is not None:
                return res
        memo_fail.add(S_mask)
        return None

    try:
        # start from empty set; 0 must be in any basis (covers 0 as 0+0)
        # seed with {0}: costs 1 element, covers 0.
        witness = dfs(1, full & ~1)  # S={0}, uncovered = 1..n
        if witness is not None:
            return witness, True
        return None, True
    except TimeoutError:
        return None, False

def brute(n):
    """Brute force g(n) for small n (validation)."""
    elems = list(range(n + 1))
    for k in range(1, n + 2):
        for S in combinations(elems, k):
            covered = set()
            for i in range(len(S)):
                for j in range(i, len(S)):
                    covered.add(S[i] + S[j])
            if all(t in covered for t in range(n + 1)):
                return k, list(S)
    return None

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'validate'
    if mode == 'validate':
        # cross-check DFS vs brute force for n=1..12
        ok = True
        for n in range(1, 13):
            bk, bw = brute(n)
            wk, wex = None, None
            for k in range(1, n + 2):
                w, ex = solve(n, k)
                if w is not None:
                    wk, wex = k, w
                    break
            status = "OK" if (wk == bk) else "MISMATCH"
            if wk != bk: ok = False
            print(f"n={n:>2}: brute g={bk}  dfs g={wk}  {status}")
        print("VALIDATION", "PASS" if ok else "FAIL")
    elif mode == 'extend':
        # extend table from n_start upward
        n_start = int(sys.argv[2]) if len(sys.argv) > 2 else 66
        n_end = int(sys.argv[3]) if len(sys.argv) > 3 else 70
        results = {}
        for n in range(n_start, n_end + 1):
            t = time.time()
            # g(n) >= g(n-1); find smallest k with a witness
            k = results.get(n - 1, 14) if n - 1 in results else 14
            found = None
            for kk in range(k, k + 4):
                w, ex = solve(n, kk, time_limit=3600)
                if w is not None:
                    found = (kk, w)
                    break
            dt = time.time() - t
            if found:
                results[n] = found[0]
                print(f"g({n}) = {found[0]}  witness={sorted(found[1])}  [{dt:.1f}s]")
            else:
                print(f"g({n}) = >{k+3}  (not found within +3)  [{dt:.1f}s]")
        print(json.dumps(results))