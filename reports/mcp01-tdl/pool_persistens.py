#!/usr/bin/env python3
"""POOL JOB — persistent homology against gudhi (PREREG_fase11.md §1.5, H1.4).

Runs only on a pool node that has ``gudhi`` (``krever: ["gudhi"]``); it is NOT
runnable on Hermes, where gudhi is absent.  Order it with

    regnepool.py bestill tdl11_gudhi --param n_grid=64

What it does.  For each field it computes the diagram twice: with the phase-1
implementation (``lib_tdl.persistence``, already verified locally against an
independent Euler-characteristic/union-find Betti curve) and with
``gudhi.CubicalComplex``.  It then reports which convention mapping reproduces
the lower-star diagram exactly, and how large the mismatch is for the others.

Why four encodings.  gudhi's cubical complex assigns to every cell the
*minimum* of the filtration values of its cofaces, so the value placed on the
top-dimensional cells is a superlevel (upper-star) quantity, not the vertex
value we want.  The lower-star filtration of a vertex-valued field is therefore
reached through the usual duality: sublevel sets of ``f`` are superlevel sets
of ``-f``.  Rather than assert which array layout implements that, the job runs
the two principled candidates (``f`` and ``-f``) with and without the
``+inf`` border, and *explains* the match instead of only measuring it.

Output: one ``RESULTAT_JSON`` line.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "fase11"))
import lib_tdl as T  # noqa: E402


def gudhi_diagram(values2d, sign, pad):
    import gudhi
    a = sign * np.asarray(values2d, float)
    if pad:
        a = np.pad(a, 1, mode="constant", constant_values=np.inf)
    cc = gudhi.CubicalComplex(top_dimensional_cells=a)
    cc.compute_persistence()
    out = {}
    for d in (0, 1):
        pairs = cc.persistence_intervals_in_dimension(d)
        out[d] = [(float(b), float(dd)) for b, dd in pairs]
    return out


def compare(ours, theirs, tol=1e-10):
    a = sorted((round(b, 12), round(d, 12)) for b, d in ours)
    b = sorted((round(x, 12), round(y, 12)) for x, y in theirs)
    if len(a) != len(b):
        return {"match": False, "n_ours": len(a), "n_gudhi": len(b),
                "max_dev": None}
    if not a:
        return {"match": True, "n": 0, "max_dev": 0.0}
    dev = max(max(abs(x[0] - y[0]), abs(x[1] - y[1])) for x, y in zip(a, b))
    return {"match": bool(dev <= tol), "n": len(a), "max_dev": float(dev)}


def fields(n_grid):
    from scipy.ndimage import gaussian_filter
    out = {}
    y, x = np.mgrid[0:n_grid, 0:n_grid]
    c = (n_grid - 1) / 2
    out["ring"] = T.norm01(np.abs(np.hypot(x - c, y - c) - n_grid * 0.25))
    out["smooth"] = T.norm01(gaussian_filter(
        np.random.default_rng(20261208).standard_normal((n_grid, n_grid)), 2.0))
    out["white"] = T.norm01(np.random.default_rng(20261215)
                            .standard_normal((n_grid, n_grid)))
    return out


def main():
    ap_n = 64
    argv = sys.argv[1:]
    for i, arg in enumerate(argv):
        if arg.startswith("--n_grid="):
            ap_n = int(arg.split("=")[1])
        elif arg == "--n_grid" and i + 1 < len(argv):
            ap_n = int(argv[i + 1])
    res = {"job": "tdl11_gudhi", "n_grid": ap_n, "gudhi_version": None,
           "fields": {}, "summary": {}}
    try:
        import gudhi
        res["gudhi_version"] = gudhi.__version__
    except Exception as exc:                               # pragma: no cover
        res["error"] = f"gudhi not importable: {exc}"
        print("RESULTAT_JSON " + json.dumps(res))
        return

    for name, s in fields(ap_n).items():
        cells = T.cubical_cells(s.shape)
        ours = T.persistence(cells, s)
        entry = {"ours": {d: T.summary(ours.get(d, [])) for d in (0, 1)},
                 "encodings": {}}
        for sign, sign_name in ((+1.0, "f"), (-1.0, "-f")):
            for pad in (False, True):
                key = f"{sign_name}{'_padinf' if pad else ''}"
                theirs = gudhi_diagram(s, sign, pad)
                entry["encodings"][key] = {
                    "H0": compare(ours.get(0, []), theirs[0]),
                    "H1": compare(ours.get(1, []), theirs[1]),
                }
        res["fields"][name] = entry

    # the convention that reproduces the diagram exactly is the answer
    keys = list(next(iter(res["fields"].values()))["encodings"])
    winners = [k for k in keys if all(
        v["encodings"][k]["H0"]["match"] and v["encodings"][k]["H1"]["match"]
        for v in res["fields"].values())]
    res["summary"] = {
        "exact_matching_encodings": winners,
        "verdict": ("PASS" if winners else "FAIL"),
        "explanation_required": (
            "if no encoding matches exactly, the difference must be explained "
            "(tie-break order, dimension ordering, or the cell/vertex "
            "off-by-one) before any of the phase-1.1 diagrams is quoted"),
    }
    print("RESULTAT_JSON " + json.dumps(res))


if __name__ == "__main__":
    main()
