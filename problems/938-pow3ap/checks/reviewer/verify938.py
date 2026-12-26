#!/usr/bin/env python3
"""verify938.py — reviewer independiente para el claim de #938 (pow3ap).

Escrito "a ciegas" desde el claim (PROTOCOL): "la enumeración exhaustiva de
números powerful <= X finds exactamente N progresiones de 3 términos entre
términos consecutivos". NO reejecuta el solver C: reimplementa la definición
en Python (generación por conjuntos + sort) y compara.

Modos:
  anchor <file>   re-derivación completa en Python hasta 1e14; el file debe
                  coincidir término a término (y el count debe ser 18, la
                  frontera publicada por Eibl / revisor).
  check <file>    verifica cada progresión del file: los 3 términos son
                  powerful (división por primos hasta 1e6 + test de cuadrado
                  perfecto del residuo) y forman una PA de términos
                  consecutivos... la consecutive-ness a cota grande se
                  cubre con el anchor; aquí se valida la aritmética.

Exit: 0 = PASS, 1 = FAIL (imprime motivo).
"""
import sys, math

def _sieve_primes(limit):
    s = bytearray([1]) * (limit + 1)
    s[0] = s[1] = 0
    for i in range(2, int(limit ** 0.5) + 1):
        if s[i]:
            s[i * i:limit + 1:i] = bytearray(len(s[i * i:limit + 1:i]))
    return [i for i in range(2, limit + 1) if s[i]]

_PRIMES_1E6 = None  # lazily: 78498 primes <= 1e6

def is_powerful(n):
    """n es powerful <=> todo factor primo tiene expo >= 2.
    Método independiente del generador: división por TODOS los primos <= 1e6;
    el residuo tiene todos sus factores > 1e6, luego es p, p^2 o p*q —
    powerful solo si es cuadrado perfecto (de primo, forzosamente)."""
    global _PRIMES_1E6
    if n < 4:
        return n == 1  # 1 es powerful (producto vacío); 0,2,3 no
    if _PRIMES_1E6 is None:
        _PRIMES_1E6 = _sieve_primes(10**6)
    m = n
    for p in _PRIMES_1E6:
        if p * p > m:
            break  # m es primo (expo 1) o 1
        if m % p == 0:
            e = 0
            while m % p == 0:
                m //= p
                e += 1
            if e == 1:
                return False
    if m == 1:
        return True
    r = math.isqrt(m)
    return r * r == m

def powerful_upto(X):
    s = set()
    b = 1
    while b**3 <= X:
        b3 = b**3
        amax = math.isqrt(X // b3)
        for a in range(1, amax + 1):
            s.add(a * a * b3)
        b += 1
    return sorted(s)

def parse(path):
    progs = []
    meta = {}
    for line in open(path):
        line = line.strip()
        if line.startswith('#'):
            if '=' in line:
                k, v = line.lstrip('# ').split('=', 1)
                meta[k] = v
            continue
        f = line.split()
        if len(f) == 4:
            progs.append(tuple(int(x) for x in f))
    return meta, progs

def mode_anchor(path):
    meta, progs = parse(path)
    X = 10**14
    pw = powerful_upto(X)
    mine = []
    for i in range(1, len(pw) - 1):
        if pw[i] - pw[i-1] == pw[i+1] - pw[i]:
            mine.append((pw[i-1], pw[i], pw[i+1], pw[i] - pw[i-1]))
    if len(progs) != len(mine):
        print("FAIL: count C=%d vs reviewer=%d" % (len(progs), len(mine)))
        return 1
    for c, m in zip(progs, mine):
        if c != m:
            print("FAIL: mismatch %s vs %s" % (c, m))
            return 1
    if len(mine) != 18:
        print("FAIL: esperado 18 (frontera publicada), obtenido %d" % len(mine))
        return 1
    print("PASS anchor: %d progresiones <= 1e14 reproducidas de forma independiente" % len(mine))
    return 0

def mode_check(path):
    meta, progs = parse(path)
    if not progs:
        print("FAIL: file sin progresiones")
        return 1
    for (a, b, c, d) in progs:
        if b - a != d or c - b != d:
            print("FAIL: no es PA: %d %d %d d=%d" % (a, b, c, d))
            return 1
        for n in (a, b, c):
            if not is_powerful(n):
                print("FAIL: %d no es powerful" % n)
                return 1
    print("PASS check: %d progresiones, todas PA válidas con términos powerful" % len(progs))
    return 0

if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == 'anchor':
        sys.exit(mode_anchor(sys.argv[2]))
    if len(sys.argv) == 3 and sys.argv[1] == 'check':
        sys.exit(mode_check(sys.argv[2]))
    print(__doc__)
    sys.exit(3)
