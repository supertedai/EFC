#!/usr/bin/env python3
"""S3b - the mass-scaling exponent p for each boundary and source variant.

Item 3 of the brief asks for C *and* p for every boundary/source choice, so the
same variants as S3 are repeated over a mass range at fixed box and spacing.
Box L = 8 (R_bc = 4), h = 0.25, six masses with r_M in [0.6, 2.0].
"""
import math
import sys
import time

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import aqual3d as A
import common as C

OUT = {}
t0 = time.time()
L, h, a0 = 8.0, 0.25, 1.0
N = int(round(L / h)) + 1
MASSES = list(np.geomspace(0.6, 2.0, 6) ** 2)


def p_for(tag, **kw):
    cases = []
    for M in MASSES:
        rM = math.sqrt(M / a0)
        radii = np.geomspace(max(1.5 * h, 0.35 * rM), 0.92 * 0.5 * L, 20)
        case = C.solve_case(N, h, M, a0, radii, dr_frac=0.1, **kw)
        rt = C.find_crossing(case["rows"], a0, key="g_mean")
        case["r_trans"] = rt
        cases.append(case)
    p, sc, n = C.fit_power_law([c["M"] for c in cases],
                               [c["r_trans"] for c in cases])
    ratio = [c["r_trans"] / c["rM"] for c in cases if np.isfinite(c["r_trans"])]
    # C at r = 10 r_M for the deepest-MOND mass in the range
    C_rows = [row for c in cases for row in c["rows"]
              if abs(row["r_over_rM"] - 10.0) < 1.0]
    C_mean = float(np.mean([row["C_meas"] for row in C_rows])) if C_rows else float("nan")
    print(f"  {tag:20s} p={p:+.4f} (sc {sc:.4f}, n={n})  "
          f"mean r_t/r_M={np.mean(ratio) if ratio else float('nan'):.4f}  "
          f"C(10 r_M)={C_mean:.4f}")
    OUT[tag] = {"p": p, "scatter": sc, "n": n,
                "mean_r_trans_over_rM": float(np.mean(ratio)) if ratio else None,
                "C_at_10rM": C_mean, "cases": cases}


def main():
    print(f"S3b  L={L} R_bc={L/2} h={h} N={N}, 6 masses r_M in [0.6, 2.0]")
    p_for("sphere", bc="sphere", r_bc=0.5 * L)
    p_for("dirichlet-1.5h", bc="dirichlet", margin=1.5)
    p_for("dirichlet-6.0h", bc="dirichlet", margin=6.0)
    p_for("open+pin", bc="open", pin_corner=True)
    p_for("source r<2h", bc="sphere", r_bc=0.5 * L, r_s=2 * h)
    p_for("offset 1.5h", bc="sphere", r_bc=0.5 * L, center=(1.5 * h, 0.0, 0.0))
    C.dump("results_s3b_p_variants.json", OUT)


if __name__ == "__main__":
    main()
    print(f"\ntotal {time.time()-t0:.0f}s")
