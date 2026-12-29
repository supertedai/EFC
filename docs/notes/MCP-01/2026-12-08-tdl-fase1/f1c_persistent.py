#!/usr/bin/env python3
"""F1c -- persistent homology with an explicit monotone filtration map.

Filtration map (preregistered, PREREG.md §4.1):

    F(sigma) = max over the vertices of sigma of the scalar s
    order: F ascending, then dimension ascending, then a deterministic key

That is the cubical lower-star filtration.  The implementation is explicit
(GF(2) column reduction with integer bitmasks) so the filtration choice is
auditable; gudhi/ripser are deliberately not used.  Cells are identified by
their vertex set, so the same code handles open and periodic boundaries.
"""
from __future__ import annotations

import itertools
import json
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FIELDS = os.path.join(OUT, "fields")
os.makedirs(OUT, exist_ok=True)


# --------------------------------------------------------------------------
#  cubical cell enumeration
# --------------------------------------------------------------------------
def cubical_cells(shape, periodic=None):
    """List of (dim, vertices) for a filled cubical grid; periodic per axis."""
    shape = tuple(int(s) for s in shape)
    d = len(shape)
    periodic = tuple(bool(p) for p in (periodic or (False,) * d))

    def step(idx, a):
        out = list(idx)
        if idx[a] + 1 >= shape[a]:
            if not periodic[a]:
                return None
            out[a] = 0
        else:
            out[a] = idx[a] + 1
        return tuple(out)

    def flat(idx):
        return int(np.ravel_multi_index(idx, shape))

    cells = []
    for idx in np.ndindex(*shape):
        cells.append((0, [flat(idx)]))
    for a in range(d):
        for idx in np.ndindex(*shape):
            nb = step(idx, a)
            if nb is None:
                continue
            cells.append((1, [flat(idx), flat(nb)]))
    for a, b in itertools.combinations(range(d), 2):
        for idx in np.ndindex(*shape):
            na, nb_ = step(idx, a), step(idx, b)
            if na is None or nb_ is None:
                continue
            ia = list(idx); ia[a] = na[a]
            ib = list(idx); ib[b] = nb_[b]
            iab = list(idx); iab[a] = na[a]; iab[b] = nb_[b]
            vs = [flat(idx), flat(tuple(ia)), flat(tuple(iab)), flat(tuple(ib))]
            if len(set(vs)) == 4:
                cells.append((2, vs))
    if d == 3:
        for idx in np.ndindex(*shape):
            ns = [step(idx, a) for a in range(3)]
            if any(n is None for n in ns):
                continue
            vs = []
            for dx in (0, 1):
                for dy in (0, 1):
                    for dz in (0, 1):
                        p = list(idx)
                        p[0] = ns[0][0] if dx else idx[0]
                        p[1] = ns[1][1] if dy else idx[1]
                        p[2] = ns[2][2] if dz else idx[2]
                        vs.append(flat(tuple(p)))
            cells.append((3, vs))
    return cells


def filtration_order(cells, s, rng=None):
    flat = np.asarray(s, float).ravel()
    vals = np.array([np.max(flat[v]) for _, v in cells])
    dims = np.array([c[0] for c in cells])
    tie = np.zeros(len(cells), dtype=np.int64) if rng is None else \
        rng.permutation(len(cells)).astype(np.int64)
    idx = np.lexsort((tie, dims, vals))
    return idx, vals


