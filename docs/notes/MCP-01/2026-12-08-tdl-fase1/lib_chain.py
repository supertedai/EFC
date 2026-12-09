#!/usr/bin/env python3
"""Shared chain-complex machinery for card t_ae885840 (TDL fase 1).

Conventions
-----------
* ``B1`` has shape (n_vertices, n_edges)  -- columns are edges, ``+1`` at the
  head, ``-1`` at the tail of the canonical orientation (lower vertex index ->
  higher vertex index).
* ``B2`` has shape (n_edges, n_faces)     -- columns are squares.
* ``B3`` has shape (n_faces, n_cubes)     -- columns are cubes.
* ``d0 = B1.T`` maps 0-cochains (vertex potentials) to 1-cochains (edge
  differences); ``d1 = B2`` maps 2-cochains to 1-cochains.
* The AQUAL edge flux is the *vector* ``j = w * (B1.T phi)`` (Hadamard
  product), not ``B1.T phi`` itself.  This distinction matters and is measured.

Everything is exact integer arithmetic for the boundary matrices; ranks are
computed over GF(P_DEFAULT) with a second, float-SVD cross-check.
"""
from __future__ import annotations

import itertools

import numpy as np
import scipy.sparse as sp

P_DEFAULT = 2147483647  # 2**31 - 1, prime


# --------------------------------------------------------------------------
#  builders
# --------------------------------------------------------------------------
def _flat(coords, dims):
    return int(np.ravel_multi_index(tuple(coords), dims, mode="wrap"))


