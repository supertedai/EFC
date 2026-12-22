#!/usr/bin/env python3
"""ONE ROW of MCP-01/02 TDL fase 1.2 (fase12/PREREG_fase12.md, locked).

    python3 reports/mcp01-tdl/pool_fluks12.py --N 41 --source dipole --mode edge \
        --domene kule --R 9.0 --tol 1e-4

computes the coexact residual f = coexact_fraction(j) for one configuration and
prints one ``RESULTAT_JSON {...}`` line.  The same script is used for the pool
rows (ADR-132, one row per job) and for the local rows and epsilon probes
(PREREG §3.2, §6).  It measures; it does not judge.  Judging is done by
``fase12/analyse_fase12.py`` with the normative rule in ``fase12/styrke_mc.py``.

Physics is unchanged (PREREG §2): the pinned solver
``controlled_matrix.solve_field`` with ``mu = x / sqrt(1 + x^2)``, the fixed
parameters of fase 1.1, and the constitutive flux j_e = w_e dPhi_e / h, all
called exactly as ``fase11/lib_flux.build_case`` calls them.  What is new is
only what PREREG §3.1 says is new:

  domene=kule  Dirichlet outside the fixed radius R (``boundary_kind="sphere_r",
               margin=R``; in lib_flux ``margin`` IS the radius for sphere_r, and
               the default MARGIN = 1.5 would silently give a ball of radius 1.5,
               so R is passed explicitly and checked in the output).  Source: a
               volume-weighted ball of radius 2.0 (dipole: two balls at
               (+-4, 0, 0) with M/2 each).  Node weight v = fraction of the cell
               [x +- h/2]^3 inside the ball, from 8^3 sub-points;
               rho = M v / (sum(v) h^3), so the mass is exactly M.
  domene=boks  The pinned fase 1.1 configuration, unchanged: ``build_case`` with
               the binary source and the 80-node Dirichlet shell.  Descriptive
               only (PREREG §3.6).

Guards (a row that fails one is not produced; the script exits non-zero):
  * the pinned files must have the sha256 in PREREG §2;
  * the fixed parameters must be those of PREREG §2;
  * kule: 9.0 < box_side/2, R in {9.0, 9 - h/4, 9 + h/4} (nominal or the two
    epsilon_R probes of §3.2), and boundary_margin == R in the result;
  * N in the ladder {21, 31, 41, 51, 61}; tol in {1e-4, 1e-5};
  * no source node may lie in the Dirichlet set (as in build_case).

``--roeyktest`` allows N = 11 (outside the ladder) for a smoke test only; such
a row is marked ``"roeyktest": true`` and the analysis refuses it.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "fase11"))
import lib_flux as F  # noqa: E402
import lib_tdl as T  # noqa: E402

CM = F.CM

PREREG_SHA256 = "db21ee71f8342b39bcfaf78faf9ee53cd73e4bcde55e491a43b17d888f128578"
PINS = {  # PREREG_fase12.md §2
    "reports/mcp01-tdl/fase11/lib_flux.py":
        "d0f47d4ec70b25766d22bb780e479987c7fd387af2e26f521265248338a73914",
    "reports/mcp01-tdl/fase11/lib_tdl.py":
        "58e4614e2b5f35755560f3688daeb11a98b13a171e95700e5451ac4a391ef892",
    "reports/mcp01-tdl/fase11/lib_chain.py":
        "f517de54715c8c98bb5532d068c5f25d9d972d510e9769416505578e5a941390",
    "pipelines/efc/native_v2_graph/reconciliation/harness/controlled_matrix.py":
        "79b44572d56f47247d1d286dfbef78664f318ced82664bc1ea539c2713ca07a4",
    "pipelines/efc/native_v2_graph/kernel/aqual.py":
        "a68997ce25d76e008d91cd9552f8bccb271b4bab28d90f09e2fa311bb83c0444",
}
FIXED = {"BOX": 20.0, "M_TOT": 50.0, "G_EFF": 1.0, "MAX_ITER": 500, "DAMPING": 0.3}
A0 = 2.0
LADDER = (21, 31, 41, 51, 61)
TOLS = (1e-4, 1e-5)
R_NOM = 9.0
R_SOURCE = 2.0
SUB = 8                         # 8^3 sub-points per cell
DIPOLE_X = 4.0


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_pins():
    bad = {p: sha256(os.path.join(REPO, p)) for p in PINS}
    bad = {p: s for p, s in bad.items() if s != PINS[p]}
    if bad:
        raise SystemExit(f"PIN BRUTT (PREREG §2): {bad}")
    for k, v in FIXED.items():
        if getattr(F, k) != v:
            raise SystemExit(f"fast parameter {k} = {getattr(F, k)}, PREREG §2 sier {v}")


def ball_weights(lat, centre, radius, sub=SUB):
    """Fraction of each node's cell [x +- h/2]^3 inside |x - centre| < radius."""
    h = lat.h
    c = np.asarray(centre, float)
    reach = radius + 0.5 * np.sqrt(3.0) * h
    near = np.flatnonzero(np.linalg.norm(lat.pos - c[None, :], axis=1) < reach)
    off = ((np.arange(sub) + 0.5) / sub - 0.5) * h
    ox, oy, oz = np.meshgrid(off, off, off, indexing="ij")
    offs = np.stack([ox.ravel(), oy.ravel(), oz.ravel()], 1)       # (sub^3, 3)
    v = np.zeros(lat.n)
    for i in near:
        d = np.linalg.norm(lat.pos[i][None, :] + offs - c[None, :], axis=1)
        v[i] = np.count_nonzero(d < radius) / offs.shape[0]
    return v