def persistence(cells, s, rng=None):
    """Lower-star persistence; returns {dim: [(birth, death), ...]}."""
    order, vals = filtration_order(cells, s, rng)
    vmap = {frozenset(c[1]): k for k, c in enumerate(cells)}
    pos = np.empty(len(cells), dtype=np.int64)
    pos[order] = np.arange(len(cells))
    dims = [c[0] for c in cells]

    cols = []
    shp = tuple(np.asarray(s).shape)
    for k in order:
        dim, vs = cells[k]
        m = 0
        if dim > 0:
            cs = np.array([np.unravel_index(v, shp) for v in vs])
            for a in range(len(shp)):
                for val in np.unique(cs[:, a]):
                    sub = [v for c, v in zip(cs, vs) if c[a] == val]
                    if len(sub) == len(vs) // 2:
                        m ^= (1 << int(pos[vmap[frozenset(sub)]]))
        cols.append(m)

    low, pair_of = {}, []
    for j in range(len(cols)):
        col = cols[j]
        while col:
            p = col.bit_length() - 1
            if p in low:
                col ^= cols[low[p]]
            else:
                break
        if col:
            p = col.bit_length() - 1
            low[p] = j
            cols[j] = col
            pair_of.append((p, j))
    birth = {p for p, _ in pair_of}
    death = {j for _, j in pair_of}
    out = {}
    for p, j in pair_of:
        out.setdefault(dims[order[p]], []).append(
            (float(vals[order[p]]), float(vals[order[j]])))
    for k in range(len(order)):
        if k in birth or k in death:
            continue
        out.setdefault(dims[order[k]], []).append(
            (float(vals[order[k]]), float("inf")))
    return {d: sorted(v) for d, v in out.items()}


# --------------------------------------------------------------------------
#  bottleneck distance
# --------------------------------------------------------------------------
def bottleneck(D1, D2):
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import maximum_bipartite_matching

    D1 = [tuple(p) for p in D1]
    D2 = [tuple(p) for p in D2]
    # zero-persistence points are always matchable to the diagonal at zero cost
    D1 = [p for p in D1 if (not np.isfinite(p[1])) or (p[1] - p[0]) > 1e-12]
    D2 = [p for p in D2 if (not np.isfinite(p[1])) or (p[1] - p[0]) > 1e-12]
    finite = [x for p in D1 + D2 for x in p if np.isfinite(x)]
    M = (max(finite) * 10 + 1) if finite else 1.0

    def dd(p, q):
        b1, d1 = p; b2, d2 = q
        v1 = M if not np.isfinite(d1) else d1
        v2 = M if not np.isfinite(d2) else d2
        return max(abs(b1 - b2), abs(v1 - v2))

    def diag_ok(p, eps):
        b, d = p
        return np.isfinite(d) and (d - b) / 2.0 <= eps

    n1, n2 = len(D1), len(D2)
    if n1 == 0 and n2 == 0:
        return 0.0
    cands = {0.0}
    cands |= {abs(a - b) for p in D1 for q in D2 for a, b in zip(p, q)
              if np.isfinite(a) and np.isfinite(b)}
    cands |= {(d - b) / 2.0 for p in D1 + D2 for b, d in [p] if np.isfinite(d)}
    cands = sorted(cands)

    def feasible(eps):
        # left: the n1 points of D1 (each must be matched, to a point of D2 or
        # to its own diagonal); right: n2 points of D2 plus n1 diagonal slots.
        rows, cols = [], []
        for i, p in enumerate(D1):
            for j, q in enumerate(D2):
                if dd(p, q) <= eps:
                    rows.append(i); cols.append(j)
            if diag_ok(p, eps):
                rows.append(i); cols.append(n2 + i)
        g = csr_matrix((np.ones(len(rows)), (rows, cols)),
                       shape=(n1, n2 + n1))
        match = maximum_bipartite_matching(g, perm_type="row")
        m = np.asarray(match)
        if m.shape[0] == n2 + n1:      # column-indexed: row matched to each column
            pairs = [(int(r), j) for j, r in enumerate(m) if r >= 0]
        else:                           # row-indexed: column matched to each row
            pairs = [(i, int(c)) for i, c in enumerate(m) if c >= 0]
        if {r for r, _ in pairs} != set(range(n1)):
            return False
        used = {c for _, c in pairs}
        # any D2 point not matched to a D1 point must be droppable to the diagonal
        for j in range(n2):
            if j not in used and not diag_ok(D2[j], eps):
                return False
        return True

    lo, hi = 0, len(cands) - 1
    if not feasible(cands[hi]):
        return float("inf")
    while lo < hi:
        mid = (lo + hi) // 2
        if feasible(cands[mid]):
            hi = mid
        else:
            lo = mid + 1
    return float(cands[lo])


