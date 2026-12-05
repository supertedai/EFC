"""Fast gate for the three studies added in this revision.

Run:  pytest -q test_p4_kt4_kt5.py

Each test checks a property that the numbers in the report depend on, not a
number itself -- so a change in the instrument that breaks a claimed property
fails here rather than silently changing a table.
"""
import math
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import aqual3d as A            # noqa: E402
import kt4_superposition as K4  # noqa: E402
import kt5_efe as K5            # noqa: E402
import p4_growth as P4          # noqa: E402

N = 21
H = 1.0
D = 8.0 * H


def _mesh():
    return A.Mesh(N=N, h=H, bc="sphere")


def _pair(mesh, M=1.0):
    pos = [(-0.5 * D, 0.0, 0.0), (0.5 * D, 0.0, 0.0)]
    return (K4.point_source(mesh, M, K4.node_at(mesh, *pos[0])),
            K4.point_source(mesh, M, K4.node_at(mesh, *pos[1])),
            pos)


def test_newtonian_superposition_is_exact():
    """mu = 1 makes the operator linear: delta_Phi must vanish identically."""
    mesh = _mesh()
    r1, r2, _ = _pair(mesh)
    s1, s2, sj, dd, _ = K4.superposition_violation(mesh, r1, r2, a0=1.0, mu="newton",
                                                  tol=1e-11)
    assert np.abs(dd).max() < 1e-10


def test_delta_phi_is_not_gauge_invariant():
    """Phi -> Phi + c is an exact symmetry, so delta_Phi shifts by -c per unit c.

    This is the property that makes delta_Phi/Phi_max configuration-dependent.
    """
    mesh = _mesh()
    r1, r2, _ = _pair(mesh)
    d = {}
    for c in (0.0, 1.0):
        s1 = A.solve_field(mesh, r1, a0=1.0, phi_bc=c, tol=1e-10, maxiter=40)
        s2 = A.solve_field(mesh, r2, a0=1.0, phi_bc=c, tol=1e-10, maxiter=40)
        sj = A.solve_field(mesh, r1 + r2, a0=1.0, phi_bc=c, tol=1e-10, maxiter=40)
        d[c] = sj.Phi - s1.Phi - s2.Phi
    shift = float(np.mean((d[1.0] - d[0.0])[~mesh.pin]))
    assert abs(shift + 1.0) < 1e-6      # predicted -c with c = 1


def test_growth_reproduces_the_papers_lcdm_row():
    """The integrator, not a table, must produce f sigma8(z=0.51) ~ 0.473."""
    s = P4.scenario(0.0, "none")
    assert abs(s["sigma8_0"] - 0.811) < 1e-6
    assert abs(s["fsigma8_051"] / 0.473 - 1.0) < 0.01


def test_unmodified_background_gives_zero_suppression():
    """Eq. (16) with no Poisson modification and no H modification is LambdaCDM."""
    s = P4.scenario(0.0, "none")
    assert abs(s["eps_z0"]) < 1e-12
    assert abs(s["eps_z051"]) < 1e-12


def test_suppression_grows_with_the_background_amplitude():
    got = [P4.scenario(b, "times_late")["eps_z0"] for b in (0.02, 0.04, 0.08)]
    assert got[0] < got[1] < got[2] < 0.02


def test_efe_is_monotone_and_absent_for_a_linear_operator():
    """Enhancement must fall with the external field, and not move at all when
    the operator is Newtonian (same construction, same estimator)."""
    e0 = K5.run_dirichlet(N=N, h=H, g_ext=0.0, radii=(4.0,))["rows"]["4"]["perp"]["E"]
    e1 = K5.run_dirichlet(N=N, h=H, g_ext=1.0, radii=(4.0,))["rows"]["4"]["perp"]["E"]
    assert e1 < e0

    n0 = K5.run_dirichlet(N=N, h=H, g_ext=0.0, mu="newton", radii=(4.0,))["rows"]["4"]["perp"]["E"]
    n1 = K5.run_dirichlet(N=N, h=H, g_ext=1.0, mu="newton", radii=(4.0,))["rows"]["4"]["perp"]["E"]
    assert abs(n1 / n0 - 1.0) < 1e-4
