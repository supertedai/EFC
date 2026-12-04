"""Fast regression tests for the study instrument (`aqual3d.py`).

Run with the canonical interpreter:

    /home/morten/.venvs/efc-mcp05/bin/python -m pytest -q test_instrument.py

Four properties the report depends on, each cheap enough for a commit gate:

  * the discrete Gauss law is exact (|flux| = 4 pi G M at every radius);
  * the historical six-neighbour observable is exactly twice the centred one;
  * C follows the continuum (1+x^2)^(1/4) as h -> 0;
  * C is invariant under (Phi, a0, rho) -> (lam Phi, lam a0, lam rho).
"""
import math
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aqual3d as A
import common as C


def solve(N=17, h=0.5, M=1.0, a0=1.0, r_bc=None, mu="standard"):
    mesh = A.Mesh(N=N, h=h, bc="sphere", r_bc=r_bc)
    rho = mesh.density_point(M)
    sol = A.solve_field(mesh, rho, a0=a0, mu=mu, tol=1e-9, maxiter=60)
    return mesh, sol


def test_discrete_gauss_law_is_exact():
    mesh, sol = solve()
    assert sol.residual < 1e-8
    for r in (1.0, 1.5, 2.0):
        flux = A.gauss_flux(sol.Phi, sol.w, mesh, r)
        # exact up to the solve residual (measured ~3e-9 relative)
        assert abs(abs(flux) / (4 * math.pi * 1.0) - 1.0) < 1e-7


def test_historical_observable_is_twice_the_centred_one():
    mesh, sol = solve()
    g_centred = A.observable_g_mag(sol.Phi, mesh.h)
    g_hist = A.observable_g_hist(sol.Phi, mesh.h)
    interior = mesh.r < 0.7 * 0.5 * mesh.side
    ratio = g_hist[interior] / g_centred[interior]
    assert np.allclose(ratio, 2.0, rtol=0, atol=1e-12)


@pytest.mark.parametrize("h,N", [(0.5, 17), (0.25, 33)])
def test_C_matches_continuum_value(h, N):
    """Measured C must approach the continuum (1+x^2)^(1/4) with refinement.

    Uses the same shell estimator as the report (width max(0.1 r, 0.6 h)) and
    compares against the continuum value averaged over the same nodes, so the
    shell bias cancels and only discretisation remains.
    """
    mesh, sol = solve(N=N, h=h, M=1.0, a0=1.0, r_bc=4.0)
    rows = C.shell_rows(sol, mesh, [1.5], 1.0, 1.0, dr_frac=0.1)
    row = rows[0]
    assert abs(row["rel_dev"]) < (0.05 if h == 0.5 else 0.01)


def test_C_is_invariant_under_the_scale_map():
    """(Phi, a0, rho) -> (lam Phi, lam a0, lam rho) leaves C unchanged."""
    out = []
    for lam in (1.0, 4.0):
        mesh, sol = solve(M=lam, a0=lam, r_bc=4.0)
        out.append(A.observable_g_mag(sol.Phi, mesh.h))
    gmag = [float(np.mean(o[np.abs(mesh.r - 1.0) <= 0.06])) for o in out]
    # g scales with lam; C = g / sqrt(a0 g_N) -> lam g / sqrt(lam a0 * lam g_N)
    C1 = gmag[0] / math.sqrt(1.0 * 1.0)
    C2 = gmag[1] / math.sqrt(4.0 * 4.0)
    assert abs(C1 / C2 - 1.0) < 1e-10
