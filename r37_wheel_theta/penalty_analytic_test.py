#!/usr/bin/env python3
"""P0-02 analytic penalty test — frozen θ-curriculum shaping vs the GPT P0 verdict table.

Formula (P0-FREEZE §2, frozen v0.2.4):
    sat(θ)  = min[ max((θ* − θ) / 5°, 0)², 1 ]        (one-sided shortfall saturation)
    r_new   = r_base − λ · g(t) · sat(θ)              (penalty added to reward = −λ·g·sat)

Verdict table (GPT P0 verdict §3.2 / §7, θ* = 30.5°, g = 1, λ = 0.9913):
    θ       : 30.5   32     29     27.5   25.5   24.9
    sat     : 0      0      0.09   0.36   1.00   1.00
    actual added penalty = −λ · sat

Also checks the frozen invariants:
  - λ = 0 ⇒ added penalty ≡ 0 (G0-1 analytic side; kit-level byte-equivalence is separate)
  - sat(θ*) = 0, sat(θ* − 5°) = 1, sat(θ* + x) = 0, monotone non-increasing in θ

Exit 0 = PASS (all |Δ| ≤ 1e-12), exit 1 = FAIL.
"""
from __future__ import annotations

import sys

LAM = 0.9913
THETA_STAR = 30.5
SAT_WIDTH = 5.0
TOL = 1e-12


def sat(theta: float, theta_star: float = THETA_STAR, width: float = SAT_WIDTH) -> float:
    shortfall = max(theta_star - theta, 0.0)
    return min((shortfall / width) ** 2, 1.0)


def added_penalty(theta: float, g: float = 1.0, lam: float = LAM) -> float:
    return -lam * g * sat(theta)


# verdict table: (θ, expected sat at θ*=30.5, g=1)
TABLE = [(30.5, 0.0), (32.0, 0.0), (29.0, 0.09), (27.5, 0.36), (25.5, 1.00), (24.9, 1.00)]


def main() -> int:
    ok = True
    print(f"θ*={THETA_STAR}°  g=1  λ={LAM}   (GPT P0 verdict §3.2 table)")
    print(f"{'θ':>6} {'sat':>10} {'exp':>6} {'|Δ|':>12} {'−λ·sat':>12}  status")
    for th, exp in TABLE:
        s = sat(th)
        d = abs(s - exp)
        p = added_penalty(th)
        status = "PASS" if d <= TOL else "FAIL"
        ok &= d <= TOL
        print(f"{th:6.1f} {s:10.6f} {exp:6.2f} {d:12.3e} {p:12.6f}  {status}")

    # invariant: λ=0 ⇒ zero penalty everywhere on the table
    for th, _ in TABLE:
        p0 = added_penalty(th, g=1.0, lam=0.0)
        if p0 != 0.0:
            ok = False
            print(f"FAIL λ=0 penalty at θ={th}: {p0}")
    print("λ=0 ⇒ added penalty ≡ 0 on table: " + ("PASS" if ok else "FAIL"))

    # invariants
    checks = [
        ("sat(θ*)=0", sat(THETA_STAR) == 0.0),
        ("sat(θ*−5°)=1", sat(THETA_STAR - SAT_WIDTH) == 1.0),
        ("sat(θ*+1°)=0", sat(THETA_STAR + 1.0) == 0.0),
        ("monotone non-increasing in θ",
         all(sat(a) >= sat(b) for a, b in zip([x * 0.5 for x in range(40, 90)],
                                              [(x + 1) * 0.5 for x in range(40, 90)]))),
    ]
    for name, passed in checks:
        ok &= passed
        print(f"{name}: {'PASS' if passed else 'FAIL'}")

    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())