def kule_sources(lat, source):
    if source == "centred":
        parts = [((0.0, 0.0, 0.0), F.M_TOT)]
    elif source == "dipole":
        parts = [((-DIPOLE_X, 0.0, 0.0), F.M_TOT / 2), ((DIPOLE_X, 0.0, 0.0), F.M_TOT / 2)]
    else:
        raise SystemExit(f"ukjent kilde {source!r}")
    return [(ball_weights(lat, c, R_SOURCE), m) for c, m in parts]


def build_kule(N, source, mode, R, tol):
    """As lib_flux.build_case, with the sphere_r boundary at radius R and the
    volume-weighted source.  The solver call and the flux are identical."""
    h = F.BOX / (N - 1)
    lat = CM.Lattice(N, h)
    bnd = F.boundary_mask(lat, "sphere_r", R)
    rho = np.zeros(lat.n)
    vol = []
    for v, mass in kule_sources(lat, source):
        if not np.any(v > 0):
            raise SystemExit(f"tom kilde ved N={N}")
        if np.any((v > 0) & bnd):
            raise SystemExit(f"kilden {source!r} overlapper Dirichlet-mengden")
        sv = float(v.sum())
        rho += mass * v / (sv * h ** 3)
        vol.append(sv * h ** 3)
    sol = CM.solve_field(lat, rho, bnd, F.G_EFF, A0, mode,
                         max_iter=F.MAX_ITER, tol=tol, damping=F.DAMPING)
    j = sol["w"] * (sol["phi"][lat.edge_j] - sol["phi"][lat.edge_i]) / h
    div_j = np.zeros(lat.n)
    np.add.at(div_j, lat.edge_i, j)
    np.add.at(div_j, lat.edge_j, -j)
    interior = ~bnd
    ideal = 4.0 / 3.0 * np.pi * R_SOURCE ** 3
    return {
        "lat": lat, "sol": sol, "j": j, "boundary": bnd,
        "boundary_kind": "sphere_r", "boundary_margin": float(R),
        "converged": bool(sol["converged"]), "iterations": int(sol["iterations"]),
        "final_change": float(sol["final_change"]),
        "div_j_over_max_j": float(np.max(np.abs(div_j[interior]))
                                  / max(np.max(np.abs(j)), 1e-300)),
        "floor_flux_l2_fraction": float(
            np.sum(j[sol["w"] <= CM.MU_FLOOR] ** 2) / max(np.sum(j ** 2), 1e-300)),
        "kilde_volum_rel_ideell": [float(x / ideal) for x in vol],
        "kilde_masse": float(rho.sum() * h ** 3),
        "dirichlet_noder": int(np.count_nonzero(bnd)),
        "minste_dirichlet_r": float(lat.r[bnd].min()),
        "storste_aktive_r": float(lat.r[~bnd].max()),
    }


KJENTE = {"N", "source", "mode", "domene", "R", "tol"}


def parse(argv):
    a = {}
    i = 0
    while i < len(argv):
        s = argv[i]
        if s == "--roeyktest":
            a["roeyktest"] = True
            i += 1
        elif s.startswith("--") and "=" in s:
            k, v = s[2:].split("=", 1)
            a[k] = v
            i += 1
        elif s.startswith("--") and i + 1 < len(argv):
            a[s[2:]] = argv[i + 1]
            i += 2
        else:
            raise SystemExit(f"ukjent argument {s!r}")
    ukjent = set(a) - KJENTE - {"roeyktest"}
    if ukjent:
        raise SystemExit(f"ukjente argumenter {sorted(ukjent)}; kjente: {sorted(KJENTE)}")
    mangler = {"N", "source", "mode", "domene"} - set(a)
    if mangler:
        raise SystemExit(f"mangler argumenter {sorted(mangler)}")
    return a


