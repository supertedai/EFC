#!/usr/bin/env python3
"""Controlled Graph-AQUAL reconciliation matrix (card t_d73cba46).

Implements ONE solver path with two constitutive modes on the same graph,
source, boundary and iteration scheme:

  * ``edge`` : w_ij = mu( |Phi_i - Phi_j| / (a0 * h) )        [DOI 31348411 eq. 4/6,
               legacy kernel `weighted_laplacian`]
  * ``face`` : w_ij = mu( |0.5*(grad_i + grad_j)| / a0 )     [KT6, merged kernel]

Flux always uses the directional edge difference (Phi_j - Phi_i)/h, exactly as
both reference implementations do. The only row-to-row difference is the
constitutive argument.

Observables are measured from the same solved field under two masks (cubic /
inscribed sphere) and two gradient conventions (O1 legacy doubled vector, O2
centered physical gradient). The protocol is frozen in ../00-PROTOCOL-FROZEN.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import time

import numpy as np
import scipy
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))

import lifecycle  # noqa: E402  (same directory: harness/lifecycle.py)
from kernel.aqual import mu_standard  # noqa: E402
from kernel.observables import measure_prefactor_C, measure_slope  # noqa: E402

MU_FLOOR = 1e-6


def _write_new(path, payload):
    """Write a JSON payload, refusing to overwrite an existing file.

    Addendum A7: no raw output may be replaced. Re-runs must archive the
    previous file first, so the cell-to-invocation mapping stays decidable.
    """
    if os.path.exists(path):
        raise FileExistsError(
            f"refusing to overwrite {path}: move the existing file to raw/archive/ first "
            "(addendum A7: no raw output is overwritten)")
    with open(path, "x") as fh:
        json.dump(payload, fh, indent=2)

# ---------------------------------------------------------------- lattice -----


class Lattice:
    """Cubic lattice with precomputed neighbour tables (kernel index order)."""

    def __init__(self, N: int, h: float):
        if N < 3 or h <= 0:
            raise ValueError("N >= 3 and h > 0 required")
        self.N = int(N)
        self.h = float(h)
        self.n = N ** 3
        grid = np.arange(self.n, dtype=np.int64).reshape(N, N, N)
        coords = np.stack(
            np.meshgrid(
                np.arange(N), np.arange(N), np.arange(N), indexing="ij"
            ),
            axis=-1,
        ).astype(float)
        self.coords = coords
        center = (N - 1) * h / 2.0
        self.pos = coords.reshape(-1, 3) * h - center
        self.r = np.linalg.norm(self.pos, axis=1)
        self.flat_index = grid.reshape(-1)

        # neighbour index tables: -1 where the neighbour does not exist
        self.plus = np.full((3, self.n), -1, dtype=np.int64)
        self.minus = np.full((3, self.n), -1, dtype=np.int64)
        for axis in range(3):
            p = np.full((N, N, N), -1, dtype=np.int64)
            m = np.full((N, N, N), -1, dtype=np.int64)
            src = [slice(None)] * 3
            dst = [slice(None)] * 3
            src[axis] = slice(0, N - 1)
            dst[axis] = slice(1, N)
            p[tuple(src)] = grid[tuple(dst)]
            m[tuple(dst)] = grid[tuple(src)]
            self.plus[axis] = p.reshape(-1)
            self.minus[axis] = m.reshape(-1)

        # undirected edge list (i < j), built axis by axis
        ei, ej = [], []
        for axis in range(3):
            i = np.flatnonzero(self.plus[axis] >= 0)
            j = self.plus[axis][i]
            ei.append(i)
            ej.append(j)
        self.edge_i = np.concatenate(ei)
        self.edge_j = np.concatenate(ej)
        self.n_edges = int(self.edge_i.size)
        deg = np.zeros(self.n, dtype=np.int64)
        np.add.at(deg, self.edge_i, 1)
        np.add.at(deg, self.edge_j, 1)
        self.degree = deg


def gradient_centered(lat: Lattice, phi: np.ndarray):
    """O2: centered physical gradient (kernel `discrete_gradient` semantics)."""
    h = lat.h
    phi = np.asarray(phi, dtype=float)
    grad = np.zeros((lat.n, 3), dtype=float)
    for axis in range(3):
        p = lat.plus[axis]
        m = lat.minus[axis]
        has_p = p >= 0
        has_m = m >= 0
        both = has_p & has_m
        gp = np.where(has_p, phi[np.where(has_p, p, 0)], 0.0)
        gm = np.where(has_m, phi[np.where(has_m, m, 0)], 0.0)
        val = np.zeros(lat.n, dtype=float)
        val[both] = (gp[both] - gm[both]) / (2.0 * h)
        only_p = has_p & ~has_m
        val[only_p] = (gp[only_p] - phi[only_p]) / h
        only_m = has_m & ~has_p
        val[only_m] = (phi[only_m] - gm[only_m]) / h
        grad[:, axis] = val
    return grad, np.linalg.norm(grad, axis=1)


def gradient_legacy(lat: Lattice, phi: np.ndarray):
    """O1: the kernel's committed `discrete_gradient` (== -2*grad(Phi) inside)."""
    h = lat.h
    phi = np.asarray(phi, dtype=float)
    grad = np.zeros((lat.n, 3), dtype=float)
    for axis in range(3):
        p = lat.plus[axis]
        m = lat.minus[axis]
        has_p = p >= 0
        has_m = m >= 0
        both = has_p & has_m
        gp = np.where(has_p, phi[np.where(has_p, p, 0)], 0.0)
        gm = np.where(has_m, phi[np.where(has_m, m, 0)], 0.0)
        val = np.zeros(lat.n, dtype=float)
        # both: (phi_i - phi_p)*h/h^2 + (phi_i - phi_m)*(-h)/h^2
        val[both] = (gm[both] - gp[both]) / h
        only_p = has_p & ~has_m
        val[only_p] = (phi[only_p] - gp[only_p]) / h
        only_m = has_m & ~has_p
        val[only_m] = (gm[only_m] - phi[only_m]) / h
        grad[:, axis] = val
    return grad, np.linalg.norm(grad, axis=1)


