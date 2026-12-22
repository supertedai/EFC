#!/usr/bin/env python3
"""Structural check behind the "bit-identical" hold-out errors in §5.2.

Why this exists
---------------
At K = 1 and K = 4 the C_K and G arms give *identical* held-out errors on the
`eight` (a0 = 2, edge) realisation.  That is not a coincidence of the data: it
is algebra.

`fit_models` forms ``C = B1o^T Qo`` (p5_celler.py:121-129), the divergence of
each selected face cycle restricted to the OBSERVED edges.  A face whose four
edges are all observed has a cycle boundary that is divergence-free (dd = 0),
so its column of ``C`` is exactly zero.  With ``C = 0`` the potential block of
the fit does not move and the face column is zero on every held-out edge, so
the prediction on the held-out edges is the G-arm prediction *exactly* - not
approximately.

This script measures that, per realisation: how many of the 16 selected faces
have a hidden edge, and the exact column norms of ``C``.  It also re-fits the
four a0 = 2 test realisations at K = 1 and K = 16 to show that the reported
errors reproduce.

Writes nothing except stdout; run as

    python3 fase11/p5b_structural.py | tee fase11/logs/p5b_structural.txt
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib_flux as F  # noqa: E402
import lib_tdl as T  # noqa: E402
import p5_celler as P5  # noqa: E402

OUT = os.path.join(HERE, "out")


def split(d, idx):
    """Reproduce p5_celler.main()'s hold-out split exactly."""
    n_edges = d["n_edges"]
    rng = np.random.default_rng(P5.SEED + idx)
    tree = P5.spanning_tree_mask(d["N"], d["edge_i"], d["edge_j"])
    cand = np.flatnonzero(~tree)
    n_hold = int(round(P5.HOLDOUT_FRACTION * n_edges))
    hold = np.sort(rng.permutation(cand)[:n_hold])
    obs = np.setdiff1d(np.arange(n_edges), hold)
    mask = np.zeros(n_edges, dtype=bool)
    mask[hold] = True
    return obs, hold, mask


def main():
    p2 = json.load(open(os.path.join(OUT, "p2.json")))
    rows = [r for r in p2["rows"] if not r["variant"]]
    p5 = json.load(open(os.path.join(OUT, "p5.json")))
    chosen = p5["selected_faces"]
    print(f"selected faces (from p5.json): {chosen}")
    print(f"{'source':9s} {'a0':4s} {'mode':5s} {'K':>3s} "
          f"{'faces_with_hidden_edge':>23s} {'max|C col|':>12s} "
          f"{'cols_exactly_0':>14s} {'hid&0':>6s} {'nohid&!0':>8s}")
    summary = []
    for idx, r in enumerate(rows):
        d, B1, B2 = P5.load_realisation(r)
        obs, hold, held = split(d, idx)
        B1o = B1[obs].tocsc()
        for K in P5.KS:
            face_edges = [np.asarray(B2[:, c].nonzero()[0], dtype=int)
                          for c in chosen[:K]]
            Qcols = [np.asarray(B2[:, c].todense(), dtype=float).ravel()
                     for c in chosen[:K]]
            Q = np.column_stack(Qcols) if Qcols else np.zeros((B1.shape[0], 0))
            Qo = Q[obs]
            C = np.asarray(B1o.T @ Qo)
            colnorm = np.max(np.abs(C)) if C.size else 0.0
            n_hidden = sum(1 for e_ in face_edges if np.any(held[e_]))
            colzero = np.all(C == 0.0, axis=0) if C.size else np.zeros(0, bool)
            n_zero = int(np.sum(colzero))
            ex_hidden_zero = [int(c) for c, e_, z in
                              zip(chosen[:K], face_edges, colzero)
                              if np.any(held[e_]) and z]
            ex_nohidden_nonzero = [int(c) for c, e_, z in
                                   zip(chosen[:K], face_edges, colzero)
                                   if not np.any(held[e_]) and not z]
            print(f"{r['source']:9s} {r['a0']:<4g} {r['mode']:5s} {K:3d} "
                  f"{n_hidden:23d} {colnorm:12.3e} {n_zero:14d} "
                  f"{len(ex_hidden_zero):6d} {len(ex_nohidden_nonzero):6d}")
            summary.append({"source": r["source"], "a0": r["a0"],
                            "mode": r["mode"], "K": K,
                            "faces_with_hidden_edge": int(n_hidden),
                            "max_abs_C_column": float(colnorm),
                            "columns_exactly_zero": n_zero,
                            "hidden_but_zero": ex_hidden_zero,
                            "no_hidden_but_nonzero": ex_nohidden_nonzero})

    print()
    print("The identity the table shows: a selected face with no hidden edge")
    print("contributes an exactly zero column to C = B1o^T Qo, so it cannot")
    print("change the potential block and is zero on the held-out edges:")
    print("the C_K and G predictions coincide exactly, per face.")
    viol = [s for s in summary if s["no_hidden_but_nonzero"]]
    print(f"faces with no hidden edge but a NON-zero C column: {len(viol)}")
    print(f"faces with a hidden edge and an exactly zero C column "
          f"(all four edges hidden): "
          f"{sum(len(s['hidden_but_zero']) for s in summary)}")

    # ---- reproduce the reported errors at K = 1 and K = 16 ----------------
    print()
    print("re-fit of the four a0 = 2 test realisations (checks the claim that")
    print("the numbers in the report reproduce, and that K = 16 is not equal):")
    print(f"{'source':9s} {'mode':5s} {'K':>3s} {'e_G':>18s} {'e_C_K':>18s} "
          f"{'e_C_rand':>18s} {'e_C_K - e_G':>13s}")
    for idx, r in enumerate(rows):
        if r["split"] != "test" or abs(r["a0"] - 2.0) > 1e-12:
            continue
        d, B1, B2 = P5.load_realisation(r)
        j = d["j"]
        obs, hold, _ = split(d, idx)
        phi, _ = P5.fit_models(B1, np.zeros((B1.shape[0], 0)), j, obs)
        e_g = P5.rel_error(j[hold], P5.predict(B1, np.zeros((B1.shape[0], 0)),
                                               phi, np.zeros(0), hold))
        for K in (1, 16):
            QK = np.column_stack([np.asarray(B2[:, c].todense(),
                                             dtype=float).ravel()
                                  for c in chosen[:K]])
            phi, a = P5.fit_models(B1, QK, j, obs)
            e_k = P5.rel_error(j[hold], P5.predict(B1, QK, phi, a, hold))
            rng = np.random.default_rng(P5.SEED + 991 + K)
            rnd = rng.choice(B2.shape[1], size=K, replace=False)
            QR = np.column_stack([np.asarray(B2[:, c].todense(),
                                             dtype=float).ravel() for c in rnd])
            QR, _ = np.linalg.qr(QR)
            phi, a = P5.fit_models(B1, QR, j, obs)
            e_r = P5.rel_error(j[hold], P5.predict(B1, QR, phi, a, hold))
            print(f"{r['source']:9s} {r['mode']:5s} {K:3d} {e_g:18.12f} "
                  f"{e_k:18.12f} {e_r:18.12f} {e_k - e_g:13.2e}")


if __name__ == "__main__":
    main()
