#!/usr/bin/env python3
"""EFC-C Bridge in the compute pool (Hetzner card t_51b21d23).

    python3 reports/efc-c-bridge/pool_bridge.py --modus reproduser
    python3 reports/efc-c-bridge/pool_bridge.py --modus sveip --a 0.36 --varighet 300000
    python3 reports/efc-c-bridge/pool_bridge.py --modus folder --a_min 0.30 --a_max 0.40
    python3 reports/efc-c-bridge/pool_bridge.py --modus hukommelse --a_lokal 0.18 --a_ekstern 0.18
    python3 reports/efc-c-bridge/pool_bridge.py --modus historikk --u 0.4 --hold 3000

The model is the delayed, saturating return of section 7.2 of
docs/drafts/EFC_C_Ontological_Clarification_Ef_is_Consciousness_DRAFT_2026-12-21.md,
with the same equations as docs/drafts/verify_efc_c_bridge.py:

    dw/dt = 0.50 + 0.40 u - w             mu(u) = 1.04 - 0.08 u
    dk/dt = 0.01 + 0.04 u + a z - mu w k   x = w k
    2 dz/dt = H(x) - z                     H(x) = x^2 / (0.20^2 + x^2)

Five modes, one per question on the card:

* ``reproduser`` runs the reference script unchanged and reports its checks.
  NumPy 2.x removed ``np.trapz``; the pool runs NumPy 2.4, where the script
  crashed (pool run cf585fcfe0c1). The only shim is ``np.trapz =
  np.trapezoid`` when ``trapz`` is missing, and the result says whether it was
  used. The script's sha256 is in the result.
* ``sveip`` is the hysteresis loop: x along a quasi-static sweep of u from 0
  to 1 and back, each direction lasting ``varighet``, with a chosen solver and
  tolerance. Reports the area between the paths.
* ``folder`` gives the fold locations in u and the equilibria at ``u`` with
  their stability (sign of mu - a H'(x), section 7.2) on 41 values of a.
* ``hukommelse`` splits the retained state in two: a local buffer z_l and an
  external return z_e, each relaxing to H(x) with its own time constant, and
  source term a_l z_l + a_e z_e. It runs the 2x2 crossed preparations of
  section 8 for three configurations (local only, external only, both) and
  reports the initial slope of k and x after ``hold`` model time units.
* ``historikk`` reaches the same ``u`` along two histories (up from the low
  branch at u=0, down from the high branch at u=1, each at sweep duration
  ``varighet``), then holds u fixed for ``hold`` and reports where x ends.

These are calculations in an illustrative 0D model. They measure; they do not
judge, and the state variables are not field quantities (section 7.2).

Prints one ``RESULTAT_JSON {...}`` line.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import io
import json
import os
import runpy
import sys
import time

import numpy as np
import scipy
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
REFERANSE = os.path.join(REPO, "docs", "drafts", "verify_efc_c_bridge.py")
METODER = ("LSODA", "Radau", "DOP853", "BDF")
GAMMA = 5.0


def sha256(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def trapes(y, x) -> float:
    f = getattr(np, "trapezoid", None) or np.trapz
    return float(f(y, x))


# --- the model (identical to verify_efc_c_bridge.py) ------------------------

def H(x):
    return x * x / (0.04 + x * x)


def Hp(x):
    return 2 * x * 0.04 / (0.04 + x * x) ** 2


def mu(u):
    return 1.04 - 0.08 * u


def f_les(x, g=GAMMA):
    """Readout C = f(x) = x(1 - exp(-gamma x)) (Eq. 6)."""
    return x * (1 - np.exp(-g * x))


def F(x, u, a):
    return 0.01 + 0.04 * u + a * H(x) - mu(u) * x


def roetter(f, xs: np.ndarray) -> list[float]:
    """Roots of f on the grid xs, sorted.

    A sign change between two neighbouring points is refined with brentq. A grid
    point where f is exactly 0 is a root in its own right: the strict test
    v[i] * v[i+1] < 0 is 0 on both sides of it, so it would otherwise be skipped.
    This happens for real: at u = 0.5 mu is exactly 1 and the equilibria for
    a = 0.34 are 0.05, 0.12 and 0.2, two of which fall on the default grid.
    """
    v = f(xs)
    ut = [float(xs[i]) for i in np.nonzero(v == 0)[0]]
    ut += [brentq(f, xs[i], xs[i + 1]) for i in np.nonzero(v[:-1] * v[1:] < 0)[0]]
    return sorted(ut)


def likevekter(u: float, a: float) -> list[dict]:
    """Equilibria in x at fixed u, with stability from mu - a H'(x)."""
    xs = np.linspace(0.0, 1.5, 300001)
    ut = []
    for r in roetter(lambda x: F(x, u, a), xs):
        d = mu(u) - a * Hp(r)
        ut.append({"x": r, "mu_minus_aHp": d, "stabil": bool(d > 0)})
    return ut


