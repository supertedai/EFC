"""Vectorized discrete AQUAL solver on a cubic mesh — study instrument.

Two discretizations are implemented side by side, because the question this
study answers is precisely *which* convention the published numbers came from:

``rule="published"``
    The rule written in the paper (DOI 10.6084/m9.figshare.31348411, eq. 4-6):

        w_ij = mu(|Phi_i - Phi_j| / (a0 * h))          edge difference
        sum_j w_ij (Phi_j - Phi_i) = 4*pi*G*rho_i      no h^2 on the source

    and the observable the package's manifest calls ``discrete_gradient``
    ("sums all six neighbour differences"), i.e.
    ``g_hist = (1/h) * sum_{6 neighbours} (Phi_i - Phi_j)``, which on an
    interior node returns twice the axis-centred gradient.

``rule="normalized"``
    The continuum-calibrated chain fixed by
    ``adr/ADR-EFC-GRAPHAQUAL-NORMALIZATION-2026-11-16``:

        node measure h^3,   RHS = 4*pi*G*rho*h^2
        w_face = mu(|g_face| / a0),  g_face = 0.5*(g_i + g_j)
        g = centred-difference gradient (one-sided at the mesh edge)

Both are solved with the same nonlinear machinery so that the only difference
between two runs is the discretization convention.

Boundary conditions
-------------------
``bc="dirichlet"``  rows with ``r > r_max - margin*h`` are pinned (Phi = phi_bc).
``bc="open"``       no pinned rows; outer cube faces are dropped (zero flux),
                    exactly the "open" boundary declared by
                    ``data/parameters.json`` in the paper package.  For a net
                    monopole this system is *inconsistent* by the discrete
                    divergence theorem; the drift is measured, not hidden.

Nonlinear solve
---------------
Picard/Newton on the frozen-weight Laplacian::

    L_w(Phi) Phi_new = -rhs

with the weights frozen at the current iterate.  Each linear solve is an
SPD matrix-free conjugate-gradient solve with a Jacobi preconditioner,
warm-started from the previous iterate.  The nonlinear residual::

    R_i = sum_j w_ij (Phi_j - Phi_i) - rhs_i

is reported for every run, normalized by ``||rhs||_inf``.

This module is an analysis instrument for a robustness study.  It is not a
physical model and asserts no physical constant.
"""
from __future__ import annotations

import math
import numpy as np
from dataclasses import dataclass, field
from scipy.sparse.linalg import cg


# --------------------------------------------------------------------------
# interpolation functions
# --------------------------------------------------------------------------
def mu_standard(x):
    """mu(x) = x / sqrt(1 + x^2)  (standard AQUAL)."""
    return x / np.sqrt(1.0 + x * x)


def mu_pure_mond(x):
    """mu(x) = x  (exact deep-MOND limit; used as an analytic control)."""
    return x


def mu_newton(x):
    """mu(x) = 1  (Newtonian control)."""
    return np.ones_like(np.asarray(x, dtype=float))


MU = {
    "standard": mu_standard,
    "pure_mond": mu_pure_mond,
    "newton": mu_newton,
}


