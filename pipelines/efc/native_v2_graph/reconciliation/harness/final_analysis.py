#!/usr/bin/env python3
"""Final analysis for card t_d73cba46 — reads raw records, applies the frozen gates.

Nothing here runs a solver or edits a raw record. Windows, tolerances and
definitions are the frozen ones (00-PROTOCOL-FROZEN.md):

  * primary window: protocol text ``W = [5.0, 7.5)`` -> bins 5.5, 6.5 (strict)
  * secondary window: harness half-open ``[5.0, 8.0)`` -> bins 5.5, 6.5, 7.5

Usage:
  final_analysis.py [raw_dir] [--json out.json]
"""
from __future__ import annotations

import glob
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

STRICT = (5.0, 7.5)
INCLUSIVE = (5.0, 8.0)
T1_REL = 0.025
T2_BAND = (0.13, 0.50)
T3_REL = 0.05

PAPER_CUBIC = {21: 2.443, 31: 2.354, 41: 2.320}
PAPER_SPHERE = {21: 2.433, 31: 2.349, 41: 2.321}
FROZEN_JSON = {
    21: {"cubic": 2.4431153681499387, "sphere": 2.4431153681499387},
    31: {"cubic": 2.3544985464922923, "sphere": 2.366418423298262},
    41: {"cubic": 2.3198280825101265, "sphere": 2.320905658155851},
}
GATE_A_PAPER_TOL = 0.005
GATE_A_FROZEN_TOL = 1e-6
GATE_B_TOL = 1e-6

# frozen decomposition factors (02-DECOMPOSITION-FACTORS-FROZEN.md, commit 02367462)
F_OBS = 0.5000000000
F_SOURCE = 1.1368372360
F_OPERATOR = 0.8535397565


def load(raw_dir):
    recs = {}
    for path in sorted(glob.glob(os.path.join(raw_dir, "matrix_*.json"))):
        with open(path, "r", encoding="utf-8") as fh:
            d = json.load(fh)
        recs[(d["mode"], d["source_mode"], d["N"])] = d
    return recs


def entry(recs, mode, smode, N, mask):
    rec = recs.get((mode, smode, N))
    return None if rec is None else rec["observables"]["masks"][mask]


def window_mean(e, obs, labels):
    """Mean of the stored per-bin C over the bins selected by ``labels``."""
    r = e[obs]["r_bins"]
    c = e[obs]["C_by_bin"]
    sel = []
    for i, rb in enumerate(r):
        if labels == "strict" and STRICT[0] < rb < STRICT[1]:
            sel.append(i)
        elif labels == "inclusive" and INCLUSIVE[0] < rb < INCLUSIVE[1]:
            sel.append(i)
    vals = [c[i] for i in sel if c[i] == c[i]]
    return (sum(vals) / len(vals)) if vals else None, sel


def C(recs, mode, smode, N, mask, obs, labels="inclusive"):
    e = entry(recs, mode, smode, N, mask)
    if e is None:
        return None
    v, _ = window_mean(e, obs, labels)
    return v


def fmt(x, nd=6):
    return "—" if x is None else f"{x:.{nd}f}"


def pct(x, nd=2):
    return "—" if x is None else f"{x * 100:.{nd}f} %"


# ------------------------------------------------------------------ tables ----

def matrix_table(recs, labels, title):
    lines = [f"### {title}", "",
             "| N | operator | source | mask | O1 (legacy) | O2 (centered) | bins |",
             "|---|---|---|---|---|---|---|"]
    for N in (21, 31, 41):
        for smode in ("normalized", "legacy_continuum"):
            for mode in ("edge", "face"):
                e = entry(recs, mode, smode, N, "cubic")
                if e is None:
                    continue
                o1, sel = window_mean(e, "O1_legacy", labels)
                o2, _ = window_mean(e, "O2_centered", labels)
                o2_cubic = C(recs, mode, smode, N, "cubic", "O2_centered", labels)
                o2_sphere = C(recs, mode, smode, N, "sphere", "O2_centered", labels)
                same = (o2_cubic is not None and o2_sphere is not None
                        and abs(o2_cubic - o2_sphere) < 5e-5)
                src = "normalized" if smode == "normalized" else "legacy-continuum"
                mask_note = "cubic = sphere" if same else "cubic ≠ sphere"
                lines.append(
                    f"| {N} | {mode} | {src} | {mask_note} | {fmt(o1)} | {fmt(o2)} | "
                    f"{len(sel)} |")
    lines.append("")
    return "\n".join(lines)


