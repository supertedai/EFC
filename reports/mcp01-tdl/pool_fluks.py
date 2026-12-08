#!/usr/bin/env python3
"""POOL JOB — the heavy half of punkt 2-3 (PREREG_fase11.md §3, §6).

The local run does the same measurement at N = 15, 21, 31.  This job does the
resolutions that do not fit on Hermes (N = 41 and up) and is the authoritative
N-sweep for the convergence question:

    is the coexact residual a discretisation artefact (-> 0) or a stable
    continuum quantity (-> const)?

Order with

    regnepool.py bestill tdl11_fluks --param nmax=41 --param nmin=21 --param a0=2.0

Prints one ``RESULTAT_JSON`` line with every row plus the fitted exponents.
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "fase11"))
import lib_flux as F  # noqa: E402
import lib_tdl as T  # noqa: E402


def fit_exponent(hs, fs):
    x = np.log(np.asarray(hs, float))
    y = np.log(np.asarray(fs, float))
    A = np.vstack([x, np.ones_like(x)]).T
    slope, intercept = np.linalg.lstsq(A, y, rcond=None)[0]
    pred = A @ np.array([slope, intercept])
    ss_res = float(np.sum((y - pred) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    return float(slope), float(1.0 - ss_res / max(ss_tot, 1e-300))


def main():
    args = {}
    argv = sys.argv[1:]
    i = 0
    while i < len(argv):
        a = argv[i]
        if a.startswith("--") and "=" in a:          # --k=v
            k, v = a[2:].split("=", 1)
            args[k] = v
            i += 1
        elif a.startswith("--") and i + 1 < len(argv):  # --k v   (manifest argv form)
            args[a[2:]] = argv[i + 1]
            i += 2
        else:
            i += 1
    nmax = int(args.get("nmax", 41))
    nmin = int(args.get("nmin", 21))
    a0 = float(args.get("a0", 2.0))
    ladder = []
    n = nmin
    while n <= nmax:
        ladder.append(n)
        n = int(round(n * 1.5))
    if ladder[-1] != nmax:
        ladder.append(nmax)

    t0 = time.time()
    res = {"job": "tdl11_fluks", "ns": ladder, "a0": a0, "rows": [], "tests": {}}
    for N in ladder:
        for source in ("centred", "dipole"):
            for mode in ("edge", "face"):
                t1 = time.time()
                case = F.build_case(N=N, source=source, a0=a0, mode=mode)
                lat = case["lat"]
                B1 = T.B1_from_edges(lat.n, lat.edge_i, lat.edge_j)
                eu = T.coexact_fraction(B1, case["j"], w_metric=None)
                mt = T.coexact_fraction(B1, case["j"], w_metric=1.0 / case["sol"]["w"])
                res["rows"].append({
                    "N": N, "h": case["h"], "source": source, "mode": mode,
                    "coexact_euclidean": eu["coexact_fraction"],
                    "coexact_metric_1_over_w": mt["coexact_fraction"],
                    "div_j_over_max_j": case["div_j_over_max_j"],
                    "floor_flux_l2_fraction": case["floor_flux_l2_fraction"],
                    "converged": case["converged"],
                    "iterations": case["iterations"],
                    "j_sha256": case["j_sha256"],
                    "seconds": round(time.time() - t1, 1),
                })
                sys.stderr.write(
                    f"N={N} {source} {mode} coex={eu['coexact_fraction']:.4e} "
                    f"t={time.time()-t1:.0f}s\n")
                sys.stderr.flush()

    get = lambda N, s, m: next(r for r in res["rows"]
                               if r["N"] == N and r["source"] == s and r["mode"] == m)
    for mode in ("edge", "face"):
        sub = [get(N, "centred", mode) for N in ladder]
        f = [r["coexact_euclidean"] for r in sub]
        p, r2 = fit_exponent([r["h"] for r in sub], f)
        res["tests"][f"P3a_centred_{mode}"] = {
            "f_by_N": f, "exponent_p": p, "fit_r2": r2,
            "verdict": "PASS" if (0.5 <= p <= 3.0) else "FAIL"}
        sub = [get(N, "dipole", mode) for N in ladder]
        fd = [r["coexact_euclidean"] for r in sub]
        res["tests"][f"P3b_dipole_{mode}"] = {
            "f_by_N": fd,
            "rel_change_low_to_high": abs(fd[-1] - fd[0]) / max(fd[0], 1e-300),
            "verdict": ("PASS" if abs(fd[-1] - fd[0]) / max(fd[0], 1e-300) < 0.30
                        else "FAIL")}
    res["seconds_total"] = round(time.time() - t0, 1)
    print("RESULTAT_JSON " + json.dumps(res))


if __name__ == "__main__":
    main()