# --------------------------------------------------------------- operators ----


def face_weights(lat: Lattice, grad: np.ndarray, a0: float):
    """mu(|0.5*(grad_i + grad_j)| / a0) per undirected edge (KT6)."""
    g_face = 0.5 * (grad[lat.edge_i] + grad[lat.edge_j])
    norm = np.linalg.norm(g_face, axis=1)
    return np.maximum(mu_standard(norm / a0), MU_FLOOR), norm


def edge_weights(lat: Lattice, phi: np.ndarray, a0: float):
    """mu(|Phi_i - Phi_j| / (a0*h)) per undirected edge (DOI eq. 4)."""
    dphi = np.abs(phi[lat.edge_i] - phi[lat.edge_j])
    return np.maximum(mu_standard(dphi / (a0 * lat.h)), MU_FLOOR), dphi / lat.h


def assemble(lat: Lattice, boundary: np.ndarray, w: np.ndarray):
    """Weighted graph Laplacian with identity rows on the Dirichlet mask."""
    rows, cols, vals = [], [], []
    keep = ~boundary[lat.edge_i]
    rows.append(lat.edge_i[keep])
    cols.append(lat.edge_j[keep])
    vals.append(-w[keep])
    keep = ~boundary[lat.edge_j]
    rows.append(lat.edge_j[keep])
    cols.append(lat.edge_i[keep])
    vals.append(-w[keep])
    diag = np.zeros(lat.n, dtype=float)
    np.add.at(diag, lat.edge_i[~boundary[lat.edge_i]], w[~boundary[lat.edge_i]])
    np.add.at(diag, lat.edge_j[~boundary[lat.edge_j]], w[~boundary[lat.edge_j]])
    diag[boundary] = 1.0
    rows = np.concatenate(rows + [np.arange(lat.n)])
    cols = np.concatenate(cols + [np.arange(lat.n)])
    vals = np.concatenate(vals + [diag])
    return coo_matrix((vals, (rows, cols)), shape=(lat.n, lat.n)).tocsr()


