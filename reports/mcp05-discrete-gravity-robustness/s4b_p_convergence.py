#!/usr/bin/env python3
"""S4b - is the mass exponent p sensitive to the stopping rule?

Same instrument and shell estimator as S6d, same box and spacing, but the
nonlinear solve is a damped Picard iteration from a linear start (the paper's
solver style, relaxation 0.3) stopped after a fixed number of iterations.
If p is a property of the operator and not of the stopping rule, it must not
move between 4 and 16 iterations.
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
MASSES = list(np.geomspace(0.75, 2.72, 6) ** 2)


def scan(cap):
    cases = []
    for M in MASSES:
        rM = math.sqrt(M / a0)
        radii = np.geomspace(max(1.5 * h, 0.35 * rM), 0.92 * 0.5 * L, 22)
        mesh = A.Mesh(N=N, h=h, bc="sphere", r_bc=0.5 * L)
        rho = mesh.density_point(M)
        sol = A.solve_field(mesh, rho, a0=a0, maxiter=cap, relax=0.3, anderson=0,
                            initial="linear", fixed_iterations=cap)
        rows = C.shell_rows(sol, mesh, radii, M, a0, dr_frac=0.1)
        cases.append({"M": M, "r_trans": C.find_crossing(rows, a0, key="g_mean"),
                      "residual": sol.residual, "rows": rows})
    p, sc, n = C.fit_power_law([c["M"] for c in cases],
                               [c["r_trans"] for c in cases])
    return p, sc, n, max(c["residual"] for c in cases), cases


def main():
    print(f"S4b  L={L} h={h} N={N}, 6 masses, damped Picard from a linear start")
    print(f"  {'cap':>4} {'p':>8} {'scatter':>8} {'n':>3} {'max residual':>13}")
    for cap in (2, 4, 8, 16, 40):
        p, sc, n, res, cases = scan(cap)
        print(f"  {cap:4d} {p:+8.4f} {sc:8.4f} {n:3d} {res:13.1e}")
        OUT[str(cap)] = {"p": p, "scatter": sc, "n": n, "max_residual": res,
                         "cases": cases}
    C.dump("results_s4b_p_convergence.json", OUT)


if __name__ == "__main__":
    main()
    print(f"\ntotal {time.time()-t0:.0f}s")
