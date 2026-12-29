#!/usr/bin/env python3
"""Aggregate the measured robustness numbers into one machine-readable summary.

Reads only the result JSONs written by the stage scripts (no hand-typed values)
and prints / writes the C and p summaries with their spreads.
"""
import glob
import json
import math
import sys

import numpy as np

OUT = {}


def load(name):
    with open(name) as f:
        return json.load(f)


def stats(vals):
    v = [x for x in vals if x is not None and np.isfinite(x)]
    if not v:
        return {"n": 0}
    return {"n": len(v), "mean": float(np.mean(v)), "std": float(np.std(v, ddof=1)) if len(v) > 1 else 0.0,
            "min": float(np.min(v)), "max": float(np.max(v))}


def main():
    # ---- validation
    v = load("results_validation.json")
    def cmeas(rows):
        return [r.get("C_meas", r.get("g_mean")) for r in rows]

    OUT["validation"] = {
        "newton_rel_dev": [r.get("rel_dev") for r in v.get("V1 newton", {}).get("rows", [])],
        "pure_mond_C": cmeas(v.get("V2 pure_mond", {}).get("rows", [])),
        "standard_C": cmeas(v.get("V3 standard", {}).get("rows", [])),
        "standard_dev_vs_analytic": [r.get("rel_dev") for r in v.get("V3 standard", {}).get("rows", [])],
        "gauss_flux_over_4piGM": [x["flux_over_4piGM"] for x in v["V5"]],
        "six_over_centred": {k: v["V6"][k] for k in ("mean_ratio", "min", "max", "n")},
        "V4_refinement": v.get("V4"),
    }

    # ---- C in deep MOND: refinement at fixed domain
    s = load("results_s1_s2.json")
    OUT["S1a_C_deep_mond"] = {
        f"h{h}": [row["C_meas"] for row in case["rows"]]
        for h, case in ((case["h"], case) for case in s["S1a"])
    }
    OUT["S1a_C_analytic_shell"] = {
        f"h{case['h']}": [row["C_an_shell"] for row in case["rows"]] for case in s["S1a"]
    }
    OUT["S1a_rel_dev"] = {
        f"h{case['h']}": [row["rel_dev"] for row in case["rows"]] for case in s["S1a"]
    }
    OUT["S1b_C_at_rM"] = {
        f"h{case['h']}": [row["C_meas"] for row in case["rows"]] for case in s["S1b"]
    }
    OUT["S2a_domain"] = {
        f"R{case['r_bc']:g}": [(row["r"], row["C_meas"]) for row in case["rows"]]
        for case in s["S2a"]
    }
    OUT["S2b_paper_scale"] = {
        f"N{case['N']}": {
            "C_centred": case["mean_C_centred"],
            "C_historical": case["mean_C_hist"],
            "C_analytic_shell": case["mean_C_an_shell"],
            "bins": [(row["r"], row["C_meas"], row["C_six"]) for row in case["rows"]],
        } for case in s["S2b"]
    }

    # ---- boundaries and sources
    b = load("results_s3_bc_source.json")
    OUT["S3_C_by_variant"] = {
        k: [(row["r"], row["C_meas"], row["rel_dev"], row["flux_over_4piGM"]) for row in v["rows"]]
        for k, v in b.items() if "rows" in v
    }
    OUT["S3_gauss_defect_open"] = b["bc_open_pin"].get("gauss_defect")
    p = load("results_s3b_p_variants.json")
    OUT["S3b_p_by_variant"] = {k: {"p": v["p"], "scatter": v["scatter"], "n": v["n"],
                                   "mean_r_trans_over_rM": v["mean_r_trans_over_rM"]}
                               for k, v in p.items()}

    # ---- convergence discipline
    s4 = load("results_s4_convergence.json")
    OUT["S4"] = {
        N: {c["rule"]: {"iters": c["iters"], "residual": c["residual"],
                        "C_centred": c["mean_C"], "C_historical": c["mean_C_six"]}
            for c in cases}
        for N, cases in s4.items()
    }

    # ---- C robustness (spread over well-posed variants at deep MOND)
    deep = []
    for case in s["S1a"]:
        if case["h"] == 0.125:
            deep += [row["C_meas"] for row in case["rows"]]
    OUT["S5_C_spread_deep_mond_h0.125"] = stats(deep)
    OUT["S5_C_spread_paper_scale_centred"] = stats(
        [case["mean_C_centred"] for case in s["S2b"]])

    # ---- p
    s6 = load("results_s6_mass.json")
    s6c = load("results_s6c_fine.json")
    OUT["S6_p"] = {
        **{k: {"p": v["p"], "scatter": v["scatter"], "p_six": v["p_six"],
               "mean_r_trans_over_rM": float(np.mean(
                   [c["r_trans"] / c["rM"] for c in v["cases"] if np.isfinite(c["r_trans"])])),
               "n": len([c for c in v["cases"] if np.isfinite(c["r_trans"])])}
           for k, v in s6.items()},
        **{k: {"p": v["p"], "scatter": v["scatter"],
               "mean_r_trans_over_rM": v["mean_r_trans_over_rM"],
               "slope_of_ratio": v["slope_of_ratio"], "n": v["N"] and len(v["cases"])}
           for k, v in s6c.items()},
    }

    # ---- fixed-h domain scan and p-vs-stopping-rule
    try:
        s2c = load("results_s2c_fixed_h.json")
        OUT["S2c_fixed_h"] = {k: v["C"] for k, v in s2c.items()}
    except FileNotFoundError:
        pass
    try:
        s4b = load("results_s4b_p_convergence.json")
        OUT["S4b_p_vs_cap"] = {k: {"p": v["p"], "scatter": v["scatter"],
                                   "max_residual": v["max_residual"]}
                               for k, v in s4b.items()}
    except FileNotFoundError:
        pass

    # ---- a0
    s7 = load("results_s7_scale.json")
    OUT["S7"] = {
        "degeneracy_rows": [[row["C_meas"] for row in p["rows"]] for p in s7["A_degeneracy"]],
        "degeneracy_spread": stats([row["C_meas"] for p in s7["A_degeneracy"] for row in p["rows"]]),
        "arithmetic": s7["C_arithmetic"],
    }

    with open("results_summary.json", "w") as f:
        json.dump(OUT, f, indent=1, default=float)

    print(json.dumps({k: OUT[k] for k in ("S5_C_spread_deep_mond_h0.125",
                                          "S5_C_spread_paper_scale_centred",
                                          "S6_p", "S7")},
                     indent=1, default=float))


if __name__ == "__main__":
    main()
