#!/usr/bin/env python3
"""Punkt 4 -- is there a documented dynamical law that admits a time series?

PREREG_fase11.md §4 fixes the protocol: search the pinned corpus, report what is
there, invent nothing.  This script performs the search mechanically so the
result is reproducible, and records the hits with file:line.

The reading of the hits is in the report; this file only guarantees that the
search was the one described and that the list is complete for the patterns
listed.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

PATTERNS = [
    r"d/dt",
    r"\\partial_t",
    r"d\\Phi/dt",
    r"\bPhi_?dot\b",
    r"\bphi_?dot\b|\bphi_?ddot\b",
    r"time[- ]dependent",
    r"wave equation",
    r"relaxation",
    r"\bretard",
    r"time[_ ]series|timeseries",
    r"trajectory",
]

PATHS = ["pipelines", "src", "theory", "efc_inference", "docs/notes",
         "reports/mcp05-discrete-gravity-robustness"]
EXTS = ["*.py", "*.md", "*.tex", "*.json", "*.txt"]


def run(pattern, paths, max_hits=40):
    cmd = ["grep", "-rInE", pattern] + [f"--include={e}" for e in EXTS] + paths
    p = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    lines = [ln for ln in p.stdout.splitlines() if ln.strip()]
    return {
        "pattern": pattern,
        "n_hits": len(lines),
        "hits": lines[:max_hits],
        "truncated": max(0, len(lines) - max_hits),
    }


def main():
    res = {"prereg_sha256": "5432d82d603bc42b38a17f44e7718b052fa83a7b8c3fae9bd1859e26b4f2265f",
           "repo_head": subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"],
                                       capture_output=True, text=True).stdout.strip(),
           "paths": PATHS, "searches": []}
    for pat in PATTERNS:
        res["searches"].append(run(pat, PATHS))

    # the one documented candidate, located explicitly
    cand = os.path.join(REPO, "efc_inference/engine/efc_background.py")
    txt = open(txt_ := cand, encoding="utf-8").read() if os.path.exists(cand) else ""
    eq13 = [ln.strip() for ln in txt.splitlines()
            if "phi_ddot" in ln or "phi_dot" in ln]
    res["documented_candidates"] = {
        "efc_background": {
            "path": os.path.relpath(cand, REPO) if txt else None,
            "sha256": __import__("hashlib").sha256(txt.encode()).hexdigest() if txt else None,
            "lines_mentioning_phi_dot": eq13[:12],
            "homogeneous": True,
            "what_it_is": ("eq. (13) of DOI 10.6084/m9.figshare.31876324, "
                           "phi_ddot + 3 H phi_dot = Gamma(rho): a background "
                           "Klein-Gordon equation with one degree of freedom, "
                           "integrated in z"),
        }
    }

    # does anything integrate the lattice potential in time?
    lattice_time = subprocess.run(
        ["grep", "-rInE", r"solve_field|damped Picard|Picard",
         os.path.join(REPO, "pipelines/efc/native_v2_graph")],
        capture_output=True, text=True).stdout.splitlines()
    res["lattice_evolution_hits"] = lattice_time[:20]
    res["verdict"] = {
        "grid_flux_time_series": "BLOKKERT",
        "why": ("the only documented dynamical law in the inspected corpus is the "
                "homogeneous background eq. (13); with phi homogeneous grad(phi)=0 "
                "and the edge flux j = mu grad(Phi) is identically zero, so it "
                "cannot generate a flux time series on the lattice. The mapping "
                "between the action's phi and the native_v2_graph solver's Phi is "
                "not shown (UNMAPPED)."),
        "not_claimed": ("this is a measurement of absence in the inspected files, "
                        "not a claim that no such law exists anywhere"),
    }
    with open(os.path.join(OUT, "p4.json"), "w") as fh:
        json.dump(res, fh, indent=2)
    print(json.dumps({s["pattern"]: s["n_hits"] for s in res["searches"]}, indent=2))
    print(json.dumps(res["verdict"], indent=2))


if __name__ == "__main__":
    main()