def folder_u(a: float) -> list[float]:
    """u at the folds: F = 0 and a H'(x) = mu(u), solved jointly."""
    def u_av_x(x):
        return (0.01 + a * H(x) - 1.04 * x) / (-0.04 - 0.08 * x)

    def gap(x):
        return a * Hp(x) - mu(u_av_x(x))

    xs = np.linspace(1e-4, 1.0, 200001)
    return sorted(u_av_x(x) for x in roetter(gap, xs))


def rhs(t, y, a, ufun):
    w, k, z = y
    uu = ufun(t)
    x = w * k
    return [0.50 + 0.40 * uu - w, 0.01 + 0.04 * uu + a * z - mu(uu) * w * k, (H(x) - z) / 2]


def holdetider(hold: float) -> list[float]:
    """Sample times in [0, hold], log-spaced. The first step is at most
    hold/10, so a short hold never asks for a time past its own end."""
    if hold <= 0:
        return [0.0]
    return sorted({0.0, *np.geomspace(min(0.1, hold / 10), hold, 12).tolist()})


def _ivp(fun, tid, y0, args, metode, rtol, t_eval=None):
    s = solve_ivp(fun, (0.0, tid), y0, t_eval=t_eval, args=args, method=metode,
                  rtol=rtol, atol=rtol * 1e-2)
    return s, {"suksess": bool(s.success), "nfev": int(s.nfev), "melding": str(s.message)[:120]}


# --- modes -------------------------------------------------------------------

def reproduser() -> dict:
    shim = not hasattr(np, "trapz")
    if shim:
        np.trapz = np.trapezoid  # the only change: NumPy 2 removed the alias
    buf = io.StringIO()
    kode = 0
    with contextlib.redirect_stdout(buf):
        try:
            runpy.run_path(REFERANSE, run_name="__main__")
        except SystemExit as e:
            kode = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
        except Exception as e:  # noqa: BLE001 — a crash is a result, not a job failure
            kode = -1
            print(f"KRASJ {type(e).__name__}: {e}")
    tekst = buf.getvalue()
    linjer = tekst.splitlines()
    ok = [l for l in linjer if l.startswith("OK ")]
    avvik = [l for l in linjer if l.startswith("AVVIK")]
    print(tekst[-4000:])
    return {
        "referanse": os.path.relpath(REFERANSE, REPO),
        "referanse_sha256": sha256(REFERANSE),
        "trapz_shim": shim,
        "exit": kode,
        "ok_antall": len(ok),
        "avvik_antall": len(avvik),
        "avvik": avvik[:50],
        "alt_stemmer": kode == 0 and not avvik and any(l.strip() == "ALT STEMMER" for l in linjer),
        "krasj": next((l for l in linjer if l.startswith("KRASJ")), None),
    }


def sveip(a, varighet, metode, rtol, punkter) -> dict:
    opp = lambda t: min(max(t / varighet, 0.0), 1.0)
    ned = lambda t: min(max(1 - t / varighet, 0.0), 1.0)
    x0 = likevekter(0.0, a)[0]["x"]
    y0 = [0.5, x0 / 0.5, H(x0)]
    te = np.linspace(0, varighet, punkter)
    s1, i1 = _ivp(rhs, varighet, y0, (a, opp), metode, rtol, te)
    s2, i2 = _ivp(rhs, varighet, s1.y[:, -1], (a, ned), metode, rtol, te)
    us = te / varighet
    if not (s1.success and s2.success) or s1.y.shape[1] != punkter or s2.y.shape[1] != punkter:
        return {"areal": None, "loeser": [i1, i2]}
    xo = s1.y[0] * s1.y[1]
    xn = (s2.y[0] * s2.y[1])[::-1]
    d = np.abs(xo - xn)
    utvalg = np.linspace(0, punkter - 1, 21).astype(int)
    return {
        "areal": trapes(d, us),
        "maks_avstand": float(d.max()),
        "u_ved_maks_avstand": float(us[int(d.argmax())]),
        "folder_u": folder_u(a),
        "baner": {"u": us[utvalg].tolist(), "x_opp": xo[utvalg].tolist(), "x_ned": xn[utvalg].tolist()},
        "loeser": [i1, i2],
    }


