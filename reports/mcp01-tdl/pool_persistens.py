#!/usr/bin/env python3
"""POOL JOB — persistent homology against gudhi (PREREG_fase11.md §1.5, H1.4).

Runs only on a pool node that has ``gudhi`` (``krever: ["gudhi"]``); it is NOT
runnable on Hermes, where gudhi is absent.  Order it with

    regnepool.py bestill tdl11_gudhi --param n_grid=64

Local check (needs gudhi): ``python3 pool_persistens.py --selftest``.

What it does.  For each field ``f`` it computes the lower-star diagram with the
phase-1 implementation (``lib_tdl.persistence``, already verified locally
against an independent Euler-characteristic/union-find Betti curve) and
compares it with ``gudhi.CubicalComplex`` under every representation listed in
``CHECKS``.  Each check carries an *expectation*, and only a result that
contradicts its expectation is a deviation.

Representations and what they should give (classification 2026-12-10)
----------------------------------------------------------------------
V(f) is the vertex construction: values on the n x n grid points, every edge
and square gets the maximum of its corners, 4-connected — exactly what
``lib_tdl.cubical_cells`` + ``lib_tdl.persistence`` build.  T(g) is gudhi's
``top_dimensional_cells=g``: values on n x n squares (pixels), every lower cell
gets the *minimum* of its cofaces, so two pixels that share only a corner are
connected (8-connectivity).  T is a different complex from V.

``vertices``  (expect: identical)  ``CubicalComplex(vertices=f)`` is V(f).
    Compared pair-for-pair with ours.  Decides the verdict.

``dual_T(-f)_pad-inf``  (expect: identical under duality)
    Alexander duality on the sphere: the complement of the sublevel set
    {f <= t} of V(f) is, cell for cell, the dual T-complex of the pixels with
    -f < -t, plus the unbounded outside.  The outside is a border of pixels
    that is present from the start, i.e. padded with **-inf**.  Then
        V(f) H0 (b, d)  <->  T H1 (-d, -b)
        V(f) H1 (b, d)  <->  T H0 finite (-d, -b)
    including V's essential H0 class (min f, inf), whose partner is the T H1
    class (-inf, -min f): the border ring encloses the interior from the
    start and is filled when the last pixel enters.  T's own essential H0
    class (born at -inf, the outside) is the only class without a partner.
    Neither side has an essential H1 class.
    This is a second, independent check of our pairing, and decides the
    verdict together with ``vertices``.
    Cf. Bleile, Garin, Heiss, Maggs & Robins (2022), "The persistent homology
    of dual digital image constructions".

``dual_T(f)_pad-inf``  (expect: identical under duality)
    Same relation with f -> -f: T(f) padded with -inf is dual to V(-f), which
    we compute with ``lib_tdl.persistence(cells, -f)``.  Tests our code on
    superlevel sets.  Decides the verdict.

``direct_T(f)`` and ``direct_T(-f)``  (expect: different — type (b))
    T(f) unpadded compared directly with V(f).  These are different complexes
    (T(f) is the sublevel filtration of the dual complex, 8-connected; T(-f)
    is moreover the superlevel filtration in units of -f), so they are not
    supposed to give the V(f) diagram.  A mismatch here is the expected
    mathematics, not an error, and is reported as ``expected_difference``.
    Without the -inf border the duality also fails at the image edge, which is
    why the unpadded arrays cannot be rescued by the (-d, -b) map either.

Removed 2026-12-10 — ``f_padinf`` and ``-f_padinf`` (type (a)).  They padded
with **+inf**, and a +inf top cell never enters a gudhi filtration, so these
encodings were bit-for-bit the unpadded ones (the selftest asserts this) and
encoded nothing.  The padding that makes the dual relation hold is -inf, and
``-f`` was compared in the wrong units and dimensions; both are fixed by the
``dual_*`` checks above.

What is compared.  gudhi drops pairs of zero persistence, while
``lib_tdl.persistence`` returns every pair, including the many zero-length ones
a lower-star filtration produces.  Zero-length pairs carry no information and
depend on the tie-break, so both sides are reduced to finite pairs with
persistence > ``tol`` plus essential pairs, and the counts dropped on each side
are reported.  Finite pairs are compared after sorting, essential pairs by
birth.  In a dual check the essential pairs are checked separately (above).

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

TOL = 1e-10


# --------------------------------------------------------------------------
#  gudhi side
# --------------------------------------------------------------------------
def _intervals(cc):
    cc.compute_persistence()
    return {d: [(float(b), float(dd))
                for b, dd in cc.persistence_intervals_in_dimension(d)]
            for d in (0, 1)}


def gudhi_vertices(values2d):
    """V(f): lower-star on the vertex grid."""
    import gudhi
    return _intervals(gudhi.CubicalComplex(
        vertices=np.asarray(values2d, float)))


def gudhi_top(values2d, pad=None):
    """T(g): values on the squares; optional constant border of width 1."""
    import gudhi
    a = np.asarray(values2d, float)
    if pad is not None:
        a = np.pad(a, 1, mode="constant", constant_values=pad)
    return _intervals(gudhi.CubicalComplex(top_dimensional_cells=a))


# --------------------------------------------------------------------------
#  comparison
# --------------------------------------------------------------------------
def informative(diag, tol=TOL):
    """Finite pairs with persistence > tol, and essential pairs."""
    fin = sorted((b, d) for b, d in diag
                 if np.isfinite(d) and (d - b) > tol)
    ess = sorted(b for b, d in diag if not np.isfinite(d))
    return fin, ess, len(diag) - len(fin) - len(ess)


def compare(ours, theirs, tol=TOL):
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


def _finite(diag):
    return [(b, d) for b, d in diag if np.isfinite(b) and np.isfinite(d)]


def _dual_map(diag, finite_only=True):
    """(b, d) -> (-d, -b); -(-inf) = inf, so (-inf, x) maps to (-x, inf)."""
    src = _finite(diag) if finite_only else diag
    return [(-d, -b) for b, d in src]


def compare_dual(ours_v, theirs_t, tol=TOL):
    """V(g) against T(-g) padded with -inf, under Alexander duality.

    V H0 <-> T H1 (-d,-b), essential class included: V (min, inf) <-> T
    (-inf, -min);  V H1 <-> T H0 finite (-d,-b).  Besides that: V exactly
    one essential H0 and no essential H1; T exactly one essential H0, born at
    -inf, no essential H1, and no other T H0 pair with a non-finite end.
    ``match`` requires all of it.
    """
    v0, v1 = ours_v.get(0, []), ours_v.get(1, [])
    h0 = compare(v0, _dual_map(theirs_t[1], finite_only=False), tol)
    h1 = compare(v1, _dual_map(theirs_t[0]), tol)
    ess_v0 = [b for b, d in v0 if not np.isfinite(d)]
    ess_v1 = [b for b, d in v1 if not np.isfinite(d)]
    ess_t0 = [b for b, d in theirs_t[0] if not np.isfinite(d)]
    ess_t1 = [b for b, d in theirs_t[1] if not np.isfinite(d)]
    # T H0 pairs with a non-finite end other than the one essential class
    # cannot occur for finite input; flag them instead of letting _finite
    # drop them silently
    odd = sum(1 for b, e in theirs_t[0]
              if not (np.isfinite(b) and np.isfinite(e))) - len(ess_t0)
    ess_ok = (len(ess_v0) == 1 and not ess_v1 and not ess_t1
              and len(ess_t0) == 1 and ess_t0[0] == -np.inf and odd == 0)
    ess = {"ours_H0": len(ess_v0), "ours_H1": len(ess_v1),
           "gudhi_H0": len(ess_t0), "gudhi_H1": len(ess_t1),
           "gudhi_H0_other_nonfinite": odd, "ok": ess_ok}
    return {"H0": h0, "H1": h1, "essential": ess,
            "match": bool(h0["match"] and h1["match"] and ess_ok)}


# --------------------------------------------------------------------------
#  the checks
# --------------------------------------------------------------------------
#  name -> (expectation, kind, decides_verdict)
CHECKS = {
    "vertices": ("identical", "direct", True),
    "dual_T(-f)_pad-inf": ("identical_under_duality", "dual", True),
    "dual_T(f)_pad-inf": ("identical_under_duality", "dual", True),
    "direct_T(f)": ("different", "direct", False),
    "direct_T(-f)": ("different", "direct", False),
}
PRIMARY = "vertices"
WHY_DIFFERENT = (
    "type (b): T = top_dimensional_cells is the dual cubical complex "
    "(values on squares, lower cells take the min of their cofaces, "
    "8-connected), not the vertex lower-star complex; T(-f) is in addition the "
    "superlevel filtration in units of -f. Not supposed to give the V(f) "
    "diagram; see the module docstring.")


def run_checks(s, ours=None, ours_neg=None):
    cells = T.cubical_cells(s.shape)
    if ours is None:
        ours = T.persistence(cells, s)
    if ours_neg is None:
        ours_neg = T.persistence(cells, -s)
    out = {}
    for name, (expect, kind, decides) in CHECKS.items():
        if name == "vertices":
            g = gudhi_vertices(s)
            r = {"H0": compare(ours.get(0, []), g[0]),
                 "H1": compare(ours.get(1, []), g[1])}
            r["match"] = bool(r["H0"]["match"] and r["H1"]["match"])
        elif name == "dual_T(-f)_pad-inf":
            r = compare_dual(ours, gudhi_top(-s, -np.inf))
        elif name == "dual_T(f)_pad-inf":
            r = compare_dual(ours_neg, gudhi_top(s, -np.inf))
        else:
            g = gudhi_top(s if name == "direct_T(f)" else -s)
            r = {"H0": compare(ours.get(0, []), g[0]),
                 "H1": compare(ours.get(1, []), g[1])}
            r["match"] = bool(r["H0"]["match"] and r["H1"]["match"])
        if expect == "different":
            status = "expected_difference" if not r["match"] \
                else "agrees_although_different_complex"
            r["why"] = WHY_DIFFERENT
        else:
            status = "match" if r["match"] else "DEVIATION"
        r.update(expectation=expect, decides_verdict=decides, status=status)
        out[name] = r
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


# --------------------------------------------------------------------------
#  selftest
# --------------------------------------------------------------------------
def selftest():
    """Checks that do not depend on the job's fields.  Returns a dict."""
    res = {}

    def check(name, cond):
        res[name] = bool(cond)

    # 1. hand-computed: two minima touching only at a corner.  V (4-connected)
    #    has two components until the saddle at level 1; T (8-connected) one.
    f = np.array([[0.0, 1.0], [1.0, 0.0]])
    cells = T.cubical_cells(f.shape)
    ours = T.persistence(cells, f)
    fin0 = informative(ours[0])[0]
    check("hand_V_two_components", fin0 == [(0.0, 1.0)])
    check("hand_gudhi_vertices_agrees",
          informative(gudhi_vertices(f)[0])[0] == [(0.0, 1.0)])
    check("hand_T_one_component",
          informative(gudhi_top(f)[0])[0] == [])

    # 2. hand-computed loop: a 3x3 ring of 0 around a centre of 1.  V(f) has
    #    one H1 class (0, 1); its dual is a T H0 pair (-1, 0) of -f.  V's
    #    essential H0 (0, inf) is dual to the T H1 class (-inf, -0).
    f = np.zeros((3, 3)); f[1, 1] = 1.0
    ours = T.persistence(T.cubical_cells(f.shape), f)
    check("hand_V_loop", informative(ours[1])[0] == [(0.0, 1.0)])
    t = gudhi_top(-f, -np.inf)
    check("hand_dual_loop_is_T_H0", _dual_map(t[0]) == [(0.0, 1.0)])
    check("hand_dual_essential_is_T_H1",
          _dual_map(t[1], finite_only=False) == [(0.0, np.inf)])
    r = compare_dual(ours, t)
    check("hand_compare_dual_counts_essential_partner",
          r["match"] and r["H0"]["n_essential_ours"] == 1
          and r["H0"]["n_essential_gudhi"] == 1)

    # 3. +inf padding is a no-op in gudhi (why f_padinf/-f_padinf were removed)
    rng = np.random.default_rng(7)
    g = rng.standard_normal((9, 9))
    a, b = gudhi_top(g), gudhi_top(g, np.inf)
    check("plus_inf_pad_is_noop", all(sorted(a[d]) == sorted(b[d])
                                      for d in (0, 1)))

    # 4. every check on small random fields, with ties (rounded values) and a
    #    random tie-break in our filtration, at several sizes
    ok_all, bad = True, []
    for n in (5, 8, 13, 21):
        for seed in range(4):
            s = np.round(np.random.default_rng(1000 * n + seed)
                         .random((n, n)), 1 if seed % 2 else 6)
            cells = T.cubical_cells(s.shape)
            tie = np.random.default_rng(seed)
            r = run_checks(s, T.persistence(cells, s, tie),
                           T.persistence(cells, -s, tie))
            for name, v in r.items():
                if v["status"] in ("DEVIATION",):
                    ok_all = False
                    bad.append(f"{name}@n={n},seed={seed}")
    check("random_fields_no_deviation", ok_all)
    if bad:
        res["deviations"] = bad[:20]
    res["pass"] = all(v for k, v in res.items() if isinstance(v, bool))
    return res


