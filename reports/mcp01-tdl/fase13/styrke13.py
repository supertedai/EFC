#!/usr/bin/env python3
"""Styrketabell for fase 1.3 ved de MAALTE eps fra fase 1.2 (PREREG_fase13 §3.5).

Bruker den normative regelen fra fase 1.2 uendret (``fase12/styrke_mc.kjoer`` ->
``regel_full``, fem punkter N = 21-61) paa syntetiske kurver f = c + C h^p med
uavhengig relativ stoey eps paa hvert punkt.  Ingen data.  eps-verdiene er de
maalte fra fase 1.2 (RAPPORT_fase12 §2), avrundet:

    0.034 (dipole face), 0.074 (dipole edge), 0.15 (centred edge og face)

samt 0.01 og 0.02 som mellompunkter.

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

PS = (0.5, 1.0, 1.5, 2.0, 3.0, 4.0)
EPS = (0.01, 0.02, 0.034, 0.074, 0.15)
CR = np.round(np.arange(0.0, 0.951, 0.05), 2)


def _kurve(arg):
    p, e, n, frø = arg
    rng = np.random.default_rng(frø)
    ut = []
    for cr in CR:
        fr, b21, neg = S.kjoer(p, float(cr), e, n, rng)
        ut.append([float(cr)] + [float(x) for x in fr] + [float(b21), float(neg)])
    return ut


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=20261217)
    a = ap.parse_args()
    jobber = [(p, e) for p in PS for e in EPS]
    frø = np.random.SeedSequence(a.seed).spawn(len(jobber))
    ut = {"n": a.n, "seed": a.seed, "regel": "fase12/styrke_mc.regel_full (fem punkter)",
          "kolonner": ["c/f61", "KONSTANT", "NULL-FORENLIG", "UAVKLART", "MODELLBRUDD",
                       "DROPP-21 brukt", "negativ grense"],
          "kurver": {}}
    with ProcessPoolExecutor() as ex:
        for (p, e), rad in zip(jobber, ex.map(_kurve, [(p, e, a.n, f) for (p, e), f in zip(jobber, frø)])):
            ut["kurver"]["%g|%g" % (p, e)] = rad
    with open(os.path.join(HERE, "styrke13.json"), "w") as fh:
        json.dump(ut, fh, indent=1, ensure_ascii=False)
    for p in PS:
        cells = []
        for e in EPS:
            rad = ut["kurver"]["%g|%g" % (p, e)]
            k0, n0 = rad[0][1], rad[0][2]
            over = [r[0] for r in rad if r[1] >= 0.8]
            mx = max(rad, key=lambda r: r[1])
            s80 = ("fra %.2f" % min(over)) if over else "uoppn. (maks %d %% ved %.2f)" % (round(100 * mx[1]), mx[0])
            cells.append("%.1f/%.1f, %s" % (100 * k0, 100 * n0, s80))
        print(p, " | ".join(cells))


if __name__ == "__main__":
    main()
