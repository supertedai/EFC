#!/usr/bin/env python3
"""Build MANIFEST.json + SHA256SUMS for the TDL phase 1.1 deliverable set.

Everything under ``reports/mcp01-tdl`` is listed except ``fase11/out/cases``:
those are the per-realisation field caches (9 MB) and are reproducible by
running ``fase11/p2_flux.py``; what is kept instead is each field's sha256,
which is already recorded inside ``out/p2.json`` and ``out/p3.json``.

Run from anywhere: ``python3 make_manifest.py``.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
FASE11 = os.path.join(HERE, "fase11")
EXCLUDE_DIRS = {os.path.join(FASE11, "out", "cases"), os.path.join(FASE11, "__pycache__")}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git(args):
    return subprocess.run(["git", "-C", REPO] + args, capture_output=True,
                          text=True).stdout.strip()


def collect():
    files = []
    for root, dirs, names in os.walk(HERE):
        dirs[:] = [d for d in dirs if os.path.join(root, d) not in EXCLUDE_DIRS]
        for n in sorted(names):
            if n in ("MANIFEST.json", "SHA256SUMS") or n.endswith(".pyc"):
                continue
            p = os.path.join(root, n)
            files.append({
                "path": os.path.relpath(p, HERE),
                "bytes": os.path.getsize(p),
                "sha256": sha256(p),
            })
    files.append({
        "path": "regnepool/manifest.json",
        "bytes": os.path.getsize(os.path.join(REPO, "regnepool/manifest.json")),
        "sha256": sha256(os.path.join(REPO, "regnepool/manifest.json")),
        "note": "pool job registration; the change is NOT merged",
    })
    return sorted(files, key=lambda r: r["path"])


def verdicts():
    out = os.path.join(FASE11, "out")
    res = {}
    p1 = json.load(open(os.path.join(out, "p1.json")))
    res["p1"] = {k: v.get("verdict") for k, v in p1["tests"].items()}
    p2 = json.load(open(os.path.join(out, "p2.json")))
    res["p2"] = {k: v["verdict"] for k, v in p2["tests"].items()}
    p3 = json.load(open(os.path.join(out, "p3.json")))
    res["p3"] = {
        "P3a_centred_edge": p3["tests"]["P3a_symmetric_goes_to_zero"]["edge"]["verdict"],
        "P3a_centred_face": p3["tests"]["P3a_symmetric_goes_to_zero"]["face"]["verdict"],
        "P3b_dipole_edge": p3["tests"]["P3b_asymmetric_stable"]["edge"]["verdict"],
        "P3b_dipole_face": p3["tests"]["P3b_asymmetric_stable"]["face"]["verdict"],
        "P3c_face_gt_edge": p3["tests"]["P3c_face_gt_edge"]["verdict"],
    }
    p3b = json.load(open(os.path.join(out, "p3b.json")))
    res["p3b_post_hoc"] = {k: v for k, v in p3b["fits"].items()}
    p4 = json.load(open(os.path.join(out, "p4.json")))
    res["p4"] = p4["verdict"]["grid_flux_time_series"]
    p5 = json.load(open(os.path.join(out, "p5.json")))
    res["p5"] = {k: v.get("verdict", v) for k, v in p5["tests"].items()}
    res["p5"]["per_K_test_improvement"] = [
        {"K": a["K"], "delta_learned_minus_random": a["delta_learned_minus_random_test"],
         "improvement_C_K": a["test"]["improvement_C_K"]} for a in p5["per_K"]]
    return res


def main():
    man = {
        "card": "t_3f251f83",
        "title": "MCP-01/02 - TDL fase 1.1: rett persistent homologi mot gudhi og generer kantfluks",
        "generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "prereg": {
            "path": "fase11/PREREG_fase11.md",
            "sha256": sha256(os.path.join(FASE11, "PREREG_fase11.md")),
            "written": ("2026-12-08T22:10:58Z (self-reported timestamp of the write; there is no "
                        "external timestamping. The hash is committed together with the results, "
                        "so the ordering 'hashed before the first measurement' is documented, "
                        "not attested)"),
        },
        "environment": {
            "python": platform.python_version(),
            "executable": sys.executable,
            "numpy": __import__("numpy").__version__,
            "scipy": __import__("scipy").__version__,
            "gudhi": None,
            "pool_used": False,
            "pool_note": ("ADR-132: a new job must stand on main for six hours after a "
                          "human merge. The two jobs are written and registered in "
                          "regnepool/manifest.json but NOT merged and NOT run."),
        },
        "source_pins": {
            "efc_repo_head_at_start": "e45c777cfc759842d39b662684e174b29e925ff9",
            "efc_git_status_at_start": "clean (verified with git status before the first file was written)",
            "phase1_prereg_sha256": "bab1af4a41f823634d45953355ce0dbc0292a546d1597a2867ee2585122eb525",
            "phase1_f1c_sha256": "7e7f5de164705672a8f72216aa86ce9eb3ad6d88b25cf5d642fe281515d463cb",
            "lib_chain_sha256": "f517de54715c8c98bb5532d068c5f25d9d972d510e9769416505578e5a941390",
            "solver": "pipelines/efc/native_v2_graph/reconciliation/harness/controlled_matrix.py",
            "constitutive_law": "pipelines/efc/native_v2_graph/kernel/aqual.py:15-25 (mu = x/sqrt(1+x^2))",
        },
        "verdicts": verdicts(),
        "falsified_predictions": [
            "H1.2 white-noise persistence < 0.10 < 0.25 < smooth (measured 0.4748 vs 0.3961)",
            "P2c max|div j|/max|j| > 0.5 in every realisation (eight: 0.385-0.390)",
            "P3a face monotone decreasing with N (1.236e-3 -> 1.513e-3 -> 1.445e-3)",
            "P3c face > edge, as a universal (fails for eight at a0=0.5)",
        ],
        "status_codes": {
            "persistence_implementation": ("Betti curves (alive H1 count per filtration level) match an "
                                           "independent Euler-characteristic + union-find algorithm "
                                           "(9683 levels, 0 mismatches); the birth-death pairing that "
                                           "longest_H1/C3 depends on is NOT independently verified, and "
                                           "H1.3 ran on the same implementation; gudhi NOT RUN"),
            "coexact_residual": "DERIVED from the pinned solver",
            "flux": "DERIVED, static; not measured, no time dependence",
            "time_series": "BLOCKED (no documented spatial evolution law in the inspected corpus)",
            "gudhi_comparison": "NOT RUN",
            "overall": "forelopig - no independent party has run the code, no peer review",
        },
        "deliverables": collect(),
        "not_committed": {
            "fase11/out/cases/*.npz": ("per-realisation phi/j/w caches, 9 MB total; "
                                       "reproducible by running fase11/p2_flux.py, and "
                                       "each field's sha256 is recorded in out/p2.json"),
        },
    }
    with open(os.path.join(HERE, "MANIFEST.json"), "w") as fh:
        json.dump(man, fh, indent=2)
    with open(os.path.join(HERE, "SHA256SUMS"), "w") as fh:
        for r in man["deliverables"]:
            if r["path"].startswith("regnepool/"):
                # The pool manifest lives at the repo root, outside this
                # directory.  Write it as a path relative to this directory so
                # that `sha256sum -c SHA256SUMS` works in one command here.
                fh.write(f"{r['sha256']}  "
                         f"{os.path.relpath(os.path.join(REPO, r['path']), HERE)}\n")
            else:
                fh.write(f"{r['sha256']}  {r['path']}\n")
    print(json.dumps({"n_deliverables": len(man["deliverables"]),
                      "verdicts": man["verdicts"]}, indent=1)[:2000])


if __name__ == "__main__":
    main()
