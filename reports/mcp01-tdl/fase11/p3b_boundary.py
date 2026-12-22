#!/usr/bin/env python3
"""Post-hoc mechanism test for the P3a face-mode failure (NOT pre-registered).

PREREG_fase11.md §3 fixed the boundary condition as the pinned Dirichlet shell
``r > r_max - 1.5 h``.  In the continuum limit that shell tends to the sphere
``r = r_max`` -- the *corner distance* -- so the physical domain is the cube
with its eight corners cut off by a sphere.  That domain is not a ball, so the
spherical symmetry the P3a prediction relies on does not survive refinement.

This script tests that mechanism directly: same solver, same operator, same
source, but the Dirichlet surface is a fixed physical radius R = 15.0, so the
domain does tend to a ball.  If the residual then decays cleanly, the plateau in
P3a is a boundary-geometry effect and not a property of the constitutive law.

It changes no pre-registered threshold.  Its outcome is reported as a
post-hoc diagnostic.
"""
from __future__ import annotations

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
R = 15.0


def fit_exponent(hs, fs):
    x = np.log(np.asarray(hs, float)); y = np.log(np.asarray(fs, float))
    A = np.vstack([x, np.ones_like(x)]).T
    slope, icpt = np.linalg.lstsq(A, y, rcond=None)[0]
    pred = A @ np.array([slope, icpt])
    return float(slope), float(1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum())


def main():
    t0 = time.time()
    rows = []
    for N in (15, 21, 31):
        for mode in ("edge", "face"):
            t1 = time.time()
            c = F.get_case(N=N, source="centred", a0=2.0, mode=mode,
                           boundary_kind="sphere_r", margin=R)
            B1 = T.B1_from_edges(c["lat"].n, c["lat"].edge_i, c["lat"].edge_j)
            eu = T.coexact_fraction(B1, c["j"], w_metric=None)
            rows.append({"N": N, "h": c["h"], "mode": mode,
                         "coexact_euclidean": eu["coexact_fraction"],
                         "converged": c["converged"],
                         "seconds": round(time.time() - t1, 1)})
            print(N, mode, f"{eu['coexact_fraction']:.4e}", f"{time.time()-t1:.0f}s",
                  flush=True)
    get = lambda N, m: next(r for r in rows if r["N"] == N and r["mode"] == m)
    tests = {}
    for mode in ("edge", "face"):
        sub = [get(N, mode) for N in (15, 21, 31)]
        f = [r["coexact_euclidean"] for r in sub]
        p, r2 = fit_exponent([r["h"] for r in sub], f)
        tests[mode] = {"f_by_N": f, "monotone_decreasing": all(
            f[i + 1] < f[i] for i in range(len(f) - 1)),
            "exponent_p": p, "fit_r2": r2}
    res = {"prereg_sha256": "5432d82d603bc42b38a17f44e7718b052fa83a7b8c3fae9bd1859e26b4f2265f",
           "registered": False,
           "purpose": ("post-hoc mechanism test for the P3a face-mode failure: is the "
                       "plateau a boundary-geometry effect?"),
           "sphere_radius": R, "rows": rows, "fits": tests,
           "seconds_total": round(time.time() - t0, 1)}
    with open(os.path.join(OUT, "p3b.json"), "w") as fh:
        json.dump(res, fh, indent=2)
    print(json.dumps(tests, indent=2))
    print("seconds", res["seconds_total"])


if __name__ == "__main__":
    main()
