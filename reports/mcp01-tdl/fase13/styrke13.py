#!/usr/bin/env python3
"""Styrketabell og deterministisk sjekk for fase 1.3 (PREREG_fase13 §3.6).

Bruker den normative regelen fra fase 1.2 uendret (``fase12/styrke_mc.regel_full``,
fem punkter N = 21-61).  Ingen data; bare syntetiske kurver.

A. Monte Carlo.  f = c + C h^p med uavhengig relativ stoey eps paa hvert punkt,
   normert slik at f(61) = 1 og c = crel:  f(h) = crel + (1 - crel) (h/h61)^p.
   crel = 1 er en flat kurve (C = 0); crel > 1 er en kurve som STIGER mot c
   (C < 0), som platået i fase 1.2 (c/f(61) = 1.007).  eps er de maalte fra
   fase 1.2 (0.034, 0.074, 0.15) og 0.01, 0.02.

B. Deterministisk (ingen stoey).  f = c_rel + (1 - c_rel)(h/h61)^p (1 + a h)/(1 + a h61)
   med hoeyere-ordens ledd a, regnet med eps-konvensjonene 1e-3 og 1e-2 som D1u
   bruker (PREREG_fase13 §3.2, V6).  Viser hvilken dom regelen gir naar sann
   c er kjent og det ikke finnes stoey, bare et ledd utenfor modellformen.

Bruk: python3 styrke13.py [--n 5000] [--seed 20261217]
Skriver styrke13.json ved siden av seg selv.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "fase12"))
import styrke_mc as S  # noqa: E402

H = S.H
PS = (0.5, 1.0, 1.5, 2.0, 3.0, 4.0)
EPS = (0.01, 0.02, 0.034, 0.074, 0.15)
CR = np.round(np.concatenate([np.arange(0.0, 0.951, 0.05), [0.97, 0.99, 1.0, 1.01, 1.03]]), 2)
DET_EPS = (1e-3, 1e-2)
DET_A = (-0.5, -0.25, 0.0, 0.25, 0.5, 1.0)
DET_C = (0.0, 0.1, 0.25, 0.5, 1.0)


def kurve(p, crel, a=0.0):
    hr = (H / H[-1]) ** p * (1 + a * H) / (1 + a * H[-1])
    return crel + (1 - crel) * hr


def _mc(arg):
    p, e, n, frø = arg
    rng = np.random.default_rng(frø)
    ut = []
    for cr in CR:
        fo = kurve(p, float(cr))[None, :] * (1 + e * rng.standard_normal((n, H.size)))
        r = S.regel_full(fo, e)
        fr = np.bincount(r["dom"], minlength=4) / n
        ut.append([float(cr)] + [float(x) for x in fr]
                  + [float((r["brukt"] == "dropp21").mean()), float(r["negativ_grense"].mean())])
    return ut


def deterministisk():
    ut = []
    for e in DET_EPS:
        for p in PS:
            for a in DET_A:
                for cr in DET_C:
                    fo = kurve(p, cr, a)[None, :]
                    r = S.regel_full(fo, e)
                    ut.append({"eps": e, "p": p, "a": a, "c_rel": cr,
                               "dom": S.DOMMER[int(r["dom"][0])], "brukt": str(r["brukt"][0]),
                               "c_hat_rel": float(r["c"][0]) if np.isfinite(r["c"][0]) else None,
                               "p_hat": float(r["p"][0]) if np.isfinite(r["p"][0]) else None})
    return ut


def intervall(rad, mal=0.8):
    over = [r[0] for r in rad if r[1] >= mal]
    mx = max(rad, key=lambda r: r[1])
    if not over:
        return "uoppn. (maks %d %% ved %.2f)" % (round(100 * mx[1]), mx[0])
    # sammenhengende delintervaller, fordi styrken ikke er monoton
    biter, start, forrige = [], None, None
    idx = {float(c): i for i, c in enumerate(CR)}
    for c in over:
        if start is None:
            start = forrige = c
        elif idx[c] == idx[forrige] + 1:
            forrige = c
        else:
            biter.append((start, forrige))
            start = forrige = c
    biter.append((start, forrige))
    return ", ".join("%.2f" % s if s == f else "%.2f–%.2f" % (s, f) for s, f in biter)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=20261217)
    a = ap.parse_args()
    jobber = [(p, e) for p in PS for e in EPS]
    frø = np.random.SeedSequence(a.seed).spawn(len(jobber))
    ut = {"n": a.n, "seed": a.seed, "regel": "fase12/styrke_mc.regel_full (fem punkter)",
          "kurve": "f(h) = c_rel + (1 - c_rel) (h/h61)^p, f(61) = 1",
          "kolonner": ["c/f61", "KONSTANT", "NULL-FORENLIG", "UAVKLART", "MODELLBRUDD",
                       "DROPP-21 brukt", "negativ grense"],
          "kurver": {}}
    with ProcessPoolExecutor() as ex:
        for (p, e), rad in zip(jobber, ex.map(_mc, [(p, e, a.n, f) for (p, e), f in zip(jobber, frø)])):
            ut["kurver"]["%g|%g" % (p, e)] = rad
    ut["deterministisk"] = deterministisk()
    with open(os.path.join(HERE, "styrke13.json"), "w") as fh:
        json.dump(ut, fh, indent=1, ensure_ascii=False)
    print("== A: c = 0: falsk KONSTANT / NULL-FORENLIG (%); 80 %-intervall; KONSTANT/MODELLBRUDD ved c/f61 = 0.97, 1.0, 1.03")
    for p in PS:
        cells = []
        for e in EPS:
            rad = ut["kurver"]["%g|%g" % (p, e)]
            byc = {r[0]: r for r in rad}
            tail = "/".join("%d-%d" % (round(100 * byc[c][1]), round(100 * byc[c][4])) for c in (0.97, 1.0, 1.03))
            cells.append("%.1f/%.1f; %s; %s" % (100 * rad[0][1], 100 * rad[0][2], intervall(rad), tail))
        print(p, " | ".join(cells))
    print("== B: deterministisk, dom per (eps, p, a, c_rel)")
    for d in ut["deterministisk"]:
        print(d["eps"], d["p"], d["a"], d["c_rel"], d["dom"], d["brukt"],
              None if d["c_hat_rel"] is None else round(d["c_hat_rel"], 4),
              None if d["p_hat"] is None else round(d["p_hat"], 3))


if __name__ == "__main__":
    main()