def laplacian_apply(lat: Lattice, boundary: np.ndarray, w: np.ndarray, phi: np.ndarray):
    """Residual L_w phi on interior rows only (boundary rows excluded)."""
    out = np.zeros(lat.n, dtype=float)
    contrib = w * (phi[lat.edge_i] - phi[lat.edge_j])
    np.add.at(out, lat.edge_i, contrib)
    np.add.at(out, lat.edge_j, -contrib)
    out[boundary] = 0.0
    return out


# ---------------------------------------------------------------- solver -----


def solve_field(lat: Lattice, rho: np.ndarray, boundary: np.ndarray, G_eff: float,
                a0: float, mode: str, max_iter: int = 500, tol: float = 1e-4,
                damping: float = 0.3, journal: list | None = None,
                journal_path: str | None = None, progress: bool = False):
    """Solve div(mu grad Phi) = 4 pi G rho on the graph by damped Picard.

    ``journal_path`` (addendum A7 / owner decision item 2) receives one JSON
    line per iteration, flushed immediately: incremental evidence that also
    serves as the solver heartbeat. The file is write-once (``x`` mode).
    """
    if mode not in ("edge", "face"):
        raise ValueError("mode must be 'edge' or 'face'")
    h = lat.h
    rhs = -4.0 * np.pi * G_eff * rho * h ** 2
    rhs[boundary] = 0.0

    # initial guess: linear Poisson with the same Dirichlet rows
    w_lin = np.ones(lat.n_edges, dtype=float)
    A0 = assemble(lat, boundary, w_lin)
    phi = spsolve(A0, rhs)

    journal_fh = open(journal_path, "x", encoding="utf-8") if journal_path else None
    converged = False
    change = 1.0
    iteration = 0
    t_solve = time.time()
    try:
        for iteration in range(max_iter):
            phi_old = phi.copy()
            if mode == "edge":
                w, arg = edge_weights(lat, phi, a0)
            else:
                grad, _ = gradient_centered(lat, phi)
                w, arg = face_weights(lat, grad, a0)
            A = assemble(lat, boundary, w)
            phi_new = spsolve(A, rhs)
            phi = (1.0 - damping) * phi_old + damping * phi_new
            change = float(np.max(np.abs(phi - phi_old)) / (np.max(np.abs(phi)) + 1e-10))
            entry = {
                "iteration": iteration + 1,
                "change": change,
                "mu_min": float(w.min()),
                "mu_max": float(w.max()),
                "mu_mean": float(w.mean()),
                "wall_since_start_s": time.time() - t_solve,
            }
            if journal is not None:
                journal.append(entry)
            if journal_fh is not None:
                journal_fh.write(json.dumps(entry) + "\n")
                journal_fh.flush()
                os.fsync(journal_fh.fileno())
            if progress:
                print(
                    f"    iter={iteration + 1} change={change:.3e} "
                    f"mu_mean={entry['mu_mean']:.4f} t={entry['wall_since_start_s']:.1f}s",
                    flush=True,
                )
            if change < tol:
                converged = True
                break
    finally:
        if journal_fh is not None:
            journal_fh.close()

    if mode == "edge":
        w, arg = edge_weights(lat, phi, a0)
    else:
        grad, _ = gradient_centered(lat, phi)
        w, arg = face_weights(lat, grad, a0)
    residual = laplacian_apply(lat, boundary, w, phi) - rhs
    interior = ~boundary
    return {
        "phi": phi,
        "w": w,
        "mu_arg": arg,
        "mode": mode,
        "iterations": iteration + 1,
        "converged": converged,
        "final_change": change,
        "residual_inf": float(np.max(np.abs(residual[interior]))),
        "residual_rhs_scale": float(np.max(np.abs(rhs[interior]))),
        "mu_mean_final": float(w.mean()),
        "mu_min_final": float(w.min()),
    }


# ------------------------------------------------------------- observables ----


