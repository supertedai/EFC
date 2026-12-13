"""KT4 — broken superposition on the cubic-graph AQUAL operator.

The paper (DOI 10.6084/m9.figshare.31348411, eq. 15) reports

    delta_Phi / Phi_max = 13.7 %   for two equal point masses at d = 8 a

with ``delta_Phi = Phi_joint - (Phi_1 + Phi_2)`` and *no* stated value of a0,
no stated box, no stated resolution, no stated definition of ``Phi_max``, and
no stated source smearing.  ``src/kill_tests.py:run_kt4()`` returns the number
as a literal.

This module re-derives the quantity from the operator itself (eq. 4-6) and asks
which of the missing choices the number belongs to.

Instrument: ``aqual3d.py`` in this directory, ``rule="normalized"`` (the chain
validated against analytic AQUAL in ``validate.py``).  The ``published`` rule is
run as a variant.

One defect in the shared instrument is worked around, not patched, so that this
directory's earlier numbers stay reproducible: ``Mesh.density_point(M, center=..)``
without ``r_s`` places the mass at the *origin* and silently ignores ``center``.
``point_source()`` below is the center-aware placement this study needs.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import aqual3d as A  # noqa: E402


def point_source(mesh, M, node):
    """rho = M/h^3 on a single node (index tuple).  Centre-aware."""
    rho = np.zeros((mesh.N,) * 3)
    rho[node] += M / mesh.h ** 3
    return rho


def node_at(mesh, x, y, z):
    """Index tuple of the node nearest to a physical coordinate."""
    i = int(round(x / mesh.h + (mesh.N - 1) / 2.0))
    j = int(round(y / mesh.h + (mesh.N - 1) / 2.0))
    k = int(round(z / mesh.h + (mesh.N - 1) / 2.0))
    for idx, n in zip((i, j, k), (mesh.N,) * 3):
        if not (0 <= idx < n):
            raise ValueError(f"source at {(x, y, z)} falls outside the mesh")
    return (i, j, k)


def superposition_violation(mesh, rho1, rho2, a0, rule="normalized", mu="standard",
                            tol=1e-9, maxiter=60, rtol_linear=1e-11):
    """Solve the three problems and return the potential differences + diagnostics."""
    kw = dict(a0=a0, rule=rule, mu=mu, tol=tol, maxiter=maxiter, rtol_linear=rtol_linear)
    t0 = time.time()
    s1 = A.solve_field(mesh, rho1, **kw)
    s2 = A.solve_field(mesh, rho2, **kw)
    sj = A.solve_field(mesh, rho1 + rho2, **kw)
    elapsed = time.time() - t0
    d = sj.Phi - s1.Phi - s2.Phi
    return s1, s2, sj, d, elapsed


def measure(mesh, pos, M, a0, rule="normalized", mu="standard", tol=1e-9,
            maxiter=60, d_sep=None):
    """All reported normalizations of delta_Phi for one configuration."""
    rho1 = point_source(mesh, M, node_at(mesh, *pos[0]))
    rho2 = point_source(mesh, M, node_at(mesh, *pos[1]))
    s1, s2, sj, d, el = superposition_violation(mesh, rho1, rho2, a0, rule=rule,
                                                mu=mu, tol=tol, maxiter=maxiter)
    interior = ~mesh.pin
    absd = np.abs(d)
    absj = np.abs(sj.Phi)

    xm, ym, zm = 0.5 * (pos[0][0] + pos[1][0]), 0.5 * (pos[0][1] + pos[1][1]), 0.5 * (pos[0][2] + pos[1][2])
    mid = node_at(mesh, xm, ym, zm)
    # core = nodes within 2 d of the binary centre
    core = mesh.r < 2.0 * (d_sep or 0.0) if d_sep else interior

    peak = float(absd[interior].max())
    phi_max = float(absj[interior].max())
    g_mid = A.g_newton(d_sep / 2.0 if d_sep else 1.0, M) if d_sep else float("nan")

    row = {
        "config": {
            "N": mesh.N, "h": mesh.h, "side": mesh.side, "bc": mesh.bc,
            "a0": a0, "M": M, "rule": rule, "mu": mu, "tol": tol,
            "pos": [list(p) for p in pos], "d": d_sep,
        },
        # delta_Phi / Phi_max, four definitions of the denominator
        "ratio_peak": peak / phi_max,
        "ratio_saddle": float(absd[mid] / absj[mid]) if absj[mid] > 0 else float("nan"),
        "ratio_rms": float(np.sqrt(np.mean(d[interior] ** 2)) / np.sqrt(np.mean(sj.Phi[interior] ** 2))),
        "ratio_core": float(absd[core].max() / absj[core].max()) if core.any() else float("nan"),
        # raw numbers
        "dphi_peak": peak,
        "phi_max": phi_max,
        "phi_at_mid": float(sj.Phi[mid]),
        "dphi_at_mid": float(d[mid]),
        "dphi_sign_at_mid": float(np.sign(d[mid])),
        # the dimensionless field strength that sets the nonlinearity
        "x_source_external": float(g_mid / a0),   # Newtonian field of one mass at the midpoint, in a0
        "rM": math.sqrt(M / a0),
        # solver bookkeeping
        "residual": [s1.residual, s2.residual, sj.residual],
        "converged": [s1.converged, s2.converged, sj.converged],
        "iters": [s1.iterations, s2.iterations, sj.iterations],
        "seconds": round(el, 1),
    }
    # smoothness: fraction of delta_Phi variance carried by its own mean gradient
    # structure -- a noise field would sit near the discretization scale, a
    # structural one at the separation scale.
    gx, gy, gz = A.grad_central(d, mesh.h)
    row["smoothness"] = {
        "dphi_peak_over_rms": float(peak / (np.sqrt(np.mean(d[core] ** 2)) + 1e-300)) if core.any() else float("nan"),
        "grad_scale_over_h": float(
            (np.sqrt(np.mean(d[core] ** 2)) / (np.sqrt(np.mean((gx[core] ** 2 + gy[core] ** 2 + gz[core] ** 2))) + 1e-300)) / mesh.h
        ) if core.any() else float("nan"),
    }
    # solver-noise floor: delta_Phi measured at a looser tolerance
    return row


def noise_floor(mesh, pos, M, a0, tols=(1e-8, 1e-10)):
    """How much of delta_Phi is solver noise?  Same configuration, two tolerances."""
    out = {}
    for tol in tols:
        row = measure(mesh, pos, M, a0, tol=tol, d_sep=abs(pos[1][0] - pos[0][0]))
        out[f"tol_{tol:g}"] = {"ratio_peak": row["ratio_peak"], "ratio_saddle": row["ratio_saddle"],
                               "dphi_peak": row["dphi_peak"], "residual": row["residual"]}
    return out


def stage_a0_scan(out, a0_list=(0.03, 0.1, 0.3, 1.0, 3.0, 10.0), N=41, h=1.0, M=1.0):
    """The missing parameter: a0.  d = 8h everywhere, as specified by the paper."""
    d = 8.0 * h
    pos = [(-0.5 * d, 0.0, 0.0), (0.5 * d, 0.0, 0.0)]
    rows = []
    for a0 in a0_list:
        mesh = A.Mesh(N=N, h=h, bc="sphere")
        row = measure(mesh, pos, M, a0, d_sep=d)
        rows.append(row)
        print(f"  a0={a0:<8g} ratio_peak={row['ratio_peak']:.4f} ratio_saddle={row['ratio_saddle']:.4f} "
              f"ratio_rms={row['ratio_rms']:.4f} ratio_core={row['ratio_core']:.4f} "
              f"x_mid={row['x_source_external']:.3g} resid={max(row['residual']):.1e}")
    out["a0_scan"] = {"N": N, "h": h, "M": M, "d": d, "rows": rows}


def stage_variants(out, a0_primary=1.0, N=41, h=1.0, M=1.0):
    """Resolution, box, source smearing, operator rule, boundary rule."""
    d = 8.0 * h
    pos = [(-0.5 * d, 0.0, 0.0), (0.5 * d, 0.0, 0.0)]
    rows = []

    def run(tag, **kw):
        N_, h_ = kw.pop("N", N), kw.pop("h", h)
        dd = 8.0 * h_
        p = [(-0.5 * dd, 0.0, 0.0), (0.5 * dd, 0.0, 0.0)]
        mesh = A.Mesh(N=N_, h=h_, bc=kw.pop("bc", "sphere"))
        row = measure(mesh, p, M, a0_primary, d_sep=dd, **kw)
        row["tag"] = tag
        rows.append(row)
        print(f"  {tag:<26} ratio_peak={row['ratio_peak']:.4f} ratio_saddle={row['ratio_saddle']:.4f} "
              f"ratio_core={row['ratio_core']:.4f} resid={max(row['residual']):.1e}")

    run("baseline N=41 h=1")
    run("box N=61 h=1", N=61)
    run("box N=31 h=1", N=31)
    run("refined N=81 h=0.5", N=81, h=0.5)
    run("published rule", rule="published")
    run("dirichlet bc", bc="dirichlet")
    out["variants"] = {"a0": a0_primary, "M": M, "rows": rows}


def stage_smearing(out, a0_primary=1.0, N=41, h=1.0, M=1.0):
    """Point source vs a smeared support (does the near field set the ratio?)."""
    d = 8.0 * h
    rows = []
    for r_s in (None, 1.0 * h, 2.0 * h):
        mesh = A.Mesh(N=N, h=h, bc="sphere")
        if r_s is None:
            pos = [(-0.5 * d, 0.0, 0.0), (0.5 * d, 0.0, 0.0)]
            row = measure(mesh, pos, M, a0_primary, d_sep=d)
        else:
            rho1 = mesh.density_point(M, center=(-0.5 * d, 0.0, 0.0), r_s=r_s)
            rho2 = mesh.density_point(M, center=(0.5 * d, 0.0, 0.0), r_s=r_s)
            s1, s2, sj, dd, el = superposition_violation(mesh, rho1, rho2, a0_primary)
            interior = ~mesh.pin
            row = {"ratio_peak": float(np.abs(dd[interior]).max() / np.abs(sj.Phi[interior]).max()),
                   "ratio_rms": float(np.sqrt(np.mean(dd[interior] ** 2)) / np.sqrt(np.mean(sj.Phi[interior] ** 2))),
                   "residual": [s1.residual, s2.residual, sj.residual], "seconds": round(el, 1)}
        row["r_s_over_h"] = None if r_s is None else r_s / h
        rows.append(row)
        print(f"  r_s/h={row['r_s_over_h']} ratio_peak={row['ratio_peak']:.4f} "
              f"ratio_rms={row['ratio_rms']:.4f}")
    out["smearing"] = {"a0": a0_primary, "N": N, "h": h, "rows": rows}


def stage_controls(out, a0=1.0, N=41, h=1.0, M=1.0):
    """Newtonian control (operator is linear -> violation must vanish) and a
    second full run at a different tolerance to bound solver noise."""
    d = 8.0 * h
    pos = [(-0.5 * d, 0.0, 0.0), (0.5 * d, 0.0, 0.0)]
    mesh = A.Mesh(N=N, h=h, bc="sphere")
    rho1 = point_source(mesh, M, node_at(mesh, *pos[0]))
    rho2 = point_source(mesh, M, node_at(mesh, *pos[1]))
    t0 = time.time()
    s1, s2, sj, dd, _ = superposition_violation(mesh, rho1, rho2, a0, mu="newton", tol=1e-10)
    interior = ~mesh.pin
    out["newton_control"] = {
        "ratio_peak": float(np.abs(dd[interior]).max() / np.abs(sj.Phi[interior]).max()),
        "dphi_peak": float(np.abs(dd[interior]).max()),
        "seconds": round(time.time() - t0, 1),
    }
    out["noise_floor"] = noise_floor(mesh, pos, M, a0)
    print(f"  newton control dphi_peak={out['newton_control']['dphi_peak']:.3e} "
          f"ratio={out['newton_control']['ratio_peak']:.3e}")
    print(f"  noise floor {json.dumps(out['noise_floor'])}")


def stage_gauge(out, a0=1.0, N=41, h=1.0, M=1.0):
    """Is delta_Phi/Phi_max a property of the operator at all?

    Eq. (4)-(6) depend on Phi only through differences, so Phi -> Phi + c is an
    exact symmetry of the problem and the boundary value is a gauge choice.
    With a uniform Dirichlet value c the three solutions each shift by c, hence
    delta_Phi(c) = delta_Phi(0) - c.  The ratio therefore depends on c.  The
    gauge-invariant object is the *gradient* violation
    delta_g = grad(Phi_joint - Phi_1 - Phi_2).
    """
    d = 8.0 * h
    pos = [(-0.5 * d, 0.0, 0.0), (0.5 * d, 0.0, 0.0)]
    mesh = A.Mesh(N=N, h=h, bc="sphere")
    rho1 = point_source(mesh, M, node_at(mesh, *pos[0]))
    rho2 = point_source(mesh, M, node_at(mesh, *pos[1]))
    rows = []
    ref = None
    for c in (0.0, 1.0, -2.5):
        s1 = A.solve_field(mesh, rho1, a0=a0, phi_bc=c, tol=1e-9, maxiter=60)
        s2 = A.solve_field(mesh, rho2, a0=a0, phi_bc=c, tol=1e-9, maxiter=60)
        sj = A.solve_field(mesh, rho1 + rho2, a0=a0, phi_bc=c, tol=1e-9, maxiter=60)
        dd = sj.Phi - s1.Phi - s2.Phi
        interior = ~mesh.pin
        if ref is None:
            ref = dd.copy()
            shift = 0.0
        else:
            shift = float(np.mean((dd - ref)[interior]))  # predicted -c
        rows.append({
            "phi_bc": c,
            "ratio_peak": float(np.abs(dd[interior]).max() / np.abs(sj.Phi[interior]).max()),
            "dphi_peak": float(np.abs(dd[interior]).max()),
            "phi_max": float(np.abs(sj.Phi[interior]).max()),
            "shift_prediction": -c,
            "shift_measured_mean": shift,
        })
        print(f"  phi_bc={c:+.1f}: ratio_peak={rows[-1]['ratio_peak']:.4f} "
              f"dphi_peak={rows[-1]['dphi_peak']:.4f} phi_max={rows[-1]['phi_max']:.4f} "
              f"shift measured/predicted {shift:+.4f}/{rows[-1]['shift_prediction']:+.1f}")
    # explicit check of the shift law: compare delta_Phi between c=0 and c=1
    out["gauge"] = {"a0": a0, "rows": rows,
                    "statement": "operator depends on Phi only through differences, so "
                                 "delta_Phi(c) = delta_Phi(0) - c and the ratio is a "
                                 "gauge-dependent quantity"}

    # gauge-invariant replacement: the gradient-level violation
    grad = []
    for a0_ in (1.0, 10.0):
        tol = 1e-9
        s1 = A.solve_field(mesh, rho1, a0=a0_, phi_bc=0.0, tol=tol, maxiter=60)
        s2 = A.solve_field(mesh, rho2, a0=a0_, phi_bc=0.0, tol=tol, maxiter=60)
        sj = A.solve_field(mesh, rho1 + rho2, a0=a0_, phi_bc=0.0, tol=tol, maxiter=60)
        g1 = A.observable_g_mag(s1.Phi, h)
        g2 = A.observable_g_mag(s2.Phi, h)
        gj = A.observable_g_mag(sj.Phi, h)
        # vector difference, not magnitude difference
        dg = []
        for axis in range(3):
            c1 = A.grad_central(s1.Phi, h)[axis]
            c2 = A.grad_central(s2.Phi, h)[axis]
            cj = A.grad_central(sj.Phi, h)[axis]
            dg.append(cj - c1 - c2)
        dgmag = np.sqrt(dg[0] ** 2 + dg[1] ** 2 + dg[2] ** 2)
        interior = ~mesh.pin
        row = {
            "a0": a0_,
            "grad_ratio_peak": float(dgmag[interior].max() / gj[interior].max()),
            "grad_ratio_mean": float(np.mean(dgmag[interior]) / np.mean(gj[interior])),
            "g_joint_max": float(gj[interior].max()),
            "dg_peak": float(dgmag[interior].max()),
        }
        grad.append(row)
        print(f"  gradient-level (gauge invariant) a0={a0_}: max|dg|/max|g|={row['grad_ratio_peak']:.4f} "
              f"mean ratio={row['grad_ratio_mean']:.4f}")
    out["gradient_invariant"] = grad


def stage_separation(out, a0=10.0, N=61, h=1.0, M=1.0):
    """The retained configuration knob: d = 4h, 8h, 12h, 16h at deep MOND."""
    rows = []
    for d_nodes in (4.0, 8.0, 12.0, 16.0):
        d = d_nodes * h
        pos = [(-0.5 * d, 0.0, 0.0), (0.5 * d, 0.0, 0.0)]
        mesh = A.Mesh(N=N, h=h, bc="sphere")
        row = measure(mesh, pos, M, a0, d_sep=d)
        row["d_over_h"] = d_nodes
        rows.append(row)
        print(f"  d={d_nodes:g}h: ratio_peak={row['ratio_peak']:.4f} ratio_saddle={row['ratio_saddle']:.4f} "
              f"resid={max(row['residual']):.1e}")
    out["separation_scan"] = {"a0": a0, "N": N, "h": h, "rows": rows}


def stage_box_saturated(out, a0=10.0, M=1.0, h=1.0, boxes=(31, 41, 81)):
    """Box dependence in the deep-MOND regime (a0 = 10, x_mid ~ 0.006), where the
    operator is scale-free and a0 drops out."""
    d = 8.0 * h
    pos = [(-0.5 * d, 0.0, 0.0), (0.5 * d, 0.0, 0.0)]
    rows = []
    for N in boxes:
        mesh = A.Mesh(N=N, h=h, bc="sphere")
        row = measure(mesh, pos, M, a0, d_sep=d)
        row["box_r_bc"] = mesh.r_bc
        rows.append(row)
        print(f"  N={N:<4d} r_bc={mesh.r_bc:.1f}: ratio_peak={row['ratio_peak']:.4f} "
              f"ratio_saddle={row['ratio_saddle']:.4f} resid={max(row['residual']):.1e}")
    out["box_saturated"] = {"a0": a0, "M": M, "h": h, "rows": rows}


def stage_paper_a0(out, M=1.0, N=41, h=1.0, a0_list=(0.001, 0.5, 2.0)):
    """The two a0 values the paper does report for KT1/KT2, measured for KT4."""
    d = 8.0 * h
    pos = [(-0.5 * d, 0.0, 0.0), (0.5 * d, 0.0, 0.0)]
    rows = []
    for a0 in a0_list:
        mesh = A.Mesh(N=N, h=h, bc="sphere")
        row = measure(mesh, pos, M, a0, d_sep=d)
        rows.append(row)
        print(f"  a0={a0:<6g} ratio_peak={row['ratio_peak']:.4f} ratio_saddle={row['ratio_saddle']:.4f} "
              f"resid={max(row['residual']):.1e}")
    out["paper_a0_values"] = {"N": N, "h": h, "M": M, "rows": rows}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="all")
    ap.add_argument("--out", default=os.path.join(HERE, "results_kt4.json"))
    args = ap.parse_args()
    # merge with whatever an earlier stage already wrote, so stages can be run
    # one at a time without losing each other's results
    if os.path.exists(args.out) and args.stage != "all":
        with open(args.out) as fh:
            out = json.load(fh)
        print(f"merging into existing {args.out}")
    else:
        out = {"what": "KT4 broken superposition, re-derived from eq. (4)-(6)",
               "instrument": "aqual3d.py, rule=normalized unless stated",
               "paper_claim": {"ratio": 0.137, "normalization": "delta_Phi/Phi_max",
                               "configuration": "two equal point masses, d = 8a",
                               "stated_a0": None, "stated_box": None, "stated_h": None}}
    if args.stage in ("all", "a0"):
        print("stage: a0 scan (the parameter the paper does not state)")
        stage_a0_scan(out)
        json.dump(out, open(args.out, "w"), indent=1)
    if args.stage in ("all", "variants"):
        print("stage: variants")
        stage_variants(out)
        json.dump(out, open(args.out, "w"), indent=1)
    if args.stage in ("all", "smearing"):
        print("stage: source smearing")
        stage_smearing(out)
        json.dump(out, open(args.out, "w"), indent=1)
    if args.stage in ("all", "controls"):
        print("stage: controls")
        stage_controls(out)
    if args.stage in ("all", "gauge"):
        print("stage: gauge dependence and the gauge-invariant replacement")
        stage_gauge(out)
    if args.stage in ("all", "separation"):
        print("stage: separation scan")
        stage_separation(out)
    if args.stage in ("all", "boxsat"):
        print("stage: box dependence in the deep-MOND regime")
        stage_box_saturated(out)
    if args.stage in ("all", "papera0"):
        print("stage: the a0 values the paper reports")
        stage_paper_a0(out)
    json.dump(out, open(args.out, "w"), indent=1)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
