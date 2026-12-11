#!/usr/bin/env python3
"""S8 - the mass exponent p for BOTH operators under identical conditions.

Pre-registered in PREREG_s8_p_begge.md (committed before this script was run).
Nothing here may be changed after the first run without an amendment that is
marked as such in the pre-registration.

The only difference between the two arms is the constitutive weight:

* ``published``  w = mu(|Phi_i - Phi_j| / (a0 h))   (paper eq. 4, edge difference)
* ``normalized`` w = mu(|g_face| / a0)               (face average of the vector)

Source normalisation is made identical: the paper's eq. (6) has 4 pi G rho_i
without h^2, which gives the cut flux 4 pi G M / h^2 (Lean:
``gauss_law_published_flux``).  At fixed h that is a constant factor on the
mass, which leaves p unchanged but moves the crossing out of the box, so the
published arm is fed rho_i * h^2 (rho in lattice units).  Both arms then
solve sum_j w_ij (Phi_j - Phi_i) = 4 pi G rho_i h^2 with the same rhs, and the
discrete Gauss flux is 4 pi G M for both (``gauss_law_normalized``).

Both arms start from the linear (Newtonian) solution, not from the continuum
profile, so the continuum answer p = 1/2 is not fed in as a warm start.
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

# ---- locked design (PREREG_s8_p_begge.md §2) ------------------------------
L = 6.0                      # box side; R_bc = L/2 = 3, spherical Dirichlet
A0 = 1.0
G = 1.0
HS = (0.25, 0.125, 0.0625)   # N = 25, 49, 97
RM = tuple(float(x) for x in np.geomspace(0.65, 1.8, 6))   # same for all h
MASSES = tuple(r * r * A0 / G for r in RM)
RULES = ("normalized", "published")
TOL = 1e-9
MAXITER = 200


def solve(rule, h, M):
    N = int(round(L / h)) + 1
    mesh = A.Mesh(N=N, h=h, bc="sphere", r_bc=0.5 * L)
    rho = mesh.density_point(M)                      # sum(rho) h^3 = M
    if rule == "published":
        rho = rho * h ** 2                           # lattice units, see docstring
    t = time.time()
    sol = A.solve_field(mesh, rho, a0=A0, G=G, rule=rule, tol=TOL,
                        maxiter=MAXITER, initial="linear")
    el = time.time() - t
    rM = math.sqrt(G * M / A0)
    radii = np.geomspace(max(1.5 * h, 0.35 * rM), 0.92 * 0.5 * L, 20)
    rows = C.shell_rows(sol, mesh, radii, M, A0, G=G, dr_frac=0.1)
    return {
        "rule": rule, "h": h, "N": N, "M": M, "rM": rM,
        "residual": sol.residual, "converged": bool(sol.converged),
        "iters": sol.iterations, "seconds": round(el, 1),
        "r_trans": C.find_crossing(rows, A0, key="g_mean"),
        "r_trans_six": C.find_crossing(rows, A0, key="g_six"),
        "flux_over_4piGM": [row["flux_over_4piGM"] for row in rows],
        "rows": rows,
    }


def fit(cases, key):
    ok = [c for c in cases if c["converged"] and math.isfinite(c[key])]
    xs = np.log([c["M"] for c in ok])
    ys = np.log([c[key] for c in ok])
    if len(ok) < 3:
        return {"p": float("nan"), "se": float("nan"), "scatter": float("nan"),
                "n": len(ok)}
    Am = np.vstack([xs, np.ones_like(xs)]).T
    coef, *_ = np.linalg.lstsq(Am, ys, rcond=None)
    res = ys - Am @ coef
    scatter = float(np.sqrt(np.sum(res ** 2) / (len(ok) - 2)))
    se = scatter / float(np.sqrt(np.sum((xs - xs.mean()) ** 2)))
    return {"p": float(coef[0]), "se": se, "scatter": scatter, "n": len(ok)}


def main():
    t0 = time.time()
    out = {"design": {"L": L, "R_bc": 0.5 * L, "a0": A0, "G": G, "h": HS,
                      "r_M": RM, "M": MASSES, "tol": TOL, "maxiter": MAXITER,
                      "initial": "linear", "bc": "sphere"},
           "env": {"python": platform.python_version(), "numpy": np.__version__,
                   "scipy": scipy.__version__, "machine": platform.machine(),
                   "system": platform.system()},
           "arms": {}}
    for rule in RULES:
        for h in HS:
            cases = []
            for M in MASSES:
                c = solve(rule, h, M)
                cases.append(c)
                print(f"{rule:10s} h={h:<7g} M={M:7.4f} r_t={c['r_trans']:.4f} "
                      f"r_t6={c['r_trans_six']:.4f} res={c['residual']:.1e} "
                      f"conv={c['converged']} it={c['iters']} {c['seconds']}s",
                      flush=True)
            key = f"{rule}_h{h:g}"
            out["arms"][key] = {"rule": rule, "h": h, "fit": fit(cases, "r_trans"),
                                "fit_six": fit(cases, "r_trans_six"),
                                "cases": cases}
            f = out["arms"][key]["fit"]
            print(f"  -> {key}: p = {f['p']:.4f}  SE = {f['se']:.4f}  "
                  f"scatter = {f['scatter']:.4f}  n = {f['n']}", flush=True)
    out["seconds_total"] = round(time.time() - t0, 1)
    C.dump("results_s8_p_begge.json", out)


if __name__ == "__main__":
    main()
