"""Condense the P4/KT4/KT5 result files into the numbers the report quotes.

Nothing is recomputed here that the study scripts did not already measure; this
file only picks the quoted rows out of the result JSONs and does the two
interpolations the report needs (the a0 that reproduces the published 13.7 %,
and the external field at which the MOND boost is halved).

Run after the study scripts:  python summarize_p4_kt4_kt5.py
"""
from __future__ import annotations

import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    p = os.path.join(HERE, name)
    return json.load(open(p)) if os.path.exists(p) else None


def loglog_cross(xs, ys, target):
    """x at which y crosses `target` (log-log linear between the bracketing pair)."""
    for i in range(len(ys) - 1):
        y1, y2 = ys[i], ys[i + 1]
        if (y1 - target) * (y2 - target) <= 0 and y1 != y2 and y1 > 0 and y2 > 0:
            t = (math.log(target) - math.log(y1)) / (math.log(y2) - math.log(y1))
            return math.exp(math.log(xs[i]) + t * (math.log(xs[i + 1]) - math.log(xs[i])))
    return None


def kt4_summary(kt4):
    if not kt4:
        return None
    out = {}
    rows = kt4["a0_scan"]["rows"]
    a0s = [r["config"]["a0"] for r in rows]
    rat = [r["ratio_peak"] for r in rows]
    out["a0_scan"] = {"a0": a0s, "ratio_peak": rat,
                      "ratio_saddle": [r["ratio_saddle"] for r in rows],
                      "x_mid": [r["x_source_external"] for r in rows]}
    out["a0_that_reproduces_0.137"] = loglog_cross(a0s, rat, 0.137)
    out["ratio_range_over_a0"] = [min(rat), max(rat)]
    out["ratio_deep_mond_limit"] = rat[-1]

    if "variants" in kt4:
        v = {r["tag"]: {"ratio_peak": r["ratio_peak"], "ratio_saddle": r["ratio_saddle"],
                        "residual": max(r["residual"])} for r in kt4["variants"]["rows"]}
        out["variants"] = v
        peaks = [r["ratio_peak"] for r in kt4["variants"]["rows"]]
        out["variant_spread"] = [min(peaks), max(peaks)]

    if "smearing" in kt4:
        out["smearing"] = [{"r_s_over_h": r["r_s_over_h"], "ratio_peak": r["ratio_peak"],
                            "ratio_rms": r.get("ratio_rms")} for r in kt4["smearing"]["rows"]]

    if "gauge" in kt4:
        out["gauge"] = [{"phi_bc": r["phi_bc"], "ratio_peak": r["ratio_peak"],
                         "shift_measured_mean": r["shift_measured_mean"],
                         "shift_prediction": r["shift_prediction"]} for r in kt4["gauge"]["rows"]]
        out["gauge_ratio_range"] = [min(r["ratio_peak"] for r in kt4["gauge"]["rows"]),
                                    max(r["ratio_peak"] for r in kt4["gauge"]["rows"])]
    if "gradient_invariant" in kt4:
        out["gradient_invariant"] = kt4["gradient_invariant"]

    if "newton_control" in kt4:
        out["newton_control"] = kt4["newton_control"]
    if "noise_floor" in kt4:
        out["noise_floor"] = kt4["noise_floor"]

    if "separation_scan" in kt4:
        out["separation"] = [{"d_over_h": r["d_over_h"], "ratio_peak": r["ratio_peak"],
                              "ratio_saddle": r["ratio_saddle"]}
                             for r in kt4["separation_scan"]["rows"]]
    if "box_saturated" in kt4:
        out["box_saturated"] = [{"N": r["config"]["N"], "r_bc": r["box_r_bc"],
                                 "ratio_peak": r["ratio_peak"]}
                                for r in kt4["box_saturated"]["rows"]]
    if "paper_a0_values" in kt4:
        out["paper_a0_values"] = [{"a0": r["config"]["a0"], "ratio_peak": r["ratio_peak"],
                                   "ratio_saddle": r["ratio_saddle"]}
                                  for r in kt4["paper_a0_values"]["rows"]]
    if "a0_scan" in kt4:
        row = rows[0]
        out["smoothness"] = row.get("smoothness")
    return out