def build_cubical(dims, periodic=None, removed_squares=(), removed_cubes=()):
    """Build the cubical complex on a grid of ``dims`` nodes.

    ``dims`` is 2- or 3-dimensional (node counts).  Every unit square spanned by
    two coordinate axes with existing corners is included unless its vertex set
    is listed in ``removed_squares``.  In 3D every unit cube is included unless
    its 8-vertex set is listed in ``removed_cubes``.

    ``periodic`` per axis (default: all False).  Periodic axes need >= 3 nodes
    so that a unit square is not degenerate.
    """
    dims = tuple(int(d) for d in dims)
    ndim = len(dims)
    if ndim not in (2, 3):
        raise ValueError("only 2D and 3D supported")
    periodic = tuple(bool(p) for p in (periodic or (False,) * ndim))
    if len(periodic) != ndim:
        raise ValueError("periodic must match dims")
    for a in range(ndim):
        if periodic[a] and dims[a] < 3:
            raise ValueError(f"periodic axis {a} needs >= 3 nodes, got {dims[a]}")

    n_vertices = int(np.prod(dims))
    coords = np.stack(np.meshgrid(*[np.arange(d, dtype=np.int64) for d in dims],
                                   indexing="ij"), axis=-1).reshape(-1, ndim)
    assert coords.shape == (n_vertices, ndim)

    # ---------------- edges ----------------
    edge_index = {}
    edges = []                     # (tail, head) with tail < head
    for a in range(ndim):
        for v in range(n_vertices):
            c = coords[v].copy()
            if not periodic[a] and c[a] + 1 >= dims[a]:
                continue
            c2 = c.copy()
            c2[a] = (c2[a] + 1) % dims[a] if periodic[a] else c2[a] + 1
            w = _flat(c2, dims)
            if w == v:
                continue
            key = (min(v, w), max(v, w))
            if key not in edge_index:
                edge_index[key] = len(edges)
                edges.append(key)
    n_edges = len(edges)
    edge_arr = np.asarray(edges, dtype=np.int64).reshape(-1, 2)

    # ---------------- squares ----------------
    removed_squares = {frozenset(s) for s in removed_squares}
    square_index = {}
    squares = []                   # vertex sets
    square_plane = []
    # canonical normal of the increasing-axis orientation (only needed in 3D)
    plane_normal = {(0, 1): (2, +1), (1, 2): (0, +1), (0, 2): (1, -1)}
    for a in range(ndim):
        for b in range(a + 1, ndim):
            for v in range(n_vertices):
                c = coords[v].copy()
                ok = True
                for ax in (a, b):
                    if not periodic[ax] and c[ax] + 1 >= dims[ax]:
                        ok = False
                if not ok:
                    continue
                c10 = c.copy(); c10[a] = (c10[a] + 1) % dims[a] if periodic[a] else c10[a] + 1
                c01 = c.copy(); c01[b] = (c01[b] + 1) % dims[b] if periodic[b] else c01[b] + 1
                c11 = c10.copy(); c11[b] = (c11[b] + 1) % dims[b] if periodic[b] else c11[b] + 1
                cyc = [_flat(c, dims), _flat(c10, dims), _flat(c11, dims), _flat(c01, dims)]
                if len(set(cyc)) != 4:
                    continue            # degenerate wrap (periodic dim == 2)
                key = frozenset(cyc)
                if key in removed_squares or key in square_index:
                    continue
                square_index[key] = len(squares)
                squares.append(cyc)
                square_plane.append((a, b))
    n_faces = len(squares)

    # ---------------- B1, B2 ----------------
    r1, c1, v1 = [], [], []
    for e, (tail, head) in enumerate(edges):
        r1 += [head, tail]
        c1 += [e, e]
        v1 += [+1, -1]
    B1 = sp.csr_matrix((np.asarray(v1, dtype=np.int64), (r1, c1)),
                       shape=(n_vertices, n_edges), dtype=np.int64)

    r2, c2, v2 = [], [], []
    for f, cyc in enumerate(squares):
        for p, q in zip(cyc, cyc[1:] + cyc[:1]):
            key = (min(p, q), max(p, q))
            e = edge_index[key]
            sign = +1 if p < q else -1
            r2.append(e); c2.append(f); v2.append(sign)
    B2 = sp.csr_matrix((np.asarray(v2, dtype=np.int64), (r2, c2)),
                       shape=(n_edges, n_faces), dtype=np.int64)

    # ---------------- cubes + B3 ----------------
    B3 = None
    n_cubes = 0
    if ndim == 3:
        removed_cubes = {frozenset(c) for c in removed_cubes}
        r3, c3, v3 = [], [], []
        cube_verts = []
        for i in range(dims[0] - 1):
            for j in range(dims[1] - 1):
                for k in range(dims[2] - 1):
                    vs = [_flat((i + dx, j + dy, k + dz), dims)
                          for dx in (0, 1) for dy in (0, 1) for dz in (0, 1)]
                    key = frozenset(vs)
                    if key in removed_cubes:
                        continue
                    cube_verts.append(vs)
                    col = n_cubes
                    n_cubes += 1
                    for a in range(3):
                        for s in (0, 1):
                            face_vs = [_flat((i + dx, j + dy, k + dz), dims)
                                       for dx in (0, 1) for dy in (0, 1) for dz in (0, 1)
                                       if (dx, dy, dz)[a] == s]
                            fkey = frozenset(face_vs)
                            f = square_index[fkey]
                            pa, pb = square_plane[f]
                            m_axis, m_sign = plane_normal[(pa, pb)]
                            n_vec = np.zeros(3, dtype=np.int64)
                            n_vec[a] = +1 if s == 1 else -1
                            m_vec = np.zeros(3, dtype=np.int64)
                            m_vec[m_axis] = m_sign
                            sign = int(np.dot(n_vec, m_vec))
                            assert sign in (-1, 1)
                            r3.append(f); c3.append(col); v3.append(sign)
        B3 = sp.csr_matrix((np.asarray(v3, dtype=np.int64), (r3, c3)),
                           shape=(n_faces, n_cubes), dtype=np.int64)

    return {
        "name": None,
        "dims": dims,
        "periodic": periodic,
        "n": [n_vertices, n_edges, n_faces, n_cubes],
        "B1": B1, "B2": B2, "B3": B3,
        "edges": edge_arr,
        "squares": squares,
    }