# --------------------------------------------------------------------------
# mesh
# --------------------------------------------------------------------------
@dataclass
class Mesh:
    """Cubic mesh with a declared boundary convention.

    ``bc="sphere"``    every node outside the inscribed sphere r > R_bc is
                       pinned (Phi = 0).  R_bc defaults to half the box side,
                       so the Dirichlet surface is a sphere, not a cube.
    ``bc="dirichlet"`` only the outermost shell r > r_max - margin*h is pinned;
                       the cube faces are graph-truncated (zero flux), which is
                       the "spherical margin shell" of the native v2 solver.
    ``bc="open"``      nothing is pinned: the truncated graph, i.e. the "open"
                       boundary declared in the paper package.
    """

    N: int
    h: float
    margin: float = 1.5
    bc: str = "dirichlet"
    r_bc: float | None = None

    def __post_init__(self):
        ax = (np.arange(self.N) - (self.N - 1) / 2.0) * self.h
        self.ax = ax
        X, Y, Z = np.meshgrid(ax, ax, ax, indexing="ij")
        self.X, self.Y, self.Z = X, Y, Z
        self.r = np.sqrt(X * X + Y * Y + Z * Z)
        self.rmax = float(self.r.max())
        self.side = (self.N - 1) * self.h
        if self.bc == "sphere":
            R = 0.5 * self.side if self.r_bc is None else float(self.r_bc)
            self.pin = self.r > R
            self.r_bc = R
        elif self.bc == "dirichlet":
            self.pin = self.r > (self.rmax - self.margin * self.h)
            self.r_bc = float(np.mean(self.r[self.pin]))
        elif self.bc == "open":
            self.pin = np.zeros((self.N,) * 3, dtype=bool)
            self.r_bc = float("nan")
        else:
            raise ValueError(f"unknown bc {self.bc!r}")

    @property
    def n_nodes(self):
        return self.N ** 3

    def density_point(self, M, center=None, r_s=None, G=1.0):
        """Node density with sum(rho)*h^3 = M over a strict-sphere support."""
        if center is None:
            dist = self.r
        else:
            cx, cy, cz = center
            dist = np.sqrt((self.X - cx) ** 2 + (self.Y - cy) ** 2 + (self.Z - cz) ** 2)
        if r_s is None:
            # single node at the origin for odd N
            i = (self.N - 1) // 2
            rho = np.zeros((self.N, self.N, self.N))
            rho[i, i, i] = M / self.h ** 3
            return rho
        mask = dist < r_s
        n_src = int(mask.sum())
        if n_src == 0:
            raise ValueError("source support contains no nodes")
        rho = np.zeros((self.N, self.N, self.N))
        rho[mask] = M / (n_src * self.h ** 3)
        return rho


# --------------------------------------------------------------------------
# operators (3D arrays, axis-aligned cubic faces)
# --------------------------------------------------------------------------
def grad_central(Phi, h):
    """Centred gradient, one-sided at the mesh edge (matches kernel/operators)."""
    gx = np.empty_like(Phi)
    gx[1:-1] = (Phi[2:] - Phi[:-2]) / (2.0 * h)
    gx[0] = (Phi[1] - Phi[0]) / h
    gx[-1] = (Phi[-1] - Phi[-2]) / h
    gy = np.empty_like(Phi)
    gy[:, 1:-1] = (Phi[:, 2:] - Phi[:, :-2]) / (2.0 * h)
    gy[:, 0] = (Phi[:, 1] - Phi[:, 0]) / h
    gy[:, -1] = (Phi[:, -1] - Phi[:, -2]) / h
    gz = np.empty_like(Phi)
    gz[:, :, 1:-1] = (Phi[:, :, 2:] - Phi[:, :, :-2]) / (2.0 * h)
    gz[:, :, 0] = (Phi[:, :, 1] - Phi[:, :, 0]) / h
    gz[:, :, -1] = (Phi[:, :, -1] - Phi[:, :, -2]) / h
    return gx, gy, gz


def _face_avg(a, axis):
    lo = [slice(None)] * 3
    hi = [slice(None)] * 3
    lo[axis] = slice(0, -1)
    hi[axis] = slice(1, None)
    return 0.5 * (a[tuple(lo)] + a[tuple(hi)])


def face_weights_face_mu(Phi, h, a0, mu, floor=0.0):
    """w on x/y/z faces from the symmetric full-vector face gradient norm."""
    gx, gy, gz = grad_central(Phi, h)
    w = []
    for axis in range(3):
        fx = _face_avg(gx, axis)
        fy = _face_avg(gy, axis)
        fz = _face_avg(gz, axis)
        norm = np.sqrt(fx * fx + fy * fy + fz * fz)
        w.append(np.maximum(mu(norm / a0), floor))
    return w


def face_weights_edge_mu(Phi, h, a0, mu, floor=0.0):
    """w on x/y/z faces from the single edge difference (the published rule)."""
    w = []
    for axis in range(3):
        lo = [slice(None)] * 3
        hi = [slice(None)] * 3
        lo[axis] = slice(0, -1)
        hi[axis] = slice(1, None)
        d = np.abs(Phi[tuple(hi)] - Phi[tuple(lo)]) / (a0 * h)
        w.append(np.maximum(mu(d), floor))
    return w


def _unit_weights(N):
    return [np.ones((N - 1, N, N)), np.ones((N, N - 1, N)), np.ones((N, N, N - 1))]


