#!/usr/bin/env python3
"""
verify470.py — Independent verifier for Kawane's Theorem 4 (Erdős #470, Part II).

Theorem 4 (v2 preprint, Zenodo 24954485): let k >= 2, M = 2^(k+1), C = 2^(k+2) = 2M.
Primes p = C - a, q = C + b, odd a > b >= 1, s = (a-b-4)/2 >= 0, a < M.
R = ab + a - b - 1 = (a-1)(b+1) = 2tM + r (0 <= r < 2M), j = s + t.
Whenever j + 1 < M: n = 2^k * p * q is a PWN  <=>  j*b <= r < M - (j+1)*a.

PWN = primitive weird number: weird (abundant + not pseudoperfect) AND every proper
divisor non-weird. For n = 2^k*p*q the theorem reduces this to:
  (1) abundant: sigma(n) > 2n
  (2) delta(n) = sigma(n) - 2n NOT representable as w + u*p + v*q, w,u,v in [0, M-1]
      (subsets of proper divisors {2^i}, {2^i p}, {2^i q}; the 2^i*p*q terms all
       exceed delta(n) since pq > delta(n))
  (3) the three maximal proper divisors 2^k p, 2^k q, 2^(k-1) p q are deficient
      (deficiency is monotone under division => all proper divisors non-abundant)

Mersenne side (corollary b): b = -1, k >= 1, q = C - 1 prime (so C = 2^(k+2),
q = 2^(k+2) - 1), odd 3 <= a < M: 2^k * (C - a) * (C - 1) is a PWN iff a(a-1) < C.
Wait — careful: corollary (b) says p = C - a, q = 2^(k+2) - 1 = C - 1, i.e. b = -1
in the p/q parametrisation q = C + b. The PWN criterion there: a(a-1) < 2^(k+2).

Usage:
  python3 verify470.py smoke          # k=2..7 must give 1151 pairs; k=2..11 -> 971
  python3 verify470.py run 12 14      # exhaustive k=12..14
"""
import sys, time

def isprime(n):
    """Deterministic Miller-Rabin (valid for all n < 3.3e24 with these bases)."""
    if n < 2:
        return False
    for sp in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % sp == 0:
            return n == sp
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True

