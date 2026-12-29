#!/usr/bin/env python3
"""SPARC radial acceleration relation: fit the EFC screening form, one row per job.

    python3 reports/sparc-rar/pool_rar.py --utvalg alle --ydisk 0.5 --ybul 0.7 \
        --regime alle --regimekilde baryon --halvdel alle --bootstrap 0

The job behind ADR-142 D6 point 2 (the first open EFC question in the research
loop, Hetzner card t_c397f716). It measures; it does not judge. The pool runs
it (regnepool/manifest.json, job ``sparc_rar``) and the result is one
``RESULTAT_JSON {...}`` line.

Model (EFC Phase 3, DOI 10.6084/m9.figshare.31224538, index.json):

    y_i = ln(g_obs,i / g_bar,i) = k ln(1 + g_dagger / g_bar,i) + e_i,
    e_i ~ N(0, sigma_y,i^2 + sigma_int^2)

fitted by unbinned maximum likelihood over (k, ln g_dagger, ln sigma_int).
The published values are k = 0.415 +- 0.029, g_dagger = (2.51 +- 0.60)e-10
m/s^2, sigma_int = 0.33 (ln) on 174 galaxies / 3264 points. That paper does not
ship its fitting code, the mass-to-light ratios, or how sigma_y was formed, and
its stated cuts (Q <= 2, i > 30 deg) select 149 galaxies in this catalogue, not
174. So every such choice is an explicit parameter here, and the row reports
what was chosen. Nothing is tuned towards the published numbers.

Choices that are fixed (and reported in the row):
  * g_obs = V_obs^2 / R, g_bar = (V_gas|V_gas| + Y_disk V_disk^2 + Y_bul V_bul^2) / R,
    the SPARC convention (Lelli, McGaugh, Schombert 2016): V_gas may be negative.
  * sigma_y = 2 errV / V_obs (velocity error only; distance and inclination
    errors are not propagated, which is what sigma_int absorbs).
  * points with V_obs <= 0, errV <= 0, R <= 0 or g_bar <= 0 are dropped and counted.

Parameters:
  utvalg     alle | q12 | q12_inc30   catalogue cuts (Q column, inclination)
  ydisk      disk mass-to-light at 3.6 um
  ybul       bulge mass-to-light at 3.6 um
  regime     alle | FLOW | TRANSITION | LATENT
  regimekilde baryon | killtest   where the regime comes from (default baryon,
             Morten's decision for K1 on 2026-12-11; killtest is kept for the
             historical comparison):
             killtest: per-galaxy regime from Kill-Test v6 Universality
             (sparc175_killtest_results.json, 171 galaxies). Any value other
             than ``alle`` keeps only galaxies that have a regime there. That
             regime is set by classify_regime(dAIC, chi2_red), i.e. by each
             galaxy's own fit of V_obs, so with a holdout it reads the
             held-out galaxies' data.
             baryon: pre-registered in regime_baryon.json. Median g_bar
             (Y_disk 0.5, Y_bul 0.7, fixed) against the published g_dagger
             frozen as a constant: FLOW below 0.1 g_dagger, TRANSITION below
             g_dagger, LATENT above. Reads no V_obs and no fit; the job
             recomputes the map and refuses to run if it differs.
  halvdel    alle | a | b | holdout_ab | holdout_ba
             deterministic split by sha256(galaxy name) parity. ``holdout_ab``
             fits on half a and reports the mean log-likelihood per point on b
             with those parameters (and the reverse for ``holdout_ba``).
  bootstrap  0..1000 galaxy-level resamples (seeded) for the spread of k.

``--selvtest`` runs an injection-recovery test on the real g_bar values with a
synthetic y drawn from known parameters. It forms g_obs from V_obs as a side
effect of reading the points, but discards it unread and prints nothing from
it, so it does not reveal what the real data give.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import time

import numpy as np
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
SPARC_DIR = os.path.join(
    REPO, "docs", "papers", "efc",
    "Comprehensive-analysis-of-175-SPARC-galaxies-demonstrating-regime-dependent-validity-in-rotation-curve-modeling",
    "sparc-n175-extended")
RC_PATH = os.path.join(SPARC_DIR, "sparc_rotation_curves.dat")
CAT_PATH = os.path.join(SPARC_DIR, "sparc_catalog.dat")
# Byte-identical to "Kill-Test v6 Universality_SPARC175/data/" (checked by the
# test); this copy is used because the pool refuses paths with spaces.
KT_PATH = os.path.join(
    REPO, "docs", "papers", "efc",
    "Comprehensive-analysis-of-175-SPARC-galaxies-demonstrating-regime-dependent-validity-in-rotation-curve-modeling",
    "results", "sparc175_killtest_results.json")

# (km/s)^2 / kpc -> m/s^2
KMS2_PER_KPC = 1.0e6 / 3.0856775814913673e19

UTVALG = ("alle", "q12", "q12_inc30")
REGIMER = ("alle", "FLOW", "TRANSITION", "LATENT")
HALVDELER = ("alle", "a", "b", "holdout_ab", "holdout_ba")
REGIMEKILDER = ("killtest", "baryon")
BARYON_PREREG = os.path.join(HERE, "regime_baryon.json")

PUBLISERT = {
    "kilde": "EFC Phase 3: SPARC Validation, DOI 10.6084/m9.figshare.31224538",
    "k": 0.415, "k_err": 0.029, "g_dagger": 2.51e-10, "g_dagger_err": 0.60e-10,
    "sigma_int_ln": 0.33, "n_gal": 174, "n_pts": 3264,
}


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 16), b""):
            h.update(b)
    return h.hexdigest()


def les_katalog(path: str = CAT_PATH) -> dict:
    """name -> {"Q": int, "inc": float}. SPARC table 1: Inc is column 6, Q column 18."""
    out = {}
    with open(path) as f:
        for linje in f:
            d = linje.split()
            if len(d) < 19 or linje.startswith("#"):
                continue
            out[d[0]] = {"inc": float(d[5]), "Q": int(d[17])}
    return out


def les_kurver(path: str = RC_PATH) -> dict:
    """name -> arrays R, Vobs, errV, Vgas, Vdisk, Vbul (SPARC mass models)."""
    rader: dict = {}
    with open(path) as f:
        for linje in f:
            d = linje.split()
            if len(d) < 8 or linje.startswith("#"):
                continue
            rader.setdefault(d[0], []).append([float(x) for x in d[2:8]])
    return {n: {k: np.array([r[i] for r in v]) for i, k in
                enumerate(("R", "Vobs", "errV", "Vgas", "Vdisk", "Vbul"))}
            for n, v in rader.items()}


def les_regimer(path: str = KT_PATH) -> dict:
    with open(path) as f:
        d = json.load(f)
    return {g["name"]: g["comparison"]["regime"] for g in d["per_galaxy_results"]}


def baryonregime_av(c: dict, prereg: dict) -> str:
    """Median g_bar of one galaxy against fixed bounds. Reads R, V_gas, V_disk
    and V_bul only (fixed Y from the pre-registration), never V_obs."""
    with np.errstate(divide="ignore", invalid="ignore"):
        g = gbar_av(c, prereg["ydisk"], prereg["ybul"])
    g = g[(c["R"] > 0) & np.isfinite(g) & (g > 0)]
    if not len(g):
        return "UTEN_PUNKTER"
    lav, hoey = prereg["grenser_i_g_ref"]
    m = float(np.median(g))
    if m < lav * prereg["g_ref"]:
        return "FLOW"
    return "TRANSITION" if m < hoey * prereg["g_ref"] else "LATENT"


# The definition behind regime_baryon.json, pinned in code so the file
# cannot be redefined together with its map and still pass.
BARYON_DEFINISJON = {"ydisk": 0.5, "ybul": 0.7, "g_ref": 2.51e-10,
                     "grenser_i_g_ref": [0.1, 1.0]}


def les_baryonregimer(kurver: dict, path: str = BARYON_PREREG) -> dict:
    """The pre-registered map, after checking its definition against the code
    and that the data reproduce it."""
    with open(path) as f:
        prereg = json.load(f)
    if {k: prereg.get(k) for k in BARYON_DEFINISJON} != BARYON_DEFINISJON:
        raise SystemExit("regime_baryon.json har en annen definisjon enn BARYON_DEFINISJON")
    beregnet = {n: baryonregime_av(c, prereg) for n, c in kurver.items()}
    if beregnet != prereg["per_galakse"]:
        raise SystemExit("regime_baryon.json stemmer ikke med dataene")
    return beregnet


def halvdel_av(navn: str) -> str:
    return "a" if hashlib.sha256(navn.encode()).digest()[0] % 2 == 0 else "b"


def gbar_av(c: dict, ydisk: float, ybul: float) -> np.ndarray:
    """Baryonic acceleration in m/s^2. V_gas is signed (SPARC convention)."""
    r = np.where(c["R"] > 0, c["R"], np.nan)
    return (c["Vgas"] * np.abs(c["Vgas"]) + ydisk * c["Vdisk"] ** 2
            + ybul * c["Vbul"] ** 2) / r * KMS2_PER_KPC


def sigma_y_av(c: dict) -> np.ndarray:
    """Error in ln(V^2). V_obs = 0 gives inf here; such points are masked by the caller."""
    with np.errstate(divide="ignore", invalid="ignore"):
        return 2.0 * c["errV"] / c["Vobs"]


def punkter(kurver: dict, navn: list, ydisk: float, ybul: float):
    """Return (gbar, y, sigma_y, galaxy index, dropped count)."""
    gb, y, sy, gi = [], [], [], []
    droppet = 0
    for i, n in enumerate(navn):
        c = kurver[n]
        gobs = c["Vobs"] ** 2 / np.where(c["R"] > 0, c["R"], np.nan) * KMS2_PER_KPC
        gbar = gbar_av(c, ydisk, ybul)
        ok = (c["Vobs"] > 0) & (c["errV"] > 0) & (c["R"] > 0) & (gbar > 0)
        ok &= np.isfinite(gobs) & np.isfinite(gbar)
        droppet += int((~ok).sum())
        gb.append(gbar[ok])
        y.append(np.log(gobs[ok] / gbar[ok]))
        sy.append(sigma_y_av(c)[ok])
        gi.append(np.full(int(ok.sum()), i))
    return (np.concatenate(gb), np.concatenate(y), np.concatenate(sy),
            np.concatenate(gi), droppet)


def nll(theta, gbar, y, sy):
    k, ln_gd, ln_si = theta
    mu = k * np.log1p(math.exp(ln_gd) / gbar)
    v = sy ** 2 + math.exp(2.0 * ln_si)
    return 0.5 * float(np.sum((y - mu) ** 2 / v + np.log(v)))


def tilpass(gbar, y, sy, start=None):
    """Unbinned ML. Several starts (or one given start); the best is kept.
    Errors from a numerical Hessian."""
    beste = None
    starter = [start] if start is not None else [
        [k0, math.log(gd0), math.log(0.3)]
        for k0 in (0.3, 0.5, 0.7) for gd0 in (1e-10, 3e-10, 1e-9)]
    for x0 in starter:
        r = minimize(nll, x0=x0, args=(gbar, y, sy), method="Nelder-Mead",
                     options={"xatol": 1e-9, "fatol": 1e-9, "maxiter": 20000,
                              "maxfev": 40000})
        if beste is None or r.fun < beste.fun:
            beste = r
    r = minimize(nll, x0=beste.x, args=(gbar, y, sy), method="BFGS",
                 options={"gtol": 1e-8})
    if r.fun > beste.fun:
        r = beste
    theta = np.array(r.x, dtype=float)
    H = hessian(lambda t: nll(t, gbar, y, sy), theta)
    try:
        C = np.linalg.inv(H)
        err = np.sqrt(np.clip(np.diag(C), 0, None))
        hess_ok = bool(np.all(np.isfinite(err)) and np.all(np.diag(C) > 0))
    except np.linalg.LinAlgError:
        err, hess_ok = np.full(3, float("nan")), False
    k, ln_gd, ln_si = theta
    gd = math.exp(ln_gd)
    return {
        "k": float(k), "k_err": float(err[0]),
        "g_dagger": gd, "g_dagger_err": float(gd * err[1]),
        "sigma_int_ln": float(math.exp(ln_si)),
        "nll": float(r.fun), "konvergert": bool(beste.success) and hess_ok,
    }


def hessian(f, x, h=1e-4):
    n = len(x)
    H = np.zeros((n, n))
    for i in range(n):
        for j in range(i, n):
            ei = np.zeros(n); ei[i] = h
            ej = np.zeros(n); ej[j] = h
            v = (f(x + ei + ej) - f(x + ei - ej) - f(x - ei + ej) + f(x - ei - ej)) / (4 * h * h)
            H[i, j] = H[j, i] = v
    return H


def velg(kurver, katalog, regimer, utvalg, regime, halvdel_navn):
    navn = sorted(kurver)
    if utvalg in ("q12", "q12_inc30"):
        navn = [n for n in navn if katalog[n]["Q"] <= 2]
    if utvalg == "q12_inc30":
        navn = [n for n in navn if katalog[n]["inc"] > 30.0]
    if regime != "alle":
        navn = [n for n in navn if regimer.get(n) == regime]
    if halvdel_navn in ("a", "b"):
        navn = [n for n in navn if halvdel_av(n) == halvdel_navn]
    return navn


def selvtest() -> dict:
    """Injection-recovery on the real g_bar (Y = 0.5/0.7), synthetic y.

    Ten seeds: the pulls (fit - truth) / err must have mean near 0 AND spread
    near 1, so errors that are too large fail as well as errors that are too small.
    A second injection with sigma_int ~ 0 checks that sigma_y is not mis-scaled
    (sigma_int would absorb it)."""
    kurver = les_kurver()
    navn = sorted(kurver)
    gbar, _, sy, _, _ = punkter(kurver, navn, 0.5, 0.7)
    sann = {"k": 0.30, "g_dagger": 4.0e-10, "sigma_int_ln": 0.20}
    mu = sann["k"] * np.log1p(sann["g_dagger"] / gbar)
    trekk = {"k": [], "g_dagger": []}
    konv = True
    for frø in range(20261211, 20261221):
        rng = np.random.default_rng(frø)
        y = mu + rng.normal(0.0, np.sqrt(sy ** 2 + sann["sigma_int_ln"] ** 2))
        fit = tilpass(gbar, y, sy)
        konv &= fit["konvergert"]
        for p in trekk:
            trekk[p].append((fit[p] - sann[p]) / fit[p + "_err"])
    spredning = {p: {"snitt": float(np.mean(v)), "std": float(np.std(v, ddof=1))}
                 for p, v in trekk.items()}
    ok = konv and all(abs(d["snitt"]) < 1.5 and 0.5 < d["std"] < 2.0
                      for d in spredning.values())
    # sigma_int ~ 0: a mis-scaled sigma_y would be absorbed into sigma_int
    rng = np.random.default_rng(7)
    y0 = mu + rng.normal(0.0, sy)
    fit0 = tilpass(gbar, y0, sy)
    ok = ok and fit0["sigma_int_ln"] < 0.05
    return {"selvtest": True, "sann": sann, "trekk": spredning, "fit": fit,
            "sigma_int_uten_spredning": fit0["sigma_int_ln"], "ok": bool(ok)}


def endelig(v):
    """NaN/inf -> None, so the row is strict JSON."""
    if isinstance(v, float) and not math.isfinite(v):
        return None
    if isinstance(v, dict):
        return {k: endelig(x) for k, x in v.items()}
    if isinstance(v, list):
        return [endelig(x) for x in v]
    return v


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--utvalg", choices=UTVALG, default="alle")
    ap.add_argument("--ydisk", type=float, default=0.5)
    ap.add_argument("--ybul", type=float, default=0.7)
    ap.add_argument("--regime", choices=REGIMER, default="alle")
    ap.add_argument("--regimekilde", choices=REGIMEKILDER, default="baryon")
    ap.add_argument("--halvdel", choices=HALVDELER, default="alle")
    ap.add_argument("--bootstrap", type=int, default=0)
    ap.add_argument("--selvtest", action="store_true")
    a = ap.parse_args(argv)
    t0 = time.time()

    if a.selvtest:
        row = selvtest()
        row["seconds"] = round(time.time() - t0, 1)
        print("RESULTAT_JSON " + json.dumps(endelig(row), allow_nan=False), flush=True)
        if not row["ok"]:
            raise SystemExit(1)
        return row

    if not (0.1 <= a.ydisk <= 1.5 and 0.1 <= a.ybul <= 1.5):
        raise SystemExit("ydisk og ybul må ligge i [0.1, 1.5]")
    if not (a.bootstrap == 0 or 2 <= a.bootstrap <= 1000):
        raise SystemExit("bootstrap må være 0 eller ligge i [2, 1000]")

    kurver, katalog = les_kurver(), les_katalog()
    regimer = les_baryonregimer(kurver) if a.regimekilde == "baryon" else les_regimer()
    mangler = sorted(set(kurver) - set(katalog))
    if mangler:
        raise SystemExit(f"galakser uten katalograd: {mangler[:5]}")

    holdout = a.halvdel.startswith("holdout_")
    tren_h = {"holdout_ab": "a", "holdout_ba": "b"}.get(a.halvdel, a.halvdel)
    navn = velg(kurver, katalog, regimer, a.utvalg, a.regime, tren_h)
    if len(navn) < 5:
        raise SystemExit(f"for få galakser i utvalget ({len(navn)})")
    gbar, y, sy, gi, droppet = punkter(kurver, navn, a.ydisk, a.ybul)
    fit = tilpass(gbar, y, sy)

    row = {
        "job": "sparc_rar",
        "script_sha256": sha256(os.path.abspath(__file__)),
        "data_sha256": {"kurver": sha256(RC_PATH), "katalog": sha256(CAT_PATH),
                        "killtest": sha256(KT_PATH),
                        "regime_baryon": sha256(BARYON_PREREG)},
        "utvalg": a.utvalg, "ydisk": a.ydisk, "ybul": a.ybul, "regime": a.regime,
        "regimekilde": a.regimekilde, "halvdel": a.halvdel, "bootstrap": a.bootstrap,
        "regimefordeling": {r: sum(v == r for v in regimer.values()) for r in REGIMER[1:]},
        "sigma_y": "2 errV / Vobs", "gbar": "Vgas|Vgas| + Ydisk Vdisk^2 + Ybul Vbul^2",
        "n_gal": len(navn), "n_pts": int(len(y)), "n_droppet": droppet,
        **fit,
        "nll_per_pkt": fit["nll"] / len(y),
        "publisert": PUBLISERT,
    }

    if holdout:
        test_h = "b" if tren_h == "a" else "a"
        tnavn = velg(kurver, katalog, regimer, a.utvalg, a.regime, test_h)
        tg, ty, tsy, _, tdropp = punkter(kurver, tnavn, a.ydisk, a.ybul)
        if not len(ty):
            raise SystemExit("ingen punkter i testhalvdelen")
        theta = [fit["k"], math.log(fit["g_dagger"]), math.log(fit["sigma_int_ln"])]
        row["holdout"] = {"halvdel": test_h, "n_gal": len(tnavn), "n_pts": int(len(ty)),
                          "n_droppet": tdropp,
                          "nll_per_pkt": nll(theta, tg, ty, tsy) / len(ty)}

    if a.bootstrap:
        rng = np.random.default_rng(20261211)
        ks = []
        idx_per_gal = [np.flatnonzero(gi == i) for i in range(len(navn))]
        for _ in range(a.bootstrap):
            trekk = rng.integers(0, len(navn), len(navn))
            ix = np.concatenate([idx_per_gal[i] for i in trekk])
            start = [fit["k"], math.log(fit["g_dagger"]), math.log(fit["sigma_int_ln"])]
            ks.append(tilpass(gbar[ix], y[ix], sy[ix], start=start)["k"])
        ks = np.array(ks)
        row["bootstrap_k"] = {"median": float(np.median(ks)), "std": float(ks.std(ddof=1)),
                              "p16": float(np.percentile(ks, 16)),
                              "p84": float(np.percentile(ks, 84))}

    row["seconds"] = round(time.time() - t0, 1)
    print("RESULTAT_JSON " + json.dumps(endelig(row), allow_nan=False), flush=True)
    return row


if __name__ == "__main__":
    main()