def gates(recs, labels):
    out = {"T1": [], "T2": [], "T3": [], "T4": {
        "verdict": "UNRESOLVED",
        "reason": "no executable Lambda-locked chain on either side (see protocol §7 T4)",
    }}

    # T1
    for smode in ("normalized", "legacy_continuum"):
        for mode in ("edge", "face"):
            for mask in ("cubic", "sphere"):
                for obs in ("O1_legacy", "O2_centered"):
                    c21 = C(recs, mode, smode, 21, mask, obs, labels)
                    c31 = C(recs, mode, smode, 31, mask, obs, labels)
                    c41 = C(recs, mode, smode, 41, mask, obs, labels)
                    if None in (c21, c31, c41):
                        continue
                    d43 = abs(c41 - c31)
                    d32 = abs(c31 - c21)
                    rel = d43 / abs(c41)
                    if labels == "strict":
                        verdict, why = "UNRESOLVED", "window holds 2 bins (<3, protocol T1 rule)"
                    else:
                        ok = rel <= T1_REL and d43 < d32
                        verdict = "PASS" if ok else "FAIL"
                        why = "" if ok else "rel>2.5% or successive differences do not shrink"
                    out["T1"].append({
                        "source": smode, "operator": mode, "mask": mask, "observable": obs,
                        "C21": c21, "C31": c31, "C41": c41,
                        "rel_41_31": rel, "d_41_31": d43, "d_31_21": d32,
                        "successive_shrink": d43 < d32, "verdict": verdict, "why": why,
                    })

    # T2 (N=41)
    for smode in ("normalized", "legacy_continuum"):
        for mask in ("cubic", "sphere"):
            for obs in ("O1_legacy", "O2_centered"):
                ce = C(recs, "edge", smode, 41, mask, obs, labels)
                cf = C(recs, "face", smode, 41, mask, obs, labels)
                if ce is None or cf is None:
                    continue
                gap = abs(ce - cf) / ce
                ok = cf < ce and T2_BAND[0] <= gap <= T2_BAND[1]
                out["T2"].append({
                    "source": smode, "mask": mask, "observable": obs,
                    "C_edge": ce, "C_face": cf, "ordering_face_lt_edge": cf < ce,
                    "rel_gap": gap, "band": list(T2_BAND),
                    "verdict": "PASS" if ok else "FAIL",
                })

    # T3 (formal)
    for smode in ("normalized", "legacy_continuum"):
        for mode in ("edge", "face"):
            for obs in ("O1_legacy", "O2_centered"):
                cc = C(recs, mode, smode, 41, "cubic", obs, labels)
                cs = C(recs, mode, smode, 41, "sphere", obs, labels)
                if cc is None or cs is None:
                    continue
                rel = abs(cc - cs) / cc
                out["T3"].append({
                    "source": smode, "operator": mode, "observable": obs,
                    "C_cubic": cc, "C_sphere": cs, "rel_diff": rel,
                    "verdict": "PASS" if rel <= T3_REL else "FAIL",
                })
    return out


def operator_pairs(recs, labels):
    rows = []
    for N in (21, 31, 41):
        for smode in ("normalized", "legacy_continuum"):
            for obs in ("O1_legacy", "O2_centered"):
                ce = C(recs, "edge", smode, N, "cubic", obs, labels)
                cf = C(recs, "face", smode, N, "cubic", obs, labels)
                if ce is None or cf is None:
                    continue
                rows.append({
                    "N": N, "source": smode, "observable": obs,
                    "C_edge": ce, "C_face": cf,
                    "abs": ce - cf, "rel": (ce - cf) / ce,
                })
    return rows


def decomposition_check(recs, labels):
    rows = []
    for N in (21, 31, 41):
        base = C(recs, "edge", "legacy_continuum", N, "cubic", "O1_legacy", labels)
        measured = C(recs, "face", "normalized", N, "cubic", "O2_centered", labels)
        if base is None or measured is None:
            continue
        pred = base * F_OBS * F_SOURCE * F_OPERATOR
        rows.append({
            "N": N, "base_edge_legacy_O1": base, "predicted": pred,
            "measured_face_normalized_O2": measured,
            "residual_rel": (measured - pred) / pred,
            "residual_pct": 100.0 * (measured - pred) / pred,
        })
    return rows


