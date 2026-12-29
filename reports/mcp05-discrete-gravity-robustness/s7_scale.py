#!/usr/bin/env python3
"""S7 - is a0 an independent physical parameter of the operator?

Two measurements and one piece of arithmetic.

(A) Numerical degeneracy.  The field equation

        sum_j mu(|Phi_i-Phi_j| / (a0 h)) (Phi_i - Phi_j) = 4 pi G rho_i h^2

is invariant under (Phi, a0, rho) -> (lam Phi, lam a0, lam rho) at fixed h, so
the dimensionless output C depends only on the combination M/a0 and on the
ratios r/r_M, h/r_M with r_M = sqrt(G M / a0).  Measured: four (M, a0) pairs
with the same r_M must give the same C to machine precision.

(B) Only r_M matters.  With M fixed and a0 varying, C(r) must collapse onto
C(r/r_M).

(C) The dimensionful identification the package ships, a0 = c^2 sqrt(Lambda),
evaluated against the MOND scale the same programme uses elsewhere.
"""
import json
import math
import sys
import time

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import aqual3d as A
import common as C

OUT = {}
t0 = time.time()

h, R = 0.25, 4.0
N = int(round(8.0 / h)) + 1
RAD = [1.0, 2.0]


def main():
    print(f"S7  N={N} h={h} R_bc={R}")
    print("\n(A) same r_M = 1, different (M, a0): C must be identical")
    print(f"  {'M':>8} {'a0':>8} {'r_M':>6} {'r':>4} {'C_meas':>10} {'C_six':>9} {'resid':>9}")
    pairs = []
    for M, a0 in ((1.0, 1.0), (4.0, 4.0), (0.25, 0.25), (100.0, 100.0)):
        case = C.solve_case(N, h, M, a0, RAD, bc="sphere", r_bc=R, dr_frac=0.12)
        pairs.append({"M": M, "a0": a0, "rM": case["rM"],
                      "residual": case["residual"], "rows": case["rows"]})
        for row in case["rows"]:
            print(f"  {M:8.3f} {a0:8.3f} {case['rM']:6.3f} {row['r']:4.1f} "
                  f"{row['C_meas']:10.7f} {row['C_six']:9.5f} {case['residual']:9.1e}")
    OUT["A_degeneracy"] = pairs

    print("\n(B) M = 1 fixed, a0 varying: C(r) collapses onto C(r/r_M)")
    print(f"  {'a0':>7} {'r_M':>6} {'r':>4} {'r/r_M':>7} {'C_meas':>9} {'C_an':>8} {'dev':>9}")
    collapse = []
    for a0 in (0.25, 1.0, 4.0):
        case = C.solve_case(N, h, 1.0, a0, [0.5, 1.0, 2.0], bc="sphere", r_bc=R,
                            dr_frac=0.12)
        collapse.append({"a0": a0, "rM": case["rM"], "rows": case["rows"]})
        for row in case["rows"]:
            print(f"  {a0:7.3f} {case['rM']:6.3f} {row['r']:4.1f} {row['r_over_rM']:7.3f} "
                  f"{row['C_meas']:9.5f} {row['C_analytic']:8.5f} {row['rel_dev']:+9.1e}")
    OUT["B_collapse"] = collapse

    # ---------------- (C) the shipped dimensionful identification
    c = 2.998e8
    Lam = 1.11e-52          # Planck 2018, as in src/lambda_screening.py
    a0_lambda = c * c * math.sqrt(Lam)
    arith = {
        "c": c, "Lambda_m-2": Lam,
        "a0_lambda_m_s2": a0_lambda,
        "a0_lambda_over_1.2e-10": a0_lambda / 1.2e-10,
        "a0_lambda_over_g_dagger_2.51e-10": a0_lambda / 2.51e-10,
        "C2": 2.32 ** 2,
        "a0_eff_over_1.2e-10": 2.32 ** 2 * a0_lambda / 1.2e-10,
        "a0_eff_over_g_dagger": 2.32 ** 2 * a0_lambda / 2.51e-10,
        "L_Lambda_metres": 1.0 / math.sqrt(Lam),
    }
    print("\n(C) shipped identification a0 = c^2 sqrt(Lambda):")
    for k, v in arith.items():
        print(f"  {k:38s} {v:.6g}")
    print("  reference MOND scales: empirical a0 = 1.2e-10 m/s^2;")
    print("  this programme's own Track-1 g_dagger = 2.51e-10 m/s^2 (AGENTS.md)")
    OUT["C_arithmetic"] = arith

    C.dump("results_s7_scale.json", OUT)


if __name__ == "__main__":
    main()
    print(f"\ntotal {time.time()-t0:.0f}s")