def folder(a_min, a_max, u) -> dict:
    rader = []
    for a in np.linspace(a_min, a_max, 41):
        fu = folder_u(float(a))
        innenfor = [v for v in fu if 0.0 <= v <= 1.0]
        lv = likevekter(u, float(a))
        rader.append({
            "a": float(a),
            "folder_u": fu,
            "fallende_u": fu[0] if len(fu) == 2 else None,
            "stigende_u": fu[1] if len(fu) == 2 else None,
            "to_folder_i_0_1": len(innenfor) == 2,
            "likevekter_ved_u": lv,
            "bistabil_ved_u": sum(1 for e in lv if e["stabil"]) >= 2,
        })
    bist = [r["a"] for r in rader if r["to_folder_i_0_1"]]
    return {
        "u": u,
        "rader": rader,
        "a_med_to_folder_i_0_1": [min(bist), max(bist)] if bist else None,
        "merknad": "grid of 41 values; the interval ends are grid points, not solved boundaries",
    }


def hukommelse(u, a_lokal, a_ekstern, tau_lokal, tau_ekstern, z_lav, z_hoey, hold,
               metode, rtol) -> dict:
    w0 = 0.50 + 0.40 * u  # w at its own equilibrium for this u (0.66 at u=0.4)
    x0 = 0.12
    k0 = x0 / w0

    def rhs2(t, y, al, ae):
        w, k, zl, ze = y
        x = w * k
        return [0.50 + 0.40 * u - w,
                0.01 + 0.04 * u + al * zl + ae * ze - mu(u) * w * k,
                (H(x) - zl) / tau_lokal,
                (H(x) - ze) / tau_ekstern]

    lv = likevekter(u, a_lokal + a_ekstern)
    konfig = {"bare_lokal": (a_lokal, 0.0), "bare_ekstern": (0.0, a_ekstern),
              "kombinert": (a_lokal, a_ekstern)}
    nivaa = {"lav": z_lav, "hoey": z_hoey}
    tider = holdetider(hold)
    ut = {}
    for navn, (al, ae) in konfig.items():
        prep = {}
        for nl, zl in nivaa.items():
            for ne, ze in nivaa.items():
                y0 = [w0, k0, zl, ze]
                stig = rhs2(0.0, y0, al, ae)[1]
                rad = {"z_lokal": zl, "z_ekstern": ze, "startstigning_k": stig}
                if hold > 0:
                    s, info = _ivp(rhs2, hold, y0, (al, ae), metode, rtol, np.array(tider))
                    xs = (s.y[0] * s.y[1]).tolist() if s.success else []
                    rad.update({"t": tider, "x": xs, "x_etter_hold": xs[-1] if xs else None,
                                "avlesning_etter_hold": float(f_les(xs[-1])) if xs else None,
                                "loeser": info})
                prep[f"lokal_{nl}_ekstern_{ne}"] = rad

        def kontrast(felt, akse):
            if akse == "ekstern":
                par = [("lokal_lav_ekstern_hoey", "lokal_lav_ekstern_lav"),
                       ("lokal_hoey_ekstern_hoey", "lokal_hoey_ekstern_lav")]
            else:
                par = [("lokal_hoey_ekstern_lav", "lokal_lav_ekstern_lav"),
                       ("lokal_hoey_ekstern_hoey", "lokal_lav_ekstern_hoey")]
            v = [(prep[h].get(felt), prep[l].get(felt)) for h, l in par]
            if any(a is None or b is None for a, b in v):
                return None
            return float(np.mean([a - b for a, b in v]))

        ut[navn] = {
            "a_lokal": al, "a_ekstern": ae,
            "preparater": prep,
            "kontrast_ekstern_startstigning": kontrast("startstigning_k", "ekstern"),
            "kontrast_lokal_startstigning": kontrast("startstigning_k", "lokal"),
            "kontrast_ekstern_etter_hold": kontrast("x_etter_hold", "ekstern"),
            "kontrast_lokal_etter_hold": kontrast("x_etter_hold", "lokal"),
            "momentan_startstigning": 0.01 + 0.04 * u + (al + ae) * float(f_les(x0)) - mu(u) * w0 * k0,
        }
    return {
        "u": u, "w0": w0, "x0": x0, "tau_lokal": tau_lokal, "tau_ekstern": tau_ekstern,
        "hold": hold, "likevekter_samlet_a": lv, "konfig": ut,
        "merknad": ("both buffers relax to the same H(x); the configurations differ only in "
                    "which buffer feeds the source term and in its time constant"),
    }


