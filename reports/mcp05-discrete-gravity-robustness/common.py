"""Shared helpers for the discrete-gravity robustness protocol."""
import json
import math
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import aqual3d as A


def shell_rows(sol, mesh, radii, M, a0, G=1.0, dr_frac=0.25, dr_min=None):
    """Per-shell measurements with an apples-to-apples analytic reference.

    ``g_an_shell`` is the continuum AQUAL acceleration averaged over the *same*
    node set, so ``rel_dev`` isolates discretization from shell bias.
    ``g_six`` is the published six-neighbour observable (manifest
    ``discrete_gradient``) divided by nothing -- i.e. twice the centred value
    for an interior node (see V6).
    """
    gmag = A.observable_g_mag(sol.Phi, mesh.h)
    gsix = np.abs(A.observable_g_hist(sol.Phi, mesh.h))
    rows = []
    for r in radii:
        # width: proportional to the radius, but never thinner than a cell
        d = max(dr_frac * r, 0.6 * mesh.h, dr_min or 0.0)
        m = np.abs(mesh.r - r) <= d
        if m.sum() < 6:
            continue
        gm = float(np.mean(gmag[m]))
        gan = float(np.mean(A.g_analytic(mesh.r[m], M, a0, G)))
        gN = A.g_newton(r, M, G)
        rM = math.sqrt(G * M / a0)
        # apples-to-apples reference: same nodes, same estimator
        gN_shell = float(np.mean(G * M / np.maximum(mesh.r[m], 1e-30) ** 2))
        C_an_shell = gan / math.sqrt(a0 * gN_shell)
        rows.append({
            "r": float(r), "n": int(m.sum()),
            "r_over_rM": r / rM, "x": rM / r,
            "g_mean": gm, "g_six": float(np.mean(gsix[m])),
            "g_an_shell": gan, "rel_dev": gm / gan - 1.0,
            "C_meas": A.c_of_g(gm, gN, a0),
            "C_six": A.c_of_g(float(np.mean(gsix[m])), gN, a0),
            "C_analytic": A.c_analytic_standard(r, M, a0, G),
            "C_an_shell": C_an_shell,
            "flux_over_4piGM": A.gauss_flux(sol.Phi, sol.w, mesh, r) / (4 * math.pi * G * M),
        })
    return rows


def solve_case(N, h, M, a0, radii, rule="normalized", mu="standard", bc="sphere",
               r_bc=None, margin=1.5, dr_frac=0.25, tol=1e-9, maxiter=80,
               r_s=None, center=None, extra=None, pin_corner=False):
    mesh = A.Mesh(N=N, h=h, margin=margin, bc=bc, r_bc=r_bc)
    if pin_corner:
        mesh.pin[0, 0, 0] = True
    rho = mesh.density_point(M, center=center, r_s=r_s)
    import time
    t = time.time()
    sol = A.solve_field(mesh, rho, a0=a0, rule=rule, mu=mu, tol=tol, maxiter=maxiter)
    el = time.time() - t
    rows = shell_rows(sol, mesh, radii, M, a0, dr_frac=dr_frac)
    case = {"N": N, "h": h, "side": mesh.side, "r_bc": getattr(mesh, "r_bc", None),
            "M": M, "a0": a0, "rM": math.sqrt(M / a0), "rule": rule, "mu": mu,
            "bc": bc, "margin": margin, "r_s": r_s,
            "residual": sol.residual, "converged": sol.converged,
            "iters": sol.iterations, "seconds": round(el, 1), "rows": rows}
    if extra:
        case.update(extra)
    return case


def find_crossing(rows, level, key="g_mean"):
    """Radius where g(r) = level, by log-log interpolation between shells."""
    rs = [row["r"] for row in rows]
    gs = [row[key] for row in rows]
    for i in range(len(rows) - 1):
        g1, g2 = gs[i], gs[i + 1]
        if (g1 - level) * (g2 - level) <= 0 and g1 != g2:
            lr1, lr2 = math.log(rs[i]), math.log(rs[i + 1])
            lg1, lg2 = math.log(max(g1, 1e-300)), math.log(max(g2, 1e-300))
            t = (math.log(level) - lg1) / (lg2 - lg1)
            return math.exp(lr1 + t * (lr2 - lr1))
    return float("nan")


def fit_power_law(xs, ys):
    """Least-squares slope of log y vs log x, with residual scatter."""
    xs = np.asarray(xs, float)
    ys = np.asarray(ys, float)
    ok = np.isfinite(xs) & np.isfinite(ys) & (xs > 0) & (ys > 0)
    if ok.sum() < 2:
        return float("nan"), float("nan"), int(ok.sum())
    lx, ly = np.log(xs[ok]), np.log(ys[ok])
    A_ = np.vstack([lx, np.ones_like(lx)]).T
    coef, res, *_ = np.linalg.lstsq(A_, ly, rcond=None)
    pred = A_ @ coef
    scatter = float(np.sqrt(np.sum((ly - pred) ** 2) / max(1, ok.sum() - 2)))
    return float(coef[0]), scatter, int(ok.sum())


def dump(name, obj):
    with open(name, "w") as f:
        json.dump(obj, f, indent=1, default=float)
    print(f"-> {name}")
