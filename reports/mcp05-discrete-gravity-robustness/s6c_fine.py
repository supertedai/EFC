#!/usr/bin/env python3
"""S6c - the exponent p at fixed physical box, h -> 0.

If p is a finite-resolution artefact of the r_trans/r_M drift, then
r_trans/r_M -> 1 and p -> 1/2 as h -> 0 at fixed box and fixed mass range.
Box L = 6 (R_bc = 3), masses with r_M in [0.5, 1.8], h = 0.5 / 0.25 / 0.125.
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
L = 6.0
a0 = 1.0
# masses chosen per h so that the crossing stays resolved
MASSES = None


def main():
    print(f"S6c  fixed box L={L} (R_bc={L/2}), h -> 0 at matched r_M ranges")
    for h in (0.5, 0.25, 0.125):
        N = int(round(L / h)) + 1
        rM_lo = max(0.55, 2.6 * h)
        masses = list(np.geomspace(rM_lo, 1.8, 6) ** 2)
        print(f"\n  h={h:g} N={N}")
        print(f"    {'M':>7} {'r_M':>6} {'r_t':>7} {'r_t/R':>6} {'r_t/r_M':>7} {'resid':>8} {'s':>5}")
        cases = []
        for M in masses:
            rM = math.sqrt(M / a0)
            radii = np.geomspace(max(1.5 * h, 0.35 * rM), 0.92 * 0.5 * L, 20)
            case = C.solve_case(N, h, M, a0, radii, bc="sphere", r_bc=0.5 * L,
                                dr_frac=0.1)
            rt = C.find_crossing(case["rows"], a0, key="g_mean")
            rt6 = C.find_crossing(case["rows"], 0.5 * a0, key="g_mean")
            case["r_trans"] = rt
            case["r_trans_six"] = rt6
            cases.append(case)
            print(f"    {M:7.3f} {rM:6.3f} {rt:7.3f} {rt/(0.5*L):6.3f} "
                  f"{rt/rM:7.3f} {case['residual']:8.1e} {case['seconds']:5.1f}")
        p, sc, n = C.fit_power_law([c["M"] for c in cases],
                                   [c["r_trans"] for c in cases])
        ratio = [c["r_trans"] / c["rM"] for c in cases]
        drift = C.fit_power_law([c["M"] for c in cases], ratio)[0]
        print(f"    p = {p:+.4f} (scatter {sc:.4f}, n={n})   "
              f"mean r_t/r_M = {np.mean(ratio):.4f}   d ln(r_t/r_M)/d ln M = {drift:+.4f}")
        OUT[f"L6_h{h:g}"] = {"h": h, "N": N, "p": p, "scatter": sc,
                             "mean_r_trans_over_rM": float(np.mean(ratio)),
                             "slope_of_ratio": drift, "cases": cases}

    C.dump("results_s6c_fine.json", OUT)


if __name__ == "__main__":
    main()
    print(f"\ntotal {time.time()-t0:.0f}s")
