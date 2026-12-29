#!/usr/bin/env python3
"""Evaluate the frozen gates and the factor decomposition from raw records.

Reads the raw solver records written by controlled_matrix.py, the frozen KT2
output of commit 63ce0de8 and KT6's own raw records, and applies the tolerances
frozen in 00-PROTOCOL-FROZEN.md. Writes analysis.json and prints a markdown
summary. It never re-runs a solver and never edits a raw record.
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # reconciliation/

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
T1_REL = 0.025
T2_BAND = (0.13, 0.50)
T3_REL = 0.05

KT6_RAW_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(HERE))),
    "outputs", "runs", "kt6_fixed_box_20261116",
)


def load_matrix(raw_dir):
    recs = {}
    for p in sorted(glob.glob(os.path.join(raw_dir, "matrix_*.json"))):
        d = json.load(open(p))
        key = (d["mode"], d["source_mode"], d["N"])
        recs[key] = d
    return recs


def cell(recs, mode, smode, N, mask, obs="O2_centered"):
    d = recs.get((mode, smode, N))
    if d is None:
        return None
    return d["observables"]["masks"][mask][obs]


def cval(recs, mode, smode, N, mask, obs="O2_centered"):
    e = cell(recs, mode, smode, N, mask, obs)
    return None if e is None else e["C_in_window"]


def gate_t1(recs, out):
    rows = []
    for (mode, smode, N) in sorted(recs):
        if N != 41:
            continue
        for mask in ("cubic", "sphere"):
            for obs in ("O1_legacy", "O2_centered"):
                c41 = cval(recs, mode, smode, 41, mask, obs)
                c31 = cval(recs, mode, smode, 31, mask, obs)
                c21 = cval(recs, mode, smode, 21, mask, obs)
                d43 = abs(c41 - c31)
                d32 = abs(c31 - c21)
                verdict = (
                    "PASS"
                    if (d43 / abs(c41) <= T1_REL and d43 < d32)
                    else "FAIL"
                )
                rows.append({
                    "mode": mode, "source": smode, "mask": mask, "observable": obs,
                    "C21": c21, "C31": c31, "C41": c41,
                    "rel_41_31": d43 / abs(c41), "d_41_31": d43, "d_31_21": d32,
                    "verdict": verdict,
                })
    out["T1"] = rows
    return rows


def gate_t2(recs, out):
    rows = []
    for smode in ("normalized", "legacy_continuum"):
        for mask in ("cubic", "sphere"):
            for obs in ("O1_legacy", "O2_centered"):
                ce = cval(recs, "edge", smode, 41, mask, obs)
                cf = cval(recs, "face", smode, 41, mask, obs)
                if ce is None or cf is None:
                    continue
                gap = abs(ce - cf) / ce
                verdict = "PASS" if (cf < ce and T2_BAND[0] <= gap <= T2_BAND[1]) else "FAIL"
                rows.append({
                    "source": smode, "mask": mask, "observable": obs,
                    "C_edge": ce, "C_face": cf, "ordering_face_lt_edge": cf < ce,
                    "rel_gap": gap, "band": list(T2_BAND), "verdict": verdict,
                })
    out["T2"] = rows
    return rows


def gate_t3(recs, out):
    rows = []
    for (mode, smode, N) in sorted(recs):
        if N != 41:
            continue
        for obs in ("O1_legacy", "O2_centered"):
            cc = cval(recs, mode, smode, 41, "cubic", obs)
            cs = cval(recs, mode, smode, 41, "sphere", obs)
            rel = abs(cc - cs) / cc
            rows.append({
                "mode": mode, "source": smode, "observable": obs,
                "C_cubic": cc, "C_sphere": cs, "rel_diff": rel,
                "verdict": "PASS" if rel <= T3_REL else "FAIL",
            })
    out["T3"] = rows
    return rows


def gate_a(out):
    rows = []
    for N in (21, 31, 41):
        for mask in ("cubic", "sphere"):
            published = PAPER_CUBIC[N] if mask == "cubic" else PAPER_SPHERE[N]
            frozen = FROZEN_JSON[N][mask]
            rows.append({
                "N": N, "mask": mask, "published": published, "frozen_json": frozen,
                "abs_delta_published": None, "abs_delta_frozen": None,
                "verdict": "pending rerun",
            })
    out["A_template"] = rows
    return rows


def gate_a_fill(rerun, out):
    """Fill the Gate A table from a rerun record (legacy KT2 JSON)."""
    rows = []
    for r in rerun["results"]:
        N = r["N"]
        for mask, key in (("cubic", "C_cubic"), ("sphere", "C_sphere")):
            published = PAPER_CUBIC[N] if mask == "cubic" else PAPER_SPHERE[N]
            frozen = FROZEN_JSON[N][mask]
            got = r[key]
            dp = abs(got - published)
            df = abs(got - frozen)
            verdict = "PASS" if (dp <= GATE_A_PAPER_TOL and df <= GATE_A_FROZEN_TOL) else "FAIL"
            rows.append({
                "N": N, "mask": mask, "rerun": got, "published": published,
                "frozen_json": frozen, "abs_delta_published": dp,
                "abs_delta_frozen_json": df,
                "tolerance_published": GATE_A_PAPER_TOL,
                "tolerance_frozen": GATE_A_FROZEN_TOL,
                "verdict": verdict,
            })
    out["A"] = rows
    return rows


def gate_b(out, rerun_dir=None):
    """Compare KT6's frozen raw records with a rerun of KT6's own runner."""
    rerun_by_N = {}
    if rerun_dir:
        mp = os.path.join(rerun_dir, "gateB_manifest.json")
        if os.path.exists(mp):
            for e in json.load(open(mp))["per_N"]:
                flat = {}
                for src, variants in e["C"].items():
                    for lab, v in variants.items():
                        flat[lab] = v
                rerun_by_N[e["N"]] = flat
    rows = []
    for p in sorted(glob.glob(os.path.join(KT6_RAW_DIR, "kt6_N*_raw.json"))):
        frozen = json.load(open(p))["results"][0]
        N = frozen["N"]
        entry = {"N": N, "frozen": {}, "rerun": rerun_by_N.get(N, {}), "deltas": {},
                 "verdict": {}}
        for src, body in frozen["sources"].items():
            for lab, v in body["variants"].items():
                entry["frozen"][lab] = v["C_mean"]
        for lab, fv in entry["frozen"].items():
            rv = entry["rerun"].get(lab)
            entry["deltas"][lab] = None if rv is None else abs(rv - fv)
            entry["verdict"][lab] = (
                "pending" if rv is None
                else ("PASS" if abs(rv - fv) <= GATE_B_TOL else "FAIL"))
        rows.append(entry)
    out["B"] = rows
    return rows


def sector_table(recs, out):
    rows = []
    for (mode, smode, N) in sorted(recs):
        if N != 41 or smode != "normalized":
            continue
        for mask in ("cubic", "sphere"):
            s = cell(recs, mode, smode, N, mask)["C_sector_O2"]
            rows.append({
                "mode": mode, "mask": mask,
                "C_axis": s["axis_max_gt_0.90"]["C_mean"],
                "C_mid": s["mid"]["C_mean"],
                "C_diagonal": s["diagonal_max_lt_0.65"]["C_mean"],
                "n_axis": s["axis_max_gt_0.90"]["n_nodes"],
                "n_diag": s["diagonal_max_lt_0.65"]["n_nodes"],
                "sector_spread_rel": s["sector_spread_rel"],
            })
    out["sectors"] = rows
    return rows


def decomposition(recs, out):
    """Measure each convention factor at h=1 (N=21) on the common window."""
    h1 = 21
    f = {}
    base = cval(recs, "face", "normalized", h1, "cubic", "O2_centered")
    f["C_face_norm_O2"] = base
    f["C_edge_norm_O2"] = cval(recs, "edge", "normalized", h1, "cubic", "O2_centered")
    f["C_edge_legacy_O1"] = cval(recs, "edge", "legacy_continuum", h1, "cubic", "O1_legacy")
    f["C_edge_legacy_O2"] = cval(recs, "edge", "legacy_continuum", h1, "cubic", "O2_centered")
    f["C_face_legacy_O1"] = cval(recs, "face", "legacy_continuum", h1, "cubic", "O1_legacy")
    f["C_face_legacy_O2"] = cval(recs, "face", "legacy_continuum", h1, "cubic", "O2_centered")
    f["C_edge_norm_O1"] = cval(recs, "edge", "normalized", h1, "cubic", "O1_legacy")
    f["C_face_norm_O1"] = cval(recs, "face", "normalized", h1, "cubic", "O1_legacy")
    if f["C_edge_norm_O2"] and f["C_edge_legacy_O2"]:
        f["factor_source"] = f["C_edge_legacy_O2"] / f["C_edge_norm_O2"]
    if f["C_edge_norm_O2"] and f["C_face_norm_O2"]:
        f["factor_operator"] = f["C_edge_norm_O2"] / f["C_face_norm_O2"]
    if f["C_edge_legacy_O1"] and f["C_edge_legacy_O2"]:
        f["factor_observable"] = f["C_edge_legacy_O1"] / f["C_edge_legacy_O2"]
    out["decomposition"] = f
    return f


def main():
    raw_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "raw", "matrix")
    gate_a_path = sys.argv[2] if len(sys.argv) > 2 else None
    gate_b_dir = sys.argv[3] if len(sys.argv) > 3 else None
    recs = load_matrix(raw_dir)
    out = {"raw_dir": raw_dir, "records": sorted(f"{k[0]}/{k[1]}/N{k[2]}" for k in recs)}
    gate_t1(recs, out)
    gate_t2(recs, out)
    gate_t3(recs, out)
    gate_a(out)
    if gate_a_path and os.path.exists(gate_a_path):
        gate_a_fill(json.load(open(gate_a_path)), out)
    gate_b(out, gate_b_dir)
    sector_table(recs, out)
    decomposition(recs, out)
    out["T4"] = {
        "verdict": "UNRESOLVED",
        "reason": (
            "no executable Lambda-locked chain on either side: the DOI package "
            "defines lambda_screening.bulk_entropic_term but calls it nowhere, "
            "the legacy KT2 runner solves only the AQUAL closure, and KT6 is "
            "explicitly generic standard AQUAL. Source -> operator -> entropic "
            "response -> Lambda-lock -> observable -> C is broken at the "
            "Lambda-lock stage in both rows."
        ),
    }
    path = os.path.join(raw_dir, "analysis.json")
    with open(path, "w") as fh:
        json.dump(out, fh, indent=2)
    print("wrote", path, flush=True)
    return out


if __name__ == "__main__":
    main()
