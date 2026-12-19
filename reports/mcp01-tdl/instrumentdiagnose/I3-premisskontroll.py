#!/usr/bin/env python3
"""I3 (t_e5b4ef41) - numerically allowed controls for the premise check.

Implements exactly the auxiliary allowed by INSTRUMENTDIAGNOSE-PREREG.md §3.6
(I3): evaluate the two locked kernels on the frozen test field
phi_t(r) = -1/(r^2+1) at N in {21, 31, 41} over interior nodes r < 7 and
compare with the two continuum operators named in the PREREG:
  * edge kernel  -> L_cont_edge = sum_n d_n( mu(|d_n phi|/a0) d_n phi )
  * face kernel  -> L_cont_face = div( mu(|grad phi|/a0) grad phi )
Report E(N) = max|L_h phi_t - L_cont phi_t| / max|L_cont phi_t| and E(31)/E(41).
No solver, no pool, no new production grids.

Supplementary (clearly marked as illustration, all reproducible without the
solver): the locked Euclidean coexact fraction of the test-field flux, the
plaquette circulation of the discrete flux, the continuum-limit curls of the
two kernels on the same radial field, and small lattices N = 3, 5, 7.

Run:
  env -u PYTHONPATH /opt/venvs/t_123ed6d9/bin/python \
      reports/mcp01-tdl/instrumentdiagnose/I3-premisskontroll.py
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
if os.environ.get("I3_REPO"):
    REPO = os.environ["I3_REPO"]
sys.path.insert(0, os.path.join(REPO, "pipelines/efc/native_v2_graph/reconciliation/harness"))
sys.path.insert(0, os.path.join(REPO, "pipelines/efc/native_v2_graph"))
sys.path.insert(0, os.path.join(REPO, "reports/mcp01-tdl/fase11"))
import controlled_matrix as CM          # noqa: E402
import lib_tdl as T                     # noqa: E402

A0 = 2.0
MU_FLOOR = float(CM.MU_FLOOR)


def phi_t(pos):
    return -1.0 / (np.sum(pos ** 2, axis=1) + 1.0)


def locked_fluxes(lat, phi):
    """The two locked kernels (controlled_matrix.py:162-172) and the locked
    flux formula j_e = w_e (phi_j - phi_i)/h (pool_fluks12.py:145)."""
    h = lat.h
    dphi = phi[lat.edge_j] - phi[lat.edge_i]
    w_edge, _ = CM.edge_weights(lat, phi, A0)
    j_edge = w_edge * dphi / h
    grad, _ = CM.gradient_centered(lat, phi)
    w_face, _ = CM.face_weights(lat, grad, A0)
    j_face = w_face * dphi / h
    return w_edge, j_edge, w_face, j_face


def L_h_at_nodes(lat, w, phi):
    """(1/h^2) sum_{j~i} w_ij (phi_j - phi_i); the sign L_h := -sum_e w_e
    (phi_i - phi_j)/h^2 of PREREG §3.6 (approximates div(mu grad))."""
    out = np.zeros(lat.n)
    contrib = w * (phi[lat.edge_j] - phi[lat.edge_i])
    np.add.at(out, lat.edge_i, contrib)
    np.add.at(out, lat.edge_j, -contrib)
    return out / lat.h ** 2


# ---------- closed forms for the two continuum operators on phi_t ----------
# R = r^2 + 1, d = x_n, S_n = sqrt(a0^2 R^4 + 4 d^2)
#   d_n phi_t = 2d/R^2,  mu(|d_n phi_t|/a0) = 2|d|/S_n,  p_n = 4 d|d|/(R^2 S_n)
#   d_n p_n = 8|d|/(R^2 S_n) - 16 d^2|d| [R S_n^2 + R^2(a0^2 R^3 + 1)]/(R^4 S_n^3)
# Isotropic: q = 4 r x/(R^2 S), S = sqrt(a0^2 R^4 + 4 r^2)
#   div q = h [4 - 4 r^2/R - 4 r^2 (a0^2 R^3 + 1)/S^2], h = 4r/(R^2 S)
def L_cont_edge_closed(pos, a=A0):
    x = np.asarray(pos, float)
    r2 = np.sum(x ** 2, axis=1)
    R = r2 + 1.0
    tot = np.zeros(x.shape[0])
    for n in range(3):
        d = x[:, n]
        S = np.sqrt(a ** 2 * R ** 4 + 4.0 * d ** 2)
        t1 = 8.0 * np.abs(d) / (R ** 2 * S)
        t2 = 16.0 * d ** 2 * np.abs(d) * (R * S ** 2 + R ** 2 * (a ** 2 * R ** 3 + 1.0)) / (R ** 4 * S ** 3)
        tot += t1 - t2
    return tot


def L_cont_face_closed(pos, a=A0):
    x = np.asarray(pos, float)
    r2 = np.sum(x ** 2, axis=1)
    r = np.sqrt(r2)
    R = r2 + 1.0
    S = np.sqrt(a ** 2 * R ** 4 + 4.0 * r2)
    hh = 4.0 * r / (R ** 2 * S)
    return hh * (4.0 - 4.0 * r2 / R - 4.0 * r2 * (a ** 2 * R ** 3 + 1.0) / S ** 2)


def flux_aniso(pos, a=A0):
    x = np.asarray(pos, float)
    r2 = np.sum(x ** 2, axis=1)
    R = r2 + 1.0
    out = np.zeros_like(x)
    for n in range(3):
        d = x[:, n]
        S = np.sqrt(a ** 2 * R ** 4 + 4.0 * d ** 2)
        out[:, n] = 4.0 * d * np.abs(d) / (R ** 2 * S)
    return out


def flux_iso(pos, a=A0):
    x = np.asarray(pos, float)
    r2 = np.sum(x ** 2, axis=1)
    r = np.sqrt(r2)
    R = r2 + 1.0
    S = np.sqrt(a ** 2 * R ** 4 + 4.0 * r2)
    return (4.0 * r / (R ** 2 * S))[:, None] * x


def curl_fd(fn, x, eps=1e-5):
    def curl_at(e):
        J = np.zeros((3, 3))
        for j in range(3):
            ej = np.zeros(3)
            ej[j] = e
            J[:, j] = (fn((x + ej)[None, :])[0] - fn((x - ej)[None, :])[0]) / (2 * e)
        return np.array([J[2, 1] - J[1, 2], J[0, 2] - J[2, 0], J[1, 0] - J[0, 1]])
    return (4.0 * curl_at(eps / 2.0) - curl_at(eps)) / 3.0


def exact_curl1_radial(x, a=A0):
    """(curl p)_1 for a radial field phi_t and p_n = f(Phi'(r) x_n/r),
    f(u) = u|u|/sqrt(a0^2+u^2):
      curl_1 = (x2 x3 / r)(Phi''/r - Phi'/r^2)[f'(u3) - f'(u2)].
    """
    x = np.asarray(x, float)
    r = float(np.linalg.norm(x))
    R = r * r + 1.0
    Pp = 2.0 * r / R ** 2
    Ppp = 2.0 / R ** 2 - 8.0 * r * r / R ** 3

    def fp(u):
        s = abs(u)
        return (2.0 * a ** 2 * s + s ** 3) / (a ** 2 + u ** 2) ** 1.5

    u2, u3 = Pp * x[1] / r, Pp * x[2] / r
    return (x[1] * x[2] / r) * (Ppp / r - Pp / r ** 2) * (fp(u3) - fp(u2))


def plaquette_circulation(lat, j):
    """Max |circulation of the 1-cochain j round an elementary plaquette|,
    absolute and relative to max|j|.  On the N^3 box (a contractible cubical
    complex) j in im(B1^T) iff every plaquette circulation vanishes."""
    N = lat.N
    ei = lat.edge_i.astype(np.int64)
    ej = lat.edge_j.astype(np.int64)
    key = {}
    for e in range(ei.size):
        key[(min(int(ei[e]), int(ej[e])), max(int(ei[e]), int(ej[e])))] = e

    def J(a, b):
        e = key[(min(a, b), max(a, b))]
        if (int(ei[e]), int(ej[e])) == (a, b):
            return j[e]
        return -j[e]

    def idx(i, k, l):
        return (i * N + k) * N + l

    mx = 0.0
    for a, b in ((0, 1), (0, 2), (1, 2)):
        for i in range(N - 1):
            for k in range(N - 1):
                for l in range(N - 1):
                    c = [i, k, l]
                    p00 = c.copy()
                    p10 = c.copy(); p10[a] += 1
                    p11 = c.copy(); p11[a] += 1; p11[b] += 1
                    p01 = c.copy(); p01[b] += 1
                    loop = [idx(*p00), idx(*p10), idx(*p11), idx(*p01)]
                    s = 0.0
                    for u, v in zip(loop, loop[1:] + loop[:1]):
                        s += J(u, v)
                    if abs(s) > mx:
                        mx = abs(s)
    return {"max_abs": float(mx),
            "max_over_maxj": float(mx / max(float(np.max(np.abs(j))), 1e-300))}


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


FILES = {
    "controlled_matrix.py": "pipelines/efc/native_v2_graph/reconciliation/harness/controlled_matrix.py",
    "aqual.py": "pipelines/efc/native_v2_graph/kernel/aqual.py",
    "lib_tdl.py": "reports/mcp01-tdl/fase11/lib_tdl.py",
    "lib_chain.py": "reports/mcp01-tdl/fase11/lib_chain.py",
    "lib_flux.py": "reports/mcp01-tdl/fase11/lib_flux.py",
    "pool_fluks12.py": "reports/mcp01-tdl/pool_fluks12.py",
    "PREREG_fase12.md": "reports/mcp01-tdl/fase12/PREREG_fase12.md",
    "PREREG_fase11.md": "reports/mcp01-tdl/fase11/PREREG_fase11.md",
    "INSTRUMENTDIAGNOSE-PREREG.md": "reports/mcp01-tdl/instrumentdiagnose/INSTRUMENTDIAGNOSE-PREREG.md",
    "styrke_mc.py": "reports/mcp01-tdl/fase12/styrke_mc.py",
}


def main():
    out = {
        "task": "t_e5b4ef41", "script_sha256": sha256(os.path.abspath(__file__)),
        "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "python": platform.python_version(), "numpy": np.__version__,
        "scipy": __import__("scipy").__version__,
        "repo": REPO, "a0": A0, "MU_FLOOR": MU_FLOOR,
        "pins": {k: sha256(os.path.join(REPO, p)) for k, p in FILES.items()},
    }
    try:
        out["repo_head"] = subprocess.check_output(
            ["git", "-C", REPO, "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        out["repo_head"] = None

    # ---------- the preregistered consistency check (N in {21,31,41}, r<7) ----------
    cc = {}
    for N in (21, 31, 41):
        t0 = time.time()
        h = 20.0 / (N - 1)
        lat = CM.Lattice(N, h)
        phi = phi_t(lat.pos)
        w_e, j_e, w_f, j_f = locked_fluxes(lat, phi)
        mask = lat.r < 7.0
        Lh_e = L_h_at_nodes(lat, w_e, phi)[mask]
        Lh_f = L_h_at_nodes(lat, w_f, phi)[mask]
        pts = lat.pos[mask]
        Lc_e = L_cont_edge_closed(pts)
        Lc_f = L_cont_face_closed(pts)
        d_e = np.abs(Lh_e - Lc_e)
        d_f = np.abs(Lh_f - Lc_f)
        rr = lat.r[mask]
        m2 = rr >= 2.0
        rms = lambda a: float(np.sqrt(np.mean(a ** 2)))
        B1 = T.B1_from_edges(lat.n, lat.edge_i, lat.edge_j)
        eu_e = T.coexact_fraction(B1, j_e, w_metric=None)
        eu_f = T.coexact_fraction(B1, j_f, w_metric=None)
        cur_e = plaquette_circulation(lat, j_e)
        cur_f = plaquette_circulation(lat, j_f)
        cc[str(N)] = {
            "N": N, "h": h, "n_points_r_lt_7": int(mask.sum()),
            "max_abs_Lcont_edge_r_lt_7": float(np.max(np.abs(Lc_e))),
            "max_abs_Lcont_face_r_lt_7": float(np.max(np.abs(Lc_f))),
            "E_edge_vs_aniso": float(np.max(d_e) / np.max(np.abs(Lc_e))),
            "E_face_vs_iso": float(np.max(d_f) / np.max(np.abs(Lc_f))),
            "E_edge_vs_iso": float(np.max(np.abs(Lh_e - Lc_f)) / np.max(np.abs(Lc_f))),
            "argmax_edge_diff": {"r": float(rr[int(np.argmax(d_e))]),
                                 "abs": float(np.max(d_e)),
                                 "Lh": float(Lh_e[int(np.argmax(d_e))]),
                                 "Lc": float(Lc_e[int(np.argmax(d_e))])},
            "argmax_face_diff": {"r": float(rr[int(np.argmax(d_f))]),
                                 "abs": float(np.max(d_f)),
                                 "Lh": float(Lh_f[int(np.argmax(d_f))]),
                                 "Lc": float(Lc_f[int(np.argmax(d_f))])},
            "restricted_r_ge_2": {
                "n": int(m2.sum()),
                "E_edge_vs_aniso": float(np.max(d_e[m2]) / np.max(np.abs(Lc_e))),
                "E_face_vs_iso": float(np.max(d_f[m2]) / np.max(np.abs(Lc_f))),
                "rms_rel_edge_to_aniso": rms(Lh_e[m2] - Lc_e[m2]) / rms(Lc_e[m2]),
                "rms_rel_edge_to_iso": rms(Lh_e[m2] - Lc_f[m2]) / rms(Lc_f[m2]),
                "rms_rel_face_to_iso": rms(Lh_f[m2] - Lc_f[m2]) / rms(Lc_f[m2]),
                "rms_rel_face_to_aniso": rms(Lh_f[m2] - Lc_e[m2]) / rms(Lc_e[m2]),
            },
            "f_testfield_edge": float(eu_e["coexact_fraction"]),
            "f_testfield_face": float(eu_f["coexact_fraction"]),
            "plaquette_curl_edge": cur_e,
            "plaquette_curl_face": cur_f,
            "seconds": round(time.time() - t0, 1),
        }
    out["consistency_check"] = cc
    out["E_ratios"] = {
        "E_edge_31_over_E_edge_41": cc["31"]["E_edge_vs_aniso"] / cc["41"]["E_edge_vs_aniso"],
        "E_face_31_over_E_face_41": cc["31"]["E_face_vs_iso"] / cc["41"]["E_face_vs_iso"],
        "edges_E31_over_E41_restricted": (cc["31"]["restricted_r_ge_2"]["E_edge_vs_aniso"]
                                          / cc["41"]["restricted_r_ge_2"]["E_edge_vs_aniso"]),
        "face_E31_over_E41_restricted": (cc["31"]["restricted_r_ge_2"]["E_face_vs_iso"]
                                         / cc["41"]["restricted_r_ge_2"]["E_face_vs_iso"]),
    }

    # ---------- closed-form vs finite-difference cross-check of L_cont ----------
    x0 = np.array([[1.0, 2.0, 3.0], [0.3, 0.7, 1.1], [2.0, 1.0, 0.5]])
    Lfd_e = np.zeros(3)
    Lfd_f = np.zeros(3)
    for j in range(3):
        e = np.zeros((1, 3))
        e[0, j] = 1e-5
        Lfd_e += (flux_aniso(x0 + e)[:, j] - flux_aniso(x0 - e)[:, j]) / 2e-5
        Lfd_f += (flux_iso(x0 + e)[:, j] - flux_iso(x0 - e)[:, j]) / 2e-5
    out["Lcont_crosscheck"] = {
        "points": x0.tolist(),
        "closed_edge": L_cont_edge_closed(x0).tolist(), "fd_edge": Lfd_e.tolist(),
        "closed_face": L_cont_face_closed(x0).tolist(), "fd_face": Lfd_f.tolist(),
    }

    # ---------- continuum counterexample: curls, symmetry breaking ----------
    pts = [[1.0, 2.0, 3.0], [0.3, 0.7, 1.1], [2.0, 1.0, 0.5], [3.0, 2.0, 1.0], [1.0, 0.0, 0.0]]
    rows = []
    for p in pts:
        p = np.asarray(p, float)
        ca = curl_fd(flux_aniso, p)
        ci = curl_fd(flux_iso, p)
        pa = flux_aniso(p[None, :])[0]
        qi = flux_iso(p[None, :])[0]
        rows.append({
            "x": p.tolist(),
            "curl_aniso": ca.tolist(), "curl_aniso_abs": float(np.linalg.norm(ca)),
            "curl_iso_abs": float(np.linalg.norm(ci)),
            "flux_aniso_norm": float(np.linalg.norm(pa)),
            "flux_iso_norm": float(np.linalg.norm(qi)),
            "ratio_curl_over_flux": float(np.linalg.norm(ca) / np.linalg.norm(pa)),
            "exact_curl1_formula": float(exact_curl1_radial(p)),
        })
    out["continuum_curls"] = rows
    # symmetry breaking at r = 3: two O_h orbits
    pt_a = np.array([[3.0, 0.0, 0.0]])
    pt_b = np.array([[1.0, 2.0, 2.0]])
    out["r3_symmetry_breaking"] = {
        "L_aniso_at_3_0_0": float(L_cont_edge_closed(pt_a)[0]),
        "L_aniso_at_1_2_2": float(L_cont_edge_closed(pt_b)[0]),
        "ratio": float(L_cont_edge_closed(pt_a)[0] / L_cont_edge_closed(pt_b)[0]),
        "L_iso_at_3_0_0": float(L_cont_face_closed(pt_a)[0]),
        "L_iso_at_1_2_2": float(L_cont_face_closed(pt_b)[0]),
    }

    # ---------- small lattices (illustration / counterexample, no solver) ----------
    small = {}
    for N in (3, 5, 7):
        h = 20.0 / (N - 1)
        lat = CM.Lattice(N, h)
        phi = phi_t(lat.pos)
        w_e, j_e, w_f, j_f = locked_fluxes(lat, phi)
        B1 = T.B1_from_edges(lat.n, lat.edge_i, lat.edge_j)
        eu_e = T.coexact_fraction(B1, j_e, w_metric=None)
        eu_f = T.coexact_fraction(B1, j_f, w_metric=None)
        small[str(N)] = {
            "N": N, "h": h, "n_nodes": lat.n, "n_edges": lat.n_edges,
            "f_edge": float(eu_e["coexact_fraction"]),
            "f_face": float(eu_f["coexact_fraction"]),
            "plaquette_curl_edge": plaquette_circulation(lat, j_e),
            "plaquette_curl_face": plaquette_circulation(lat, j_f),
        }
    out["small_lattice"] = small

    return out


if __name__ == "__main__":
    res = main()
    dst = os.environ.get("I3_OUT", os.path.join(HERE, "I3-premisskontroll-out.json"))
    with open(dst, "w") as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps(res, indent=1))
    print("written:", dst)