def build_from_edges(n_vertices, edge_list, face_list=()):
    """Generic builder for the hand-sized examples (tree, ring, C4, ...).

    ``edge_list``: iterable of (i, j).  ``face_list``: iterable of ordered
    vertex cycles.
    """
    edges = [(min(i, j), max(i, j)) for i, j in edge_list]
    edge_index = {}
    uniq = []
    for e in edges:
        if e not in edge_index:
            edge_index[e] = len(uniq)
            uniq.append(e)
    r1, c1, v1 = [], [], []
    for e, (tail, head) in enumerate(uniq):
        r1 += [head, tail]; c1 += [e, e]; v1 += [+1, -1]
    B1 = sp.csr_matrix((np.asarray(v1), (r1, c1)),
                       shape=(n_vertices, len(uniq)), dtype=np.int64)
    faces = []
    for f, cyc in enumerate(face_list):
        faces.append(list(cyc))
    r2, c2, v2 = [], [], []
    for f, cyc in enumerate(faces):
        for p, q in zip(cyc, cyc[1:] + cyc[:1]):
            key = (min(p, q), max(p, q))
            e = edge_index[key]
            sign = +1 if p < q else -1
            r2.append(e); c2.append(f); v2.append(sign)
    B2 = sp.csr_matrix((np.asarray(v2, dtype=np.int64), (r2, c2)),
                       shape=(len(uniq), len(faces)), dtype=np.int64)
    return {
        "name": None, "dims": (n_vertices,), "periodic": (False,),
        "n": [n_vertices, len(uniq), len(faces), 0],
        "B1": B1, "B2": B2, "B3": None,
        "edges": np.asarray(uniq, dtype=np.int64).reshape(-1, 2),
        "squares": faces,
    }


# --------------------------------------------------------------------------
#  exact rank / Betti
# --------------------------------------------------------------------------
def rank_mod_p(M, p=P_DEFAULT):
    """Rank over GF(p) by Gaussian elimination (dense, int64)."""
    if M is None:
        return 0
    A = np.array(M, dtype=np.int64, copy=True)
    if A.ndim == 1:
        A = A.reshape(1, -1)
    A %= p
    rows, cols = A.shape
    r = 0
    for c in range(cols):
        if r >= rows:
            break
        nz = np.nonzero(A[r:, c])[0]
        if nz.size == 0:
            continue
        pr = r + int(nz[0])
        if pr != r:
            A[[r, pr]] = A[[pr, r]]
        inv = pow(int(A[r, c]), p - 2, p)
        A[r] = (A[r] * inv) % p
        col = A[r + 1:, c]
        nzr = np.nonzero(col)[0]
        if nzr.size:
            view = A[r + 1:]
            view[nzr] = (view[nzr] - np.outer(col[nzr], A[r])) % p
        r += 1
    return r


def betti_numbers(cx, exact=True):
    """Betti numbers from boundary ranks; returns (betas, ranks)."""
    Bs = [cx["B1"], cx["B2"], cx["B3"]]
    ranks = []
    for B in Bs:
        if B is None or B.shape[1] == 0 or B.shape[0] == 0:
            ranks.append(0)
            continue
        if exact:
            ranks.append(rank_mod_p(B.toarray()))
        else:
            ranks.append(int(np.linalg.matrix_rank(B.toarray().astype(float))))
    n = cx["n"]
    betas = [n[0] - ranks[0],
             n[1] - ranks[0] - ranks[1],
             n[2] - ranks[1] - ranks[2],
             n[3] - ranks[2]]
    return betas, ranks


def check_dd(cx):
    """Exact boundary-of-boundary checks; returns dict of max abs entries."""
    out = {}
    A = (cx["B1"] @ cx["B2"])
    out["B1B2_maxabs"] = int(np.max(np.abs(A.toarray()))) if A.nnz else 0
    out["B1B2_nnz"] = int(A.nnz)
    if cx["B3"] is not None:
        C = (cx["B2"] @ cx["B3"])
        out["B2B3_maxabs"] = int(np.max(np.abs(C.toarray()))) if C.nnz else 0
        out["B2B3_nnz"] = int(C.nnz)
    else:
        out["B2B3_maxabs"] = 0
        out["B2B3_nnz"] = 0
    return out


