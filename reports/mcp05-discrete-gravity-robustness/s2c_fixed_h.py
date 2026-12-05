#!/usr/bin/env python3
"""S2c - at fixed spacing h, does C depend on the domain size N?

h = 1 (the paper's lattice spacing), M = 1, a0 = 1 (r_M = 1), spherical
Dirichlet at R_bc = L/2, so increasing N moves the wall but changes nothing
else.  If C at a fixed physical radius changes with N, the published N-trend
could be a domain effect; if it does not, it cannot.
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


def main():
    print("S2c  h=1, M=1, a0=1 (r_M=1), R_bc=L/2, C at fixed physical radii")
    print(f"  {'N':>4} {'L':>4} {'r=2':>9} {'r=3':>9} {'r=4':>9} {'r=6':>9} {'resid':>9}")
    for N in (21, 31, 41):
        L = float(N - 1)
        radii = [2.0, 3.0, 4.0, 6.0]
        case = C.solve_case(N, 1.0, 1.0, 1.0, radii, bc="sphere", r_bc=0.5 * L,
                            dr_frac=0.06)
        vals = {f"r{row['r']:g}": row["C_meas"] for row in case["rows"]}
        OUT[f"N{N}"] = {"L": L, "residual": case["residual"],
                        "iters": case["iters"], "C": vals,
                        "rows": case["rows"]}
        print(f"  {N:4d} {L:4.0f} " + "".join(
            f"{vals.get(f'r{r:g}', float('nan')):9.5f}" for r in radii)
            + f" {case['residual']:9.1e}")
    C.dump("results_s2c_fixed_h.json", OUT)


if __name__ == "__main__":
    main()
    print(f"\ntotal {time.time()-t0:.0f}s")
