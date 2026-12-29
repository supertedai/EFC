#!/usr/bin/env python3
"""Algebraic check of the Woodbury rewrite used in p5_celler.fit_models.

`p5_celler.fit_models` eliminates the face block with the Woodbury identity
instead of forming ``L - C D^-1 C^T``: that product is 9261 x 9261 dense
(686 MB) at N = 21 and killed the process with SIGKILL.  The earlier report
called the two paths "bit-identical on the control" without leaving a log.

This script measures the difference instead of asserting it.  On synthetic
complexes where the dense product *does* fit in memory (n = 10 and n = 40
nodes per side) it fits the same design matrix twice:

  * ``P5.fit_models``  - the Woodbury path that produced the p5 numbers,
  * ``fit_dense``      - a reference implementation that forms the full dense
                         Schur complement and solves it, with the same gauge
                         pinning and the same least-squares system.

and reports max |dphi|, max |da| and the held-out error of both.

Run with

    python3 fase11/verify_woodbury.py | tee fase11/logs/woodbury_dense_check.txt

Status: this checks the *algebra of the implementation*, not the physics.
"""
from __future__ import annotations

import os
import sys
import time

import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib_chain as L  # noqa: E402
import p5_celler as P5  # noqa: E402


def fit_dense(B1, faces, j, obs):
    """Dense reference: form L - C D^-1 C^T explicitly and solve."""
    B1o = B1[obs]
    jo = j[obs]
    Lm = np.asarray((B1o.T @ B1o).todense())
    b = np.asarray(B1o.T @ jo).ravel()
    pattern = sp.csr_matrix(Lm != 0)
    ncomp, labels = connected_components(pattern, directed=False)
    gauges = [int(np.flatnonzero(labels == c)[0]) for c in range(ncomp)]

    M = Lm.copy()
    for g in gauges:
        M[g, :] = 0.0
        M[:, g] = 0.0
        M[g, g] = 1.0
    b = b.copy()
    b[gauges] = 0.0
    x0 = np.linalg.solve(M, b)

    K = faces.shape[1]
    if K == 0:
        return x0, np.zeros(0)
    Qo = faces[obs]
    C = np.asarray(B1o.T @ Qo)
    C[gauges, :] = 0.0
    X = np.linalg.solve(M, C)
    D = Qo.T @ Qo
    G = D - C.T @ X
    a = np.linalg.solve(G, Qo.T @ jo - C.T @ x0)
    return x0 - X @ a, a


def spanning_forest(n_nodes, edges):
    """True for the edges of a BFS spanning forest (2D grid, unlike lib's 3D)."""
    adj = [[] for _ in range(n_nodes)]
    for e, (a, b) in enumerate(edges):
        adj[int(a)].append((int(b), e))
        adj[int(b)].append((int(a), e))
    seen = np.zeros(n_nodes, dtype=bool)
    in_tree = np.zeros(len(edges), dtype=bool)
    for root in range(n_nodes):
        if seen[root]:
            continue
        seen[root] = True
        stack = [root]
        while stack:
            u = stack.pop()
            for v, e in adj[u]:
                if not seen[v]:
                    seen[v] = True
                    in_tree[e] = True
                    stack.append(v)
    return in_tree


def one(n, K, seed=20261208, alpha=0.5, sigma=0.02):
    cx = L.build_cubical((n, n))
    B1 = sp.csr_matrix(cx["B1"]).T.tocsr()   # (n_edges, n_nodes)
    n_e = B1.shape[0]
    rng = np.random.default_rng(seed)

    phi_true = np.sin(np.pi * np.mgrid[0:n, 0:n][0] / (n - 1)).ravel()
    faces = np.asarray(cx["B2"][:, :K].todense())   # (n_edges, K) cycles
    cyc = faces.sum(axis=1)
    flow = np.asarray(B1 @ phi_true).ravel()
    flow = flow + alpha * cyc / np.linalg.norm(cyc)
    noise = rng.standard_normal(flow.size)
    flow = flow + sigma * np.linalg.norm(flow) / np.linalg.norm(noise) * noise

    tree = spanning_forest(B1.shape[1], cx["edges"])
    cand = np.flatnonzero(~tree)
    n_hold = int(round(0.20 * n_e))
    hold = np.sort(rng.permutation(cand)[:n_hold])
    obs = np.setdiff1d(np.arange(n_e), hold)

    t0 = time.time()
    phi_w, a_w = P5.fit_models(B1, faces, flow, obs)
    t_w = time.time() - t0
    t0 = time.time()
    phi_d, a_d = fit_dense(B1, faces, flow, obs)
    t_d = time.time() - t0

    e_w = P5.rel_error(flow[hold], P5.predict(B1, faces, phi_w, a_w, hold))
    e_d = P5.rel_error(flow[hold], P5.predict(B1, faces, phi_d, a_d, hold))
    return {
        "n": n, "K": K, "n_nodes": B1.shape[1], "n_edges": n_e,
        "max_abs_dphi": float(np.max(np.abs(phi_w - phi_d))),
        "rel_dphi": float(np.max(np.abs(phi_w - phi_d))
                          / max(np.max(np.abs(phi_d)), 1e-300)),
        "max_abs_da": float(np.max(np.abs(a_w - a_d))) if a_w.size else 0.0,
        "e_holdout_woodbury": e_w, "e_holdout_dense": e_d,
        "abs_de": float(abs(e_w - e_d)),
        "identical_bitwise_phi": bool(np.array_equal(phi_w, phi_d)),
        "identical_bitwise_a": bool(a_w.size and np.array_equal(a_w, a_d)),
        "seconds_woodbury": round(t_w, 2), "seconds_dense": round(t_d, 2),
    }


def main():
    print("Woodbury vs dense Schur elimination, same system, same gauge pinning")
    print(f"{'n':>4s} {'K':>3s} {'max|dphi|':>12s} {'rel dphi':>11s} "
          f"{'max|da|':>11s} {'e_wood':>12s} {'e_dense':>12s} "
          f"{'|de|':>9s} {'bitwise phi':>12s} {'bitwise a':>10s}")
    rows = []
    for n, K in ((10, 4), (10, 8), (40, 4), (40, 16)):
        r = one(n, K)
        rows.append(r)
        print(f"{r['n']:4d} {r['K']:3d} {r['max_abs_dphi']:12.3e} "
              f"{r['rel_dphi']:11.3e} {r['max_abs_da']:11.3e} "
              f"{r['e_holdout_woodbury']:12.8f} {r['e_holdout_dense']:12.8f} "
              f"{r['abs_de']:9.2e} {str(r['identical_bitwise_phi']):>12s} "
              f"{str(r['identical_bitwise_a']):>10s}")

    worst = max(r["rel_dphi"] for r in rows)
    worst_da = max(r["max_abs_da"] for r in rows)
    worst_de = max(r["abs_de"] for r in rows)
    print()
    print(f"worst relative |dphi| = {worst:.3e}; worst |da| = {worst_da:.3e}; "
          f"worst |de_holdout| = {worst_de:.3e}")
    print("bit-identical in floating point on every row: "
          f"{all(r['identical_bitwise_phi'] for r in rows)}")
    print()
    print("Reading: the two paths solve the same least-squares problem, and the")
    print("agreement is at the level shown above.  The phrase 'bit-identical'")
    print("in the earlier commit is downgraded to this measured number.")


if __name__ == "__main__":
    main()
