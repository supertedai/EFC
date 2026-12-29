#!/usr/bin/env python3
"""Punkt 2 -- generate the flux realisations (PREREG_fase11.md §2).

Runs the 16 preregistered realisations plus the 4 boundary variants, and for
each one records the configuration, the solver diagnostics, the divergence of
the flux, and the Hodge content of ``j`` under two inner products.

Writes ``out/p2.json`` and one ``out/cases/*.npz`` per realisation (phi, j, w
and the edge list, so punkt 5 can run without re-solving).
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
os.makedirs(OUT, exist_ok=True)


def analyse(case):
    lat = case["lat"]
    B1 = T.B1_from_edges(lat.n, lat.edge_i, lat.edge_j)
    eu = T.coexact_fraction(B1, case["j"], w_metric=None)
    mt = T.coexact_fraction(B1, case["j"], w_metric=1.0 / case["sol"]["w"])
    row = {k: case[k] for k in (
        "N", "h", "box_side", "source", "a0", "mode", "boundary_kind",
        "boundary_margin", "r_source", "n_nodes", "n_edges", "converged",
        "iterations", "final_change", "mu_mean", "mu_min",
        "div_j_over_max_j", "floor_edge_count", "floor_flux_l2_fraction",
        "phi_sha256", "j_sha256")}
    row["euclidean"] = {"coexact_fraction": eu["coexact_fraction"],
                        "rel_residual": eu["rel_residual"]}
    row["metric_1_over_w"] = {"coexact_fraction": mt["coexact_fraction"],
                              "rel_residual": mt["rel_residual"]}
    row["j_absmax"] = float(np.max(np.abs(case["j"])))
    return row


def main():
    t0 = time.time()
    res = {"prereg_sha256": "5432d82d603bc42b38a17f44e7718b052fa83a7b8c3fae9bd1859e26b4f2265f",
           "operator": ("j_e = w_e * (phi_j - phi_i)/h with w from "
                        "controlled_matrix.edge_weights / face_weights"),
           "constitutive_law": "mu(x) = x/sqrt(1+x^2), kernel/aqual.py:15-25",
           "status": "DERIVED (not measured, no time dependence)",
           "rows": []}
    rows = F.case_table()
    for i, spec in enumerate(rows):
        kw = dict(N=spec["N"], source=spec["source"], a0=spec["a0"],
                  mode=spec["mode"],
                  boundary_kind=spec.get("boundary_kind", "dirichlet_shell"),
                  margin=spec.get("margin", F.MARGIN))
        t1 = time.time()
        case = F.get_case(**kw)
        row = analyse(case)
        row.update({"split": spec["split"], "variant": spec["variant"],
                    "cache": os.path.relpath(case["cache_path"], HERE),
                    "seconds": round(time.time() - t1, 2)})
        res["rows"].append(row)
        print(f"[{i+1}/{len(rows)}] {F.key(row)} conv={row['converged']} "
              f"it={row['iterations']} coex_eu={row['euclidean']['coexact_fraction']:.3e} "
              f"coex_mt={row['metric_1_over_w']['coexact_fraction']:.3e} "
              f"t={row['seconds']}s", flush=True)

    # ---- preregistered predictions ----------------------------------------
    real = [r for r in res["rows"] if not r["variant"]]
    res["tests"] = {
        "P2a_convergence": {
            "criterion": "all 16 realisations converged with final_change < 1e-4",
            "verdict": "PASS" if all(r["converged"] and r["final_change"] < 1e-4
                                     for r in real) else "FAIL",
            "n_converged": sum(r["converged"] for r in real), "n_total": len(real),
            "max_final_change": max(r["final_change"] for r in real),
            "max_iterations": max(r["iterations"] for r in real),
        },
        "P2c_not_divergence_free": {
            "criterion": "max|div j|/max|j| > 0.5 in every realisation",
            "verdict": "PASS" if all(r["div_j_over_max_j"] > 0.5 for r in real) else "FAIL",
            "min_value": min(r["div_j_over_max_j"] for r in real),
            "max_value": max(r["div_j_over_max_j"] for r in real),
        },
        "P3d_floor_not_the_cause": {
            "criterion": "floor-edge flux L2 fraction < 1e-4 in every realisation",
            "verdict": "PASS" if all(r["floor_flux_l2_fraction"] < 1e-4
                                     for r in real) else "FAIL",
            "max_fraction": max(r["floor_flux_l2_fraction"] for r in real),
            "max_floor_edges": max(r["floor_edge_count"] for r in real),
        },
    }
    res["seconds_total"] = round(time.time() - t0, 2)
    with open(os.path.join(OUT, "p2.json"), "w") as fh:
        json.dump(res, fh, indent=2)
    print(json.dumps({k: v["verdict"] for k, v in res["tests"].items()}, indent=2))
    print("seconds", res["seconds_total"])


if __name__ == "__main__":
    main()
