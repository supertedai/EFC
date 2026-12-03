#!/usr/bin/env python3
"""Render the markdown tables used by REPORT.md from analysis.json/posthoc.json."""
import json
import os
import sys


def f(x, nd=4):
    if x is None:
        return "—"
    if isinstance(x, float):
        return f"{x:.{nd}f}"
    return str(x)


def main(raw_dir, posthoc_path=None):
    a = json.load(open(os.path.join(raw_dir, "analysis.json")))
    ph = json.load(open(posthoc_path)) if posthoc_path and os.path.exists(posthoc_path) else []

    print("### Gate A — KT2 reproduction (frozen run vs paper vs rerun)\n")
    print("| N | mask | rerun | paper | Δ vs paper | Δ vs frozen JSON | verdict |")
    print("|---|---|---|---|---|---|---|")
    for r in a.get("A", []):
        print(f"| {r['N']} | {r['mask']} | {f(r['rerun'],6)} | {r['published']} | "
              f"{f(r['abs_delta_published'],6)} | {f(r['abs_delta_frozen_json'],2)} | {r['verdict']} |")

    print("\n### Gate B — KT6 reproduction\n")
    print("| N | variant | frozen | rerun | Δ | verdict |")
    print("|---|---|---|---|---|---|")
    for e in a.get("B", []):
        for lab, fv in e["frozen"].items():
            rv = e["rerun"].get(lab)
            print(f"| {e['N']} | {lab} | {f(fv,6)} | {f(rv,6)} | "
                  f"{f(e['deltas'].get(lab),2)} | {e['verdict'][lab]} |")

    print("\n### T1 — numerical convergence (fixed operator/mask/observable)\n")
    print("| operator | source | mask | obs | C(21) | C(31) | C(41) | rel Δ(41,31) | Δ(41,31) | Δ(31,21) | verdict |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in a.get("T1", []):
        print(f"| {r['mode']} | {r['source']} | {r['mask']} | {r['observable']} | "
              f"{f(r['C21'])} | {f(r['C31'])} | {f(r['C41'])} | {f(r['rel_41_31'])} | "
              f"{f(r['d_41_31'])} | {f(r['d_31_21'])} | {r['verdict']} |")

    print("\n### T2 — operator robustness (N=41)\n")
    print("| source | mask | obs | C_edge | C_face | face<edge | rel gap | band | verdict |")
    print("|---|---|---|---|---|---|---|---|---|")
    for r in a.get("T2", []):
        print(f"| {r['source']} | {r['mask']} | {r['observable']} | {f(r['C_edge'])} | "
              f"{f(r['C_face'])} | {r['ordering_face_lt_edge']} | {f(r['rel_gap'])} | "
              f"{r['band']} | {r['verdict']} |")

    print("\n### T3 — geometry robustness (N=41)\n")
    print("| operator | source | obs | C_cubic | C_sphere | rel diff | verdict |")
    print("|---|---|---|---|---|---|---|")
    for r in a.get("T3", []):
        print(f"| {r['mode']} | {r['source']} | {r['observable']} | {f(r['C_cubic'])} | "
              f"{f(r['C_sphere'])} | {f(r['rel_diff'],6)} | {r['verdict']} |")

    print("\n### Decomposition at h=1 (N=21, cubic mask, common window)\n")
    d = a.get("decomposition", {})
    for k in ("C_face_norm_O2", "C_edge_norm_O2", "C_edge_legacy_O2",
              "C_edge_legacy_O1", "C_face_legacy_O1", "C_face_legacy_O2",
              "C_edge_norm_O1", "C_face_norm_O1"):
        print(f"* `{k}` = {f(d.get(k))}")
    for k in ("factor_source", "factor_operator", "factor_observable"):
        print(f"* **{k}** = {f(d.get(k))}")

    if ph:
        print("\n### Flux closure F(r)/(4πGM) (post-hoc, corrected sign)\n")
        names = [e["file"] for e in ph]
        print("| shell | " + " | ".join(names) + " |")
        print("|---" * (len(names) + 1) + "|")
        for s in ph[0]["flux"]:
            row = [f(e["flux"][s]["flux_ratio_F_over_4piGM"], 4) for e in ph]
            print(f"| {s} | " + " | ".join(row) + " |")

        print("\n### Spherical vs cubic-shell binning of the same field (O2)\n")
        print("| file | bin | C spherical | n | C cubic | n | rel diff |")
        print("|---|---|---|---|---|---|---|")
        for e in ph:
            for sp, cu in zip(e["bins_spherical_O2"], e["bins_cubic_O2"]):
                rel = ("—" if (sp["C"] is None or cu["C"] is None)
                       else f((cu["C"] - sp["C"]) / sp["C"], 4))
                print(f"| {e['file']} | {sp['bin']} | {f(sp['C'])} | {sp['n']} | "
                      f"{f(cu['C'])} | {cu['n']} | {rel} |")

        print("\n### Angular anisotropy at fixed radial bin (O2)\n")
        print("| file | bin | C axis | n | C diagonal | n | rel diff |")
        print("|---|---|---|---|---|---|---|")
        for e in ph:
            for rb, cc in e["anisotropy"]["O2_centered"].items():
                print(f"| {e['file']} | {rb} | {f(cc['axis'])} | {cc['n_axis']} | "
                      f"{f(cc['diagonal'])} | {cc['n_diagonal']} | "
                      f"{f(cc['rel_difference'])} |")

        print("\n### Sphere-cut sensitivity on the same field (window C, O2)\n")
        print("| file | " + " | ".join(ph[0]["sphere_cut_sensitivity"]) + " |")
        print("|---" * (len(ph[0]["sphere_cut_sensitivity"]) + 1) + "|")
        for e in ph:
            print(f"| {e['file']} | " + " | ".join(
                f(v["C_O2"]) for v in e["sphere_cut_sensitivity"].values()) + " |")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
