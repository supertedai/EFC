#!/usr/bin/env python3
"""Behaviour-level tests for the controlled reconciliation harness.

Run: env -u PYTHONPATH <venv>/bin/python -m pytest \
        pipelines/efc/native_v2_graph/reconciliation/tests -q
"""
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(os.path.dirname(HERE))  # pipelines/efc/native_v2_graph
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "harness"))

import controlled_matrix as cm  # noqa: E402
from kernel.aqual import mu_standard  # noqa: E402
from kernel.fields import multi_source_density  # noqa: E402
from kernel.graph import boundary_mask, build_cubic_lattice, radial_distances  # noqa: E402
from kernel.operators import discrete_gradient as kernel_gradient  # noqa: E402
from kernel.solver import solve_aqual as kernel_solve_aqual  # noqa: E402


def test_lattice_matches_kernel_geometry():
    N, h = 5, 0.7
    lat = cm.Lattice(N, h)
    pos, adj, deg = build_cubic_lattice(N, spacing=h)
    assert lat.n == N ** 3
    assert np.allclose(lat.pos, pos, atol=1e-12)
    assert np.allclose(lat.r, radial_distances(pos), atol=1e-12)
    # degree multiset must match, and every listed neighbour must be an edge
    kernel_edges = {(i, j) for i, ns in enumerate(adj) for j in ns if i < j}
    mine = {(int(i), int(j)) for i, j in zip(lat.edge_i, lat.edge_j)}
    assert mine == kernel_edges
    assert lat.n_edges == len(kernel_edges)
    b_kernel = boundary_mask(pos, lat.r, 1.5, h)
    b_mine = lat.r > (float(np.max(lat.r)) - 1.5 * h)
    assert np.array_equal(b_kernel, b_mine)


def test_centered_gradient_matches_kernel_operator():
    N, h = 7, 0.9
    lat = cm.Lattice(N, h)
    rng = np.random.default_rng(7)
    phi = rng.normal(size=lat.n)
    grad, mag = cm.gradient_centered(lat, phi)
    pos, adj, _ = build_cubic_lattice(N, spacing=h)
    g_ref, mag_ref = kernel_gradient(pos, adj, phi, spacing=h)
    assert np.allclose(grad, g_ref, atol=1e-12)
    assert np.allclose(mag, mag_ref, atol=1e-12)


def test_legacy_gradient_is_double_centered_gradient():
    """O1 == -2 * centered grad(Phi) on interior nodes (the published C's g)."""
    N, h = 7, 1.0
    lat = cm.Lattice(N, h)
    rng = np.random.default_rng(11)
    phi = rng.normal(size=lat.n)
    g1, mag1 = cm.gradient_legacy(lat, phi)
    g2, mag2 = cm.gradient_centered(lat, phi)
    # interior = nodes whose 6 neighbours all exist
    interior = np.ones(lat.n, dtype=bool)
    for axis in range(3):
        interior &= lat.plus[axis] >= 0
        interior &= lat.minus[axis] >= 0
    assert np.allclose(g1[interior], -2.0 * g2[interior], atol=1e-12)
    assert np.allclose(mag1[interior], 2.0 * mag2[interior], atol=1e-12)
    # explicit reference over the neighbour tables (committed legacy formula)
    for axis in range(3):
        p, m = lat.plus[axis], lat.minus[axis]
        ref = np.zeros(lat.n)
        for i in range(lat.n):
            acc = 0.0
            for j, dr in ((p[i], h), (m[i], -h)):
                if j >= 0:
                    acc += (phi[i] - phi[j]) * dr / h ** 2
            ref[i] = acc
        assert np.allclose(g1[:, axis], ref, atol=1e-12)


def test_edge_weight_is_paper_equation_4():
    N, h = 5, 1.0
    lat = cm.Lattice(N, h)
    rng = np.random.default_rng(3)
    phi = rng.normal(size=lat.n)
    a0 = 2.0
    w, arg = cm.edge_weights(lat, phi, a0)
    dphi = np.abs(phi[lat.edge_i] - phi[lat.edge_j])
    assert np.allclose(arg, dphi / h, atol=0)
    assert np.allclose(w, np.maximum(mu_standard(dphi / (a0 * h)), cm.MU_FLOOR))