def main(argv=None):
    t0 = time.time()
    a = parse(sys.argv[1:] if argv is None else argv)
    N = int(a["N"])
    source = a["source"]
    mode = a["mode"]
    domene = a["domene"]
    R = float(a.get("R", R_NOM))
    tol = float(a.get("tol", 1e-4))
    roeyk = bool(a.get("roeyktest", False))

    check_pins()
    if source not in ("centred", "dipole") or mode not in ("edge", "face"):
        raise SystemExit("source må være centred/dipole og mode edge/face")
    if domene not in ("kule", "boks"):
        raise SystemExit("domene må være kule eller boks")
    if N not in LADDER and not (roeyk and N == 11):
        raise SystemExit(f"N = {N} er ikke i stigen {LADDER}")
    if not any(abs(tol - t) <= 1e-12 for t in TOLS):
        raise SystemExit(f"tol = {tol} er ikke {TOLS}")
    h = F.BOX / (N - 1)

    if domene == "kule":
        if not R_NOM < F.BOX / 2:
            raise SystemExit("R = 9 må være mindre enn box_side/2")
        lov = {"nominell": R_NOM, "minus_h4": R_NOM - h / 4, "pluss_h4": R_NOM + h / 4}
        rtype = next((k for k, v in lov.items() if abs(R - v) <= 1e-9), None)
        if rtype is None:
            raise SystemExit(f"R = {R} er verken 9.0 eller 9 ± h/4 (h = {h})")
        probe = rtype != "nominell" or abs(tol - 1e-4) > 1e-12
        if probe and N not in (21, 31) and not roeyk:
            raise SystemExit("ε-prober (R = 9 ± h/4 eller tol = 1e-5) kjøres bare ved N = 21 og 31 (§3.2)")
        if rtype != "nominell" and abs(tol - 1e-4) > 1e-12:
            raise SystemExit("R-probe og tol-probe kombineres ikke (§3.2)")
        case = build_kule(N, source, mode, R, tol)
        if case["boundary_margin"] != R:
            raise SystemExit("boundary_margin i resultatet er ikke R")
    else:
        if abs(R - R_NOM) > 1e-12 or abs(tol - 1e-4) > 1e-12:
            raise SystemExit("boks-rader kjøres bare med standardverdiene (§3.6)")
        rtype = None
        case = F.build_case(N=N, source=source, a0=A0, mode=mode, tol=tol)

    lat = case["lat"]
    B1 = T.B1_from_edges(lat.n, lat.edge_i, lat.edge_j)
    eu = T.coexact_fraction(B1, case["j"], w_metric=None)
    mt = T.coexact_fraction(B1, case["j"], w_metric=1.0 / case["sol"]["w"])
    row = {
        "job": "tdl12_fluks", "prereg_sha256": PREREG_SHA256,
        "script_sha256": sha256(os.path.abspath(__file__)),
        "pins_ok": True, "roeyktest": roeyk,
        "N": N, "h": h, "source": source, "mode": mode, "domene": domene,
        "R": R if domene == "kule" else None, "R_type": rtype, "tol": tol,
        "a0": A0, "boundary_kind": case["boundary_kind"],
        "boundary_margin": float(case["boundary_margin"]),
        "indreprodukt_doemt": "euklidsk",
        "coexact_euclidean": eu["coexact_fraction"],
        "coexact_metric_1_over_w": mt["coexact_fraction"],
        "rel_residual_euclidean": eu["rel_residual"],
        "converged": case["converged"], "iterations": case["iterations"],
        "final_change": case["final_change"],
        "div_j_over_max_j": case["div_j_over_max_j"],
        "floor_flux_l2_fraction": case["floor_flux_l2_fraction"],
        "j_sha256": hashlib.sha256(np.ascontiguousarray(case["j"]).tobytes()).hexdigest(),
        "phi_sha256": hashlib.sha256(
            np.ascontiguousarray(case["sol"]["phi"]).tobytes()).hexdigest(),
        "seconds": round(time.time() - t0, 1),
    }
    for k in ("kilde_volum_rel_ideell", "kilde_masse", "dirichlet_noder",
              "minste_dirichlet_r", "storste_aktive_r"):
        if k in case:
            row[k] = case[k]
    print("RESULTAT_JSON " + json.dumps(row), flush=True)
    return row


if __name__ == "__main__":
    main()