def profile(lat: Lattice, field: np.ndarray, boundary: np.ndarray,
            r_max_frac: float = 0.85):
    """Kernel-equivalent volume-weighted radial binning (1/r^2 weights)."""
    r_limit = r_max_frac * float(np.max(lat.r))
    r_bins = np.arange(2.5, r_limit, 1.0)
    fb = np.zeros(r_bins.size)
    fs = np.zeros(r_bins.size)
    cnt = np.zeros(r_bins.size, dtype=int)
    for k, rb in enumerate(r_bins):
        mask = (lat.r > rb - 0.5) & (lat.r < rb + 0.5) & (~boundary)
        c = int(np.sum(mask))
        if c > 0:
            ww = 1.0 / (4.0 * np.pi * lat.r[mask] ** 2 + 1e-10)
            ww = ww / np.sum(ww)
            fb[k] = float(np.sum(ww * field[mask]))
            fs[k] = float(np.std(field[mask]))
            cnt[k] = c
    return r_bins, fb, fs, cnt


def cut_flux(lat: Lattice, phi: np.ndarray, w: np.ndarray, radius: float) -> float:
    """Outward AQUAL flux sum w_ij (Phi_j - Phi_i) h over edges crossing radius."""
    inside_i = lat.r[lat.edge_i] < radius
    inside_j = lat.r[lat.edge_j] < radius
    crossing = inside_i != inside_j
    ei = lat.edge_i[crossing]
    ej = lat.edge_j[crossing]
    outward_sign = np.where(inside_i[crossing], 1.0, -1.0)
    dphi = phi[ej] - phi[ei]
    return float(np.sum(w[crossing] * outward_sign * dphi * lat.h))


SECTOR_EDGES = (0.90, 0.65)


def sector_masks(lat: Lattice):
    """Split nodes by lattice orientation of r_hat: axis / mid / diagonal."""
    r_hat = np.zeros_like(lat.pos)
    nz = lat.r > 1e-12
    r_hat[nz] = lat.pos[nz] / lat.r[nz, None]
    mx = np.max(np.abs(r_hat), axis=1)
    return {
        "axis_max_gt_0.90": mx > SECTOR_EDGES[0],
        "mid": (mx <= SECTOR_EDGES[0]) & (mx >= SECTOR_EDGES[1]),
        "diagonal_max_lt_0.65": mx < SECTOR_EDGES[1],
    }


def sector_C(lat: Lattice, field: np.ndarray, boundary: np.ndarray,
             a0: float, window, G_eff: float, M: float):
    """Window-mean C per lattice-orientation sector (rotational-invariance probe)."""
    out = {}
    r_hat = np.zeros_like(lat.pos)
    nz = lat.r > 1e-12
    r_hat[nz] = lat.pos[nz] / lat.r[nz, None]
    mx = np.max(np.abs(r_hat), axis=1)
    sectors = {
        "axis_max_gt_0.90": mx > SECTOR_EDGES[0],
        "mid": (mx <= SECTOR_EDGES[0]) & (mx >= SECTOR_EDGES[1]),
        "diagonal_max_lt_0.65": mx < SECTOR_EDGES[1],
    }
    g_newton = G_eff * M / lat.r ** 2
    in_win = (lat.r > window[0]) & (lat.r < window[1]) & (~boundary) & (field > 0)
    for name, sm in sectors.items():
        m = in_win & sm
        if np.sum(m) < 5:
            out[name] = {"C_mean": None, "n_nodes": int(np.sum(m))}
            continue
        c = field[m] / np.sqrt(a0 * g_newton[m])
        out[name] = {
            "C_mean": float(np.mean(c)),
            "C_std": float(np.std(c)),
            "n_nodes": int(np.sum(m)),
        }
    vals = [v["C_mean"] for v in out.values() if v["C_mean"] is not None]
    out["sector_spread_rel"] = (
        float((max(vals) - min(vals)) / np.mean(vals)) if len(vals) >= 2 else None
    )
    return out


