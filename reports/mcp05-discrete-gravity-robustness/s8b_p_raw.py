#!/usr/bin/env python3
"""S8b - the paper's operator WITHOUT source normalisation (Amendment A1).

Same locked design as s8_p_begge.py (imported from it). The single difference
is the source: rhs = 4 pi G rho_i with sum(rho) h^3 = M, exactly as eq. (6)
is written, i.e. no h^2 anywhere. Reference arm `published_raw`.
"""
import json
import math
import platform
import sys
import time

import numpy as np
import scipy

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import aqual3d as A
import common as C
import s8_p_begge as S


def solve_raw(h, M):
    N = int(round(S.L / h)) + 1
    mesh = A.Mesh(N=N, h=h, bc="sphere", r_bc=0.5 * S.L)
    rho = mesh.density_point(M)                      # sum(rho) h^3 = M, no h^2
    t = time.time()
    sol = A.solve_field(mesh, rho, a0=S.A0, G=S.G, rule="published", tol=S.TOL,
                        maxiter=S.MAXITER, initial="linear")
    el = time.time() - t
    rM = math.sqrt(S.G * M / S.A0)
    radii = np.geomspace(max(1.5 * h, 0.35 * rM), 0.92 * 0.5 * S.L, 20)
    rows = C.shell_rows(sol, mesh, radii, M, S.A0, G=S.G, dr_frac=0.1)
    return {
        "rule": "published_raw", "h": h, "N": N, "M": M, "rM": rM,
        "residual": sol.residual, "converged": bool(sol.converged),
        "iters": sol.iterations, "seconds": round(el, 1),
        "r_trans": C.find_crossing(rows, S.A0, key="g_mean"),
        "r_trans_six": C.find_crossing(rows, S.A0, key="g_six"),
        "flux_over_4piGM": [row["flux_over_4piGM"] for row in rows],
        "rows": rows,
    }


def main():
    t0 = time.time()
    out = {"design": {"same_as": "s8_p_begge.py", "rule": "published_raw",
                      "source": "4 pi G rho_i, sum(rho) h^3 = M, no h^2"},
           "env": {"python": platform.python_version(), "numpy": np.__version__,
                   "scipy": scipy.__version__, "machine": platform.machine()},
           "arms": {}}
    for h in S.HS:
        cases = []
        for M in S.MASSES:
            c = solve_raw(h, M)
            cases.append(c)
            print(f"published_raw h={h:<7g} M={M:7.4f} r_t={c['r_trans']:.4f} "
                  f"r_t6={c['r_trans_six']:.4f} res={c['residual']:.1e} "
                  f"conv={c['converged']} it={c['iters']} {c['seconds']}s",
                  flush=True)
        key = f"published_raw_h{h:g}"
        out["arms"][key] = {"rule": "published_raw", "h": h,
                            "fit": S.fit(cases, "r_trans"),
                            "fit_six": S.fit(cases, "r_trans_six"), "cases": cases}
        f = out["arms"][key]["fit"]
        print(f"  -> {key}: p = {f['p']:.4f}  SE = {f['se']:.4f}  "
              f"scatter = {f['scatter']:.4f}  n = {f['n']}", flush=True)
    out["seconds_total"] = round(time.time() - t0, 1)
    C.dump("results_s8b_p_raw.json", out)


if __name__ == "__main__":
    main()
