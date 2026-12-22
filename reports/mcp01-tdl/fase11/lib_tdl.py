#!/usr/bin/env python3
"""Shared library for MCP-01/02 TDL phase 1.1 (card t_3f251f83).

Three things live here and nothing else:

1. ``cubical_cells`` / ``filtration_order`` / ``persistence`` -- copied
   unchanged from phase 1 (``f1c_persistent.py``, sha256 7e7f5de1...), so the
   object being re-tested is the same object phase 1 tested.
2. ``betti_curve`` -- an INDEPENDENT check of the same diagram: Euler
   characteristic plus union-find on the sublevel complex.  It shares no code
   path with the GF(2) column reduction, so agreement is evidence about the
   implementation, not a restatement of it.
3. ``B1_from_edges`` / ``B2_from_faces`` / ``flux`` -- the chain-complex pieces
   and the constitutive flux ``j = w * dPhi / h`` used by the flux arms.

Status codes follow ``efc-premise-default``: everything computed here from the
pinned solver is DERIVED, never VERIFIED.
"""
from __future__ import annotations

import itertools

import numpy as np
import scipy.sparse as sp


# --------------------------------------------------------------------------
#  1. cubical cells -- identical to phase 1 f1c_persistent.py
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
#  2. independent Betti curve (Euler characteristic + union-find)
# --------------------------------------------------------------------------
class _DSU:
    def __init__(self, n):
        self.p = np.arange(n)
        self.rank = np.zeros(n, dtype=np.int8)

    def find(self, a):
        p = self.p
        root = a
        while p[root] != root:
            root = p[root]
        while p[a] != root:          # path compression
            p[a], a = root, p[a]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.p[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True


def betti_curve(cells, s):
    """beta_0, chi and beta_1 for every distinct filtration level.

    ``beta_1 = beta_0 - chi`` with ``chi = V - E + F``.  beta_2 = 0 for every
    proper sublevel set of a rectangular 2D grid: a 2-cycle would need a closed
    surface, which a planar cubical complex cannot contain.  Only dims 0/1/2
    are handled (2D fields).

    Returns dict with ``levels`` (ascending distinct cell values), ``beta0``,
    ``chi``, ``beta1``.
    """
    flat = np.asarray(s, float).ravel()
    vals = np.array([np.max(flat[v]) for _, v in cells])
    dims = np.array([c[0] for c in cells])
    if dims.max() > 2:
        raise ValueError("betti_curve handles 2D complexes only")

    levels = np.unique(vals)
    # per level: how many cells of each dim have appeared
    counts = {}
    for d in (0, 1, 2):
        v = np.sort(vals[dims == d])
        counts[d] = np.searchsorted(v, levels, side="right")
    chi = counts[0] - counts[1] + counts[2]

    # union-find sweep: vertices appear at their own value, edges at max endpoint
    order_v = np.argsort(vals[dims == 0], kind="stable")
    order_e = np.argsort(vals[dims == 1], kind="stable")
    v_val = vals[dims == 0][order_v]
    e_val = vals[dims == 1][order_e]
    # vertex/edge identity: cell index inside its own dimension
    vidx = np.flatnonzero(dims == 0)[order_v]
    eidx = np.flatnonzero(dims == 1)[order_e]

    dsu = _DSU(len(vidx))
    vpos = {int(global_i): k for k, global_i in enumerate(vidx)}
    comps = 0
    iv = ie = 0
    beta0 = np.zeros(len(levels), dtype=np.int64)
    for li, t in enumerate(levels):
        while iv < len(vidx) and v_val[iv] <= t:
            dsu.find(iv)
            comps += 1
            iv += 1
        while ie < len(eidx) and e_val[ie] <= t:
            vs = cells[eidx[ie]][1]
            a = vpos[int(vs[0])]
            b = vpos[int(vs[1])]
            if dsu.union(a, b):
                comps -= 1
            ie += 1
        beta0[li] = comps
    beta1 = beta0 - chi
    return {"levels": levels, "beta0": beta0, "chi": chi, "beta1": beta1}


def alive_curve(diagram, levels):
    """Number of classes alive on [birth, death) at each level."""
    n = np.zeros(len(levels), dtype=np.int64)
    for b, d in diagram:
        i0 = int(np.searchsorted(levels, b, side="left"))
        if np.isfinite(d):
            i1 = int(np.searchsorted(levels, d, side="left"))
        else:
            i1 = len(levels)
        if i1 > i0:
            n[i0:i1] += 1
    return n


def check_betti_identity(cells, s, diagram_h1):
    """Compare the GF(2) diagram against the independent Betti curve."""
    bc = betti_curve(cells, s)
    alive = alive_curve(diagram_h1, bc["levels"])
    diff = alive - bc["beta1"]
    worst = int(np.max(np.abs(diff))) if diff.size else 0
    return {
        "levels": int(len(bc["levels"])),
        "max_abs_diff": worst,
        "n_levels_mismatched": int(np.count_nonzero(diff)),
        "first_mismatch": (
            None if worst == 0 else {
                "level": float(bc["levels"][int(np.argmax(np.abs(diff)))]),
                "alive_diagram": int(alive[int(np.argmax(np.abs(diff)))]),
                "beta1_independent": int(bc["beta1"][int(np.argmax(np.abs(diff)))]),
            }),
        "beta1_max": int(bc["beta1"].max()) if bc["beta1"].size else 0,
        "beta1_sum": int(bc["beta1"].sum()),
    }


# --------------------------------------------------------------------------
#  3. chain complex pieces and the constitutive flux
# --------------------------------------------------------------------------
def B1_from_edges(n_nodes, edge_i, edge_j):
    """Boundary of a 1-chain: B1 @ phi = phi_j - phi_i (rows = edges)."""
    ei = np.asarray(edge_i, np.int64)
    ej = np.asarray(edge_j, np.int64)
    m = ei.size
    rows = np.concatenate([np.arange(m), np.arange(m)])
    cols = np.concatenate([ej, ei])
    vals = np.concatenate([np.ones(m), -np.ones(m)])
    return sp.csr_matrix((vals, (rows, cols)), shape=(m, n_nodes))


def B2_from_faces(shape, edge_index):
    """Boundary of a 2-chain on a cubical 3D grid (rows = edges, cols = faces).

    ``edge_index`` maps (min_node, max_node) -> canonical edge row.  Each face
    is the closed 4-edge loop (i,j) -> (i+1,j) -> (i+1,j+1) -> (i,j+1) -> (i,j)
    in the (a,b) plane, oriented +.  The span is all that is used; the sign
    convention only has to give B1 @ B2 = 0, which is asserted by the caller.
    """
    shape = tuple(int(x) for x in shape)
    N = shape[0]
    flat = lambda i, j, k: (i * N + j) * N + k
    rows, cols, vals = [], [], []
    col = 0
    for a, b in itertools.combinations(range(3), 2):
        for i in range(shape[0] - 1):
            for j in range(shape[1] - 1):
                for k in range(shape[2] - 1):
                    idx = [i, j, k]
                    p00 = list(idx)
                    p10 = list(idx); p10[a] += 1
                    p11 = list(idx); p11[a] += 1; p11[b] += 1
                    p01 = list(idx); p01[b] += 1
                    loop = [flat(*p00), flat(*p10), flat(*p11), flat(*p01)]
                    for u, v, sgn in zip(loop, loop[1:] + loop[:1],
                                         (+1, +1, -1, -1)):
                        key = (min(u, v), max(u, v))
                        e = edge_index[key]
                        rows.append(e)
                        cols.append(col)
                        vals.append(sgn)
                    col += 1
    return sp.csr_matrix((vals, (rows, cols)),
                         shape=(len(edge_index), col))


def face_cycles_from_cells(cells2, shape, edge_index):
    """Same 2-cells, enumerated from ``cubical_cells`` vertex sets."""
    raise NotImplementedError  # kept explicit: B2_from_faces is the one used


def flux(phi, w, edge_i, edge_j, h):
    """j_e = w_e * (phi_j - phi_i) / h  (DERIVED from the constitutive law)."""
    return np.asarray(w, float) * (phi[edge_j] - phi[edge_i]) / h


def coexact_fraction(B1, j, w_metric=None):
    """Fraction of ``j`` outside im(B1^T) in the chosen inner product.

    ``B1`` is the gradient operator (rows = edges, shape (n_edges, n_nodes)),
    i.e. ``dphi = B1 @ phi``.  ``lib_chain.grad_fit_sparse`` wants its transpose
    (the coboundary matrix), so it is transposed here once.
    """
    import os
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    from lib_chain import grad_fit_sparse
    fit = grad_fit_sparse(sp.csr_matrix(B1).T.tocsr(), j, w=w_metric)
    return {
        "grad_fraction": fit["grad_fraction"],
        "coexact_fraction": 1.0 - fit["grad_fraction"],
        "rel_residual": fit["rel_residual"],
        "grad_part": fit["g"],
    }


def norm01(s):
    s = np.asarray(s, float)
    lo, hi = float(s.min()), float(s.max())
    return (s - lo) / (hi - lo) if hi > lo else np.zeros_like(s)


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