def measure(lat: Lattice, sol: dict, boundary: np.ndarray, G_eff: float,
            a0: float, M_target: float, R_sphere: float, window, shells):
    """Return every observable of the protocol for one solved field."""
    phi = sol["phi"]
    g1_vec, g1 = gradient_legacy(lat, phi)
    g2_vec, g2 = gradient_centered(lat, phi)
    # physical acceleration g = -grad(Phi); radial component (inward positive)
    # g2 = grad(Phi); g_vec = -g2; -g_vec . r_hat = g2 . r_hat
    r_hat = np.zeros_like(lat.pos)
    nz = lat.r > 1e-12
    r_hat[nz] = lat.pos[nz] / lat.r[nz, None]
    g_radial = np.sum(g2_vec * r_hat, axis=1)

    out = {"masks": {}, "flux": {}}
    w = sol["w"]
    for shell in shells:
        out["flux"][str(float(shell))] = cut_flux(lat, phi, w, shell)

    for mask_name, mask_boundary in (
        ("cubic", boundary),
        ("sphere", boundary | (lat.r > R_sphere)),
    ):
        entry = {}
        for obs_name, fld in (("O1_legacy", g1), ("O2_centered", g2),
                              ("g_radial", g_radial)):
            r, fb, fs, cnt = profile(lat, fld, mask_boundary)
            g_newton = G_eff * M_target / r ** 2
            sel = (r > window[0]) & (r < window[1])
            if np.sum(sel) < 2:
                c_mean, c_spread = float("nan"), float("nan")
            else:
                c_mean, c_spread = method_C(fb, g_newton, a0, sel)
            slope, n_slope = measure_slope(r, fb, window[0], window[1])
            entry[obs_name] = {
                "r_bins": r.tolist(),
                "value_bins": fb.tolist(),
                "spread_bins": fs.tolist(),
                "counts": cnt.tolist(),
                "g_newton_bins": g_newton.tolist(),
                "window_mask": sel.tolist(),
                "C_in_window": float(c_mean),
                "C_bin_spread_not_uncertainty": float(c_spread),
                "C_by_bin": (fb / np.sqrt(a0 * g_newton)).tolist(),
                "slope_loglog": float(slope) if np.isfinite(slope) else None,
                "slope_bin_count": int(n_slope),
                "g_over_a0_window": (
                    (fb[sel] / a0).tolist() if np.any(sel) else []
                ),
            }
        _c = np.asarray(entry["O2_centered"]["counts"])
        _w = np.asarray(entry["O2_centered"]["window_mask"], dtype=bool)
        entry["window_counts_total"] = int(np.sum(_c[_w]))
        # flux-closure observable, frozen definition:
        # C_closure(r) = [F(r)/(4 pi r^2)] / sqrt(a0 G M / r^2)
        closure = {}
        for shell in shells:
            F = out["flux"][str(float(shell))]
            g_n = G_eff * M_target / shell ** 2
            closure[str(float(shell))] = float(
                (F / (4.0 * np.pi * shell ** 2)) / math.sqrt(a0 * g_n)
            )
        entry["C_sector_O2"] = sector_C(
            lat, g2, mask_boundary, a0, window, G_eff, M_target
        )
        entry["C_closure_by_shell"] = closure
        entry["C_closure_flux_ratio_F_over_4piGM"] = {
            str(float(s)): float(out["flux"][str(float(s))]
                                 / (4.0 * np.pi * G_eff * M_target))
            for s in shells
        }
        out["masks"][mask_name] = entry
    out["g1_over_g2_ratio_median"] = float(
        np.median(g1[~boundary] / np.where(g2[~boundary] > 0, g2[~boundary], np.nan))
    )
    return out


def method_C(fb, g_newton, a0, sel):
    mask = sel & (fb > 0) & (g_newton > 0)
    if np.sum(mask) < 2:
        return float("nan"), float("nan")
    c = fb[mask] / np.sqrt(a0 * g_newton[mask])
    return float(np.mean(c)), float(np.std(c))


# ------------------------------------------------------------------ main -----