# --------------------------------------------------------------------------
#  main
# --------------------------------------------------------------------------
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
        if "--selftest" in argv:
            sys.exit(1)
        return

    st = selftest()
    res["selftest"] = st
    if "--selftest" in argv:
        print(json.dumps(st, indent=1))
        sys.exit(0 if st["pass"] else 1)

    for name, s in fields(ap_n).items():
        cells = T.cubical_cells(s.shape)
        ours = T.persistence(cells, s)
        entry = {"ours": {d: T.summary(ours.get(d, [])) for d in (0, 1)},
                 "checks": run_checks(s, ours=ours)}
        res["fields"][name] = entry

    def status(k):
        return sorted({v["checks"][k]["status"]
                       for v in res["fields"].values()})
    statuses = {k: status(k) for k in CHECKS}
    deviations = [k for k, v in statuses.items() if "DEVIATION" in v]
    primary_ok = statuses[PRIMARY] == ["match"]
    deciding_ok = all(statuses[k] == ["match"]
                      for k, c in CHECKS.items() if c[2])
    res["summary"] = {
        "primary_encoding": PRIMARY,
        "primary_match": primary_ok,
        "deciding_checks": [k for k, c in CHECKS.items() if c[2]],
        "status_per_check": statuses,
        "expected_differences": [k for k, c in CHECKS.items()
                                 if c[0] == "different"],
        "deviations": deviations,
        "selftest_pass": st["pass"],
        "verdict": "PASS" if (deciding_ok and st["pass"]) else "FAIL",
        "compared": "finite pairs with persistence > 1e-10, and essential "
                    "pairs by birth; zero-length pairs dropped on both sides; "
                    "dual checks map (b,d)->(-d,-b) and swap H0<->H1",
        "explanation_required": (
            "a DEVIATION in any check means a bug in our code or in the "
            "mapping and must be explained before any phase-1.1 diagram is "
            "quoted; expected_difference is the documented type-(b) "
            "difference between the vertex and the top-cell complex"),
    }
    print("RESULTAT_JSON " + json.dumps(res))


if __name__ == "__main__":
    main()