def check_pair(k, a, b):
    """Return dict with criterion verdict + brute-force verdict for one (a,b) pair."""
    M = 1 << (k + 1)
    C = 1 << (k + 2)
    p, q = C - a, C + b
    n = (1 << k) * p * q
    sigma_n = (M - 1) * (p + 1) * (q + 1)
    delta = sigma_n - 2 * n

    abundant = sigma_n > 2 * n

    # (2) representability of delta as w + u*p + v*q, w,u,v in [0, M-1]
    # For each u: need v in [0, M-1] with delta - u*p - v*q in [0, M-1]
    #   v in [ceil((delta - u*p - M + 1)/q), floor((delta - u*p)/q)]
    representable = False
    dp = delta
    for u in range(M):
        rem = dp - u * p
        if rem < 0:
            break  # u*p grows; v >= 0 => rem - v*q <= rem < 0 for u*p > delta
        lo_v = -((-(rem - M + 1)) // q)   # ceil((rem - M + 1)/q)
        hi_v = rem // q                    # floor(rem/q)
        lo_v = max(lo_v, 0)
        hi_v = min(hi_v, M - 1)
        if lo_v <= hi_v:
            representable = True
            break

    # (3) deficiency of the three maximal proper divisors:
    # deficient(m) <=> 2m - sigma(m) > 0. (Kawane's delta is abundance sigma-2n;
    # his "delta(2^k p) = a - M - 1 < 0" <=> our 2m-sigma = M - a + 1 > 0.)
    sigma_2kp = (M - 1) * (p + 1)          # sigma(2^k * p)
    def_2kp = 2 * (1 << k) * p - sigma_2kp # = p - M + 1 = M - a + 1 > 0 (a < M)
    sigma_2kq = (M - 1) * (q + 1)
    def_2kq = 2 * (1 << k) * q - sigma_2kq
    sigma_2km1pq = (M // 2 - 1) * (p + 1) * (q + 1)
    def_2km1pq = 2 * ((1 << (k - 1)) * p * q) - sigma_2km1pq
    primitive = def_2kp > 0 and def_2kq > 0 and def_2km1pq > 0

    weird = abundant and not representable
    pwn_bf = weird and primitive

    # criterion (Theorem 4)
    s = (a - b - 4) // 2
    R = (a - 1) * (b + 1)
    t, r = divmod(R, 2 * M)
    j = s + t
    in_scope = (j + 1 < M)
    criterion = (j * b <= r < M - (j + 1) * a)

    return dict(k=k, a=a, b=b, p=p, q=q, n=n, s=s, t=t, r=r, j=j,
                in_scope=in_scope, criterion=criterion, pwn_bf=pwn_bf,
                abundant=abundant, representable=representable, primitive=primitive,
                weird=weird)

def enum_pairs(k):
    """Yield (a, b) for all prime pairs p=C-a, q=C+b in the theorem domain."""
    M = 1 << (k + 1)
    C = 1 << (k + 2)
    # p = C - a prime, a odd, 5 <= a < M  =>  p in (C-M, C-5], p prime, C-p odd
    primes_p = [x for x in range(C - M + 1, C - 4) if x % 2 == 1 and isprime(x)]
    # q = C + b prime, b odd, 1 <= b <= a-4  =>  q in (C, C + a - 4]
    for p in primes_p:
        a = C - p
        if a < 5 or a >= M:
            continue
        qmax = C + a - 4
        for q in range(C + 1, qmax + 1, 2):  # q odd => b = q-C odd
            if isprime(q):
                yield a, q - C

def mersenne_checks(k):
    """Corollary (b): b=-1 side. q = C-1 prime, odd a in [3, M). PWN iff a(a-1) < C."""
    M = 1 << (k + 1)
    C = 1 << (k + 2)
    q = C - 1
    if not isprime(q):
        return []
    out = []
    for a in range(3, M, 2):
        p = C - a
        if not isprime(p):
            continue
        n = (1 << k) * p * q
        sigma_n = (M - 1) * (p + 1) * (q + 1)
        delta = sigma_n - 2 * n
        abundant = sigma_n > 2 * n
        representable = False
        for u in range(M):
            rem = delta - u * p
            if rem < 0:
                break
            lo_v = max(-((-(rem - M + 1)) // q), 0)
            hi_v = min(rem // q, M - 1)
            if lo_v <= hi_v:
                representable = True
                break
        # primitivity: maximal proper divisors 2^k p, 2^k q, 2^(k-1) p q deficient
        def_2kp = 2 * (1 << k) * p - (M - 1) * (p + 1)
        def_2kq = 2 * (1 << k) * q - (M - 1) * (q + 1)
        def_2km1pq = 2 * ((1 << (k - 1)) * p * q) - (M // 2 - 1) * (p + 1) * (q + 1)
        primitive = def_2kp > 0 and def_2kq > 0 and def_2km1pq > 0
        pwn_bf = abundant and not representable and primitive
        criterion = a * (a - 1) < C
        out.append(dict(k=k, a=a, p=p, q=q, criterion=criterion, pwn_bf=pwn_bf))
    return out

def run(k1, k2, mode='main'):
    total_pairs = mismatches = pwns = 0
    t0 = time.time()
    for k in range(k1, k2 + 1):
        kp = km = 0
        for a, b in enum_pairs(k):
            kp += 1
            res = check_pair(k, a, b)
            if res['in_scope']:
                if res['criterion'] != res['pwn_bf']:
                    mismatches += 1
                    print(f"MISMATCH k={k} a={a} b={b}: crit={res['criterion']} bf={res['pwn_bf']}")
                if res['pwn_bf']:
                    pwns += 1
        if mode == 'mersenne':
            mp = mm2 = 0
            for res in mersenne_checks(k):
                mp += 1
                if res['criterion'] != res['pwn_bf']:
                    mm2 += 1
                    print(f"MERSENNE MISMATCH k={k} a={res['a']}")
            print(f"k={k}: mersenne pairs={mp} mismatches={mm2}")
            total_pairs += mp
            mismatches += mm2
        else:
            print(f"k={k}: prime pairs={kp} (cumulative {total_pairs + kp})")
            total_pairs += kp
    print(f"TOTAL pairs={total_pairs} PWNs={pwns} mismatches={mismatches} time={time.time()-t0:.1f}s")

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'smoke'
    if cmd == 'smoke':
        print('--- smoke k=2..7 (target 1151 pairs) ---')
        run(2, 7)
        print('--- smoke k=2..11 (target 971 pairs, 55 t=0 PWNs + 22 t>=1) ---')
        # recount with t split
        t0s = t1s = 0
        for k in range(2, 12):
            for a, b in enum_pairs(k):
                res = check_pair(k, a, b)
                if res['in_scope'] and res['pwn_bf']:
                    if res['t'] == 0: t0s += 1
                    else: t1s += 1
        print(f'PWN split k=2..11: t=0 -> {t0s} (target 55), t>=1 -> {t1s} (target 22)')
        run(2, 11)
    elif cmd == 'run':
        run(int(sys.argv[2]), int(sys.argv[3]))
    elif cmd == 'mersenne':
        run(int(sys.argv[2]), int(sys.argv[3]), mode='mersenne')