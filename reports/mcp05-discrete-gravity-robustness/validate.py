#!/usr/bin/env python3
"""Validation of the study instrument against analytic solutions.

Checks that must pass before any robustness number is reported:

  V1  Newtonian control (mu = 1):            g = G M / r^2
  V2  Pure deep-MOND control (mu = x):       g = sqrt(a0 G M) / r
  V3  Standard AQUAL:                        C(r) = (1 + x^2)^(1/4)
  V4  Fixed-box refinement:                  g(r) converges as h -> 0
  V5  Discrete Gauss law:                    |flux| = 4 pi G M exactly
  V6  Published observable:                  g_six = 2 x centred gradient
"""
import json
import math
import sys
import time

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import aqual3d as A

rep = {}


def run(mesh, M, a0, mu, G=1.0, rule="normalized", tol=1e-9):
    rho = mesh.density_point(M)
    t = time.time()
    sol = A.solve_field(mesh, rho, a0=a0, mu=mu, rule=rule, tol=tol, maxiter=60)
    return sol, time.time() - t


def main():
    t0 = time.time()
    M = 1.0

    # ---- V1 / V2 / V3 on one mesh -------------------------------------
    N, h, side = 33, 0.25, 8.0
    mesh = A.Mesh(N=N, h=h, margin=1.5, bc="dirichlet")
    print(f"V1-V3 mesh: N={N} h={h} side={side} r_M=1 (G=M=1)")
    for tag, mu, a0 in (("V1 newton", "newton", 1e6),
                        ("V2 pure_mond", "pure_mond", 1.0),
                        ("V3 standard", "standard", 1.0)):
        sol, el = run(mesh, M, a0, mu)
        rows = A.radial_profile(sol, mesh, [1.0, 2.0, 3.0], dr=0.3, a0=a0, M=M)
        print(f"\n{tag}: resid={sol.residual:.1e} it={sol.iterations} {el:.1f}s")
        print(f"  {'r':>4} {'g_mean':>12} {'analytic':>12} {'dev':>9} {'C_meas':>8} {'C_an':>8}")
        devs = []
        for row in rows:
            r = row["r"]
            if mu == "newton":
                ana, cm, ca = M / r**2, float("nan"), float("nan")
            elif mu == "pure_mond":
                ana = math.sqrt(a0 * M / r**2)
                cm = A.c_of_g(row["g_mean"], M / r**2, a0)
                ca = 1.0
            else:
                ana = math.sqrt(a0 * M / r**2) * A.c_analytic_standard(r, M, a0)
                cm = A.c_of_g(row["g_mean"], M / r**2, a0)
                ca = A.c_analytic_standard(r, M, a0)
            devs.append(row["g_mean"] / ana - 1.0)
            print(f"  {r:4.2f} {row['g_mean']:12.6e} {ana:12.6e} "
                  f"{devs[-1]:+9.2e} {cm:8.5f} {ca:8.5f}")
        rep[tag] = {"residual": sol.residual, "max_rel_dev": max(abs(d) for d in devs),
                    "rows": rows}

    # ---- V4 refinement at a fixed box in the deep-MOND regime ---------
    print("\nV4 fixed-box refinement; standard AQUAL, a0=1, M=0.01 (r_M=0.1), side=6")
    print(f"  {'h':>7} {'N':>4} {'r':>4} {'g_mean':>12} {'analytic':>12} {'dev':>9} "
          f"{'resid':>9} {'it':>3} {'s':>6}")
    v4 = []
    for h in (0.5, 0.25, 0.125):
        side = 6.0
        N = int(round(side / h)) + 1
        m = A.Mesh(N=N, h=h, margin=1.5, bc="dirichlet")
        a0, Mv = 1.0, 0.01
        sol, el = run(m, Mv, a0, "standard")
        gmag = A.observable_g_mag(sol.Phi, h)
        for r in (1.0, 2.0):
            shell = np.abs(m.r - r) <= 0.06 * r     # narrow shell, matched reference
            g = float(np.mean(gmag[shell]))
            ana = float(np.mean(A.g_analytic(m.r[shell], Mv, a0)))
            print(f"  {h:7.3f} {N:4d} {r:4.1f} {g:12.6e} {ana:12.6e} "
                  f"{g/ana-1:+9.2e} {sol.residual:9.1e} {sol.iterations:3d} {el:6.1f}")
            v4.append({"h": h, "N": N, "r": r, "n": int(shell.sum()), "g": g,
                       "analytic_shell": ana, "rel_dev": g / ana - 1.0,
                       "residual": sol.residual})
    rep["V4"] = v4

    # ---- V5 Gauss law --------------------------------------------------
    sol, _ = run(mesh, M, 1.0, "standard")
    print("\nV5 discrete Gauss law (standard AQUAL, r_M=1):")
    v5 = []
    for r in (0.75, 1.5, 2.5, 3.5):
        f = A.gauss_flux(sol.Phi, sol.w, mesh, r)
        print(f"  r={r:4.2f}  |flux|/(4 pi G M) = {abs(f)/(4*math.pi*M):.12f}")
        v5.append({"r": r, "flux_over_4piGM": abs(f) / (4 * math.pi * M)})
    rep["V5"] = v5

    # ---- V6 published observable --------------------------------------
    gmag = A.observable_g_mag(sol.Phi, h)
    ghist = A.observable_g_hist(sol.Phi, h)
    inner = mesh.r < 1.0
    ratio = np.abs(ghist[inner]) / gmag[inner]
    print(f"\nV6 published six-neighbour observable / centred |grad| on interior nodes:")
    print(f"  n={inner.sum()}  mean={ratio.mean():.6f}  median={np.median(ratio):.6f}  "
          f"min={ratio.min():.6f}  max={ratio.max():.6f}")
    rep["V6"] = {"mean_ratio": float(ratio.mean()), "median": float(np.median(ratio)),
                 "min": float(ratio.min()), "max": float(ratio.max()), "n": int(inner.sum())}

    with open("results_validation.json", "w") as f:
        json.dump(rep, f, indent=1, default=float)
    print(f"\ntotal {time.time()-t0:.1f}s -> results_validation.json")


if __name__ == "__main__":
    main()
