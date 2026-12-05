#!/usr/bin/env python3
"""S4 - solver convergence and residuals: were the reported numbers converged?

Paper protocol (section 5): "solved iteratively via damped nonlinear relaxation
until ||dPhi||_inf < 1e-4".  This script reproduces that stopping rule exactly
(damped Picard, relaxation 0.3, absolute change threshold) and asks what the
answer would have been at other stopping rules, and what the *equation
residual* is at the moment the paper's criterion fires.

Setup: the paper's own physical box -- side 20, M = 50, a0 = 2 (r_M = 5),
bins 5.5-8.5, h = 20/(N-1).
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

BINS = [5.5, 6.5, 7.5, 8.5]


def run(N, rule="normalized", stop=None, fixed=None, anderson=0, relax=0.3,
        initial="linear", maxiter=400, max_linear_iter=None):
    h = 20.0 / (N - 1)
    mesh = A.Mesh(N=N, h=h, bc="sphere", r_bc=10.0)
    rho = mesh.density_point(50.0)
    t = time.time()
    sol = A.solve_field(mesh, rho, a0=2.0, rule=rule, tol=1e-9, maxiter=maxiter,
                        relax=relax, anderson=anderson, initial=initial,
                        stop_on_change=stop, fixed_iterations=fixed,
                        max_linear_iter=max_linear_iter)
    el = time.time() - t
    rows = C.shell_rows(sol, mesh, BINS, 50.0, 2.0, dr_frac=0.12)
    c_c = float(np.mean([r["C_meas"] for r in rows]))
    c_s = float(np.mean([r["C_six"] for r in rows]))
    return {"N": N, "h": h, "iters": sol.iterations, "residual": sol.residual,
            "converged": sol.converged, "mean_C": c_c, "mean_C_six": c_s,
            "rows": rows, "seconds": round(el, 1),
            "history_tail": sol.history[-3:] if sol.history else []}


def main():
    for N in (21, 41):
        print(f"\nS4  N={N} h={20/(N-1):.3f}  (paper box side 20, r_M = 5)")
        print(f"  {'stopping rule':28s} {'iters':>6} {'max|dPhi|':>10} "
              f"{'residual':>10} {'C_centred':>10} {'C_six':>8} {'s':>5}")
        cases = []

        # (a) the paper's criterion: absolute change < 1e-4
        case = run(N, stop=1e-4)
        last = case["history_tail"][-1] if case["history_tail"] else {}
        print(f"  {'||dPhi||_inf < 1e-4 (paper)':28s} {case['iters']:6d} "
              f"{last.get('change', float('nan')):10.2e} {case['residual']:10.2e} "
              f"{case['mean_C']:10.4f} {case['mean_C_six']:8.4f} {case['seconds']:5.1f}")
        cases.append({"rule": "paper ||dPhi||_inf < 1e-4", **case})

        # (b) other absolute thresholds
        for thr in (1e-2, 1e-3, 1e-5, 1e-6):
            case = run(N, stop=thr)
            last = case["history_tail"][-1] if case["history_tail"] else {}
            print(f"  {f'||dPhi||_inf < {thr:g}':28s} {case['iters']:6d} "
                  f"{last.get('change', float('nan')):10.2e} {case['residual']:10.2e} "
                  f"{case['mean_C']:10.4f} {case['mean_C_six']:8.4f} {case['seconds']:5.1f}")
            cases.append({"rule": f"||dPhi||_inf < {thr:g}", **case})

        # (c) fixed iteration counts
        for k in (2, 4, 8, 16):
            case = run(N, fixed=k)
            print(f"  {f'fixed {k} iterations':28s} {case['iters']:6d} "
                  f"{'-':>10} {case['residual']:10.2e} {case['mean_C']:10.4f} "
                  f"{case['mean_C_six']:8.4f} {case['seconds']:5.1f}")
            cases.append({"rule": f"fixed {k} iterations", **case})

        # (d) converged: Anderson acceleration to residual < 1e-9
        case = run(N, anderson=8, relax=1.0, initial="analytic", maxiter=80)
        print(f"  {'converged (AA, resid<1e-9)':28s} {case['iters']:6d} "
              f"{'-':>10} {case['residual']:10.2e} {case['mean_C']:10.4f} "
              f"{case['mean_C_six']:8.4f} {case['seconds']:5.1f}")
        cases.append({"rule": "converged (Anderson, residual<1e-9)", **case})

        OUT[f"N{N}"] = cases

    C.dump("results_s4_convergence.json", OUT)


if __name__ == "__main__":
    main()
    print(f"\ntotal {time.time()-t0:.0f}s")
