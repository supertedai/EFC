"""KT5 — external field effect, measured rather than asserted.

The paper (DOI 10.6084/m9.figshare.31348411, sect. 5.5) reports only that
"after radial projection, enhancement decreases monotonically with external
field strength" and states that the test is qualitative; `src/kill_tests.py`
records no number at all.  `data/kill_test_results.json` carries the string
"monotonic decrease after radial projection" and `quantitative: false`.

This module supplies the missing construction and the missing number.

External field, two independent constructions
---------------------------------------------
``dirichlet``  a uniform field imposed on the Dirichlet surface as the linear
               potential ``Phi_ext = -g_ext * x`` added to the analytic radial
               self-potential of the test mass.  This gives a field of exactly
               ``g_ext`` at every pinned node, independent of radius.
``neighbour``  a second point mass at distance D; its own AQUAL field at the
               test mass is the external field (measured, not assumed).  This is
               the "galaxy-pair" construction the paper defers to.

Estimator
---------
The internal response is read on the axis *perpendicular* to the external field
(point ``(0, r, 0)`` and its mirror), where the external field has no radial
component at all, and cross-checked on the parallel axis by subtracting the
declared ``g_ext``.  Enhancement is reported as

    E(r) = g_internal(r) / g_N(r),        g_N = G M / r^2
    C(r) = g_internal(r) / sqrt(a0 g_N)   (the paper's KT2 prefactor)

``E`` and ``C`` are the same information; ``E`` is the one that must fall to 1
as the external field grows.

Controls
--------
``mu="newton"``: the operator is linear, so E(g_ext) must be constant to machine
precision.  Any decrease seen with ``mu="standard"`` is then nonlinearity, not
numerics.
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
from kt4_superposition import point_source, node_at  # noqa: E402


# --------------------------------------------------------------------------
# external field constructions
# --------------------------------------------------------------------------
def bc_uniform_external(mesh, M, a0, g_ext, G=1.0, mu="standard"):
    """Dirichlet values for (self-potential + uniform field along +x).

    ``mu`` must match the interpolation of the run, otherwise a mismatch between
    the imposed boundary profile and the interior solution is read as a spurious
    external-field response (visible in the Newtonian control).
    """
    phi_self = A.initial_potential(mesh, M, a0, G, mu)
    return phi_self - g_ext * mesh.X


def g_axis(Phi, h, axis, node, step, half_width=0):
    """Central difference of Phi along `axis` at `node`, averaged over a window."""
    vals = []
    idx = list(node)
    for s in range(-half_width, half_width + 1):
        i = idx[axis] + s
        lo = list(idx)
        hi = list(idx)
        lo[axis] = i - step
        hi[axis] = i + step
        vals.append(-(Phi[tuple(hi)] - Phi[tuple(lo)]) / (2.0 * h))
    return float(np.mean(vals))


def measure_internal(Phi, mesh, r, axis, M, a0, G=1.0):
    """Internal field at radius r on `axis`, as the mean of the two mirror points."""
    c = (mesh.N - 1) // 2
    k = int(round(r / mesh.h))
    node_p = [c, c, c]
    node_m = [c, c, c]
    node_p[axis] += k
    node_m[axis] -= k
    gp = g_axis(Phi, mesh.h, axis, tuple(node_p), 1)
    gm = g_axis(Phi, mesh.h, axis, tuple(node_m), 1)
    # outward radial component: +g on the + side, -g on the - side (any axis)
    inward_mean = 0.5 * (gp - gm)
    gN = G * M / (r * r)
    return {"g_int": float(inward_mean), "g_N": float(gN),
            "E": float(inward_mean / gN), "C": float(inward_mean / math.sqrt(a0 * gN)),
            "g_plus": float(gp), "g_minus": float(gm)}


def run_dirichlet(N=41, h=1.0, M=1.0, a0=1.0, g_ext=0.0, mu="standard",
                  radii=(2.0, 3.0, 4.0, 5.0, 6.0), tol=1e-9, maxiter=60,
                  rule="normalized"):
    mesh = A.Mesh(N=N, h=h, bc="sphere")
    rho = point_source(mesh, M, node_at(mesh, 0.0, 0.0, 0.0))
    phi_bc = bc_uniform_external(mesh, M, a0, g_ext, mu=mu) if g_ext else 0.0
    t0 = time.time()
    sol = A.solve_field(mesh, rho, a0=a0, rule=rule, mu=mu, phi_bc=phi_bc,
                        tol=tol, maxiter=maxiter)
    el = time.time() - t0
    rows = {}
    for r in radii:
        q = measure_internal(sol.Phi, mesh, r, axis=1, M=M, a0=a0)
        par = measure_internal(sol.Phi, mesh, r, axis=0, M=M, a0=a0)
        # With Phi_ext = -g_ext x, the external field adds +g_ext to the +x node
        # and -g_ext to the -x node, so the internal radial field there is the
        # same 0.5*(g_plus - g_minus) combination as on the perpendicular axis.
        # The two axes therefore differ only by the quadrupole distortion the
        # external field induces -- which is reported as an anisotropy.
        par["anisotropy_perp_over_par"] = q["g_int"] / par["g_int"] if par["g_int"] else None
        rows[f"{r:g}"] = {"perp": q, "parallel": par}
    return {"config": {"N": N, "h": h, "M": M, "a0": a0, "g_ext": g_ext,
                       "g_ext_over_a0": g_ext / a0, "mu": mu, "rule": rule,
                       "bc": "sphere", "r_bc": mesh.r_bc},
            "rows": rows, "residual": sol.residual, "converged": sol.converged,
            "iters": sol.iterations, "seconds": round(el, 1)}


def run_neighbour(N=61, h=1.0, M=1.0, a0=1.0, M_ext=20.0, D=12.0, mu="standard",
                  radii=(2.0, 3.0, 4.0), tol=1e-9, maxiter=60, rule="normalized"):
    """Galaxy-pair construction: the external field is measured from the
    neighbour's own solution at the test mass."""
    mesh = A.Mesh(N=N, h=h, bc="sphere")
    rho_t = point_source(mesh, M, node_at(mesh, 0.0, 0.0, 0.0))
    rho_e = point_source(mesh, M_ext, node_at(mesh, D, 0.0, 0.0))
    s_e = A.solve_field(mesh, rho_e, a0=a0, rule=rule, mu=mu, tol=tol, maxiter=maxiter)
    s_j = A.solve_field(mesh, rho_t + rho_e, a0=a0, rule=rule, mu=mu, tol=tol, maxiter=maxiter)
    # external field at the test mass, from the neighbour-only solution
    g_ext = abs(g_axis(s_e.Phi, h, 0, ((mesh.N - 1) // 2,) * 3, 1))
    rows = {}
    c = (mesh.N - 1) // 2
    for r in radii:
        k = int(round(r / h))
        # perpendicular axis (y) at (0, +-r, 0): neighbour field there is not
        # purely radial, so subtract the neighbour-only field node by node
        g_vals = []
        for sgn in (+1, -1):
            node = (c, c + sgn * k, c)
            gt = g_axis(s_j.Phi, h, 1, node, 1)
            ge = g_axis(s_e.Phi, h, 1, node, 1)
            g_vals.append(gt - ge)
        g_int = float(0.5 * (g_vals[0] - g_vals[1]))
        gN = M / (r * r)
        rows[f"{r:g}"] = {"g_int": g_int, "g_N": gN, "E": g_int / gN,
                          "C": g_int / math.sqrt(a0 * gN)}
    return {"config": {"N": N, "h": h, "M": M, "a0": a0, "M_ext": M_ext, "D": D,
                       "mu": mu, "rule": rule, "g_ext_measured": g_ext,
                       "g_ext_over_a0": g_ext / a0},
            "rows": rows, "residual": [s_e.residual, s_j.residual],
            "converged": [s_e.converged, s_j.converged]}


# --------------------------------------------------------------------------
# analytic reference (heuristic, labelled)
# --------------------------------------------------------------------------
def efe_heuristic(r, M, a0, g_ext, G=1.0, mu=A.mu_standard):
    """Self-consistent single-point EFE estimate:  mu(g_tot) g_int = g_N with
    g_tot^2 = g_ext^2 + g_int^2.  A standard MOND argument, not a derivation;
    reported only to show the shape the measurement is compared against."""
    gN = G * M / (r * r)
    lo, hi = 1e-12, 1e6 * max(gN, a0)
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        gt = math.sqrt(g_ext * g_ext + mid * mid)
        if float(mu(gt / a0)) * mid < gN:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


def loglog_slope(xs, ys):
    x = np.log(np.asarray(xs, dtype=float))
    y = np.log(np.asarray(ys, dtype=float))
    return float(np.polyfit(x, y, 1)[0])


# --------------------------------------------------------------------------
# stages
# --------------------------------------------------------------------------
def stage_scan(out, a0=1.0, N=41, h=1.0, M=1.0,
               g_fracs=(0.0, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0)):
    rows = []
    for frac in g_fracs:
        row = run_dirichlet(N=N, h=h, M=M, a0=a0, g_ext=frac * a0)
        row["g_ext_over_a0"] = frac
        rows.append(row)
        e4 = row["rows"]["4"]["perp"]["E"]
        c4 = row["rows"]["4"]["perp"]["C"]
        e4p = row["rows"]["4"]["parallel"]["E"]
        print(f"  g_ext/a0={frac:<6g} E(r=4) perp={e4:.4f} parallel={e4p:.4f} "
              f"C={c4:.4f} resid={row['residual']:.1e}")
    out["scan_dirichlet"] = {"a0": a0, "M": M, "N": N, "h": h, "rows": rows}

    # monotonicity and slope on the perpendicular estimator
    fr = [r["g_ext_over_a0"] for r in rows]
    for rr in ("2", "3", "4", "5", "6"):
        Es = [r["rows"][rr]["perp"]["E"] for r in rows]
        mono = all(Es[i] >= Es[i + 1] - 1e-9 for i in range(len(Es) - 1))
        out.setdefault("monotonicity", {})[f"r={rr}"] = {
            "E": Es, "g_ext_over_a0": fr, "monotone_nonincreasing": mono,
        }
        print(f"  monotone at r={rr}: {mono}   E = " + " ".join(f"{e:.3f}" for e in Es))

    # local log-log slopes over the decade where the external field crosses a0
    prof = {}
    for rr in ("3", "4", "5"):
        Es = np.array([r["rows"][rr]["perp"]["E"] for r in rows])
        xs = np.array(fr)
        m = (xs > 0.03) & (xs < 3.0)
        prof[f"r={rr}"] = {"slope_dlnE_dlng_ext": loglog_slope(xs[m], Es[m]) if m.sum() > 1 else None,
                           "window": [0.03, 3.0]}
    out["slopes"] = prof
    print(f"  dlnE/dlng_ext over 0.03<g_ext/a0<3: " +
          " ".join(f"{k}:{v['slope_dlnE_dlng_ext']:+.3f}" for k, v in prof.items()))

    # analytic heuristic at the same points
    heur = []
    for frac in g_fracs:
        heur.append({"g_ext_over_a0": frac,
                     "E_r4": efe_heuristic(4.0, M, a0, frac * a0) / (M / 16.0)})
    out["heuristic_r4"] = heur
    print("  heuristic E(r=4): " + " ".join(f"{h['E_r4']:.3f}" for h in heur))


def stage_controls(out, a0=1.0, N=41, h=1.0, M=1.0):
    rows = []
    for frac in (0.0, 0.1, 1.0, 10.0):
        row = run_dirichlet(N=N, h=h, M=M, a0=a0, g_ext=frac * a0, mu="newton")
        E = row["rows"]["4"]["perp"]["E"]
        rows.append({"g_ext_over_a0": frac, "E_newton": E})
        print(f"  newton control g_ext/a0={frac:<6g} E(r=4)={E:.10f}")
    out["newton_control"] = rows

    # Does the EFE discriminate this operator from any other nonlinear mu?
    rows = []
    for frac in (0.0, 1.0):
        row = run_dirichlet(N=N, h=h, M=M, a0=a0, g_ext=frac * a0, mu="pure_mond",
                            radii=(3.0, 4.0))
        rows.append({"g_ext_over_a0": frac,
                     "E_r4": row["rows"]["4"]["perp"]["E"],
                     "E_r3": row["rows"]["3"]["perp"]["E"],
                     "residual": row["residual"]})
        print(f"  pure-MOND control g_ext/a0={frac:<6g} E(r=4)={rows[-1]['E_r4']:.4f} "
              f"E(r=3)={rows[-1]['E_r3']:.4f}")
    out["pure_mond_control"] = rows


def stage_bc_sensitivity(out, a0=1.0, M=1.0):
    """Does the EFE measurement depend on where the Dirichlet surface sits?"""
    rows = []
    for N in (31, 41, 61):
        for frac in (0.1, 1.0):
            row = run_dirichlet(N=N, h=1.0, M=M, a0=a0, g_ext=frac * a0, radii=(4.0,))
            rows.append({"N": N, "r_bc": row["config"]["r_bc"], "g_ext_over_a0": frac,
                         "E_r4": row["rows"]["4"]["perp"]["E"],
                         "E_r4_parallel": row["rows"]["4"]["parallel"]["E"]})
            print(f"  r_bc={row['config']['r_bc']:.1f} g_ext/a0={frac:<5g} "
                  f"E(r=4) perp={rows[-1]['E_r4']:.4f} parallel={rows[-1]['E_r4_parallel']:.4f}")
    out["bc_sensitivity"] = rows


def stage_neighbour(out, a0=1.0, h=1.0, M=1.0):
    rows = []
    for M_ext, D in ((10.0, 12.0), (40.0, 12.0), (40.0, 6.0)):
        row = run_neighbour(h=h, M=M, a0=a0, M_ext=M_ext, D=D)
        rows.append(row)
        print(f"  neighbour M_ext={M_ext:<5g} D={D:<5g} g_ext={row['config']['g_ext_measured']:.4g} "
              f"(g_ext/a0={row['config']['g_ext_over_a0']:.3g}) E(r=3)={row['rows']['3']['E']:.4f}")
    out["neighbour"] = rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="all")
    ap.add_argument("--out", default=os.path.join(HERE, "results_kt5.json"))
    args = ap.parse_args()
    if os.path.exists(args.out) and args.stage != "all":
        with open(args.out) as fh:
            out = json.load(fh)
        print(f"merging into existing {args.out}")
    else:
        out = {"what": "KT5 external field effect, measured on the operator",
               "paper_claim": {"text": "monotonic decrease after radial projection",
                               "quantitative": False, "number": None},
               "estimator": "internal field on the axis perpendicular to the external "
                            "field, divided by G M / r^2; parallel axis with g_ext "
                            "subtracted as a cross-check"}
    if args.stage in ("all", "scan"):
        print("stage: external-field scan (Dirichlet uniform gradient)")
        stage_scan(out)
        json.dump(out, open(args.out, "w"), indent=1)
    if args.stage in ("all", "controls"):
        print("stage: Newtonian control")
        stage_controls(out)
    if args.stage in ("all", "bc"):
        print("stage: boundary sensitivity")
        stage_bc_sensitivity(out)
    if args.stage in ("all", "neighbour"):
        print("stage: neighbour-mass cross-check")
        stage_neighbour(out)
    json.dump(out, open(args.out, "w"), indent=1)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
