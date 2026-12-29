# Cross-checks for Erdos #1107 r=2 census: independent brute + anchors + negative controls.
# Stdlib only. Run on .70: python3 r2_checks.py
import subprocess, os

D = '/opt/mathmining/results/1107-r2'
BIN = os.path.join(D, 'sumfull1107')

def solver(r, N, one=1, lst=None):
    args = [BIN, str(r), str(N), f'--one={one}']
    if lst: args.append(f'--list={lst}')
    out = subprocess.run(args, capture_output=True, text=True, cwd=D)
    return out.stdout.strip()

def powerful(n):
    # n >= 1 powerful iff every prime exponent in n is >= 2
    if n == 1:
        return True
    d = 2
    m = n
    while d * d <= m:
        if m % d == 0:
            e = 0
            while m % d == 0:
                m //= d
                e += 1
            if e < 2:
                return False
        d += 1
    if m > 1:  # leftover prime with exponent 1
        return False
    return True

def count_powerful(N):
    # every powerful n has unique form a^2 * b^3 with b squarefree:
    # count = sum over squarefree b <= N^(1/3) of floor(sqrt(N / b^3))
    import math
    def squarefree(b):
        d = 2
        m = b
        while d * d <= m:
            if m % (d * d) == 0:
                return False
            if m % d == 0:
                m //= d
                if m % d == 0:
                    return False
            d += 1
        return True
    total = 0
    b = 1
    while b ** 3 <= N:
        if squarefree(b):
            total += math.isqrt(N // b ** 3)
        b += 1
    return total

# --- Anchor A: independent Python count of powerful numbers <= 1e8 (A001694) ---
print('ANCHOR_A_powerful_count_1e8_python =', count_powerful(10**8))

# --- Anchor B: solver coin count at 1e8 (ncoins column) ---
print('SOLVER_1e8 =', solver(2, 10**8))

# --- Cross-check C: brute sums-of-<=3-powerful up to 20000 vs solver same N ---
N = 20000
coins = [n for n in range(1, N + 1) if powerful(n)]
bits = 1  # S0 = {0}
mask = (1 << (N + 1)) - 1
for _ in range(3):
    acc = bits
    for c in coins:
        acc |= bits << c
        acc &= mask
    bits = acc
exc = [n for n in range(1, N + 1) if not (bits >> n) & 1]
print('BRUTE_ncoins_20000 =', len(coins))
print('BRUTE_exc_20000 =', exc)
print('SOLVER_20000 =', solver(2, 20000, lst='x_exc_20000.txt'))
print('SOLVER_exc_20000 =', open(os.path.join(D, 'x_exc_20000.txt')).read().split())

# --- Negative control D: drop coin 1 (--one=0) => 1 itself becomes exception ---
print('NEGCTRL_one0_20000 =', solver(2, 20000, one=0))

# --- Anchor E: solver at 4e7 reproduces OEIS A056828 frontier (no terms < 4e7) ---
print('SOLVER_4e7 =', solver(2, 40_000_000, lst='x_exc_4e7.txt'))