def run(N, mode, M=50.0, G_eff=1.0, a0=2.0, r_source=2.0, box_side=20.0,
        boundary_margin=1.5, max_iter=500, tol=1e-4, damping=0.3,
        source_mode="normalized",
        window=(5.0, 8.0), shells=(5.5, 6.5, 7.5), out_dir=None,
        dump_field=False, journal_path=None, progress=False):
    h = box_side / (N - 1)
    lat = Lattice(N, h)
    r_max = float(np.max(lat.r))
    boundary = lat.r > (r_max - boundary_margin * h)
    mask = lat.r < r_source
    n_src = int(np.count_nonzero(mask))
    if n_src == 0:
        raise ValueError("empty source support")
    if np.any(mask & boundary):
        raise ValueError("source overlaps the Dirichlet mask; configuration rejected")
    sphere_volume = (4.0 / 3.0) * np.pi * r_source ** 3
    f_h = n_src * h ** 3 / sphere_volume
    if source_mode == "normalized":
        m_field = M
    elif source_mode == "legacy_continuum":
        # legacy/DOI eq. 6 source: continuum density M/V_sphere sampled on nodes
        m_field = M * f_h
    else:
        raise ValueError("source_mode must be 'normalized' or 'legacy_continuum'")
    rho = np.zeros(lat.n)
    rho[mask] = m_field / (n_src * h ** 3)
    assert abs(float(np.sum(rho) * h ** 3) - m_field) < 1e-9 * M

    journal = []
    t0 = time.time()
    sol = solve_field(lat, rho, boundary, G_eff, a0, mode, max_iter=max_iter,
                      tol=tol, damping=damping, journal=journal,
                      journal_path=journal_path, progress=progress)
    wall = time.time() - t0
    R_sphere = 0.8 * box_side / 2.0
    obs = measure(lat, sol, boundary, G_eff, a0, M, R_sphere, window, shells)

    record: dict = {
        "N": int(N),
        "h": float(h),
        "box_side": float(box_side),
        "mode": mode,
        "n_nodes": int(lat.n),
        "n_edges": int(lat.n_edges),
        "source_mode": source_mode,
        "source_nodes": n_src,
        "unsampled_node_mass_fraction_f_h": float(f_h),
        "source_input_mass_over_M": float(m_field / M),
        "nodes_off_degree6_not_dirichlet": int(
            np.count_nonzero((lat.degree < 6) & (~boundary))
        ),
        "cubic_face_nodes_inside_dirichlet_shell_frac": float(
            np.count_nonzero((lat.degree < 6) & (~boundary)) / lat.n
        ),
        "source_mass_discrete_over_M": float(np.sum(rho) * h ** 3 / M),
        "active_source_mass_over_M": float(np.sum(rho[~boundary]) * h ** 3 / M),
        "boundary_nodes": int(np.count_nonzero(boundary)),
        "r_max": r_max,
        "R_sphere": R_sphere,
        "window": list(window),
        "shells": list(shells),
        "converged": bool(sol["converged"]),
        "iterations": int(sol["iterations"]),
        "final_change": float(sol["final_change"]),
        "residual_inf": sol["residual_inf"],
        "residual_rhs_scale": sol["residual_rhs_scale"],
        "mu_mean_final": sol["mu_mean_final"],
        "mu_min_final": sol["mu_min_final"],
        "wall_time_s": wall,
        "iteration_journal": journal,
        "observables": obs,
        "params": {
            "M": M, "G_eff": G_eff, "a0": a0, "r_source": r_source,
            "boundary_margin": boundary_margin, "max_iter": max_iter,
            "tol": tol, "damping": damping,
        },
        "field_sha256": hashlib.sha256(
            np.ascontiguousarray(sol["phi"]).tobytes()
        ).hexdigest(),
    }
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        if dump_field:
            _tag = mode if source_mode == "normalized" else f"{mode}_{source_mode}"
            _npz = os.path.join(out_dir, f"field_{_tag}_N{N}.npz")
            if os.path.exists(_npz):
                raise FileExistsError(
                    f"refusing to overwrite {_npz}: move the existing file to raw/archive/ first "
                    "(addendum A7: no raw output is overwritten)")
            np.savez_compressed(
                _npz,
                phi=sol["phi"], pos=lat.pos, r=lat.r, boundary=boundary,
                w=sol["w"], mu_arg=sol["mu_arg"],
                edge_i=lat.edge_i, edge_j=lat.edge_j, degree=lat.degree,
            )
        tag = mode if source_mode == "normalized" else f"{mode}_{source_mode}"
        path = os.path.join(out_dir, f"matrix_{tag}_N{N}.json")
        _write_new(path, record)
        record["path"] = path
    return record


