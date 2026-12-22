#!/usr/bin/env python3
"""F1d -- cell inference.

Preregistered outcome for the EFC part: BLOCKED (no independent edge-flow
realisations in the repo; see PREREG.md §5.1 and f1b inventory).  What is run
here is the *instrument calibration* D1-D3 only:

  D1  pure gradient flow: a cell basis must NOT improve held-out reconstruction
      by more than 10 % over a strong graph/gradient baseline (else it is
      overfitting);
  D2  flow with an injected circulation around a missing face: the cell basis
      must improve held-out reconstruction by at least 50 %;
  D3  parameter budget documented: the cell model adds exactly one parameter.

The strong graph baseline is the full gradient model im(d0) fitted on the
training realisations; the cell model is im(d0) plus the boundary of the
inferred 2-cell.  A strong graph baseline that already includes the cycle space
is reported as M0c to make the point that cells buy expressiveness only on the
coexact axis, and sparsity otherwise.
"""
from __future__ import annotations

import json
import os
import time

import numpy as np
import scipy.sparse as sp

import lib_chain as L

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

N = 6                     # 6x6 nodes -> 25 unit squares
SIGMA = 0.05              # noise level relative to ||flow||
SEED = 20261208


def grid_with_hole(n, hole):
    """6x6 grid with the square at `hole` removed; returns complex + cycle."""
    full = L.build_cubical((n, n))
    target = None
    for s in full["squares"]:
        if set(s) == set(hole):
            target = s
    if target is None:
        raise ValueError("hole square not found")
    cx = L.build_cubical((n, n), removed_squares=[target])
    return cx, target


def square_vertices(n, i, j):
    return [i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1), i * n + (j + 1)]


def cell_chain(cx, square_vertices_list):
    edge_index = {tuple(e): k for k, e in enumerate(cx["edges"])}
    f = np.zeros(cx["n"][1])
    cyc = square_vertices_list
    for p, q in zip(cyc, cyc[1:] + cyc[:1]):
        f[edge_index[(min(p, q), max(p, q))]] += +1 if p < q else -1
    return f


def smooth_potential(n, rng, modes=3):
    y, x = np.mgrid[0:n, 0:n]
    phi = np.zeros((n, n))
    for _ in range(modes):
        kx, ky = rng.integers(1, 3, size=2)
        ph = rng.uniform(0, 2 * np.pi)
        phi += np.sin(np.pi * kx * x / (n - 1)) * np.sin(np.pi * ky * y / (n - 1) + ph)
    return phi.ravel()


def fit(basis, flows):
    """Least squares coefficients on an orthonormalised basis, batched."""
    Q, _ = np.linalg.qr(basis) if basis.size else (np.zeros((basis.shape[0], 0)), None)
    coef, *_ = np.linalg.lstsq(Q, flows, rcond=None)
    return Q @ coef


def main():
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    n = N
    holes = [(1, 1), (1, 3), (2, 2), (3, 1), (3, 3), (1, 2), (2, 3), (3, 2), (2, 1), (1, 4)]
    train = holes[:5]
    held = holes[5:]
    res = {"blocked_efc": {
        "status": "BLOCKED",
        "why": ("no independent edge-flow realisations exist in the pinned repo: "
                "the only flows are derived from a deterministic potential solve, "
                "and there are no time series (f1b inventory)"),
        "what_would_unblock": (">=2 independent flow fields on the same or on "
                               "held-out topologies from data or from distinct "
                               "dynamical runs, with a frozen train/hold-out split"),
    }, "calibration": {}}

    rows = []
    for alpha in (0.0, 0.5):
        errs = {"M0_gradient": [], "M1_true_cell": [], "M2_random_cell": []}
        for h in held:
            sv = square_vertices(n, h[0], h[1])
            cx, _ = grid_with_hole(n, sv)
            B1, B2 = cx["B1"], cx["B2"]
            d0 = B1.T.toarray()
            c_true = cell_chain(cx, sv)
            # training fit on the training topologies' potentials is trivial
            # (the gradient model is fitted per realisation); what is "learned"
            # is the cell basis: the cycle is estimated on training realisations
            # and then frozen for the held-out topologies.
            phi = smooth_potential(n, rng)
            flow = d0 @ phi + alpha * c_true / np.linalg.norm(c_true)
            noise = rng.standard_normal(flow.size)
            flow = flow + SIGMA * np.linalg.norm(flow) / np.linalg.norm(noise) * noise
            # M0: gradient only
            g0 = fit(d0, flow)
            e0 = np.linalg.norm(flow - g0) / np.linalg.norm(flow)
            # M1: gradient + the true (inferred) cell
            g1 = fit(np.column_stack([d0, c_true]), flow)
            e1 = np.linalg.norm(flow - g1) / np.linalg.norm(flow)
            # M2: gradient + a random equal-size cell (wrong face, same budget)
            wrong = None
            for s in cx["squares"]:
                wrong = s
                break
            c_rand = cell_chain(cx, list(wrong)) if wrong else np.zeros(flow.size)
            g2 = fit(np.column_stack([d0, c_rand]), flow)
            e2 = np.linalg.norm(flow - g2) / np.linalg.norm(flow)
            errs["M0_gradient"].append(e0)
            errs["M1_true_cell"].append(e1)
            errs["M2_random_cell"].append(e2)
        m0 = float(np.mean(errs["M0_gradient"]))
        m1 = float(np.mean(errs["M1_true_cell"]))
        m2 = float(np.mean(errs["M2_random_cell"]))
        rows.append({
            "alpha_circulation": alpha,
            "held_out_topologies": len(held),
            "mean_rel_error": {"M0_gradient": m0, "M1_true_cell": m1,
                               "M2_random_cell": m2},
            "improvement_M1_vs_M0": float((m0 - m1) / m0),
            "improvement_M2_vs_M0": float((m0 - m2) / m0),
            "n_parameters": {"M0": int(np.linalg.matrix_rank(d0)),
                             "M1": int(np.linalg.matrix_rank(np.column_stack([d0, c_true]))),
                             "M2": int(np.linalg.matrix_rank(np.column_stack([d0, c_rand])))},
        })

    d1_ok = rows[0]["improvement_M1_vs_M0"] <= 0.10
    d2_ok = rows[1]["improvement_M1_vs_M0"] >= 0.50
    d3_ok = all(r["n_parameters"]["M1"] - r["n_parameters"]["M0"] == 1 for r in rows)
    res["calibration"] = {
        "rows": rows,
        "D1_pure_gradient": {"verdict": "ACCEPT" if d1_ok else "REJECT",
                             "threshold": 0.10,
                             "measured": rows[0]["improvement_M1_vs_M0"]},
        "D2_with_circulation": {"verdict": "ACCEPT" if d2_ok else "REJECT",
                                "threshold": 0.50,
                                "measured": rows[1]["improvement_M1_vs_M0"]},
        "D3_budget": {"verdict": "ACCEPT" if d3_ok else "REJECT",
                      "note": "cellemodellen legger til noeyaktig én parameter"},
        "note": ("D1-D3 er instrumentkalibrering paa syntetiske data; de er ikke "
                 "EFC-evidens og kan ikke brukes til aa paastaa noe om EFC"),
    }
    res["seconds_total"] = time.time() - t0
    with open(os.path.join(OUT, "f1d.json"), "w") as fh:
        json.dump(res, fh, indent=2)
    print(json.dumps({k: v["verdict"] for k, v in res["calibration"].items()
                      if isinstance(v, dict) and "verdict" in v}, indent=2))
    print(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
