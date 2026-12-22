#!/usr/bin/env python3
"""S8c - the paper's operator on the robustness study's own refinement series,
gated by a known-answer replay (Amendment A2, PREREG_s8_p_begge.md).

Part K  known answer: s6c (p) and S1a (C at r = 10 r_M) replayed with
        rule="normalized" exactly as the study ran them (C.solve_case,
        analytic warm start). Must match results_s6c_fine.json /
        results_s1_s2.json before parts P and C are trusted.
Part P  the s6c grid (L = 6, R_bc = 3, h = 0.5/0.25/0.125, the same masses per
        h as s6c) with three arms: published (rho h^2, "lås begge"),
        published_raw (eq. 6 as written, no h^2) and a normalized control.
        All three start linear (initial="linear"), because the analytic
        warm start reads the mass from sum(rho) h^3 and would be wrong for
        the rescaled source.
Part C  S1a (R_bc = 4, M = 0.01, a0 = 1, r_M = 0.1, h = 0.5/0.25/0.125):
        C at r = 1.0 = 10 r_M for the same three arms.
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
from s8_p_begge import fit

ARMS = (("normalized_linear", "normalized", 0), ("published", "published", 2),
        ("published_raw", "published", 0))   # (name, rule, extra h-power on rho;
#  normalized already has h^2 inside solve_field, so its extra power is 0 - A3)


def run(N, h, M, a0, radii, r_bc, dr_frac, rule, hpow, initial):
    mesh = A.Mesh(N=N, h=h, bc="sphere", r_bc=r_bc)
    rho = mesh.density_point(M) * h ** hpow
    t = time.time()
    sol = A.solve_field(mesh, rho, a0=a0, rule=rule, tol=1e-9, maxiter=200,
                        initial=initial)
    rows = C.shell_rows(sol, mesh, radii, M, a0, dr_frac=dr_frac)
    return {"N": N, "h": h, "M": M, "a0": a0, "rule": rule, "rho_h_power": hpow,
            "initial": initial, "residual": sol.residual,
            "converged": bool(sol.converged), "iters": sol.iterations,
            "seconds": round(time.time() - t, 1), "rows": rows}


def s6c_masses(h):
    return list(np.geomspace(max(0.55, 2.6 * h), 1.8, 6) ** 2)


def s6c_radii(h, M, L=6.0):
    return np.geomspace(max(1.5 * h, 0.35 * math.sqrt(M)), 0.92 * 0.5 * L, 20)


def with_rt(case):
    case["r_trans"] = C.find_crossing(case["rows"], 1.0, key="g_mean")
    case["r_trans_six"] = C.find_crossing(case["rows"], 1.0, key="g_six")
    case["converged"] = bool(case.get("converged", True))
    return case


def main():
    t0 = time.time()
    out = {"env": {"python": platform.python_version(), "numpy": np.__version__,
                   "scipy": scipy.__version__, "machine": platform.machine()},
           "K": {}, "P": {}, "C": {}}
    ref_p = json.load(open("results_s6c_fine.json"))
    ref_c = json.load(open("results_s1_s2.json"))["S1a"]

    # ---- Part K: known answer
    for h in (0.5, 0.25, 0.125):
        N = int(round(6.0 / h)) + 1
        cases = [with_rt(C.solve_case(N, h, M, 1.0, s6c_radii(h, M), bc="sphere",
                                      r_bc=3.0, dr_frac=0.1))
                 for M in s6c_masses(h)]
        f = fit(cases, "r_trans")
        f["ref_p"] = ref_p[f"L6_h{h:g}"]["p"]
        f["delta"] = f["p"] - f["ref_p"]
        out["K"][f"p_h{h:g}"] = f
        print(f"K p  h={h:<6g} p={f['p']:.4f} ref={f['ref_p']:.4f} "
              f"delta={f['delta']:+.2e}", flush=True)
    for h, ref in zip((0.5, 0.25, 0.125), ref_c):
        N = int(round(8.0 / h)) + 1
        case = C.solve_case(N, h, 0.01, 1.0, [1.0, 1.5, 2.0], bc="sphere",
                            r_bc=4.0, dr_frac=0.1)
        c = next(r["C_meas"] for r in case["rows"] if r["r"] == 1.0)
        cr = next(r["C_meas"] for r in ref["rows"] if r["r"] == 1.0)
        out["K"][f"C_h{h:g}"] = {"C": c, "ref": cr, "delta": c - cr}
        print(f"K C  h={h:<6g} C={c:.5f} ref={cr:.5f} delta={c-cr:+.2e}", flush=True)

    # ---- Part P: s6c grid, three arms
    for name, rule, hp in ARMS:
        for h in (0.5, 0.25, 0.125):
            N = int(round(6.0 / h)) + 1
            cases = [with_rt(run(N, h, M, 1.0, s6c_radii(h, M), 3.0, 0.1,
                                 rule, hp, "linear")) for M in s6c_masses(h)]
            f = fit(cases, "r_trans")
            f6 = fit(cases, "r_trans_six")
            out["P"][f"{name}_h{h:g}"] = {"fit": f, "fit_six": f6, "cases": cases}
            nan = sum(1 for c in cases if not math.isfinite(c["r_trans"]))
            nc = sum(1 for c in cases if not c["converged"])
            print(f"P {name:18s} h={h:<6g} p={f['p']:.4f} SE={f['se']:.4f} "
                  f"scatter={f['scatter']:.4f} n={f['n']} nan={nan} "
                  f"unconverged={nc} flux={cases[0]['rows'][0]['flux_over_4piGM']:+.4f}",
                  flush=True)

    # ---- Part C: C(10 r_M), S1a config, three arms
    for name, rule, hp in ARMS:
        for h in (0.5, 0.25, 0.125):
            N = int(round(8.0 / h)) + 1
            case = run(N, h, 0.01, 1.0, [1.0, 1.5, 2.0], 4.0, 0.1, rule, hp,
                       "linear")
            row = next((r for r in case["rows"] if r["r"] == 1.0), None)
            c = row["C_meas"] if row else float("nan")
            c6 = row["C_six"] if row else float("nan")
            fl = row["flux_over_4piGM"] if row else float("nan")
            out["C"][f"{name}_h{h:g}"] = {"C": c, "C_six": c6, "flux_over_4piGM": fl,
                                          "residual": case["residual"],
                                          "converged": case["converged"],
                                          "iters": case["iters"]}
            print(f"C {name:18s} h={h:<6g} C(10rM)={c:.5f} C_six={c6:.5f} "
                  f"res={case['residual']:.1e} conv={case['converged']} flux={fl:+.4f}",
                  flush=True)

    out["seconds_total"] = round(time.time() - t0, 1)
    C.dump("results_s8c_kjent_svar.json", out)


if __name__ == "__main__":
    main()