def _parser():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--modes", nargs="+", default=["edge", "face"])
    ap.add_argument("--N", nargs="+", type=int, default=[21, 31, 41])
    ap.add_argument("--dump-field", action="store_true")
    ap.add_argument("--source-modes", nargs="+", default=["normalized"],
                    choices=["normalized", "legacy_continuum"])
    # half-open [5.0, 8.0) == the frozen bins 5.5 / 6.5 / 7.5 (protocol §6)
    ap.add_argument("--window", nargs=2, type=float, default=[5.0, 8.0])
    ap.add_argument("--shells", nargs="+", type=float, default=[5.5, 6.5, 7.5])
    # lifecycle (owner decision 2026-12-03, item 2). Internal flags are passed
    # by the worker to the solver it owns and never by a human call.
    ap.add_argument("--label", default=None, help="lifecycle run label")
    ap.add_argument("--solver", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--watch-parent-pipe", action="store_true", help=argparse.SUPPRESS)
    return ap


def solver_main(argv=None):
    """Solver body: runs in this process, owned by the worker that launched it."""
    args = _parser().parse_args(argv)
    os.makedirs(args.out, exist_ok=True)
    if args.watch_parent_pipe:
        # abrupt worker death (SIGKILL/crash) closes the pipe -> we take our own
        # process group down instead of writing orphaned results
        lifecycle.install_parent_pipe_watchdog()
    stamp = lifecycle.utc().replace(":", "-")
    manifest = {
        "argv": list(sys.argv),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "python": sys.version,
        "executable": sys.executable,
        "started_utc": lifecycle.utc(),
        "solver_pid": os.getpid(),
        "solver_pgid": os.getpgid(0),
        "watch_parent_pipe": bool(args.watch_parent_pipe),
        "runs": [],
    }
    for N in args.N:
        for smode in args.source_modes:
            for mode in args.modes:
                tag = mode if smode == "normalized" else f"{mode}_{smode}"
                jpath = os.path.join(args.out, f"journal_{stamp}_{tag}_N{N}.jsonl")
                rec = run(N, mode, window=tuple(args.window),
                          shells=tuple(args.shells), out_dir=args.out,
                          source_mode=smode, dump_field=args.dump_field,
                          journal_path=jpath, progress=True)
                manifest["runs"].append({
                    "N": N, "mode": mode, "source_mode": smode,
                    "path": rec["path"],
                    "journal": jpath,
                    "field_sha256": rec["field_sha256"],
                    "iterations": rec["iterations"],
                    "converged": rec["converged"],
                    "wall_time_s": rec["wall_time_s"],
                })
                print(
                    f"done N={N} mode={mode} src={smode} it={rec['iterations']} "
                    f"conv={rec['converged']} wall={rec['wall_time_s']:.1f}s",
                    flush=True,
                )
    manifest["finished_utc"] = lifecycle.utc()
    # Per-invocation manifest, never overwritten (addendum A7). The old
    # fixed name made earlier invocations untraceable.
    _write_new(os.path.join(args.out, f"manifest_{stamp}.json"), manifest)
    return 0


def worker_main(argv=None):
    """Worker body: owns the solver process group for this invocation."""
    argv = list(argv or [])
    args = _parser().parse_args(argv)
    os.makedirs(args.out, exist_ok=True)
    stamp = lifecycle.utc().replace(":", "-")
    label = args.label or f"matrix_{stamp}"
    child_argv = [
        sys.executable, os.path.abspath(__file__), "--solver", "--watch-parent-pipe",
        *[str(a) for a in argv],
    ]
    with lifecycle.owned_solver(
        child_argv,
        run_dir=os.path.join(args.out, ".lifecycle"),
        label=label,
        log_path=os.path.join(args.out, f"worker_{stamp}.log"),
    ) as handle:
        print(json.dumps({
            "lifecycle": "worker-owned",
            "worker_pid": os.getpid(),
            "worker_pgrp": os.getpgid(0),
            "solver_pid": handle.pid,
            "solver_pgid": handle.pgid,
            "registry": handle.registry_path,
            "log": handle.log_path,
        }), flush=True)
        rc = handle.proc.wait()
        print(json.dumps({
            "solver_exit": rc,
            "group_empty_after": lifecycle.group_empty(handle.pgid),
        }), flush=True)
    return rc


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--solver" in argv:
        return solver_main([a for a in argv if a != "--solver"])
    return worker_main(argv)


if __name__ == "__main__":
    sys.exit(main())