# --------------------------------------------------------------------------
#  scalar fields and summaries
# --------------------------------------------------------------------------
def norm01(s):
    s = np.asarray(s, float)
    lo, hi = float(s.min()), float(s.max())
    return (s - lo) / (hi - lo) if hi > lo else np.zeros_like(s)


def slice_from_npz(path):
    d = np.load(path)
    N = int(round(d["phi"].size ** (1 / 3)))
    phi = np.asarray(d["phi"], float).reshape(N, N, N)
    return phi[:, :, N // 2]


def synthetic_ring(n=64):
    y, x = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(x - c, y - c)
    return np.abs(r - n * 0.25)


def synthetic_smooth(n=64, seed=20261208):
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(seed)
    return gaussian_filter(rng.standard_normal((n, n)), sigma=2.0)


def summary(diag):
    fin = [p for p in diag if np.isfinite(p[1])]
    pos = [d - b for b, d in fin if (d - b) > 1e-12]
    return {
        "n_intervals": len(diag),
        "n_finite": len(fin),
        "n_essential": len(diag) - len(fin),
        "n_positive": len(pos),
        "total_persistence": float(sum(pos)),
        "max_persistence": float(max(pos, default=0.0)),
        "longest": sorted(round(x, 6) for x in pos)[-5:],
    }


def main():
    t0 = time.time()
    res = {"filtration": ("cubical lower-star: F(cell)=max vertex scalar; ties "
                          "by dimension then deterministic key"),
           "implementation": "GF(2) reduction, integer bitmask columns",
           "tests": {}}

    # ---- C2/C3 synthetic controls -------------------------------------
    n = 64
    ring = norm01(synthetic_ring(n))
    d_ring = persistence(cubical_cells((n, n)), ring)
    smooth = norm01(synthetic_smooth(n))
    d_smooth = persistence(cubical_cells((n, n)), smooth)
    lr = max((d - b for b, d in d_ring.get(1, []) if np.isfinite(d)), default=0.0)
    ls = max((d - b for b, d in d_smooth.get(1, []) if np.isfinite(d)), default=0.0)
    res["tests"]["C2_synthetic_ring"] = {
        "verdict": "ACCEPT" if lr >= 0.5 else "REJECT",
        "longest_H1": float(lr), "threshold": 0.5,
        "diagram": summary(d_ring.get(1, [])),
        "H0": summary(d_ring.get(0, [])),
    }
    res["tests"]["C3_synthetic_smooth"] = {
        "verdict": "ACCEPT" if ls <= 0.25 else "REJECT",
        "longest_H1": float(ls), "threshold": 0.25,
        "diagram": summary(d_smooth.get(1, [])),
    }

    # ---- C1 tie-break invariance --------------------------------------
    sl21 = norm01(slice_from_npz(os.path.join(FIELDS, "field_edge_N21.npz")))
    cells21 = cubical_cells(sl21.shape)
    base = persistence(cells21, sl21)
    boots = []
    for seed in (1, 2, 3, 4, 5):
        d = persistence(cells21, sl21, rng=np.random.default_rng(seed))
        boots.append({"seed": seed,
                      "bottleneck_H0": bottleneck(base.get(0, []), d.get(0, [])),
                      "bottleneck_H1": bottleneck(base.get(1, []), d.get(1, []))})
    ok1 = all(b["bottleneck_H0"] == 0.0 and b["bottleneck_H1"] == 0.0 for b in boots)
    res["tests"]["C1_tiebreak_invariance"] = {
        "verdict": "ACCEPT" if ok1 else "REJECT", "rows": boots,
        "base_H0": summary(base.get(0, [])), "base_H1": summary(base.get(1, [])),
    }

    # ---- C4 resolution: N=21 vs N=31 ----------------------------------
    sl31 = norm01(slice_from_npz(os.path.join(FIELDS, "field_edge_N31.npz")))
    d21 = persistence(cells21, sl21)
    d31 = persistence(cubical_cells(sl31.shape), sl31)
    b0 = bottleneck(d21.get(0, []), d31.get(0, []))
    b1 = bottleneck(d21.get(1, []), d31.get(1, []))
    s21h1 = summary(d21.get(1, []))
    s31h1 = summary(d31.get(1, []))
    res["tests"]["C4_resolution"] = {
        "verdict": ("STABIL (VAKUØS: begge H1-diagrammer trivielle)"
                    if (s21h1["n_positive"] == 0 and s31h1["n_positive"] == 0)
                    else ("STABIL" if (b0 <= 0.05 and b1 <= 0.05) else "SENSITIV")),
        "threshold": 0.05, "bottleneck_H0": b0, "bottleneck_H1": b1,
        "N21": {"H0": summary(d21.get(0, [])), "H1": s21h1},
        "N31": {"H0": summary(d31.get(0, [])), "H1": s31h1},
    }

    # ---- C5 boundary crop ---------------------------------------------
    N = sl21.shape[0]
    k = int(round((N - 1) * 0.1))
    crop = norm01(sl21[k:N - k, k:N - k])
    dc = persistence(cubical_cells(crop.shape), crop)
    b0c = bottleneck(d21.get(0, []), dc.get(0, []))
    b1c = bottleneck(d21.get(1, []), dc.get(1, []))
    sch1 = summary(dc.get(1, []))
    res["tests"]["C5_boundary_crop"] = {
        "verdict": ("STABIL (VAKUØS: begge H1-diagrammer trivielle)"
                    if (s21h1["n_positive"] == 0 and sch1["n_positive"] == 0)
                    else ("STABIL" if (b0c <= 0.05 and b1c <= 0.05) else "SENSITIV")),
        "threshold": 0.05, "crop_shape": list(crop.shape),
        "bottleneck_H0": b0c, "bottleneck_H1": b1c,
        "crop": {"H0": summary(dc.get(0, [])), "H1": sch1},
    }

    # ---- C6 open disc vs periodic torus -------------------------------
    dt = persistence(cubical_cells(sl21.shape, periodic=(True, True)), sl21)
    res["tests"]["C6_boundary_topology"] = {
        "verdict": "MÅLING",
        "open_disc": {"H0": summary(d21.get(0, [])), "H1": summary(d21.get(1, []))},
        "periodic_torus": {"H0": summary(dt.get(0, [])),
                           "H1": summary(dt.get(1, []))},
        "note": ("same scalar values, different complex: the boundary condition "
                 "changes the topology, so no Betti number is BC-independent"),
    }

    # ---- C7 3D subsample ----------------------------------------------
    d3 = np.load(os.path.join(FIELDS, "field_edge_N21.npz"))
    phi3 = norm01(np.asarray(d3["phi"], float).reshape(21, 21, 21)[::2, ::2, ::2])
    d3d = persistence(cubical_cells(phi3.shape), phi3)
    res["tests"]["C7_3d_subsample"] = {
        "verdict": "MÅLING", "shape": list(phi3.shape),
        "H0": summary(d3d.get(0, [])), "H1": summary(d3d.get(1, [])),
        "H2": summary(d3d.get(2, [])),
        "note": ("H2 classes are features of the sublevel sets of the potential "
                 "on a subsampled lattice, not physical cavities"),
    }

    res["seconds_total"] = time.time() - t0
    with open(os.path.join(OUT, "f1c.json"), "w") as fh:
        json.dump(res, fh, indent=2)
    print(json.dumps({k: v.get("verdict") for k, v in res["tests"].items()}, indent=2))
    print("seconds", round(res["seconds_total"], 2))


if __name__ == "__main__":
    main()
