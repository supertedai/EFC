#!/usr/bin/env python3
"""POOL JOB — persistent homology against gudhi (PREREG_fase11.md §1.5, H1.4).

Runs only on a pool node that has ``gudhi`` (``krever: ["gudhi"]``); it is NOT
runnable on Hermes, where gudhi is absent.  Order it with

    regnepool.py bestill tdl11_gudhi --param n_grid=64

What it does.  For each field it computes the diagram twice: with the phase-1
implementation (``lib_tdl.persistence``, already verified locally against an
independent Euler-characteristic/union-find Betti curve) and with
``gudhi.CubicalComplex``, and reports which encoding reproduces the lower-star
diagram exactly.

The encoding that should match.  ``CubicalComplex(vertices=f)`` gives every
cell the *maximum* of its vertex values, which is exactly the lower-star
filtration of a vertex-valued field on the 4-connected cubical grid that
``lib_tdl.cubical_cells`` builds.  That is the primary encoding (``vertices``)
and the verdict is decided by it alone.

The four ``top_dimensional_cells`` encodings (``f`` and ``-f``, with and
without a ``+inf`` border) are kept as diagnostics only.  There the array
values sit on the squares and every lower cell gets the *minimum* over its
cofaces, so they filter a dual complex; none of them is the lower-star
diagram, and a mismatch there is expected.  (The first run of this job,
2026-12-09, offered only these four and reported FAIL for that reason.)

What is compared.  gudhi drops pairs of zero persistence
(``compute_persistence`` keeps only persistence > ``min_persistence`` = 0),
while ``lib_tdl.persistence`` returns every pair, including the many
zero-length ones a lower-star filtration produces.  Zero-length pairs carry
no information and depend on the tie-break, so both sides are reduced to
finite pairs with persistence > ``tol`` plus essential pairs, and the counts
dropped on each side are reported.  Finite pairs are compared after sorting,
essential pairs by birth.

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


def gudhi_diagram(values2d, encoding):
    """Diagram from gudhi for one named encoding (see module docstring)."""
    import gudhi
    a = np.asarray(values2d, float)
    if encoding == "vertices":
        cc = gudhi.CubicalComplex(vertices=a)
    else:
        sign = -1.0 if encoding.startswith("-f") else 1.0
        a = sign * a
        if encoding.endswith("_padinf"):
            a = np.pad(a, 1, mode="constant", constant_values=np.inf)
        cc = gudhi.CubicalComplex(top_dimensional_cells=a)
    cc.compute_persistence()
    out = {}
    for d in (0, 1):
        pairs = cc.persistence_intervals_in_dimension(d)
        out[d] = [(float(b), float(dd)) for b, dd in pairs]
    return out


ENCODINGS = ("vertices", "f", "f_padinf", "-f", "-f_padinf")
PRIMARY = "vertices"


def informative(diag, tol):
    """Finite pairs with persistence > tol, and essential pairs."""
    fin = sorted((b, d) for b, d in diag
                 if np.isfinite(d) and (d - b) > tol)
    ess = sorted(b for b, d in diag if not np.isfinite(d))
    return fin, ess, len(diag) - len(fin) - len(ess)


def compare(ours, theirs, tol=1e-10):
    fa, ea, za = informative(ours, tol)
    fb, eb, zb = informative(theirs, tol)
    out = {"n_ours": len(fa) + len(ea), "n_gudhi": len(fb) + len(eb),
           "n_essential_ours": len(ea), "n_essential_gudhi": len(eb),
           "zero_dropped_ours": za, "zero_dropped_gudhi": zb}
    if len(fa) != len(fb) or len(ea) != len(eb):
        out.update(match=False, max_dev=None)
        return out
    devs = [max(abs(x[0] - y[0]), abs(x[1] - y[1])) for x, y in zip(fa, fb)]
    devs += [abs(x - y) for x, y in zip(ea, eb)]
    dev = float(max(devs, default=0.0))
    out.update(match=bool(dev <= tol), max_dev=dev)
    return out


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
        for key in ENCODINGS:
            theirs = gudhi_diagram(s, key)
            entry["encodings"][key] = {
                "H0": compare(ours.get(0, []), theirs[0]),
                "H1": compare(ours.get(1, []), theirs[1]),
            }
        res["fields"][name] = entry

    # the verdict is decided by the lower-star encoding alone; the others are
    # reported so a reader can see which ones also happen to agree
    def ok(k):
        return all(v["encodings"][k]["H0"]["match"]
                   and v["encodings"][k]["H1"]["match"]
                   for v in res["fields"].values())
    res["summary"] = {
        "primary_encoding": PRIMARY,
        "primary_match": ok(PRIMARY),
        "exact_matching_encodings": [k for k in ENCODINGS if ok(k)],
        "verdict": "PASS" if ok(PRIMARY) else "FAIL",
        "compared": "finite pairs with persistence > 1e-10, and essential "
                    "pairs by birth; zero-length pairs dropped on both sides",
        "explanation_required": (
            "if the vertices encoding does not match exactly, the difference "
            "must be explained before any of the phase-1.1 diagrams is quoted"),
    }
    print("RESULTAT_JSON " + json.dumps(res))


if __name__ == "__main__":
    main()