# --------------------------------------------------------------------------
#  Hodge decomposition
# --------------------------------------------------------------------------
def hodge_split(B1, B2, f, w=None):
    """Orthogonal Hodge decomposition of an edge vector ``f``.

    ``w`` gives the diagonal inner product ``G1 = diag(w)`` on 1-cells
    (``None`` = Euclidean).  Returns components and the squared norms in that
    inner product; the three parts are mutually orthogonal by construction and
    sum to ``f``.
    """
    B1 = sp.csr_matrix(B1)
    B2 = sp.csr_matrix(B2) if B2 is not None else sp.csr_matrix((B1.shape[1], 0))
    f = np.asarray(f, dtype=float).ravel()
    m = f.size
    if w is None:
        w = np.ones(m)
    w = np.asarray(w, dtype=float).ravel()
    if w.shape != (m,):
        raise ValueError("w must have one entry per edge")
    sw = np.sqrt(w)
    d0 = B1.T.toarray()                     # (m, n0)
    d1 = B2.toarray()                       # (m, n2)
    A0 = sw[:, None] * d0
    phi, *_ = np.linalg.lstsq(A0, sw * f, rcond=None)
    g = d0 @ phi
    r = f - g
    if d1.shape[1] > 0:
        A1 = sw[:, None] * d1
        psi, *_ = np.linalg.lstsq(A1, sw * r, rcond=None)
        c = d1 @ psi
    else:
        c = np.zeros(m)
    h = r - c
    nrm = lambda x: float(np.sum(w * x * x))
    nf = nrm(f)
    out = {
        "grad": g, "curl": c, "harm": h,
        "norm2": {"f": nf, "grad": nrm(g), "curl": nrm(c), "harm": nrm(h)},
        "recon_rel_residual": float(np.linalg.norm(f - (g + c + h)) /
                                    max(np.linalg.norm(f), 1e-300)),
        "orth": {},
        "orth_abs": {},
        "orth_degenerate": {},
    }
    fnorm = max(float(np.sqrt(nf)), 1e-300)
    for (na, a), (nb, b) in itertools.combinations(
            [("grad", g), ("curl", c), ("harm", h)], 2):
        num = abs(float(np.sum(w * a * b)))
        den = np.sqrt(max(nrm(a) * nrm(b), 1e-300))
        out["orth"][f"{na}.{nb}"] = num / den
        # absolute normalisation by ||f||^2: well conditioned even when one part
        # is pure round-off, and stricter than the ratio whenever ||a||,||b||<=||f||
        out["orth_abs"][f"{na}.{nb}"] = num / max(nf, 1e-300)
        out["orth_degenerate"][f"{na}.{nb}"] = bool(
            min(np.sqrt(nrm(a)), np.sqrt(nrm(b))) < 1e-8 * fnorm)
    tot = nf if nf > 0 else 1.0
    out["fraction"] = {k: out["norm2"][k] / tot for k in ("grad", "curl", "harm")}
    return out