def apply_laplacian(v, w):
    """F_i = sum_j w_ij (v_j - v_i)   (zero flux at cube faces).

    This is the discrete field-equation operator: the equation is ``F = rhs``.
    """
    out = np.zeros_like(v)
    for axis, wa in enumerate(w):
        lo = [slice(None)] * 3
        hi = [slice(None)] * 3
        lo[axis] = slice(0, -1)
        hi[axis] = slice(1, None)
        d = v[tuple(hi)] - v[tuple(lo)]
        f = wa * d
        out[tuple(lo)] += f
        out[tuple(hi)] -= f
    return out


def discrete_flux(Phi, w):
    """Physical flux sum:  F_i = sum_j w_ij (Phi_j - Phi_i).

    Equals minus the SPD field operator, so the field equation is
    ``-F = rhs`` i.e. ``sum_j w_ij (Phi_i - Phi_j) = 4 pi G rho_i h^2``.
    """
    return apply_laplacian(Phi, w)


def field_op(Phi, w):
    """SPD field operator  (L Phi)_i = sum_j w_ij (Phi_i - Phi_j)."""
    return -apply_laplacian(Phi, w)


def observable_g_hist(Phi, h):
    """The historical "six-neighbour" gradient observable, per ADR-EFC-GRAPHAQUAL.

    Each axis component is the difference of the two opposite neighbours,
    ``(Phi_{i+e} - Phi_{i-e}) / h`` -- i.e. the centred difference *without* the
    central-gradient normalisation 1/(2h) -- so an interior node returns twice
    the axis gradient of ``observable_g_mag``.  At a mesh edge only one
    neighbour exists and the one-sided difference is used (factor 1).
    """
    comps = []
    for axis in range(3):
        g = np.empty_like(Phi)
        lo1 = [slice(None)] * 3
        hi1 = [slice(None)] * 3
        lo1[axis] = slice(0, -2)
        hi1[axis] = slice(2, None)
        g[tuple([slice(None)] * 3)] = 0.0
        mid = [slice(None)] * 3
        mid[axis] = slice(1, -1)
        g[tuple(mid)] = (Phi[tuple(hi1)] - Phi[tuple(lo1)]) / h
        first = [slice(None)] * 3
        first[axis] = 0
        second = [slice(None)] * 3
        second[axis] = 1
        g[tuple(first)] = (Phi[tuple(second)] - Phi[tuple(first)]) / h
        last = [slice(None)] * 3
        last[axis] = -1
        pen = [slice(None)] * 3
        pen[axis] = -2
        g[tuple(last)] = (Phi[tuple(last)] - Phi[tuple(pen)]) / h
        comps.append(g)
    return np.sqrt(comps[0] ** 2 + comps[1] ** 2 + comps[2] ** 2)


def observable_g_mag(Phi, h):
    """Centred-difference gradient magnitude at nodes."""
    gx, gy, gz = grad_central(Phi, h)
    return np.sqrt(gx * gx + gy * gy + gz * gz)


# --------------------------------------------------------------------------
# linear solve: matrix-free CG with Jacobi preconditioner and pinned rows
# --------------------------------------------------------------------------
class _Op:
    """SPD operator with pinned (Dirichlet) rows replaced by identity."""

    def __init__(self, w, pin, shape):
        self.w = w
        self.pin = pin
        self.shape = shape
        self.diag = self._diag()

    def _diag(self):
        acc = np.zeros(self.shape, dtype=float)
        for axis, wa in enumerate(self.w):
            lo = [slice(None)] * 3
            hi = [slice(None)] * 3
            lo[axis] = slice(0, -1)
            hi[axis] = slice(1, None)
            acc[tuple(lo)] += wa
            acc[tuple(hi)] += wa
        acc[self.pin] = 1.0
        return acc

    def matvec(self, v):
        out = -apply_laplacian(v, self.w)
        out[self.pin] = v[self.pin]
        return out


def _anderson_next(Xs, Fs):
    """Anderson acceleration: x_next = sum_i c_i (x_i + f_i), sum_i c_i = 1."""
    m = len(Fs)
    if m == 1:
        return Xs[0] + Fs[0]
    A = np.empty((m, m))
    for i in range(m):
        fi = Fs[i].ravel()
        for j in range(i, m):
            v = float(np.dot(fi, Fs[j].ravel()))
            A[i, j] = v
            A[j, i] = v
    # KKT system for  min ||sum c_i f_i||  s.t.  sum c_i = 1
    K = np.zeros((m + 1, m + 1))
    K[:m, :m] = A + 1e-14 * np.trace(A) * np.eye(m)
    K[:m, m] = 1.0
    K[m, :m] = 1.0
    rhs = np.zeros(m + 1)
    rhs[m] = 1.0
    try:
        sol = np.linalg.solve(K, rhs)
    except np.linalg.LinAlgError:
        return Xs[-1] + Fs[-1]
    c = sol[:m]
    if not np.all(np.isfinite(c)):
        return Xs[-1] + Fs[-1]
    out = np.zeros_like(Xs[0])
    for ci, xi, fi in zip(c, Xs, Fs):
        out += ci * (xi + fi)
    return out


