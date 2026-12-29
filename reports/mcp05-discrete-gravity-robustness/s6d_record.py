#!/usr/bin/env python3
"""S6d - record the converged mass-scaling scans as JSON (full profile rows).

Same configurations as s6_mass2.py pass (i): L = 8 and L = 12 at h = 0.25,
converged solves (Anderson, residual < 1e-9).  Written to JSON so the report's
numbers have a machine-readable artifact; the stopping-rule sensitivity is in
s6b.log (p is 0.4730-0.4738 for iteration caps 4, 8, 16, 32 at L = 8).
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
a0 = 1.0


def main():
    for (L, h) in ((8.0, 0.25), (12.0, 0.25)):
        key = f"L{L:g}_h{h:g}"
        masses = list(np.geomspace(max(0.6, 3.0 * h), 0.34 * L, 10) ** 2)
        print(f"\n{key}: R_bc={L/2:g}, 10 masses, M in [{masses[0]:.3f}, {masses[-1]:.3f}]")
        print(f"  {'M':>8} {'r_M':>6} {'r_t':>7} {'r_t/R':>6} {'r_t/r_M':>7} "
              f"{'r_t(six)':>8} {'resid':>8} {'it':>3} {'s':>5}")
        cases = []
        for M in masses:
            rM = math.sqrt(M / a0)
            radii = np.geomspace(max(1.5 * h, 0.35 * rM), 0.92 * 0.5 * L, 22)
            case = C.solve_case(int(round(L / h)) + 1, h, M, a0, radii,
                                bc="sphere", r_bc=0.5 * L, dr_frac=0.1)
            rt = C.find_crossing(case["rows"], a0, key="g_mean")
            rt6 = C.find_crossing(case["rows"], 0.5 * a0, key="g_mean")
            case["r_trans"] = rt
            case["r_trans_six"] = rt6
            case["r_trans_over_R"] = rt / (0.5 * L)
            cases.append(case)
            print(f"  {M:8.4f} {rM:6.3f} {rt:7.3f} {rt/(0.5*L):6.3f} {rt/rM:7.3f} "
                  f"{rt6:8.3f} {case['residual']:8.1e} {case['iters']:3d} {case['seconds']:5.1f}")
        p, sc, n = C.fit_power_law([c["M"] for c in cases],
                                   [c["r_trans"] for c in cases])
        p6, sc6, _ = C.fit_power_law([c["M"] for c in cases],
                                     [c["r_trans_six"] for c in cases])
        windows = []
        for i in range(len(cases) - 4):
            sub = cases[i:i + 5]
            pw, sw, nw = C.fit_power_law([c["M"] for c in sub],
                                         [c["r_trans"] for c in sub])
            windows.append({"M_lo": sub[0]["M"], "M_hi": sub[-1]["M"],
                            "r_trans_over_R_max": max(c["r_trans_over_R"] for c in sub),
                            "p": pw, "scatter": sw, "n": nw})
        print(f"  p(converged) = {p:+.4f} (scatter {sc:.4f}, n={n});  "
              f"p(six-neighbour) = {p6:+.4f};  analytic control = +0.5000")
        OUT[key] = {"L": L, "h": h, "N": int(round(L / h)) + 1, "a0": a0,
                    "p": p, "scatter": sc, "p_six": p6, "p_six_scatter": sc6,
                    "windows": windows, "cases": cases}

    C.dump("results_s6_mass.json", OUT)


if __name__ == "__main__":
    main()
    print(f"\ntotal {time.time()-t0:.0f}s")
