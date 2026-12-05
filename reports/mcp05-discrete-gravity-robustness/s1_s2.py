#!/usr/bin/env python3
"""S1/S2 - refinement at a fixed physical domain, and domain vs spacing.

Units: G = 1, a0 = 1 unless stated.  The only physical scale of the operator
is r_M = sqrt(G M / a0), so every configuration is described by r/r_M,
h/r_M and R_bc/r_M.

S1  fixed spherical domain (R_bc = L/2), h -> 0, two regimes:
      (a) r_M = 0.1, x = r_M/r <= 0.1   (deep MOND)
      (b) r_M = 1,   x = 0.5 .. 1       (the regime the published number lives in)
S2a fixed h = 0.25, R_bc varying:      domain effect at fixed resolution
S2b paper-scale reproduction:           box 20, M = 50, a0 = 2, r_M = 5,
                                        bins 5.5-8.5, h = 20/(N-1), both
                                        estimators (centred and historical)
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
t_start = time.time()


def run_case(N, h, M, a0, radii, bc="sphere", r_bc=None, tag="", rule="normalized"):
    case = C.solve_case(N, h, M, a0, radii, bc=bc, r_bc=r_bc, rule=rule, dr_frac=0.1)
    case["tag"] = tag
    return case


def main():
    # ---------------- S1a: deep MOND refinement, fixed spherical domain
    print("S1a  R_bc=4, r_M=0.1 (x<=0.1), h -> 0")
    print(f"  {'h':>6} {'N':>4} {'r':>4} {'C_meas':>8} {'C_an_sh':>8} {'dev':>10} "
          f"{'flux':>6} {'resid':>8} {'it':>3} {'s':>5}")
    s1a = []
    for h in (0.5, 0.25, 0.125):
        N = int(round(8.0 / h)) + 1
        case = run_case(N, h, 0.01, 1.0, [1.0, 1.5, 2.0], r_bc=4.0, tag=f"S1a_h{h:g}")
        s1a.append(case)
        for row in case["rows"]:
            print(f"  {h:6.3f} {N:4d} {row['r']:4.1f} {row['C_meas']:8.5f} "
                  f"{row['C_an_shell']:8.5f} {row['rel_dev']:+10.2e} "
                  f"{row['flux_over_4piGM']:6.3f} {case['residual']:8.1e} "
                  f"{case['iters']:3d} {case['seconds']:5.1f}")
    OUT["S1a"] = s1a

    # ---------------- S1b: transition-regime refinement, fixed domain
    print("\nS1b  R_bc=4, r_M=1 (x=0.5..1), h -> 0")
    print(f"  {'h':>6} {'N':>4} {'r':>4} {'C_meas':>8} {'C_an_sh':>8} {'dev':>10} "
          f"{'resid':>8} {'it':>3} {'s':>5}")
    s1b = []
    for h in (0.5, 0.25, 0.125):
        N = int(round(8.0 / h)) + 1
        case = run_case(N, h, 1.0, 1.0, [1.0, 1.5, 2.0], r_bc=4.0, tag=f"S1b_h{h:g}")
        s1b.append(case)
        for row in case["rows"]:
            print(f"  {h:6.3f} {N:4d} {row['r']:4.1f} {row['C_meas']:8.5f} "
                  f"{row['C_an_shell']:8.5f} {row['rel_dev']:+10.2e} "
                  f"{case['residual']:8.1e} {case['iters']:3d} {case['seconds']:5.1f}")
    OUT["S1b"] = s1b

    # ---------------- S2a: fixed h, domain varying
    print("\nS2a  h=0.25, r_M=0.1, R_bc varying; C at r=1 and r=2")
    print(f"  {'R_bc':>5} {'N':>4} {'r':>4} {'C_meas':>8} {'C_an_sh':>8} {'dev':>10} {'resid':>8} {'s':>5}")
    s2a = []
    for L in (4.0, 6.0, 8.0, 12.0):
        N = int(round(L / 0.25)) + 1
        case = run_case(N, 0.25, 0.01, 1.0, [1.0, 2.0], r_bc=0.5 * L,
                        tag=f"S2a_R{L/2:g}")
        s2a.append(case)
        for row in case["rows"]:
            print(f"  {0.5*L:5.1f} {N:4d} {row['r']:4.1f} {row['C_meas']:8.5f} "
                  f"{row['C_an_shell']:8.5f} {row['rel_dev']:+10.2e} "
                  f"{case['residual']:8.1e} {case['seconds']:5.1f}")
    OUT["S2a"] = s2a

    # ---------------- S2b: paper-scale reproduction
    print("\nS2b  paper scale: box 20, M=50, a0=2 (r_M=5), bins 5.5-8.5,")
    print("     h = 20/(N-1); C_centred vs C_hist (historical six-neighbour")
    print("     observable).  Published triple: 2.443 / 2.354 / 2.320")
    s2b = []
    bins = [5.5, 6.5, 7.5, 8.5]
    for N in (21, 31, 41):
        h = 20.0 / (N - 1)
        case = run_case(N, h, 50.0, 2.0, bins, bc="sphere", r_bc=10.0,
                        tag=f"S2b_N{N}")
        c_c = float(np.mean([row["C_meas"] for row in case["rows"]]))
        c_s = float(np.mean([row["C_six"] for row in case["rows"]]))
        an = float(np.mean([row["C_an_shell"] for row in case["rows"]]))
        case["mean_C_centred"] = c_c
        case["mean_C_hist"] = c_s
        case["mean_C_an_shell"] = an
        s2b.append(case)
        print(f"  N={N:3d} h={h:.3f}: C_centred={c_c:.4f}  C_hist={c_s:.4f}  "
              f"C_an_shell={an:.4f}  C_hist/(2*C_centred)={c_s/(2*c_c):.4f}  "
              f"resid={case['residual']:.1e}  s={case['seconds']:.0f}")
        print("          by bin: " + "  ".join(
            f"{row['r']:.1f}:{row['C_meas']:.3f}/{row['C_six']:.3f}" for row in case["rows"]))
    OUT["S2b"] = s2b

    C.dump("results_s1_s2.json", OUT)


if __name__ == "__main__":
    main()
    print(f"\ntotal {time.time()-t_start:.0f}s")