def test_face_weight_uses_full_vector_norm_and_dominates_edge_weight():
    """Q2 inequality: mu(|grad|/a0) >= mu(|dPhi_n|/h /a0) for the same field."""
    N, h = 9, 1.0
    lat = cm.Lattice(N, h)
    # field with a gradient along x only, plus a transverse (y) component
    phi = 0.3 * lat.pos[:, 0] + 1.7 * lat.pos[:, 1]
    grad, _ = cm.gradient_centered(lat, phi)
    w_face, norm_face = cm.face_weights(lat, grad, 2.0)
    w_edge, dirichlet = cm.edge_weights(lat, phi, 2.0)
    interior = (lat.plus[2] >= 0) & (lat.minus[2] >= 0) & \
               (lat.plus[1] >= 0) & (lat.minus[1] >= 0)
    ei = lat.edge_i
    m = interior[ei]
    assert np.all(norm_face[m] >= dirichlet[m] - 1e-12)
    assert np.all(w_face[m] >= w_edge[m] - 1e-12)
    assert np.median(w_face[m] / w_edge[m]) > 1.0


def test_face_path_reproduces_merged_kernel_solver():
    N, h, M, G, a0 = 11, 1.0, 50.0, 1.0, 2.0
    lat = cm.Lattice(N, h)
    pos, adj, deg = build_cubic_lattice(N, spacing=h)
    r_max = float(np.max(lat.r))
    bnd = lat.r > (r_max - 1.5 * h)
    rho = multi_source_density(pos, [([0, 0, 0], M)], 2.0, spacing=h)
    sol = cm.solve_field(lat, rho, bnd, G, a0, "face", max_iter=500, tol=1e-4,
                         damping=0.3)
    ref = kernel_solve_aqual(N=N, sources=[([0, 0, 0], M)], G_eff=G, a0=a0,
                             r_source=2.0, spacing=h, max_iter=500, tol=1e-4,
                             damping=0.3, quiet=True)
    assert sol["iterations"] == ref["iterations"]
    scale = np.max(np.abs(ref["Phi"]))
    assert np.max(np.abs(sol["phi"] - ref["Phi"])) / scale < 1e-10


def test_c_formula_matches_kernel_measure_prefactor_C():
    rng = np.random.default_rng(5)
    r = np.arange(2.5, 12.5, 1.0)
    g = np.abs(rng.normal(size=r.size)) + 0.5
    gn = 50.0 / r ** 2
    a0 = 2.0
    sel = (r > 5.0) & (r < 8.0)
    mine, _ = cm.method_C(g, gn, a0, sel)
    ref, _ = __import__("kernel.observables", fromlist=["x"]).measure_prefactor_C(
        r, g, gn, a0, 5.0, 8.0)
    assert mine == pytest.approx(ref, rel=1e-12)


def test_source_measure_is_exact_and_rejects_boundary_overlap():
    rec = cm.run(11, "edge", out_dir=None)
    assert rec["source_mass_discrete_over_M"] == pytest.approx(1.0, rel=1e-12)
    assert rec["active_source_mass_over_M"] == pytest.approx(1.0, rel=1e-12)
    with pytest.raises(ValueError):
        cm.run(11, "edge", r_source=16.0, out_dir=None)


def test_window_bins_exist_for_both_masks():
    rec = cm.run(11, "face", out_dir=None)
    for mask in ("cubic", "sphere"):
        entry = rec["observables"]["masks"][mask]["O2_centered"]
        sel = np.array(entry["window_mask"], dtype=bool)
        assert sel.sum() == 3, f"{mask}: expected bins 5.5/6.5/7.5"
        counts = np.array(entry["counts"])[sel]
        assert np.all(counts > 0)


def test_write_new_refuses_to_overwrite(tmp_path):
    """Addendum A7: a second write to the same path must fail and leave the file intact."""
    p = tmp_path / "matrix_face_N21.json"
    cm._write_new(str(p), {"a": 1})
    first = p.read_text()
    with pytest.raises(FileExistsError):
        cm._write_new(str(p), {"a": 2})
    assert p.read_text() == first
    assert '"a": 1' in first
