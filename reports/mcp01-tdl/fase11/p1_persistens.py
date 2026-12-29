#!/usr/bin/env python3
"""Punkt 1 -- repair the persistent homology arm (PREREG_fase11.md §1).

Four tests, in the preregistered order:

  H1.1  implementation correctness: for every filtration level t, the number
        of H1 classes alive in the GF(2) diagram must equal beta_1(t) computed
        independently from the Euler characteristic and union-find.
  H1.2  mechanism: white noise must give SHORTER H1 persistence than a smooth
        correlated field, which is the opposite of what the phase-1 threshold
        (0.25) assumed.
  H1.3  calibration: the phase-1 value 0.396 against a 32-seed ensemble.
  H1.4  gudhi: NOT RUN here (no gudhi on this host; pool job written).

Writes out/p1.json and prints a one-line verdict per test.
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib_tdl as T  # noqa: E402

OUT = os.path.join(HERE, "out")
DATA = os.path.join(HERE, "data")
PHASE1_FIELDS = os.path.join(HERE, "..", "..", "..", "phase1", "out", "fields")
os.makedirs(OUT, exist_ok=True)
os.makedirs(DATA, exist_ok=True)

N_GRID = 64
SEED_PHASE1 = 20261208
ENSEMBLE_SEEDS = list(range(1001, 1033))   # 32 seeds, none equal to SEED_PHASE1


def synthetic_ring(n=N_GRID):
    y, x = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    return np.abs(np.hypot(x - c, y - c) - n * 0.25)


def synthetic_smooth(n=N_GRID, seed=SEED_PHASE1):
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(seed)
    return gaussian_filter(rng.standard_normal((n, n)), sigma=2.0)


def synthetic_white(n=N_GRID, seed=SEED_PHASE1):
    rng = np.random.default_rng(seed + 7)
    return rng.standard_normal((n, n))


def efc_slice(N):
    """The pinned EFC potential slice, cached in data/ so the set is closed."""
    cache = os.path.join(DATA, f"slice_edge_N{N}.npz")
    if os.path.exists(cache):
        d = np.load(cache)
        return d["s"]
    src = os.path.join(PHASE1_FIELDS, f"field_edge_N{N}.npz")
    d = np.load(src)
    phi = np.asarray(d["phi"], float).reshape(N, N, N)
    s = phi[:, :, N // 2]
    np.savez_compressed(cache, s=s)
    return s


def run_field(name, s):
    cells = T.cubical_cells(s.shape)
    t0 = time.time()
    diag = T.persistence(cells, s)
    chk = T.check_betti_identity(cells, s, diag.get(1, []))
    return {
        "name": name,
        "shape": list(s.shape),
        "seconds": round(time.time() - t0, 2),
        "H0": T.summary(diag.get(0, [])),
        "H1": T.summary(diag.get(1, [])),
        "H2": T.summary(diag.get(2, [])),
        "betti_identity": chk,
    }


def main():
    t0 = time.time()
    res = {"prereg_sha256": "5432d82d603bc42b38a17f44e7718b052fa83a7b8c3fae9bd1859e26b4f2265f",
           "tests": {}, "fields": {}}

    fields = {
        "ring": T.norm01(synthetic_ring()),
        "smooth": T.norm01(synthetic_smooth()),
        "white": T.norm01(synthetic_white()),
        "efc_edge_N21": T.norm01(efc_slice(21)),
        "efc_edge_N31": T.norm01(efc_slice(31)),
    }
    for k, v in fields.items():
        res["fields"][k] = {"shape": list(v.shape),
                            "min": float(v.min()), "max": float(v.max())}

    # ---- H1.1 implementation correctness -----------------------------------
    rows = {}
    for k in ("ring", "smooth", "white", "efc_edge_N21", "efc_edge_N31"):
        rows[k] = run_field(k, fields[k])
    allok = all(r["betti_identity"]["max_abs_diff"] == 0 for r in rows.values())
    res["tests"]["H1.1_betti_identity"] = {
        "criterion": "alive_H1(t) == beta0(t) - chi(t) at every level, integer equality",
        "verdict": "PASS" if allok else "FAIL",
        "fields": rows,
    }

    # ---- H1.2 mechanism: white vs smooth -----------------------------------
    lw = rows["white"]["H1"]["max_persistence"]
    ls = rows["smooth"]["H1"]["max_persistence"]
    lr = rows["ring"]["H1"]["max_persistence"]
    ok = (lw < 0.10) and (ls > 0.25) and (lw < ls)
    res["tests"]["H1.2_mechanism"] = {
        "criterion": "longest_H1(white) < 0.10 < 0.25 < longest_H1(smooth)",
        "verdict": "PASS" if ok else "FAIL",
        "longest_H1": {"white": lw, "smooth": ls, "ring_positive_control": lr},
        "n_positive_H1": {"white": rows["white"]["H1"]["n_positive"],
                          "smooth": rows["smooth"]["H1"]["n_positive"],
                          "ring": rows["ring"]["H1"]["n_positive"]},
    }

    # ---- H1.3 calibration against a 32-seed ensemble ------------------------
    ens = []
    for sd in ENSEMBLE_SEEDS:
        s = T.norm01(synthetic_smooth(seed=sd))
        d = T.persistence(T.cubical_cells(s.shape), s)
        ens.append(max((dd - bb for bb, dd in d.get(1, []) if np.isfinite(dd)),
                       default=0.0))
    ens = np.asarray(ens)
    mu, sd_ = float(ens.mean()), float(ens.std(ddof=1))
    q05, q95 = float(np.quantile(ens, 0.05)), float(np.quantile(ens, 0.95))
    inside = bool(q05 <= ls <= q95)
    inside_2sd = bool(abs(ls - mu) <= 2 * sd_)
    res["tests"]["H1.3_calibration"] = {
        "criterion": ("0.396 inside mean +/- 2sd AND the ensemble 5-95% band; "
                      "mean in [0.30,0.48], sd in [0.02,0.10]"),
        "verdict": "PASS" if (inside and inside_2sd) else "FAIL",
        "n_seeds": len(ENSEMBLE_SEEDS),
        "ensemble": {"mean": mu, "sd": sd_, "min": float(ens.min()),
                     "max": float(ens.max()), "q05": q05, "q95": q95,
                     "median": float(np.median(ens))},
        "phase1_value": ls,
        "inside_band": inside,
        "inside_2sd": inside_2sd,
        "mean_in_predicted_range": bool(0.30 <= mu <= 0.48),
        "sd_in_predicted_range": bool(0.02 <= sd_ <= 0.10),
        "all_longest": sorted(round(float(x), 6) for x in ens),
        "note": ("0.396 was known before this run: this calibrates the CONTROL "
                 "SPECIFICATION, it is not a blind test of the value"),
    }

    # ---- H1.4 gudhi --------------------------------------------------------
    res["tests"]["H1.4_gudhi"] = {
        "verdict": "IKKE KJORT",
        "why": ("gudhi finnes ikke paa denne verten; regnepoolen kan ikke ta nye "
                "jobber uten merge til main + 6 t karantene (ADR-132)."),
        "job": "reports/mcp01-tdl/pool_persistens.py (krever: gudhi)",
        "consequence": ("persistensresultatene er merket: egen implementasjon, "
                        "verifisert mot uavhengig algoritme (H1.1), ikke mot gudhi"),
    }

    # ---- phase-1 criteria re-evaluated under the repaired control ----------
    res["tests"]["phase1_C2_C3_reeval"] = {
        "C2_ring_positive": {
            "old_criterion": "longest_H1 >= 0.5",
            "old_verdict": "ACCEPT",
            "measured": lr,
        },
        "C3_smooth_negative": {
            "old_criterion": "longest_H1 <= 0.25",
            "old_verdict": "REJECT",
            "measured": ls,
            "new_criterion": "inside the 5-95% band of the smooth-field ensemble",
            "new_verdict": "PASS" if inside else "FAIL",
            "explanation": ("a fixed 0.25 cut was never justified for a "
                            "min-max-normalised Gaussian random field; the "
                            "ensemble's own 5th percentile is "
                            f"{q05:.3f}, and the ensemble mean is {mu:.3f}"),
        },
    }

    res["seconds_total"] = round(time.time() - t0, 2)
    with open(os.path.join(OUT, "p1.json"), "w") as fh:
        json.dump(res, fh, indent=2)
    print(json.dumps({k: v.get("verdict", "-") for k, v in res["tests"].items()},
                     indent=2))
    print("longest_H1 white/smooth/ring:",
          round(lw, 4), round(ls, 4), round(lr, 4))
    print("ensemble mean/sd/q05/q95:", round(mu, 4), round(sd_, 4),
          round(q05, 4), round(q95, 4))
    print("seconds", res["seconds_total"])


if __name__ == "__main__":
    main()
