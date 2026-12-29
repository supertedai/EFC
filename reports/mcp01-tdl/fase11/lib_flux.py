#!/usr/bin/env python3
"""Flux realisations for MCP-01/02 TDL phase 1.1 (PREREG_fase11.md §2-§3).

The point of this module is that nothing about the physics is new.  It calls
the pinned solver path unchanged:

    controlled_matrix.solve_field  ->  div(mu grad Phi) = 4 pi G rho
    kernel/aqual.mu_standard       ->  mu(x) = x / sqrt(1 + x^2)

and reads off the constitutive flux

    j_e = mu(|dPhi|/(a0 h)) * dPhi_e / h        (edge mode)
    j_e = mu(|0.5(grad_i+grad_j)|/a0) * dPhi_e / h   (face mode)

i.e. exactly the operator and the constitutive law already committed in the
repository (DOI 31348411 eq. 4/6 for the edge kernel, KT6 for the merged
face kernel).  What varies here is only the *configuration*: source shape,
MOND regime and boundary condition.

Status: j is DERIVED from the solver's own law.  It is not a measured current,
it has no time dependence, and it carries no information the potential does
not already carry.
"""
from __future__ import annotations

import hashlib
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
HARNESS = os.path.join(REPO, "pipelines/efc/native_v2_graph/reconciliation/harness")
PIPE = os.path.join(REPO, "pipelines/efc/native_v2_graph")
for p in (HARNESS, PIPE):
    if p not in sys.path:
        sys.path.insert(0, p)

import controlled_matrix as CM  # noqa: E402

BOX = 20.0
M_TOT = 50.0
G_EFF = 1.0
MARGIN = 1.5
MAX_ITER = 500
TOL = 1e-4
DAMPING = 0.3


# --------------------------------------------------------------------------
#  sources: (centre, radius, mass fraction)
# --------------------------------------------------------------------------
def _sphere_weight(lat, centre, radius):
    c = np.asarray(centre, float)
    return np.linalg.norm(lat.pos - c[None, :], axis=1) < radius


def sources(name, lat, N, h, r_source):
    """Return a list of (mask, mass) pairs; the masses sum to M_TOT."""
    if name == "centred":
        return [(_sphere_weight(lat, (0.0, 0.0, 0.0), r_source), M_TOT)]
    if name == "offcentre":
        return [(_sphere_weight(lat, (3.5, 0.0, 0.0), r_source), M_TOT)]
    if name == "dipole":
        return [(_sphere_weight(lat, (-4.0, 0.0, 0.0), r_source), M_TOT / 2),
                (_sphere_weight(lat, (4.0, 0.0, 0.0), r_source), M_TOT / 2)]
    if name == "eight":
        d = 6.0 / np.sqrt(3.0)
        out = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    out.append((_sphere_weight(
                        lat, (sx * d, sy * d, sz * d), r_source), M_TOT / 8))
        return out
    raise ValueError(f"unknown source {name!r}")


def boundary_mask(lat, kind, margin=MARGIN):
    if kind == "dirichlet_shell":
        r_max = float(np.max(lat.r))
        return lat.r > (r_max - margin * lat.h)
    if kind == "sphere_r":
        # ``margin`` is used as the fixed physical radius here: the boundary is
        # r > R with R independent of h, so the domain tends to a ball instead of
        # the cube-with-cut-corners that ``dirichlet_shell`` produces
        return lat.r > margin
    if kind == "neumann_gauge":
        b = np.zeros(lat.n, dtype=bool)
        b[0] = True
        return b
    raise ValueError(f"unknown boundary {kind!r}")


def build_case(N, source="centred", a0=2.0, mode="edge", box_side=BOX,
               margin=MARGIN, boundary_kind="dirichlet_shell",
               r_source=None, max_iter=MAX_ITER, tol=TOL):
    """Solve one configuration and return its potential, weights and flux."""
    h = box_side / (N - 1)
    lat = CM.Lattice(N, h)
    if r_source is None:
        r_source = max(2.0, 1.2 * h)
    bnd = boundary_mask(lat, boundary_kind, margin)

    rho = np.zeros(lat.n)
    for mask, mass in sources(source, lat, N, h, r_source):
        n_src = int(np.count_nonzero(mask))
        if n_src == 0:
            raise ValueError(f"empty source support for {source!r} at N={N}")
        if np.any(mask & bnd):
            raise ValueError(f"source {source!r} overlaps the Dirichlet mask")
        rho[mask] += mass / (n_src * h ** 3)

    sol = CM.solve_field(lat, rho, bnd, G_EFF, a0, mode,
                         max_iter=max_iter, tol=tol, damping=DAMPING)
    j = sol["w"] * (sol["phi"][lat.edge_j] - sol["phi"][lat.edge_i]) / h
    div_j = np.zeros(lat.n)
    np.add.at(div_j, lat.edge_i, j)
    np.add.at(div_j, lat.edge_j, -j)
    interior = ~bnd
    return {
        "N": int(N), "h": float(h), "box_side": float(box_side),
        "source": source, "a0": float(a0), "mode": mode,
        "boundary_kind": boundary_kind, "boundary_margin": float(margin),
        "r_source": float(r_source),
        "lat": lat, "sol": sol, "j": j, "rho": rho, "boundary": bnd,
        "n_nodes": int(lat.n), "n_edges": int(lat.n_edges),
        "converged": bool(sol["converged"]),
        "iterations": int(sol["iterations"]),
        "final_change": float(sol["final_change"]),
        "mu_mean": float(sol["mu_mean_final"]),
        "mu_min": float(sol["mu_min_final"]),
        "div_j_over_max_j": float(np.max(np.abs(div_j[interior]))
                                  / max(np.max(np.abs(j)), 1e-300)),
        "floor_edge_count": int(np.count_nonzero(sol["w"] <= CM.MU_FLOOR)),
        "floor_flux_l2_fraction": float(
            np.sum(j[sol["w"] <= CM.MU_FLOOR] ** 2) / max(np.sum(j ** 2), 1e-300)),
        "phi_sha256": hashlib.sha256(
            np.ascontiguousarray(sol["phi"]).tobytes()).hexdigest(),
        "j_sha256": hashlib.sha256(
            np.ascontiguousarray(j).tobytes()).hexdigest(),
    }


