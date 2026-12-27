#!/usr/bin/env python3
"""Independent exact-rational replay of the certified thresholds for Erdős #142.

Verifies with EXACT rational arithmetic (no floating point in any decision):

  B(λ) = sqrt(8·log2(1/λ))   lies inside the open interval claimed for each
  published construction, and the strict grid upper bound holds.

Inputs (from Donahue v1.0.2 correction, CLAIMS.md "Correction 2026-12-20"):
  - signed asymmetric construction (Donahue):  λ = 145129603/250000000
    claimed open interval for B: (2.505332345001703, 2.505332345001704)
    strict grid bound: C < 2.505332346 (10^-9 grid)
  - Lewis, tower interpolation:                λ = 5805185281/10^10
    claimed open interval for B: (2.505331884336506, 2.505331884336507)
    note: the rounded decimal 2.5053318843 lies BELOW the threshold.

Recipe per the correction (CLAIMS.md):
  x = 1/λ, z = 1 - 1/x;  ln x = Σ_{j≥1} z^j / j, partial sum to N=84 terms,
  remainder positive and bounded by the geometric bound z^(N+1)/((N+1)(1-z)).
  ln 2 computed the same way with x = 2 (z = 1/2).
  B^2 = 8·ln(1/λ)/ln 2 — interval arithmetic on the two series bounds, then
  containment checks against the squared claimed endpoints.

Controls (must FAIL, proving the checks discriminate):
  - Donahue λ perturbed by +10^-9 must fall OUTSIDE the claimed interval.
  - The grid bound one step below (2.505332345) must be REJECTED as a strict
    upper bound (B is above it).

Usage: python3 -I -B threshold_check.py   (exit 0 = all checks pass)
"""
import sys
from fractions import Fraction as Q

N_TERMS = 84


def ln_bounds(x: Q):
    """Rigorous interval (lo, hi) for ln(x), x > 1, via the z-series."""
    z = 1 - 1 / x
    assert 0 < z < 1, "z must be in (0,1)"
    s = Q(0)
    zj = z
    for j in range(1, N_TERMS + 1):
        s += zj / j
        zj *= z
    rem = zj / ((N_TERMS + 1) * (1 - z))  # > 0, geometric comparison bound
    return s, s + rem


def b2_interval(lam: Q):
    """Rigorous interval for B(λ)^2 = 8·ln(1/λ)/ln 2."""
    a_lo, a_hi = ln_bounds(1 / lam)   # ln(1/λ)
    b_lo, b_hi = ln_bounds(Q(2))      # ln 2
    return 8 * a_lo / b_hi, 8 * a_hi / b_lo


def check_contains(r_lo, r_hi, lo, hi):
    """True iff rigorous interval (r_lo, r_hi) ⊆ open (lo², hi²)."""
    return r_lo >= lo * lo and r_hi <= hi * hi


def main():
    failures = []

    # ---- Donahue signed asymmetric construction -----------------------------
    lam_d = Q(145129603, 250000000)          # 0.580518412 exactly
    r_lo, r_hi = b2_interval(lam_d)
    lo_d, hi_d = Q('2.505332345001703'), Q('2.505332345001704')
    ok = check_contains(r_lo, r_hi, lo_d, hi_d)
    print(f"Donahue λ={float(lam_d):.12f}: B² ∈ [{float(r_lo):.15f}, {float(r_hi):.15f}]")
    print(f"  claimed B ∈ ({float(lo_d):.15f}, {float(hi_d):.15f})  -> "
          f"{'PASS' if ok else 'FAIL'}")
    if not ok:
        failures.append("donahue-interval")

    # strict grid bound C < 2.505332346
    grid_ok = Q(2505332346, 10**9)
    ok_grid = r_hi < grid_ok * grid_ok
    print(f"  strict bound B < 2.505332346 (10^-9 grid): {'PASS' if ok_grid else 'FAIL'}")
    if not ok_grid:
        failures.append("donahue-grid")

    # control: one grid step below must be rejected (B is above it)
    below = Q(2505332345, 10**9)
    ctl = r_hi >= below * below
    print(f"  control: bound 2.505332345 rejected (B above it): {'PASS' if ctl else 'FAIL'}")
    if not ctl:
        failures.append("donahue-control-below")

    # control: λ perturbed by +1e-9 must leave the claimed interval
    lam_p = lam_d + Q(1, 10**9)
    p_lo, p_hi = b2_interval(lam_p)
    ctl2 = not check_contains(p_lo, p_hi, lo_d, hi_d)
    print(f"  control: λ+1e-9 falls outside claimed interval: {'PASS' if ctl2 else 'FAIL'}")
    if not ctl2:
        failures.append("donahue-control-perturb")

    # ---- Lewis tower interpolation ------------------------------------------
    lam_l = Q(5805185281, 10**10)            # 0.580518528100 exactly
    l_lo, l_hi = b2_interval(lam_l)
    lo_l, hi_l = Q('2.505331884336506'), Q('2.505331884336507')
    ok = check_contains(l_lo, l_hi, lo_l, hi_l)
    print(f"\nLewis   λ={float(lam_l):.12f}: B² ∈ [{float(l_lo):.15f}, {float(l_hi):.15f}]")
    print(f"  claimed B ∈ ({float(lo_l):.15f}, {float(hi_l):.15f})  -> "
          f"{'PASS' if ok else 'FAIL'}")
    if not ok:
        failures.append("lewis-interval")

    # note from the correction: rounded 2.5053318843 lies BELOW the threshold
    rounded = Q('2.5053318843')
    ok_note = l_lo >= rounded * rounded
    print(f"  note check: rounded 2.5053318843 below B: {'PASS' if ok_note else 'FAIL'}")
    if not ok_note:
        failures.append("lewis-rounded-note")

    # ordering control: Lewis constant strictly below Donahue's
    ok_order = l_hi < r_lo
    print(f"  ordering: Lewis B < Donahue B (stronger bound): {'PASS' if ok_order else 'FAIL'}")
    if not ok_order:
        failures.append("ordering")

    print()
    if failures:
        print(f"RESULT: FAIL ({', '.join(failures)})")
        return 1
    print("RESULT: ALL CHECKS PASS")
    return 0


if __name__ == '__main__':
    sys.exit(main())