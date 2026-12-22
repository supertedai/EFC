#!/usr/bin/env python3
"""Punkt 3 -- the coexact residual: discretisation artefact or stable size?

Same physics, three resolutions (fixed ``box_side``, so ``h`` shrinks), two
sources (symmetric ``centred`` and asymmetric ``dipole``) and both operator
modes.  PREREG_fase11.md §3 fixes the predictions before the run:

  P3a  centred: f(N) decreasing, fit f ~ h^p with p in [0.5, 3.0]
  P3b  dipole:  f(N) approaches a non-zero constant,
                |f(31) - f(21)| / f(21) < 0.30
  P3c  f_face > f_edge at the same N and source
  P3d  (measured in p2) the mu-floor does not carry the flux

Usage:  p3_residual.py [--ns 15,21,31] [--a0 2.0]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib_flux as F  # noqa: E402
import lib_tdl as T  # noqa: E402

OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)


def one(N, source, mode, a0):
    case = F.get_case(N=N, source=source, a0=a0, mode=mode)
    lat = case["lat"]
    B1 = T.B1_from_edges(lat.n, lat.edge_i, lat.edge_j)
    eu = T.coexact_fraction(B1, case["j"], w_metric=None)
    mt = T.coexact_fraction(B1, case["j"], w_metric=1.0 / case["sol"]["w"])
    return {
        "N": N, "h": case["h"], "source": source, "mode": mode, "a0": a0,
        "coexact_euclidean": eu["coexact_fraction"],
        "rel_residual_euclidean": eu["rel_residual"],
        "coexact_metric_1_over_w": mt["coexact_fraction"],
        "div_j_over_max_j": case["div_j_over_max_j"],
        "floor_flux_l2_fraction": case["floor_flux_l2_fraction"],
        "floor_edge_count": case["floor_edge_count"],
        "mu_mean": case["mu_mean"],
        "converged": case["converged"], "iterations": case["iterations"],
        "j_sha256": case["j_sha256"],
    }


def fit_exponent(hs, fs):
    """Least-squares slope of log f against log h."""
    x = np.log(np.asarray(hs, float))
    y = np.log(np.asarray(fs, float))
    A = np.vstack([x, np.ones_like(x)]).T
    slope, intercept = np.linalg.lstsq(A, y, rcond=None)[0]
    pred = A @ np.array([slope, intercept])
    ss_res = float(np.sum((y - pred) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    return float(slope), float(1.0 - ss_res / max(ss_tot, 1e-300))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ns", default="15,21,31")
    ap.add_argument("--a0", type=float, default=2.0)
    args = ap.parse_args()
    ns = [int(x) for x in args.ns.split(",")]

    t0 = time.time()
    res = {"prereg_sha256": "5432d82d603bc42b38a17f44e7718b052fa83a7b8c3fae9bd1859e26b4f2265f",
           "a0": args.a0, "ns": ns, "rows": [], "tests": {}}

    for N in ns:
        for source in ("centred", "dipole"):
            for mode in ("edge", "face"):
                t1 = time.time()
                row = one(N, source, mode, args.a0)
                row["seconds"] = round(time.time() - t1, 2)
                res["rows"].append(row)
                print(f"N={N} {source:8s} {mode:4s} "
                      f"coex_eu={row['coexact_euclidean']:.4e} "
                      f"coex_mt={row['coexact_metric_1_over_w']:.4e} "
                      f"div={row['div_j_over_max_j']:.2f} "
                      f"conv={row['converged']} t={row['seconds']}s", flush=True)

    rows = res["rows"]
    get = lambda N, s, m: next(r for r in rows
                               if r["N"] == N and r["source"] == s and r["mode"] == m)

    # ---- P3a: symmetric case must fall to zero ----------------------------
    p3a = {}
    for mode in ("edge", "face"):
        sub = [get(N, "centred", mode) for N in ns]
        f = [r["coexact_euclidean"] for r in sub]
        decreasing = all(f[i + 1] < f[i] for i in range(len(f) - 1))
        p, r2 = fit_exponent([r["h"] for r in sub], f)
        p3a[mode] = {"f_by_N": f, "monotone_decreasing": decreasing,
                     "exponent_p": p, "fit_r2": r2,
                     "verdict": "PASS" if (decreasing and 0.5 <= p <= 3.0) else "FAIL"}
    res["tests"]["P3a_symmetric_goes_to_zero"] = p3a

    # ---- P3b: asymmetric case approaches a constant -----------------------
    p3b = {}
    if len(ns) >= 2:
        for mode in ("edge", "face"):
            f21 = get(21, "dipole", mode)["coexact_euclidean"] if 21 in ns else None
            f31 = get(max(ns), "dipole", mode)["coexact_euclidean"]
            rel = abs(f31 - f21) / max(f21, 1e-300) if f21 else None
            p3b[mode] = {"f_lowest_N": f21, "f_highest_N": f31,
                         "rel_change": rel,
                         "verdict": ("PASS" if rel is not None and rel < 0.30
                                     else "FAIL")}
    res["tests"]["P3b_asymmetric_stable"] = p3b

    # ---- P3c: face residual larger than edge ------------------------------
    p3c = {}
    for source in ("centred", "dipole"):
        for N in ns:
            fe = get(N, source, "edge")["coexact_euclidean"]
            ff = get(N, source, "face")["coexact_euclidean"]
            p3c[f"{source}_N{N}"] = {"edge": fe, "face": ff, "face_gt_edge": ff > fe}
    res["tests"]["P3c_face_gt_edge"] = {
        "rows": p3c,
        "verdict": "PASS" if all(v["face_gt_edge"] for v in p3c.values()) else "FAIL",
    }

    res["seconds_total"] = round(time.time() - t0, 2)
    with open(os.path.join(OUT, "p3.json"), "w") as fh:
        json.dump(res, fh, indent=2)
    print(json.dumps({k: (v if k != "P3c_face_gt_edge" else v["verdict"])
                      for k, v in res["tests"].items()}, indent=2, default=str))
    print("seconds", res["seconds_total"])


if __name__ == "__main__":
    main()