def historikk(a, u, varighet, hold, metode, rtol) -> dict:
    lv = likevekter(u, a)
    resultat = {}
    for navn, (u_fra, x_fra) in {
        "nedenfra": (0.0, likevekter(0.0, a)[0]["x"]),
        "ovenfra": (1.0, likevekter(1.0, a)[-1]["x"]),
    }.items():
        T = max(varighet * abs(u - u_fra), 1e-9)
        ufun = lambda t, T=T, u0=u_fra: u0 + (u - u0) * min(max(t / T, 0.0), 1.0)
        w0 = 0.50 + 0.40 * u_fra
        y0 = [w0, x_fra / w0, H(x_fra)]
        s1, i1 = _ivp(rhs, T, y0, (a, ufun), metode, rtol)
        x_ankomst = float(s1.y[0, -1] * s1.y[1, -1]) if s1.success else None
        rad = {"u_fra": u_fra, "x_fra": x_fra, "sveipetid": T, "x_ved_ankomst": x_ankomst,
               "loeser": [i1]}
        if s1.success and hold > 0:
            tider = np.array(holdetider(hold))
            s2, i2 = _ivp(rhs, hold, s1.y[:, -1], (a, lambda t: u), metode, rtol, tider)
            xs = (s2.y[0] * s2.y[1]).tolist() if s2.success else []
            rad.update({"t": tider.tolist(), "x": xs, "x_etter_hold": xs[-1] if xs else None})
            rad["loeser"].append(i2)
        xe = rad.get("x_etter_hold", x_ankomst)
        if xe is not None and lv:
            naer = min(lv, key=lambda e: abs(e["x"] - xe))
            rad["naermeste_likevekt"] = naer
        resultat[navn] = rad
    a_, b_ = (resultat[k].get("x_etter_hold", resultat[k]["x_ved_ankomst"]) for k in ("nedenfra", "ovenfra"))
    return {"a": a, "u": u, "varighet": varighet, "hold": hold, "likevekter": lv,
            "historier": resultat,
            "avstand_mellom_historier": None if a_ is None or b_ is None else abs(a_ - b_)}


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser()
    p.add_argument("--modus", choices=("reproduser", "sveip", "folder", "hukommelse", "historikk"),
                   default="reproduser")
    p.add_argument("--a", type=float, default=0.36)
    p.add_argument("--varighet", type=float, default=300.0)
    p.add_argument("--metode", choices=METODER, default="LSODA")
    p.add_argument("--rtol", type=float, default=1e-10)
    p.add_argument("--punkter", type=int, default=30001)
    p.add_argument("--u", type=float, default=0.4)
    p.add_argument("--a_min", type=float, default=0.30)
    p.add_argument("--a_max", type=float, default=0.40)
    p.add_argument("--a_lokal", type=float, default=0.0)
    p.add_argument("--a_ekstern", type=float, default=0.36)
    p.add_argument("--tau_lokal", type=float, default=2.0)
    p.add_argument("--tau_ekstern", type=float, default=2.0)
    p.add_argument("--z_lav", type=float, default=0.2)
    p.add_argument("--z_hoey", type=float, default=0.8)
    p.add_argument("--hold", type=float, default=1000.0)
    return p


def main(argv=None) -> int:
    p = parser()
    g = p.parse_args(argv)
    if g.a_min > g.a_max:
        p.error("a_min > a_max")

    start = time.time()
    if g.modus == "reproduser":
        res = reproduser()
    elif g.modus == "sveip":
        res = sveip(g.a, g.varighet, g.metode, g.rtol, g.punkter)
    elif g.modus == "folder":
        res = folder(g.a_min, g.a_max, g.u)
    elif g.modus == "hukommelse":
        res = hukommelse(g.u, g.a_lokal, g.a_ekstern, g.tau_lokal, g.tau_ekstern,
                         g.z_lav, g.z_hoey, g.hold, g.metode, g.rtol)
    else:
        res = historikk(g.a, g.u, g.varighet, g.hold, g.metode, g.rtol)

    ut = {
        "jobb": "efc_c_bridge",
        "modus": g.modus,
        "parametre": vars(g),
        "modell_kilde": "docs/drafts/EFC_C_Ontological_Clarification_Ef_is_Consciousness_DRAFT_2026-12-21.md §7.2-8",
        "skript_sha256": sha256(os.path.abspath(__file__)),
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "sekunder": round(time.time() - start, 3),
        "resultat": res,
    }
    print("RESULTAT_JSON " + json.dumps(ut, ensure_ascii=False))
    if g.modus == "reproduser":
        return 0 if res["alt_stemmer"] else 1
    if g.modus == "sveip" and res.get("areal") is None:
        return 1  # a solver failed; the reason is in resultat.loeser
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
