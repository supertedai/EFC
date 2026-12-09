#!/usr/bin/env python3
"""POOL JOB — the heavy half of punkt 2-3 (PREREG_fase11.md §3, §6).

The local run does the same measurement at N = 15, 21, 31.  This job does the
resolutions that do not fit on Hermes (N = 41 and up) and is the authoritative
N-sweep for the convergence question:

    is the coexact residual a discretisation artefact (-> 0) or a stable
    continuum quantity (-> const)?

The outcome is judged against the *pre-registered* criteria, not against
whatever the numbers happen to look like:

  P3a  centred: f(N) monotone decreasing AND the fitted f ~ h^p has p in
       [0.5, 3.0]
  P3b  dipole:  |f(31) - f(21)| / f(21) < 0.30, evaluated on the two
       pre-registered resolutions (N = 31 and N = 21), not on first/last
  P3c  f_face > f_edge at the same N and the same source

Order with

    regnepool.py bestill tdl11_fluks --param nmax=51 --param nmin=21 --param a0=2.0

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
    nmax = int(args.get("nmax", 51))
    nmin = int(args.get("nmin", 21))
    a0 = float(args.get("a0", 2.0))
    # PREREG §6 names N = 41 and 51, i.e. odd resolutions.  The old ladder
    # ``round(n * 1.5)`` produced 21, 32, 41: even N, and never 51, so the
    # verdict was computed on resolutions the pre-registration does not name.
    # The ladder is now taken from an explicit odd series and clipped to
    # [nmin, nmax]; N = 21 and 31 - the two points P3b is registered on -
    # are always in it as long as they fall inside that window.
    _LADDER = (11, 15, 21, 31, 41, 51, 61)
    ladder = [n for n in _LADDER if nmin <= n <= nmax]
    if not ladder:
        raise SystemExit(f"empty ladder for nmin={nmin} nmax={nmax}")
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
    # ---- P3a: centred, monotone decreasing + exponent in [0.5, 3.0] -------
    for mode in ("edge", "face"):
        sub = [get(N, "centred", mode) for N in ladder]
        f = [r["coexact_euclidean"] for r in sub]
        decreasing = all(f[i + 1] < f[i] for i in range(len(f) - 1))
        p, r2 = fit_exponent([r["h"] for r in sub], f)
        res["tests"][f"P3a_centred_{mode}"] = {
            "criterion": "PREREG §3 P3a: f(N) monotone decreasing and p in [0.5, 3.0]",
            "f_by_N": f, "monotone_decreasing": decreasing,
            "exponent_p": p, "fit_r2": r2,
            "verdict": "PASS" if (decreasing and 0.5 <= p <= 3.0) else "FAIL"}
    # ---- P3b: dipole, the PRE-REGISTERED |f(31)-f(21)|/f(21) < 0.30 -------
    for mode in ("edge", "face"):
        if 21 in ladder and 31 in ladder:
            f21 = get(21, "dipole", mode)["coexact_euclidean"]
            f31 = get(31, "dipole", mode)["coexact_euclidean"]
            rel = abs(f31 - f21) / max(f21, 1e-300)
            res["tests"][f"P3b_dipole_{mode}"] = {
                "criterion": "PREREG §3 P3b: |f(31)-f(21)|/f(21) < 0.30",
                "f_21": f21, "f_31": f31, "rel_change_21_to_31": rel,
                "verdict": "PASS" if rel < 0.30 else "FAIL"}
        else:
            res["tests"][f"P3b_dipole_{mode}"] = {
                "criterion": "PREREG §3 P3b: |f(31)-f(21)|/f(21) < 0.30",
                "verdict": "IKKE EVALUERBAR",
                "why": ("the pre-registered criterion is defined on N = 21 and "
                        f"N = 31; the ladder is {ladder}")}
    # ---- P3c: face > edge at the same N and the same source ---------------
    p3c = {}
    for source in ("centred", "dipole"):
        for N in ladder:
            fe = get(N, source, "edge")["coexact_euclidean"]
            ff = get(N, source, "face")["coexact_euclidean"]
            p3c[f"{source}_N{N}"] = {"edge": fe, "face": ff,
                                     "face_gt_edge": bool(ff > fe)}
    res["tests"]["P3c_face_gt_edge"] = {
        "criterion": "PREREG §3 P3c: f_face > f_edge at the same N and source",
        "rows": p3c,
        "verdict": "PASS" if all(v["face_gt_edge"] for v in p3c.values()) else "FAIL"}
    res["prereg_sha256"] = "5432d82d603bc42b38a17f44e7718b052fa83a7b8c3fae9bd1859e26b4f2265f"
    res["seconds_total"] = round(time.time() - t0, 1)
    print("RESULTAT_JSON " + json.dumps(res))


if __name__ == "__main__":
    main()
