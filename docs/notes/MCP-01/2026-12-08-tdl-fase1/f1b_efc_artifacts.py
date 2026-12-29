#!/usr/bin/env python3
"""F1b -- what the EFC grid artifacts actually contain, and the derived-flux arm.

Two separate things, kept separate in the output:

1. INVENTORY: for every pinned artifact, what is stored (per-node field or only
   radial aggregates), units, operator, boundary, grid, and whether a
   direction-dependent edge flux exists at all.
2. DERIVED ARM: regenerate the pinned potential (verified by ``field_sha256``),
   form the *derived* flux ``j = w * dPhi`` and measure its Hodge content under
   two inner products.  This is a derived quantity, not a measured flux.
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import subprocess
import sys
import time

import numpy as np
import scipy.sparse as sp

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FIELDS = os.path.join(OUT, "fields")
REPO = "/opt/agent-work/EFC"
PIPE = os.path.join(REPO, "pipelines/efc/native_v2_graph")
HARNESS = os.path.join(PIPE, "reconciliation/harness")
os.makedirs(FIELDS, exist_ok=True)

sys.path.insert(0, HARNESS)
sys.path.insert(0, PIPE)

import lib_chain as L  # noqa: E402


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git(args):
    return subprocess.run(["git", "-C", REPO] + args, capture_output=True,
                          text=True, check=True).stdout.strip()


# --------------------------------------------------------------------------
#  1. inventory
# --------------------------------------------------------------------------
def inventory():
    head = git(["rev-parse", "HEAD"])
    status = git(["status", "--porcelain", "-uall"])
    files = []
    patterns = [
        "pipelines/efc/native_v2_graph/reconciliation/raw/matrix/matrix_*.json",
        "pipelines/efc/native_v2_graph/reconciliation/raw/matrix/manifest*.json",
        "pipelines/efc/native_v2_graph/reconciliation/raw/matrix/SHA256SUMS",
        "pipelines/efc/native_v2_graph/reconciliation/raw/gateA_kt2_repro/*.json",
        "pipelines/efc/native_v2_graph/reconciliation/raw/gateB_kt6/*.json",
        "pipelines/efc/native_v2_graph/outputs/runs/kt6_fixed_box_20261116/*.json",
        "pipelines/efc/native_v2_graph/outputs/runs/kt6_acceptance_probes_20261116/*.json",
        "pipelines/efc/native_v2_graph/reconciliation/*.md",
    ]
    seen = set()
    for pat in patterns:
        for path in sorted(glob.glob(os.path.join(REPO, pat))):
            if path in seen:
                continue
            seen.add(path)
            rel = os.path.relpath(path, REPO)
            st = os.stat(path)
            entry = {"path": rel, "bytes": st.st_size, "sha256": sha256(path)}
            if path.endswith(".json"):
                try:
                    with open(path) as fh:
                        d = json.load(fh)
                    keys = list(d.keys()) if isinstance(d, dict) else []
                    entry["top_keys"] = keys[:20]
                    # does it carry a per-node field?
                    entry["carries_per_node_field"] = any(
                        isinstance(d.get(k), list) and len(d.get(k, [])) > 100
                        and isinstance(d.get(k, [None])[0], (int, float))
                        and k in ("phi", "potential", "field")
                        for k in keys)
                    if "field_sha256" in d:
                        entry["field_sha256"] = d["field_sha256"]
                    if "N" in d:
                        entry["N"] = d["N"]
                    if "h" in d:
                        entry["h"] = d["h"]
                    if "mode" in d:
                        entry["mode"] = d["mode"]
                    if "params" in d:
                        entry["params"] = d["params"]
                except Exception as exc:               # pragma: no cover
                    entry["parse_error"] = str(exc)
            files.append(entry)

    # explicit searches for committed per-node fields / time series
    npz = subprocess.run(["bash", "-lc",
                          f"find {PIPE} -name '*.npz' -o -name '*.npy' | head -20"],
                         capture_output=True, text=True).stdout.split()
    gitignore = ""
    gi = os.path.join(REPO, ".gitignore")
    if os.path.exists(gi):
        with open(gi) as fh:
            gitignore = fh.read()

    # a matrix record: which fields are aggregated?
    sample = json.load(open(os.path.join(
        REPO, "pipelines/efc/native_v2_graph/reconciliation/raw/matrix/matrix_edge_N21.json")))
    obs = sample["observables"]
    mask0 = next(iter(obs["masks"].values()))

    inv = {
        "repo_head": head,
        "git_status_clean": status == "",
        "n_files": len(files),
        "files": files,
        "npz_or_npy_committed": npz,
        "gitignore_mentions_npz": [ln for ln in gitignore.splitlines()
                                   if "npz" in ln or "npy" in ln],
        "matrix_record_structure": {
            "top_keys": list(sample.keys()),
            "observable_keys": list(obs.keys()),
            "mask_entry_keys": list(mask0.keys()),
            "has_per_node_phi": "phi" in sample,
            "field_sha256_present": "field_sha256" in sample,
            "what_is_stored": ("radial-bin aggregates (C, slopes, flux per shell) "
                               "plus scalar metadata; the per-node potential is "
                               "NOT committed, only its sha256"),
        },
        "grid_and_units": {
            "N": sample["N"], "h": sample["h"], "box_side": sample["box_side"],
            "n_nodes": sample["n_nodes"], "n_edges": sample["n_edges"],
            "units": ("dimensionless code units throughout; no SI mapping is "
                      "asserted by the artifact or its report"),
            "boundary": ("Dirichlet shell Phi=0 on r > r_max - 1.5h; outer cube "
                         "faces truncated, not pinned"),
            "operator": ("edge mode: w_ij = mu(|Phi_i-Phi_j|/(a0 h)); "
                         "face mode: w_ij = mu(|0.5*(grad_i+grad_j)|/a0) -- a "
                         "PER-EDGE weight from node-centred gradients, not a "
                         "topological 2-cell quantity"),
            "params": sample["params"],
        },
        "direction_dependent_edge_flux_present": False,
        "time_series_present": False,
        "independent_realisations_present": False,
    }
    return inv


# --------------------------------------------------------------------------
#  2. regenerate the pinned fields
# --------------------------------------------------------------------------
EXPECTED = {}


def expected_hashes():
    man = json.load(open(os.path.join(
        REPO, "pipelines/efc/native_v2_graph/reconciliation/raw/matrix/manifest.json")))
    out = {}
    for r in man["runs"]:
        if r.get("source_mode", "normalized") == "normalized":
            out[(r["N"], r["mode"])] = r["field_sha256"]
    return out


def regenerate(plan=((21, "edge"), (21, "face"), (31, "edge"), (31, "face"))):
    os.environ.setdefault("PYTHONHASHSEED", "0")
    import controlled_matrix as CM
    exp = expected_hashes()
    rows = []
    for N, mode in plan:
        npz = os.path.join(FIELDS, f"field_{mode}_N{N}.npz")
        t0 = time.time()
        if os.path.exists(npz):
            d = np.load(npz)
            got = hashlib.sha256(np.ascontiguousarray(d["phi"]).tobytes()).hexdigest()
            secs = None
        else:
            rec = CM.run(N, mode, out_dir=FIELDS, dump_field=True)
            got = rec["field_sha256"]
            secs = time.time() - t0
        rows.append({
            "N": N, "mode": mode, "field_sha256": got,
            "expected": exp.get((N, mode)),
            "match": got == exp.get((N, mode)),
            "seconds": secs,
        })
        print(f"regen N={N} {mode}: match={rows[-1]['match']} s={secs}", flush=True)
    return rows


# --------------------------------------------------------------------------
#  3. derived-flux arm
# --------------------------------------------------------------------------
def canon_edges(edge_i, edge_j):
    lo = np.minimum(edge_i, edge_j)
    hi = np.maximum(edge_i, edge_j)
    sign = np.where(edge_i < edge_j, +1.0, -1.0)
    order = np.lexsort((hi, lo))
    return lo[order], hi[order], sign[order], order


def build_b1(nv, tail, head):
    m = len(tail)
    rows = np.concatenate([head, tail])
    cols = np.concatenate([np.arange(m), np.arange(m)])
    vals = np.concatenate([np.ones(m), -np.ones(m)])
    return sp.csr_matrix((vals, (rows, cols)), shape=(nv, m))


def derived_arm(N, mode):
    d = np.load(os.path.join(FIELDS, f"field_{mode}_N{N}.npz"))
    phi = np.asarray(d["phi"], float)
    w = np.asarray(d["w"], float)
    ei, ej = d["edge_i"], d["edge_j"]
    nv = phi.size
    tail, head, sign, order = canon_edges(ei, ej)
    # flux along the solver's own edge direction, then mapped to canonical
    j_solver = w * (phi[ej] - phi[ei])
    j = sign * j_solver[order]
    wc = w[order]
    B1 = build_b1(nv, tail, head)

    dphi = np.asarray(B1.T @ phi).ravel()          # canonical gradient cochain
    fit_i = L.grad_fit_sparse(B1, j, w=None)
    fit_w = L.grad_fit_sparse(B1, j, w=1.0 / wc)
    fit_d = L.grad_fit_sparse(B1, dphi, w=None)

    div_j = np.asarray(B1 @ j).ravel()
    div_g_i = np.asarray(B1 @ fit_i["g"]).ravel()
    coex_i = j - fit_i["g"]
    div_coex_i = np.asarray(B1 @ coex_i).ravel()

    return {
        "N": N, "mode": mode, "n_nodes": int(nv), "n_edges": int(len(tail)),
        "flux_definition": "j_e = w_e * (Phi_head - Phi_tail), canonical orientation",
        "flux_equals_w_times_dphi_maxabs": float(np.max(np.abs(j - wc * dphi))),
        "euclidean": {
            "grad_fraction": fit_i["grad_fraction"],
            "coexact_fraction": 1.0 - fit_i["grad_fraction"],
            "rel_residual": fit_i["rel_residual"],
        },
        "metric_diag_1_over_w": {
            "grad_fraction": fit_w["grad_fraction"],
            "coexact_fraction": 1.0 - fit_w["grad_fraction"],
            "rel_residual": fit_w["rel_residual"],
        },
        "pure_gradient_control": {
            "grad_fraction": fit_d["grad_fraction"],
            "rel_residual": fit_d["rel_residual"],
        },
        "divergence": {
            "max_abs_div_flux_over_max_abs_flux": float(
                np.max(np.abs(div_j)) / max(np.max(np.abs(j)), 1e-300)),
            "max_abs_div_coexact": float(np.max(np.abs(div_coex_i))),
            "max_abs_div_gradient_part": float(np.max(np.abs(div_g_i))),
            "note": "coexact part is divergence-free by construction; the source "
                    "sits entirely in the gradient part",
        },
        "w_range": [float(wc.min()), float(wc.max())],
    }


def main():
    t0 = time.time()
    inv = inventory()
    regen = regenerate()
    arms = [derived_arm(N, m) for N, m in ((21, "edge"), (21, "face"),
                                           (31, "edge"), (31, "face"))]
    res = {
        "inventory": inv,
        "regeneration": regen,
        "regen_all_match": bool(all(r["match"] for r in regen)),
        "derived_arm": arms,
        "seconds_total": time.time() - t0,
    }
    with open(os.path.join(OUT, "f1b.json"), "w") as fh:
        json.dump(res, fh, indent=2)
    print(json.dumps({k: (v if k in ("regen_all_match", "seconds_total") else "...")
                      for k, v in res.items()}, indent=1))
    for a in arms:
        print(a["N"], a["mode"], "euclid coexact", round(a["euclidean"]["coexact_fraction"], 6),
              "| metric coexact", round(a["metric_diag_1_over_w"]["coexact_fraction"], 6))


if __name__ == "__main__":
    main()