def kt5_summary(kt5):
    if not kt5:
        return None
    out = {}
    if "scan_dirichlet" not in kt5:
        return out
    rows = kt5["scan_dirichlet"]["rows"]
    fr = [r["g_ext_over_a0"] for r in rows]
    e4 = [r["rows"]["4"]["perp"]["E"] for r in rows]
    e4p = [r["rows"]["4"]["parallel"]["E"] for r in rows]
    e_newton = None
    if "newton_control" in kt5:
        nc = {r["g_ext_over_a0"]: r["E_newton"] for r in kt5["newton_control"]}
        e_newton = nc.get(0.0)
    boost = [e / e_newton for e in e4] if e_newton else None
    out["g_ext_over_a0"] = fr
    out["E_r4_perp"] = e4
    out["E_r4_parallel"] = e4p
    out["E_newton"] = e_newton
    out["boost_r4"] = boost
    out["boost_half_point"] = loglog_cross(fr[1:], boost[1:], 2.0) if boost else None
    out["monotonicity"] = kt5.get("monotonicity")
    out["slopes"] = kt5.get("slopes")
    pair = [(r["rows"]["4"]["perp"]["E"], r["rows"]["4"]["parallel"]["E"])
            for r in rows if r.get("g_ext_over_a0") == 1.0]
    out["projection_spread_at_g_ext_1"] = (
        max(pair[0]) / min(pair[0]) if pair else None)
    if "bc_sensitivity" in kt5:
        out["bc_sensitivity"] = kt5["bc_sensitivity"]
    if "neighbour" in kt5:
        out["neighbour"] = [{"g_ext_over_a0": r["config"]["g_ext_over_a0"],
                             "E_r3": r["rows"]["3"]["E"],
                             "M_ext": r["config"]["M_ext"], "D": r["config"]["D"]}
                            for r in kt5["neighbour"]]
    if "pure_mond_control" in kt5:
        out["pure_mond_control"] = kt5["pure_mond_control"]
    out["newton_control"] = kt5.get("newton_control")
    out["heuristic_r4"] = kt5.get("heuristic_r4")
    return out


def p4_summary(p4):
    if not p4:
        return None
    out = {}
    b = p4["baseline_lcdm"]
    out["baseline"] = {"sigma8": b["sigma8_0"], "fsigma8_051": b["fsigma8_051"],
                       "dev_vs_paper_fsigma8": b["dev_fsigma8_vs_paper"],
                       "paper_fsigma8": b["paper_lcdm"]["fsigma8_051"]}
    out["baseline_convergence_spread"] = p4["baseline_convergence_spread"]
    out["eq16_as_written"] = p4["eq16_as_written"]

    fam = {}
    for r in p4["families"]["rows"]:
        fam.setdefault(r["family"], {})[r["beta"]] = r["eps_z0"]
    out["eps0_by_family_and_beta"] = fam
    out["eps0_at_beta_0.08"] = {k: v[0.08] for k, v in fam.items() if 0.08 in v}
    vals = [v for v in out["eps0_at_beta_0.08"].values()]
    out["eps0_spread_at_beta_0.08"] = [min(vals), max(vals), max(vals) / min(vals)]

    out["required_beta"] = [r for r in p4["required_amplitude"]["rows"]]

    ic = p4["internal_consistency"]
    out["paper_table"] = ic["paper_table"]
    out["suppression_ratio_fsigma8_over_sigma8_measured"] = [
        (1 - r["ratio_fsigma8"]) / (1 - r["ratio_sigma8"]) for r in ic["rows"]]
    out["suppression_ratio_fsigma8_over_sigma8_paper"] = (
        (1 - ic["paper_table"]["fsigma8_ratio"]) / (1 - ic["paper_table"]["sigma8_ratio"]))
    out["eps051_over_eps0_range"] = [
        r["suppression_ratio_051_over_0"] for r in ic["rows"] if r["suppression_ratio_051_over_0"]]
    out["sensitivity"] = p4["sensitivity"]
    out["mu_channel"] = p4["mu_channel_sensitivity"]
    out["mu_channel_required"] = p4.get("mu_channel_required")
    return out


def main():
    kt4 = load("results_kt4.json")
    kt5 = load("results_kt5.json")
    p4 = load("results_p4.json")
    summary = {
        "what": "condensed P4 / KT4 / KT5 numbers quoted in REPORT_P4_KT4_KT5.md",
        "kt4": kt4_summary(kt4),
        "kt5": kt5_summary(kt5),
        "p4": p4_summary(p4),
    }
    path = os.path.join(HERE, "results_summary_p4_kt4_kt5.json")
    json.dump(summary, open(path, "w"), indent=1)
    print(json.dumps({k: (v is not None) for k, v in summary.items() if k != "what"}, indent=1))
    print("wrote", path)


if __name__ == "__main__":
    main()