def _solve_linear(w, b, pin, x0=None, rtol=1e-11, maxiter=None):
    shape = (w[0].shape[0] + 1,) * 3
    op = _Op(w, pin, shape)
    M = 1.0 / np.maximum(op.diag, 1e-300)
    n = int(np.prod(shape))
    if maxiter is None:
        maxiter = int(min(4000, 20 * shape[0]))
    it = {"n": 0}

    def mv(v):
        it["n"] += 1
        return op.matvec(v)

    from scipy.sparse.linalg import LinearOperator
    A = LinearOperator((n, n), matvec=lambda v: mv(v.reshape(shape)).ravel(), dtype=float)
    Mi = LinearOperator((n, n), matvec=lambda v: (M.ravel() * v), dtype=float)
    x0f = np.zeros(n) if x0 is None else x0.ravel().copy()
    x, info = cg(A, b.ravel(), x0=x0f, rtol=rtol, atol=0.0, maxiter=maxiter, M=Mi)
    return x.reshape(shape), info, it["n"]


# --------------------------------------------------------------------------
# nonlinear solve
# --------------------------------------------------------------------------
@dataclass
class Solution:
    Phi: np.ndarray
    w: list
    residual: float            # ||F - rhs||_inf / ||rhs||_inf
    residual_abs: float
    iterations: int
    linear_iterations_total: int
    converged: bool
    history: list = field(default_factory=list)
    cg_incomplete: int = 0


def g_analytic(r, M, a0, G=1.0, mu="standard"):
    """Continuum AQUAL point-source acceleration (standard mu, closed form)."""
    r = np.maximum(np.asarray(r, dtype=float), 1e-30)
    gN = G * M / (r * r)
    if mu == "newton":
        return gN
    if mu == "pure_mond":
        return np.sqrt(a0 * gN)
    s = gN / a0
    y = 0.5 * (s + np.sqrt(s * s + 4.0))
    return a0 * np.sqrt(np.maximum(y * y - 1.0, 0.0))


def initial_potential(mesh, M, a0, G=1.0, mu="standard"):
    """Continuum AQUAL radial potential, used as the warm start.

    Phi(r) = + integral_r^R g dr'  with Phi = 0 at the pinned shell radius R,
    matching the sign convention of the solved equation
    (sum_j w_ij (Phi_i - Phi_j) = 4 pi G rho_i h^2).
    """
    if mesh.pin.any():
        R = float(np.mean(mesh.r[mesh.pin]))
    else:
        R = 0.5 * mesh.side
    rr = np.geomspace(max(1e-3 * mesh.h, 1e-6), R * 1.2, 4000)
    g = g_analytic(rr, M, a0, G, mu)
    integ = np.concatenate([[0.0], np.cumsum(0.5 * (g[1:] + g[:-1]) * np.diff(rr))])
    tot = np.interp(R, rr, integ)
    Phi = tot - np.interp(np.maximum(mesh.r, rr[0]), rr, integ)
    Phi[mesh.r >= R] = 0.0
    return Phi