def closure_and_regime(recs, labels):
    rows = []
    for N in (21, 31, 41):
        for smode in ("normalized", "legacy_continuum"):
            for mode in ("edge", "face"):
                e = entry(recs, mode, smode, N, "cubic")
                if e is None:
                    continue
                o2 = e["O2_centered"]
                sel = [i for i, rb in enumerate(o2["r_bins"])
                       if INCLUSIVE[0] < rb < INCLUSIVE[1]]
                g_a0 = [o2["value_bins"][i] / 2.0 for i in sel]
                closure = e["C_closure_by_shell"]
                flux_ratio = e["C_closure_flux_ratio_F_over_4piGM"]
                # strict window mean of C_closure from the three shells
                cl_vals = [closure[k] for k in ("5.5", "6.5", "7.5")
                           if closure.get(k) == closure.get(k)]
                cl_mean = sum(cl_vals) / len(cl_vals) if cl_vals else None
                rows.append({
                    "N": N, "source": smode, "operator": mode,
                    "g_over_a0_window": g_a0,
                    "g_over_a0_mean": (sum(g_a0) / len(g_a0)) if g_a0 else None,
                    "slope_loglog": o2["slope_loglog"],
                    "C_closure_shell_mean": cl_mean,
                    "C_closure_by_shell": closure,
                    "flux_ratio_F_over_4piGM": flux_ratio,
                    "sector_spread_rel": e["C_sector_O2"].get("sector_spread_rel"),
                    "C_sector": e["C_sector_O2"],
                    "converged": recs[(mode, smode, N)]["converged"],
                    "iterations": recs[(mode, smode, N)]["iterations"],
                    "final_change": recs[(mode, smode, N)]["final_change"],
                    "residual_inf": recs[(mode, smode, N)]["residual_inf"],
                    "residual_rhs_scale": recs[(mode, smode, N)]["residual_rhs_scale"],
                    "wall_time_s": recs[(mode, smode, N)]["wall_time_s"],
                })
    return rows


def c_provenance(recs):
    """The four separately defined C quantities, with the numbers on each side."""
    out = {}
    # C_GA,edge: published convention, legacy source, O1, cubic, inclusive window
    out["C_GA_edge_N41_O1_inclusive"] = C(recs, "edge", "legacy_continuum", 41, "cubic",
                                          "O1_legacy", "inclusive")
    out["C_GA_edge_N41_O1_strict"] = C(recs, "edge", "legacy_continuum", 41, "cubic",
                                       "O1_legacy", "strict")
    # C_KT6,face: KT6 variant D reference (frozen raw), same window definition
    out["C_KT6_face_reference"] = {"N21": 1.161688, "N31": 1.152630, "N41": 1.158414}
    out["C_KT6_face_matrix_face_normalized_O2_inclusive"] = {
        str(N): C(recs, "face", "normalized", N, "cubic", "O2_centered", "inclusive")
        for N in (21, 31, 41)
    }
    return out


def main():
    raw_dir = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") \
        else os.path.join(ROOT, "raw", "matrix")
    recs = load(raw_dir)
    out = {
        "raw_dir": raw_dir,
        "records": sorted(f"{k[0]}/{k[1]}/N{k[2]}" for k in recs),
        "windows": {"strict_protocol_text": list(STRICT),
                    "inclusive_harness": list(INCLUSIVE)},
        "frozen_factors": {"observable": F_OBS, "source": F_SOURCE,
                           "operator": F_OPERATOR},
        "gates_primary_strict": gates(recs, "strict"),
        "gates_secondary_inclusive": gates(recs, "inclusive"),
        "operator_pairs_strict": operator_pairs(recs, "strict"),
        "operator_pairs_inclusive": operator_pairs(recs, "inclusive"),
        "decomposition_strict": decomposition_check(recs, "strict"),
        "decomposition_inclusive": decomposition_check(recs, "inclusive"),
        "closure_regime": closure_and_regime(recs, "inclusive"),
        "c_provenance": c_provenance(recs),
        "T4": {"verdict": "UNRESOLVED",
               "reason": "no executable Lambda-locked implementation on either side"},
    }
    out_path = os.path.join(ROOT, "analysis_final.json")
    for i, a in enumerate(sys.argv):
        if a == "--json" and i + 1 < len(sys.argv):
            out_path = sys.argv[i + 1]
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
    print(f"wrote {out_path}\n")
    print(matrix_table(recs, "strict", "2×2×2 matrix — primary window [5.0, 7.5), bins 5.5/6.5"))
    print(matrix_table(recs, "inclusive", "2×2×2 matrix — secondary window [5.0, 8.0), bins 5.5/6.5/7.5"))
    return out


if __name__ == "__main__":
    main()
