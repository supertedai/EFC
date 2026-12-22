#!/usr/bin/env python3
"""Kill-Test v6 re-run in the pool: the known answer for K1 (ADR-142 D6 pt 2).

    python3 reports/sparc-rar/pool_killtest.py

"Kill-Test v6 (k = 0.415 +- 0.029, 171/175, 60.2 %)" is quoted as one result
but comes from two analyses (Hetzner card t_927a118c, 2026-12-11): 171/175 and
60.2 % are from Kill-Test v6 Universality, which fits a 3-parameter curve
v_flat*sqrt(1-exp(-(r/r_t)^s)) per galaxy against a halo-only NFW and has no
k; k is from EFC Phase 3 (pool_rar.py). This job re-runs the first one, so
the loop can be measured against a known answer on real data before the open
round. It uses the published functions, imported from the in-repo script
(the byte-identical copy under scripts/, because the pool refuses paths with
spaces), and a driver loop that mirrors run_universality_analysis line for
line. Its regime is set by classify_regime(dAIC, chi2_red), i.e. by the fit.

Prints one ``RESULTAT_JSON {...}`` line.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import time

import numpy as np
import scipy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
_SPARC = os.path.join(
    REPO, "docs", "papers", "efc",
    "Comprehensive-analysis-of-175-SPARC-galaxies-demonstrating-regime-dependent-validity-in-rotation-curve-modeling")
RC_PATH = os.path.join(_SPARC, "sparc-n175-extended", "sparc_rotation_curves.dat")
KT_SCRIPT = os.path.join(_SPARC, "scripts", "sparc175_killtest_universality.py")


def sha256(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def last_kt():
    spec = importlib.util.spec_from_file_location("kt_v6", KT_SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def kjoer(kt) -> dict:
    gal = kt.load_sparc_data(RC_PATH)
    per, feilet = {}, []
    verd = {"EFC_decisive": 0, "EFC": 0, "tied": 0, "LCDM": 0, "LCDM_decisive": 0}
    reg = {"FLOW": 0, "TRANSITION": 0, "LATENT": 0}
    ce, cn = [], []
    for navn in sorted(gal):
        g = gal[navn]
        r, v, e = g["r"], g["v_obs"], g["v_err"]
        if len(r) < 5:
            feilet.append(navn)
            continue
        m = np.isfinite(r) & np.isfinite(v) & np.isfinite(e)
        r, v, e = r[m], np.abs(v[m]), e[m]
        if len(r) < 5:
            feilet.append(navn)
            continue
        fe, fn = kt.fit_efc(r, v, e), kt.fit_nfw(r, v, e)
        if not (fe.get("converged") and fn.get("converged")):
            feilet.append(navn)
            continue
        d = fn["aic"] - fe["aic"]
        verd[kt.assign_verdict(d)] += 1
        reg[kt.classify_regime(d, fe["chi2_red"])] += 1
        ce.append(fe["chi2_red"])
        cn.append(fn["chi2_red"])
        per[navn] = round(d, 3)
    n = len(per)
    return {
        "n_galakser": len(gal), "n_tilpasset": n, "n_feilet": len(feilet), "feilet": feilet,
        "dommer": verd, "regimefordeling": reg,
        "efc_seier_prosent": round(100.0 * (verd["EFC_decisive"] + verd["EFC"]) / max(n, 1), 1),
        "lcdm_seier_prosent": round(100.0 * (verd["LCDM_decisive"] + verd["LCDM"]) / max(n, 1), 1),
        "uavgjort_prosent": round(100.0 * verd["tied"] / max(n, 1), 1),
        "median_delta_aic": round(float(np.median(list(per.values()))), 3),
        "median_chi2_red_efc": round(float(np.median(ce)), 4),
        "median_chi2_red_nfw": round(float(np.median(cn)), 4),
        "delta_aic_per_galakse": per,
    }


def main() -> dict:
    t0 = time.time()
    row = {"job": "sparc_killtest",
           "script_sha256": sha256(os.path.abspath(__file__)),
           "data_sha256": {"kurver": sha256(RC_PATH), "killtest_skript": sha256(KT_SCRIPT)},
           "versjoner": {"numpy": np.__version__, "scipy": scipy.__version__},
           "resultat": kjoer(last_kt())}
    row["seconds"] = round(time.time() - t0, 1)
    print("RESULTAT_JSON " + json.dumps(row, allow_nan=False), flush=True)
    return row


if __name__ == "__main__":
    main()