def solve_field(mesh: Mesh, rho, a0, G=1.0, rule="normalized", mu="standard",
                phi_bc=0.0, tol=1e-9, maxiter=80, relax=1.0,
                rtol_linear=1e-11, verbose=False, max_linear_iter=None,
                stop_on_change=None, w_floor=0.0, fixed_iterations=None,
                anderson=8, initial="analytic"):
    """Solve the discrete AQUAL equation.  Returns a :class:`Solution`."""
    mu_f = MU[mu] if isinstance(mu, str) else mu
    if rule == "normalized":
        rhs = 4.0 * math.pi * G * rho * mesh.h ** 2
    elif rule == "published":
        rhs = 4.0 * math.pi * G * rho
    else:
        raise ValueError(rule)

    pin = mesh.pin
    b = rhs.copy()
    # phi_bc may be a scalar (uniform Dirichlet value) or a full array; the
    # array form exists so that a uniform external field can be imposed as a
    # linear gradient on the Dirichlet surface (see kt5_efe.py).  The scalar
    # path is unchanged.
    _bc_arr = None
    if np.ndim(phi_bc) > 0:
        _bc_arr = np.broadcast_to(np.asarray(phi_bc, dtype=float), pin.shape)
        b[pin] = _bc_arr[pin]
    else:
        b[pin] = phi_bc

    Phi = np.zeros_like(rho)
    if _bc_arr is None:
        Phi[pin] = phi_bc
    else:
        Phi[pin] = _bc_arr[pin]

    if rule == "normalized":
        w_func = lambda P: face_weights_face_mu(P, mesh.h, a0, mu_f, floor=w_floor)
    else:
        w_func = lambda P: face_weights_edge_mu(P, mesh.h, a0, mu_f, floor=w_floor)

    # Warm start.  AQUAL's mu(0) = 0 makes Phi = 0 a degenerate starting point,
    # so the first iterate is either the linear (Newtonian) solution or the
    # closed-form continuum radial profile.
    M_eff = float(np.sum(rho) * mesh.h ** 3)
    if initial == "analytic" and M_eff > 0:
        Phi = initial_potential(mesh, M_eff, a0, G,
                                mu if isinstance(mu, str) else "standard")
        if _bc_arr is None:
            Phi[pin] = phi_bc
        else:
            Phi[pin] = _bc_arr[pin]
        lin_total = 0
        cg_incomplete = 0
    else:
        Phi, info0, nit0 = _solve_linear(_unit_weights(mesh.N), b, pin, x0=Phi,
                                         rtol=rtol_linear, maxiter=max_linear_iter)
        lin_total = nit0
        cg_incomplete = 0 if info0 == 0 else 1
    converged = False
    change = np.inf
    it = 0
    history = []
    w = w_func(Phi)
    Xs, Fs = [], []
    prev_resn = np.inf
    for it in range(1, maxiter + 1):
        G, info, nit = _solve_linear(w, b, pin, x0=Phi, rtol=rtol_linear,
                                     maxiter=max_linear_iter)
        lin_total += nit
        cg_incomplete += 0 if info == 0 else 1
        if rule == "published" and mesh.bc == "open":
            # no pinned rows: the system is singular up to a constant; fix gauge
            G = G - np.mean(G[~pin]) + np.mean(Phi[~pin])
        if anderson:
            Xs.append(Phi.copy())
            Fs.append(G - Phi)
            if len(Xs) > max(1, anderson) + 1:
                Xs.pop(0)
                Fs.pop(0)
            Phi_new = _anderson_next(Xs, Fs)
        else:
            Phi_new = G
        if relax != 1.0:
            Phi_new = Phi + relax * (Phi_new - Phi)
        change = float(np.max(np.abs(Phi_new - Phi)))
        Phi = Phi_new
        w_new = w_func(Phi)
        F = field_op(Phi, w_new)
        res = F - rhs
        res[pin] = 0.0
        resn = float(np.max(np.abs(res)) / (np.max(np.abs(rhs)) + 1e-300))
        history.append({"iter": it, "change": change, "residual": resn,
                        "linear_iters": nit})
        if verbose:
            print(f"    it {it:3d}  change {change:.3e}  resid {resn:.3e}  cg {nit}")
        w = w_new
        if fixed_iterations is not None:
            ok = it >= fixed_iterations
        elif stop_on_change is not None:
            ok = change < stop_on_change
        else:
            ok = resn < tol
        if ok:
            converged = (fixed_iterations is not None) or (resn < tol)
            break
        if resn > 5.0 * prev_resn and len(Xs) > 2:
            # Anderson stalled: drop the history and take a plain Picard step
            Xs, Fs = [], []
            prev_resn = np.inf
            continue
        prev_resn = min(prev_resn, resn)
    F = field_op(Phi, w)
    res = F - rhs
    res[pin] = 0.0
    res_abs = float(np.max(np.abs(res)))
    resn = res_abs / (float(np.max(np.abs(rhs))) + 1e-300)
    return Solution(Phi=Phi, w=w, residual=resn, residual_abs=res_abs,
                    iterations=it, linear_iterations_total=lin_total,
                    converged=converged, history=history,
                    cg_incomplete=cg_incomplete)


