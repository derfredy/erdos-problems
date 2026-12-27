#!/usr/bin/env python3
"""probe_853.py — Erdős #853 (A390769): r(X) = menor par que NO aparece entre las
primeras X brechas entre primos consecutivos. Criba segmentada + marcado incremental;
checkpoint PROBE853_JSON por cada potencia de 10 (los resultados sobreviven a un kill).

Referencia de frontera (thealex9817, VERIFIED 24-dic): r(10^3)=36, r(10^4)=66,
r(10^5)=102, r(10^6)=156, r(10^7)=200. Objetivo: extender a 10^8 / 10^9.

Uso: python3 probe_853.py <X> [seg_size]
"""
import sys, time, json, math
import numpy as np

def base_primes(s):
    sv = np.ones(s + 1, dtype=bool)
    sv[0:2] = False
    for i in range(2, int(s**0.5) + 1):
        if sv[i]:
            sv[i*i::i] = False
    return [int(x) for x in np.nonzero(sv)[0]]

def main():
    X = int(sys.argv[1])
    seg = int(sys.argv[2]) if len(sys.argv) > 2 else 20_000_000
    t0 = time.time()
    # cota del primo X-ésimo (Dusart): p_X < X(ln X + ln ln X) para X grande; margen 2%
    lx = math.log(X)
    lxl = math.log(lx) if lx > 1 else 1.0
    bound = int(X * (lx + lxl) * 1.02) + 1000
    bp = base_primes(int(bound**0.5) + 1)

    seen_sz = 1 << 16  # 65536 — la brecha máxima hasta 2.5e10 es ~1e3, muy por debajo
    seen = np.zeros(seen_sz, dtype=bool)
    cps = [10**k for k in range(3, 13) if 10**k <= X]
    results = {}
    count = 0
    prev = None
    lo = 2
    nseg = 0
    while count < X and lo <= bound:
        hi = min(lo + seg, bound + 1)
        sa = np.ones(hi - lo, dtype=bool)
        for p in bp:
            start = ((max(lo, 2 * p) + p - 1) // p) * p
            if start < hi:
                sa[start - lo::p] = False
        idx = np.nonzero(sa)[0]
        if len(idx):
            idx += lo
            if prev is None:
                prev = int(idx[0])
                idx = idx[1:]
            if len(idx):
                chunk = np.empty(len(idx), dtype=np.int64)
                chunk[0] = int(idx[0]) - prev
                np.subtract(idx[1:], idx[:-1], out=chunk[1:])
                prev = int(idx[-1])
                c0 = count
                count += len(chunk)
                mx = int(chunk.max())
                if mx >= seen_sz:
                    print(f"FATAL: brecha {mx} >= visto {seen_sz}", flush=True)
                    sys.exit(2)
                for c in list(cps):
                    if c0 < c <= count:
                        cut = min(c, X) - c0
                        tmp = seen.copy()
                        tmp[chunk[:cut]] = True
                        ev = ~tmp[2::2]
                        if ev.all():
                            r = -1
                        else:
                            r = int(2 + 2 * int(np.argmax(ev)))
                        results[str(c)] = r
                        cps.remove(c)
                        print(f"CHECKPOINT x={c} r={r} primes_gaps={count} elapsed={time.time()-t0:.0f}s", flush=True)
                seen[chunk] = True
        nseg += 1
        if nseg % 100 == 0:
            print(f"seg {nseg} lo={lo} gaps={count} elapsed={time.time()-t0:.0f}s", flush=True)
        lo = hi

    out = {
        'problem': 853, 'oeis': 'A390769', 'target_X': X,
        'bound_primes': bound, 'segments': nseg,
        'gaps_total': count, 'wall_s': round(time.time() - t0, 1),
        'table': results,
        'frontier_ref': {'1000': 36, '10000': 66, '100000': 102, '1000000': 156, '10000000': 200,
                         'source': 'thealex9817 submission fuvxxj VERIFIED 2026-12-24'},
        'note': 'r(X) = menor par no presente entre las primeras X brechas primarias; criba segmentada, 1 core',
    }
    print('PROBE853_JSON ' + json.dumps(out))

if __name__ == '__main__':
    main()