def key(case):
    return (f"N{case['N']}_{case['source']}_a{case['a0']:g}_{case['mode']}"
            f"_{case['boundary_kind']}_m{case['boundary_margin']:g}")


def case_table():
    """16 realisations (8 train / 8 test) + 4 boundary variants."""
    rows = []
    for source in ("centred", "offcentre", "dipole", "eight"):
        for a0 in (2.0, 0.5):
            for mode in ("edge", "face"):
                rows.append({"N": 21, "source": source, "a0": a0, "mode": mode,
                             "split": ("train" if source in ("centred", "offcentre")
                                       else "test"), "variant": False})
    for source, margin, bkind in (("centred", 3.0, "dirichlet_shell"),
                                  ("dipole", 3.0, "dirichlet_shell"),
                                  ("centred", MARGIN, "neumann_gauge"),
                                  ("dipole", MARGIN, "neumann_gauge")):
        rows.append({"N": 21, "source": source, "a0": 2.0, "mode": "edge",
                     "split": "variant", "variant": True,
                     "boundary_kind": bkind, "margin": margin})
    return rows


CACHE = os.path.join(HERE, "out", "cases")


def get_case(cachedir=CACHE, **kw):
    """Build a case, caching phi/j/w in ``out/cases`` keyed by configuration.

    A cache hit skips the solve and rebuilds only the lattice geometry (~1 s at
    N=31) so the returned object is the same shape either way.
    """
    os.makedirs(cachedir, exist_ok=True)
    box_side = kw.get("box_side", BOX)
    h = box_side / (kw["N"] - 1)
    probe = {"N": kw["N"], "source": kw.get("source", "centred"),
             "a0": kw.get("a0", 2.0), "mode": kw.get("mode", "edge"),
             "boundary_kind": kw.get("boundary_kind", "dirichlet_shell"),
             "boundary_margin": kw.get("margin", MARGIN)}
    path = os.path.join(cachedir, key(probe) + ".npz")
    if os.path.exists(path):
        d = np.load(path)
        lat = CM.Lattice(int(probe["N"]), h)
        assert lat.n_edges == d["w"].size, "cache/lattice mismatch"
        w = d["w"].astype(np.float64)
        phi = d["phi"]
        j = d["j"].astype(np.float64)
        bnd = boundary_mask(lat, probe["boundary_kind"], probe["boundary_margin"])
        div_j = np.zeros(lat.n)
        np.add.at(div_j, lat.edge_i, j)
        np.add.at(div_j, lat.edge_j, -j)
        interior = ~bnd
        return {
            "N": int(probe["N"]), "h": float(h), "box_side": float(box_side),
            "source": probe["source"], "a0": float(probe["a0"]),
            "mode": probe["mode"], "boundary_kind": probe["boundary_kind"],
            "boundary_margin": float(probe["boundary_margin"]),
            "r_source": float(max(2.0, 1.2 * h)),
            "lat": lat, "sol": {"phi": phi, "w": w}, "j": j,
            "rho": None, "boundary": bnd,
            "n_nodes": int(lat.n), "n_edges": int(lat.n_edges),
            "converged": True, "iterations": -1, "final_change": 0.0,
            "mu_mean": float(w.mean()), "mu_min": float(w.min()),
            "div_j_over_max_j": float(np.max(np.abs(div_j[interior]))
                                      / max(np.max(np.abs(j)), 1e-300)),
            "floor_edge_count": int(np.count_nonzero(w <= CM.MU_FLOOR)),
            "floor_flux_l2_fraction": float(
                np.sum(j[w <= CM.MU_FLOOR] ** 2) / max(np.sum(j ** 2), 1e-300)),
            "phi_sha256": hashlib.sha256(np.ascontiguousarray(phi).tobytes()).hexdigest(),
            "j_sha256": hashlib.sha256(np.ascontiguousarray(j).tobytes()).hexdigest(),
            "cache_path": path, "cache_hit": True,
        }
    case = build_case(**kw)
    case["cache_hit"] = False
    np.savez_compressed(
        path,
        phi=case["sol"]["phi"].astype(np.float64),
        j=case["j"].astype(np.float32),
        w=case["sol"]["w"].astype(np.float32),
        edge_i=case["lat"].edge_i, edge_j=case["lat"].edge_j,
        meta=np.array([case["N"], case["h"], case["a0"], case["n_nodes"],
                       case["n_edges"]], dtype=np.float64))
    case["cache_path"] = path
    return case


def load_case(path):
    d = np.load(path)
    N, h, a0, n_nodes, n_edges = [float(x) for x in d["meta"]]
    return {"phi": d["phi"], "j": d["j"].astype(np.float64),
            "w": d["w"].astype(np.float64),
            "edge_i": d["edge_i"], "edge_j": d["edge_j"],
            "N": int(N), "h": h, "a0": a0, "n_nodes": int(n_nodes),
            "n_edges": int(n_edges), "path": path}