# --------------------------------------------------------------------------
# diagnostics
# --------------------------------------------------------------------------
def shell_mean(values, mesh, r, dr=0.5):
    m = np.abs(mesh.r - r) <= dr
    if m.sum() == 0:
        return float("nan"), 0
    return float(np.mean(values[m])), int(m.sum())


def shell_rms(values, mesh, r, dr=0.5):
    m = np.abs(mesh.r - r) <= dr
    if m.sum() == 0:
        return float("nan"), 0
    return float(np.sqrt(np.mean(values[m] ** 2))), int(m.sum())


def gauss_flux(Phi, w, mesh, r):
    """Physical outward AQUAL flux through the graph cut at radius r.

    Each crossing face contributes mu * (Phi_out - Phi_in); the face area is
    h^2 and the normal derivative is (Phi_out-Phi_in)/h, so the physical flux
    is h * sum_faces w (Phi_out - Phi_in).  Equals 4 pi G M for any surface
    enclosing only the source -- the discrete Gauss law.
    """
    inside = mesh.r < r
    total = 0.0
    for axis, wa in enumerate(w):
        lo = [slice(None)] * 3
        hi = [slice(None)] * 3
        lo[axis] = slice(0, -1)
        hi[axis] = slice(1, None)
        in_lo = inside[tuple(lo)]
        in_hi = inside[tuple(hi)]
        crossing = in_lo != in_hi
        if crossing.any():
            dPhi = Phi[tuple(hi)] - Phi[tuple(lo)]
            sign = np.where(in_lo, 1.0, -1.0)
            total += float(np.sum((wa * dPhi * sign)[crossing]))
    return total * mesh.h


def radial_profile(sol: Solution, mesh: Mesh, radii, dr=0.5, a0=None,
                   G=1.0, M=None, h=None):
    """Measured g, rms g and Gauss-consistent g on spherical shells.

    Returns a list of dicts with the three estimators:

    ``g_mean``   angular mean of |grad Phi| on the shell
    ``g_rms``    angular rms of |grad Phi| on the shell
    ``g_gauss``  from the discrete Gauss law:  mu(g) g = F_Gauss / (4 pi r^2)
    ``g_hist``   angular mean of the published six-neighbour observable / 2
    """
    h = mesh.h if h is None else h
    gmag = observable_g_mag(sol.Phi, h)
    ghist = observable_g_hist(sol.Phi, h) / 2.0
    out = []
    for r in radii:
        gm, n1 = shell_mean(gmag, mesh, r, dr)
        gr, _ = shell_rms(gmag, mesh, r, dr)
        gh, _ = shell_mean(np.abs(ghist), mesh, r, dr)
        flux = gauss_flux(sol.Phi, sol.w, mesh, r)
        row = {"r": r, "n": n1, "g_mean": gm, "g_rms": gr, "g_hist": gh,
               "flux": flux}
        if a0 is not None and G is not None:
            # g_gauss solves mu(g) g = flux/(4 pi r^2)
            target = flux / (4.0 * math.pi * r * r)
            row["mu_g_flux"] = target
            if target > 0:
                row["g_gauss"] = _invert_mu(target, a0)
        out.append(row)
    return out


def _invert_mu(target, a0, mu="standard"):
    """Solve mu(g/a0) * g = target for g (monotone; bisection)."""
    lo, hi = 1e-30, max(1e3 * a0, 1e3 * target)
    f = MU[mu]
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        if float(f(mid / a0)) * mid < target:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


def g_newton(r, M, G=1.0):
    return G * M / (r * r)


def c_of_g(g, gN, a0):
    """C = g / sqrt(a0 gN)  (the published definition)."""
    return g / math.sqrt(a0 * gN)


def c_analytic_standard(r, M, a0, G=1.0):
    """Continuum AQUAL point-source value: C(x) = (1+x^2)^(1/4), x = g/a0."""
    gN = G * M / (r * r)
    # g^2/a0 / sqrt(1+x^2) = gN  ->  g = sqrt(a0 gN) (1+x^2)^(1/4)
    x2 = None
    # solve x from  x^2/sqrt(1+x^2) * a0 = gN
    s = gN / a0
    # x^2 = s sqrt(1+x^2)  -> let y=sqrt(1+x^2): y^2-1 = s y -> y = (s+sqrt(s^2+4))/2
    y = 0.5 * (s + math.sqrt(s * s + 4.0))
    x2 = y * y - 1.0
    return (1.0 + x2) ** 0.25