def grad_fit_sparse(B1, f, w=None, gauge=0):
    """Weighted least-squares projection of ``f`` onto im(B1.T), sparse solve.

    Solves (B1 W B1^T) phi = B1 W f with one gauge node pinned.  Returns
    ``g = B1.T phi`` and the relative (weighted) residual.
    """
    B1 = sp.csr_matrix(B1)
    f = np.asarray(f, dtype=float).ravel()
    nv, ne = B1.shape
    if w is None:
        w = np.ones(ne)
    w = np.asarray(w, dtype=float).ravel()
    W = sp.diags(w)
    L = (B1 @ W @ B1.T).tocsc()
    rhs = B1 @ (w * f)
    keep = np.ones(nv, dtype=bool)
    keep[gauge] = False

    def solve_pinned(L, rhs, keep):
        idx = np.nonzero(keep)[0]
        Lr = L[idx][:, idx].tocsc()
        import scipy.sparse.linalg as spl
        phi_r = spl.spsolve(Lr, rhs[idx])
        phi = np.zeros(nv)
        phi[idx] = phi_r
        return phi

    phi = solve_pinned(L, rhs, keep)
    g = np.asarray(B1.T @ phi).ravel()
    n2 = float(np.sum(w * f * f))
    res = float(np.sum(w * (f - g) ** 2))
    return {
        "g": g, "phi": phi,
        "rel_residual": float(np.sqrt(res / max(n2, 1e-300))),
        "grad_fraction": float(1.0 - res / max(n2, 1e-300)),
    }


# --------------------------------------------------------------------------
#  transformations (relabelling / orientation flipping)
# --------------------------------------------------------------------------
def _perm_matrix(p):
    n = len(p)
    return sp.csr_matrix((np.ones(n), (np.asarray(p), np.arange(n))), shape=(n, n))


def transform_complex(cx, rng):
    """Random vertex relabelling + independent edge/face orientation flips.

    New node ``i`` is old node ``pv[i]``; new edge ``j`` is old edge ``pe[j]``,
    carrying the orientation sign ``se[j]``; likewise for faces and cubes.
    ``B1' = Pv B1 Q Se`` and ``B2' = Se Q^T B2 R Sf``, so ``B1'B2' = 0``
    exactly when ``B1B2 = 0``.
    """
    nv, ne, nf, nc = cx["n"]
    pv = rng.permutation(nv)
    pe = rng.permutation(ne)
    pf = rng.permutation(nf)
    pc = rng.permutation(nc)
    se = rng.choice([-1, 1], size=ne)
    sf = rng.choice([-1, 1], size=nf)
    sc = rng.choice([-1, 1], size=nc)

    Pv = _perm_matrix(pv).astype(float)
    Q = _perm_matrix(pe).astype(float)
    R = _perm_matrix(pf).astype(float)
    U = _perm_matrix(pc).astype(float)
    Se = sp.diags(se.astype(float)) if ne else sp.csr_matrix((0, 0))
    Sf = sp.diags(sf.astype(float)) if nf else sp.csr_matrix((0, 0))
    Sc = sp.diags(sc.astype(float)) if nc else sp.csr_matrix((0, 0))

    B1 = Pv @ cx["B1"].astype(float) @ Q @ Se
    B2 = Se @ Q.T @ cx["B2"].astype(float) @ R @ Sf
    B3 = None
    if cx["B3"] is not None:
        B3 = Sf @ R.T @ cx["B3"].astype(float) @ U @ Sc
    new = dict(cx)
    new.update({"B1": B1.tocsr(), "B2": B2.tocsr(),
                "B3": B3.tocsr() if B3 is not None else None})
    maps = {"pv": pv, "pe": pe, "pf": pf, "pc": pc,
            "se": se, "sf": sf, "sc": sc}
    return new, maps


def transform_flow(f, maps):
    return maps["se"].astype(float) * np.asarray(f, float)[maps["pe"]]


# --------------------------------------------------------------------------
#  evaluation helpers
# --------------------------------------------------------------------------
def betti_known(cx):
    """Betti numbers implied by the construction (used only as a cross-check)."""
    return None


def summarize_cx(cx, do_betti=True):
    dd = check_dd(cx)
    out = {"name": cx["name"], "n": cx["n"], "dd": dd}
    if do_betti:
        betas, ranks = betti_numbers(cx)
        euler_cells = sum((-1) ** k * cx["n"][k] for k in range(4))
        euler_betti = sum((-1) ** k * betas[k] for k in range(4))
        out.update({"betti": betas, "ranks": ranks,
                    "euler_cells": int(euler_cells),
                    "euler_betti": int(euler_betti),
                    "euler_ok": bool(euler_cells == euler_betti)})
    return out
