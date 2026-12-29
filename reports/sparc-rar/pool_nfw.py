#!/usr/bin/env python3
"""EFC screening form against NFW with baryons, per galaxy, one row per job.

    python3 reports/sparc-rar/pool_nfw.py --utvalg alle --regime alle \
        --regimekilde baryon --halvdel holdout_ab --frihet ups --ydisk 0.5 --ybul 0.7

K1 in the ADR-142 research loop (Hetzner cards t_927a118c, t_c397f716). The
comparison Morten asked for on 2026-12-11: NFW as its own comparison, with
baryons, with comparable degrees of freedom, and with AIC on the fitted
galaxies kept apart from hits on held-out galaxies. It measures, and it does
not judge beyond ``konklusjon``: the held-out verdict under the rule
pre-registered in FORHAANDSREGISTRERING, next to the raw numbers it came
from. The result is one ``RESULTAT_JSON {...}`` line.

Steps:
  1. k and g_dagger are fitted with pool_rar.tilpass on the training galaxies
     (the same unbinned RAR fit as the job ``sparc_rar``, Y fixed at ydisk/ybul).
  2. Every galaxy in the selection gets two curve fits to its V_obs:
       EFC: V = V_bar sqrt(mu), mu = (1 + g_dagger/g_bar)^k, k and g_dagger frozen
       NFW: V^2 = V_bar^2 + V_NFW(V200, c)^2, Kill-Test v6's parametrisation,
            bounds and optimiser settings
     V_bar is formed with the SAME baryon model for both.
  3. Per galaxy AIC = chi2 + 2 n_free, dAIC = AIC_NFW - AIC_EFC (positive:
     EFC preferred), and Kill-Test v6's verdict bands.

K1 method, confirmed by Morten on 2026-12-11 (cards t_c397f716, t_25bd6175):
  * Comparable degrees of freedom means the same baryon freedom for EFC and
    NFW, not necessarily the same total number of free parameters. NFW keeps
    its two halo parameters, and AIC charges them.
  * K1 runs both variants, ``frihet fast`` and ``frihet ups``.
  * The holdout tests global transferability: k and g_dagger are frozen
    from the training half, while the per-galaxy parameters (Y in ``ups``,
    and NFW's halo) are still fitted to each held-out galaxy's curve. It is
    not a fully blind prediction.
  * AIC is an approximation here, because k and g_dagger are fitted with a
    different likelihood (see Accounting below).

``frihet`` sets the per-galaxy freedom, and it is the same baryon freedom for
both models:
  ups   both models fit Y_disk (and Y_bul if the galaxy has a bulge) per
        galaxy, inside the same bounds [0.1, 1.5]. NFW adds V200 and c.
        n_free: EFC = n_Y, NFW = n_Y + 2.
  fast  Y fixed at ydisk/ybul for both. n_free: EFC = 0, NFW = 2.
EFC's two shared parameters (k, g_dagger) are not per galaxy. They are charged
once, 2 x 2 = 4, on the set they were fitted on (``i_utvalget``), and not on
held-out galaxies, where they are frozen (``holdt_ute``). Both sets are
reported apart and never summed.

With ``halvdel alle`` there is no held-out set: k is fitted on, and scored on,
the whole selection. With ``holdout_ab`` k is fitted on half a, ``i_utvalget``
scores half a and ``holdt_ute`` scores half b (``holdout_ba`` the reverse).
NFW has no shared parameter, so it is fitted per galaxy in both sets.

Points: V_obs > 0, errV > 0, R > 0, finite, and V_bar^2 > 0 at the reference
Y (ydisk, ybul), the same points the RAR fit keeps (it drops g_bar <= 0).
Both models are scored on exactly these points. If a free Y in ``ups`` takes
V_bar^2 to <= 0 at a kept point, the EFC curve is 0 there and the NFW curve
sqrt(max(V_bar^2 + V_NFW^2, 0)). Galaxies with fewer than 5 kept points are
not scored and are listed in ``hoppet_over``; their points still enter the k
fit, which is the sparc_rar fit unchanged.

Accounting: the per-galaxy dAIC, the verdicts, the win shares and the median
carry only the per-galaxy parameters. The charge for k and g_dagger (2 x 2)
is applied once, to ``sum_delta_aic`` of the set they were fitted on. It is an
approximation: k and g_dagger are fitted by the RAR likelihood in ln g with Y
fixed, not by the curve chi2.

Limits: ``regime LATENT`` with the baryon map has 6 galaxies, too few for a
half split, and stops with a message. With ``--regimekilde killtest`` and a
regime other than ``alle`` the held-out galaxies are chosen by Kill-Test
regimes, which come from fitting their own V_obs (see pool_rar.py).

``--selvtest`` replaces V_obs with synthetic curves built on the real baryons
(one set drawn from the EFC form, one from NFW plus baryons) and checks that
the median held-out dAIC points to the model that made the data. It reads no real V_obs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import time
from fractions import Fraction

import numpy as np
from scipy.optimize import differential_evolution

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pool_rar as R  # noqa: E402
import pool_killtest as K  # noqa: E402

FRIHET = ("ups", "fast")
HALVDELER = ("alle", "holdout_ab", "holdout_ba")
UPS_GRENSER = (0.1, 1.5)
MIN_PUNKTER = 5
GLOBALE_EFC = 2  # k and g_dagger
DOMMER = ("EFC_decisive", "EFC", "tied", "LCDM", "LCDM_decisive")

# ── PRE-REGISTRATION OF THE HELD-OUT VERDICT ─────────────────────────────────
#
# Registered 2026-12-21, before any pool run of this job (Hetzner card
# t_0984f63c). It fixes, in git, the rule that turns the held-out numbers into
# ``konklusjon.dom_holdt_ute``, which the evidence boundary reads.
#
# Who chose what. Morten's own words on 2026-12-21 are the rule «det som er
# mest logisk og modelluavhengig inkl. implisitt bias som ikke er lett å
# fange» and «Ja, begge deler» to two points: the verdict only in the
# deviation regime, and checking whether efc.rotation_engine only runs the
# LCDM limit. Everything else below was chosen by the main session under
# that rule, not by Morten in person, and he can reverse it before this
# lands: dchi2 instead of AIC; frihet ups only; holdout_ab only (the
# manifest's standard half, fixed by the name-hash split before any result);
# the galaxy band +-2.0 (Kill-Test v6's tied band, reused); the share margin
# 0.10; the median threshold +-2.0; n >= 30; and N = 5 regime points
# (= MIN_PUNKTER).
#
# * Only the deviation regime counts (Morten, 2026-12-21, «Ja, begge deler»):
#   the points where EFC says it deviates from GR, g_bar < g_dagger. Above it
#   mu -> 1, EFC reduces to GR as grad S -> 0 (KC2 makes that a kill
#   criterion), and «fitted just as well without the field» is expected by
#   construction there, so it carries no force. The cut uses g_bar from the
#   baryons at the reference Y and the frozen g_dagger, never V_obs or either
#   model's fit. Both models are still fitted to the whole curve (the method
#   of 2026-12-11 unchanged); only the comparison is restricted. A galaxy
#   counts when it has at least ``min_punkter_i_avvik`` points in the regime.
#   dchi2 over the whole curve is reported raw.
# * The verdict is on the fit, dchi2 = chi2_NFW - chi2_EFC per held-out galaxy
#   in the deviation regime (positive: EFC fits better). NOT on AIC: on held-out galaxies EFC has k and
#   g_dagger frozen and is charged 0, NFW fits V200 and c and is charged 2, so
#   dAIC = dchi2 + 4. Equal fits would then give every galaxy to EFC and the
#   falsifier «fitted just as well without the field» would read as support.
#   With dchi2 equal fits are ``uavgjort``. The cost is the mirror image and is
#   stated here, not hidden: dchi2 does not charge NFW for its two extra halo
#   parameters, so the more flexible model is favoured, against EFC. AIC and
#   dAIC are still reported as raw numbers, next to the verdict.
# * Skews that are known and NOT removed, stated so a reader can weigh them:
#   - against EFC: dchi2 does not charge NFW for V200 and c (above); both
#     models are fitted to the whole curve and compared only in the regime,
#     and EFC, with k and g_dagger frozen, has no per-galaxy freedom there to
#     follow the regime points, while NFW's halo does.
#   - for EFC: the comparison is against cuspy NFW only (Kill-Test v6 bounds,
#     no c-M relation); beating NFW does not rule out other halo profiles.
#   - against the node's own wording: the falsifier says «equally well
#     WITHOUT the field» falsifies, but an equal fit here ends as
#     ``uavgjort`` and gives no ``nfw`` (contradicts) edge; ``nfw`` needs NFW
#     clearly better. Symmetric in the code, and a weaker test of the
#     falsifier than its words.
#   - unsigned: the regime is cut at the REFERENCE Y (ydisk, ybul), while
#     the ups fits use a free Y per galaxy, so a point's g_bar in a fit can
#     differ from the g_bar that put it in or out of the regime. Accepted,
#     because the cut must never come from a fit.
#   - neutral: the +-2 band is absolute, it does not scale with the number of
#     regime points; and numpy/scipy versions are reported, not pinned
#     (differential_evolution can differ between versions).
# * Only ``frihet ups`` gives a verdict: it gives both models the same baryon
#   freedom (Y_disk, Y_bul per galaxy). ``fast`` and ``holdout_ba`` are raw
#   numbers only, so one registration has one chance per node.
# * Symmetric: a galaxy is an EFC fit when dchi2 > band, an NFW fit when
#   dchi2 < -band, else tied. ``efc`` needs the EFC count to exceed the NFW
#   count by the margin times n AND the median dchi2 > threshold; ``nfw`` is
#   the mirror; ``uavgjort`` is the default. Counts are compared exactly.
# * The held-out set is the deterministic split by sha256(galaxy name) parity
#   in pool_rar.halvdel_av, which existed before this registration and was not
#   chosen from any result. Its member list is locked below by hash; a run on
#   another list reports ``ikke_maalt``.
# * K1 is not blind (the Kill-Test analyses saw the same curves). This
#   registers the verdict rule, not a blind study.
# * No adjustment after a run has landed. Changing a threshold, the held-out
#   list or the coupling is a NEW registration with a new date, and runs made
#   under the old one do not count under the new one. Every row carries
#   ``registrering`` and ``registrering_sha256`` (the content), and the
#   evidence coupling pins that hash together with ``script_sha256`` and the
#   data hashes, so the method cannot drift under an unchanged date either.
#   test_nfw.py pins the literal values.
FORHAANDSREGISTRERING = {
    "dato": "2026-12-21",
    "kort": "t_0984f63c",
    "maal": "delta_chi2",      # chi2_NFW - chi2_EFC per held-out galaxy
    "regime": "g_bar < g_dagger",  # reference Y, frozen g_dagger
    "min_punkter_i_avvik": 5,  # = MIN_PUNKTER, the floor for scoring a curve
    "galakse_baand": 2.0,      # |dchi2| <= 2 is a tied galaxy
    "andel_margin": 0.10,      # (efc_fits - nfw_fits) / n, and its mirror
    "median_terskel": 2.0,     # median dchi2 beyond +-2
    "min_holdt_ute": 30,       # held-out galaxies with enough regime points
    "konfig": {"utvalg": "alle", "regime": "alle", "regimekilde": "baryon",
               "frihet": "ups", "ydisk": 0.5, "ybul": 0.7},
    # sha256 of "\n".join(sorted(held-out names)) from pool_rar.velg, before
    # any fit. Only holdout_ab (half b held out, 84 galaxies) gives a verdict.
    "holdt_ute_sha256": {
        "holdout_ab": "defbedd3a58ee7bb22d26d2917edd4d229a51e824ceb3aa19e38049bd7516215",
    },
}
UTFALL = ("efc", "nfw", "uavgjort", "ikke_maalt")


def registrering_sha256() -> str:
    """The content of the registration, so a changed threshold, list or date
    is a different registration even if someone forgets to move the date.
    The evidence coupling pins this hash, the script hash and the data hashes."""
    return hashlib.sha256(json.dumps(FORHAANDSREGISTRERING, sort_keys=True,
                                     ensure_ascii=True).encode()).hexdigest()


def navneliste_sha256(navn) -> str:
    return hashlib.sha256("\n".join(sorted(navn)).encode()).hexdigest()


def konklusjon(row: dict, test_navn) -> dict:
    """The held-out verdict under the registration above, with its raw numbers.

    ``dom_holdt_ute`` is ``ikke_maalt`` unless every validity flag holds, so an
    invalid run is never a verdict either way."""
    reg = FORHAANDSREGISTRERING
    h = row.get("holdt_ute") or {}
    per = h.get("per_galakse") or {}
    i_avvik = [r for r in per.values()
               if int(r.get("n_pkt_avvik") or 0) >= reg["min_punkter_i_avvik"]]
    dchi2 = [float(r["chi2_nfw_avvik"]) - float(r["chi2_efc_avvik"]) for r in i_avvik]
    hel = [float(r["chi2_nfw"]) - float(r["chi2_efc"]) for r in per.values()]
    n = len(dchi2)
    baand = reg["galakse_baand"]
    e = sum(1 for d in dchi2 if d > baand)
    f = sum(1 for d in dchi2 if d < -baand)
    md = float(np.median(dchi2)) if n else None
    flagg = {
        "forhaandsregistrert": (row.get("halvdel") in reg["holdt_ute_sha256"]
                                and all(row.get(k) == v for k, v in reg["konfig"].items())),
        "utvalg_laast": (test_navn is not None
                         and navneliste_sha256(test_navn)
                         == reg["holdt_ute_sha256"].get(row.get("halvdel"))),
        "k_konvergert": bool((row.get("rar") or {}).get("konvergert")),
        "holdt_ute_n_minst_30": n >= reg["min_holdt_ute"],
    }
    # The margin as an exact fraction of the count, mirrored for nfw.
    margin = Fraction(str(reg["andel_margin"])) * n
    if not all(flagg.values()) or md is None:
        dom = "ikke_maalt"
    elif e - f >= margin and md > reg["median_terskel"]:
        dom = "efc"
    elif f - e >= margin and md < -reg["median_terskel"]:
        dom = "nfw"
    else:
        dom = "uavgjort"
    doms = h.get("dommer") or {}
    return {
        "registrering": reg["dato"],
        "registrering_sha256": registrering_sha256(),
        **flagg,
        "dom_holdt_ute": dom,
        "raa": {"n_holdt_ute": n, "n_scoret": len(per),
                "n_for_faa_i_avvik": len(per) - n,
                "efc_bedre": e, "nfw_bedre": f, "uavgjort": n - e - f,
                "andel_differanse": round((e - f) / n, 4) if n else None,
                "median_delta_chi2": round(md, 4) if md is not None else None,
                "sum_delta_chi2": round(sum(dchi2), 3),
                # the whole curve, reported and never used for the verdict
                "median_delta_chi2_hel": round(float(np.median(hel)), 4) if hel else None,
                "sum_delta_chi2_hel": round(sum(hel), 3),
                # AIC, reported and never used for the verdict (see above)
                "median_delta_aic": h.get("median_delta_aic"),
                "aic_dommer": {k: int(doms.get(k, 0)) for k in DOMMER},
                "holdt_ute_sha256": (navneliste_sha256(test_navn)
                                     if test_navn is not None else None)},
    }


def kurvepunkter(c: dict, ydisk: float = 0.5, ybul: float = 0.7) -> dict | None:
    ok = (c["Vobs"] > 0) & (c["errV"] > 0) & (c["R"] > 0)
    ok &= np.isfinite(c["Vobs"]) & np.isfinite(c["errV"]) & np.isfinite(c["R"])
    ok &= vbar2(c, ydisk, ybul) > 0
    if int(ok.sum()) < MIN_PUNKTER:
        return None
    return {k: c[k][ok] for k in ("R", "Vobs", "errV", "Vgas", "Vdisk", "Vbul")}


def vbar2(p: dict, yd: float, yb: float) -> np.ndarray:
    return p["Vgas"] * np.abs(p["Vgas"]) + yd * p["Vdisk"] ** 2 + yb * p["Vbul"] ** 2


def har_bulge(p: dict) -> bool:
    return bool(np.any(p["Vbul"] != 0))


def efc_v(p: dict, yd: float, yb: float, k: float, gd: float) -> np.ndarray:
    vb2 = vbar2(p, yd, yb)
    pos = vb2 > 0
    gbar = np.where(pos, vb2, 1.0) / p["R"] * R.KMS2_PER_KPC
    return np.where(pos, np.sqrt(np.where(pos, vb2, 0.0)) * (1.0 + gd / gbar) ** (k / 2.0), 0.0)


def nfw_v(kt, p: dict, yd: float, yb: float, v200: float, c: float) -> np.ndarray:
    return np.sqrt(np.maximum(vbar2(p, yd, yb) + kt.nfw_velocity(p["R"], v200, c) ** 2, 0.0))


def chi2(p: dict, v: np.ndarray) -> float:
    return float(np.sum(((p["Vobs"] - v) / p["errV"]) ** 2))


def chi2_paa(p: dict, v: np.ndarray, maske: np.ndarray) -> float:
    return float(np.sum((((p["Vobs"] - v) / p["errV"]) ** 2)[maske]))


def avviksregime(p: dict, gd: float, ydisk: float, ybul: float) -> np.ndarray:
    """Points where EFC says it deviates from GR: g_bar < g_dagger.

    g_bar is the baryonic acceleration at the reference Y (ydisk, ybul), the
    same Y the RAR fit and the point selection use, and g_dagger is the frozen
    value from the training half. Above g_dagger mu -> 1 and the two models
    coincide by construction (EFC reduces to GR as grad S -> 0)."""
    gbar = vbar2(p, ydisk, ybul) / p["R"] * R.KMS2_PER_KPC
    return gbar < gd


def de(f, grenser):
    """Kill-Test v6's optimiser settings, used for both models."""
    r = differential_evolution(f, grenser, seed=42, maxiter=500, tol=1e-8, polish=True,
                               init="sobol")
    return float(r.fun), [float(x) for x in r.x]


def tilpass_galakse(kt, p: dict, k: float, gd: float, frihet: str,
                    ydisk: float, ybul: float) -> dict:
    nfw_g = [kt.NFW_BOUNDS["V200"], kt.NFW_BOUNDS["c"]]
    if frihet == "fast":
        ce = chi2(p, efc_v(p, ydisk, ybul, k, gd))
        cn, xn = de(lambda x: chi2(p, nfw_v(kt, p, ydisk, ybul, *x)), nfw_g)
        n_ups = 0
        ups_e, ups_n = [ydisk, ybul], [ydisk, ybul]
    else:
        bulge = har_bulge(p)
        n_ups = 2 if bulge else 1
        ug = [UPS_GRENSER] * n_ups

        def yy(x):
            return (x[0], x[1]) if bulge else (x[0], ybul)

        ce, xe = de(lambda x: chi2(p, efc_v(p, *yy(x), k, gd)), ug)
        cn, xn = de(lambda x: chi2(p, nfw_v(kt, p, *yy(x[2:]), x[0], x[1])), nfw_g + ug)
        ups_e, ups_n = list(yy(xe)), list(yy(xn[2:]))
    fe, fn = n_ups, n_ups + 2
    d = (cn + 2 * fn) - (ce + 2 * fe)
    # The deviation regime (see FORHAANDSREGISTRERING): g_bar < g_dagger, with
    # g_bar from the baryons at the REFERENCE Y and g_dagger frozen. Neither
    # V_obs nor either fit decides which points are in it. Both fitted curves
    # are then scored on exactly those points.
    avvik = avviksregime(p, gd, ydisk, ybul)
    ve = efc_v(p, ups_e[0], ups_e[1], k, gd)
    vn = nfw_v(kt, p, ups_n[0], ups_n[1], xn[0], xn[1])
    return {"n_pkt": int(len(p["R"])), "frie_efc": fe, "frie_nfw": fn,
            "n_pkt_avvik": int(avvik.sum()),
            "chi2_efc_avvik": round(chi2_paa(p, ve, avvik), 4),
            "chi2_nfw_avvik": round(chi2_paa(p, vn, avvik), 4),
            "chi2_efc": round(ce, 4), "chi2_nfw": round(cn, 4),
            "delta_aic": round(d, 4), "dom": kt.assign_verdict(d),
            "ups_efc": [round(u, 4) for u in ups_e], "ups_nfw": [round(u, 4) for u in ups_n],
            "nfw_v200_c": [round(xn[0], 4), round(xn[1], 4)]}


def poeng(kt, kurver: dict, navn: list, k: float, gd: float, frihet: str,
          ydisk: float, ybul: float, globale: int) -> dict:
    """One set of galaxies. ``globale`` is the number of shared EFC parameters
    charged to this set: 2 where they were fitted, 0 where they are frozen."""
    rad, hoppet = {}, []
    for n in navn:
        p = kurvepunkter(kurver[n], ydisk, ybul)
        if p is None:
            hoppet.append(n)
            continue
        rad[n] = tilpass_galakse(kt, p, k, gd, frihet, ydisk, ybul)
    d = np.array([r["delta_aic"] for r in rad.values()])
    doms = {v: sum(r["dom"] == v for r in rad.values()) for v in DOMMER}
    m = max(len(rad), 1)
    sum_d = float(d.sum()) if len(d) else 0.0
    return {
        "n_galakser": len(rad), "hoppet_over": hoppet,
        "globale_efc_parametre_belastet": globale,
        "dommer": doms,
        "efc_seier_andel": round((doms["EFC_decisive"] + doms["EFC"]) / m, 4),
        "nfw_seier_andel": round((doms["LCDM_decisive"] + doms["LCDM"]) / m, 4),
        "median_delta_aic": round(float(np.median(d)), 4) if len(d) else None,
        "sum_delta_aic": round(sum_d - 2 * globale, 3),
        "sum_chi2_efc": round(sum(r["chi2_efc"] for r in rad.values()), 3),
        "sum_chi2_nfw": round(sum(r["chi2_nfw"] for r in rad.values()), 3),
        "per_galakse": rad,
    }


def analyse(kurver, katalog, regimer, a, kt) -> dict:
    holdout = a.halvdel != "alle"
    tren_h = {"holdout_ab": "a", "holdout_ba": "b"}.get(a.halvdel, "alle")
    tren = R.velg(kurver, katalog, regimer, a.utvalg, a.regime, tren_h)
    if len(tren) < 5:
        raise SystemExit(f"for få galakser i utvalget ({len(tren)})")
    gbar, y, sy, _, droppet = R.punkter(kurver, tren, a.ydisk, a.ybul)
    fit = R.tilpass(gbar, y, sy)
    k, gd = fit["k"], fit["g_dagger"]
    i_utvalget = poeng(kt, kurver, tren, k, gd, a.frihet, a.ydisk, a.ybul, GLOBALE_EFC)
    if not i_utvalget["n_galakser"]:
        raise SystemExit("ingen galakser å score i utvalget")
    ut = {"rar": {"n_gal": len(tren), "n_pts": int(len(y)), "n_droppet": droppet,
                  "k": k, "g_dagger": gd, "sigma_int_ln": fit["sigma_int_ln"],
                  "konvergert": fit["konvergert"]},
          "i_utvalget": i_utvalget}
    if holdout:
        test_h = "b" if tren_h == "a" else "a"
        test = R.velg(kurver, katalog, regimer, a.utvalg, a.regime, test_h)
        if not test:
            raise SystemExit("ingen galakser i testhalvdelen")
        ut["holdt_ute"] = poeng(kt, kurver, test, k, gd, a.frihet, a.ydisk, a.ybul, 0)
        ut["holdt_ute"]["halvdel"] = test_h
        ut["_holdt_ute_navn"] = list(test)
    return ut


def syntetiske(kurver: dict, navn: list, modell: str, kt, rng,
               yd: float = 0.5, yb: float = 0.7) -> dict:
    """Synthetic V_obs on the real baryons (Y yd/yb), 5 % errors, 3 % scatter."""
    ut = {}
    for n in navn:
        c = {k: v.copy() for k, v in kurver[n].items()}
        p = {**c}
        if modell == "efc":
            v = efc_v(p, yd, yb, 0.4, 1.5e-10)
        else:
            v = nfw_v(kt, p, yd, yb, 120.0, 8.0)
        v = np.where(c["R"] > 0, v, 0.0)
        c["errV"] = np.maximum(0.05 * v, 1.0)
        c["Vobs"] = np.maximum(v * (1 + rng.normal(0, 0.03, len(v))), 0.0)
        ut[n] = c
    return ut


def selvtest(kt, n: int = 12, frihet: str = "ups") -> dict:
    kurver, katalog = R.les_kurver(), R.les_katalog()
    navn = [m for m in sorted(kurver) if kurvepunkter(kurver[m]) is not None][:n]
    rng = np.random.default_rng(20261211)
    a = argparse.Namespace(utvalg="alle", regime="alle", halvdel="holdout_ab",
                           frihet=frihet, ydisk=0.5, ybul=0.7)
    ut = {"selvtest": True, "n": len(navn), "frihet": frihet}
    ok = True
    for modell in ("efc", "nfw"):
        syn = syntetiske(kurver, navn, modell, kt, rng)
        regimer = {m: "alle" for m in syn}
        r = analyse(syn, katalog, regimer, a, kt)
        h = r["holdt_ute"]
        md = h["median_delta_aic"]
        ut[modell] = {"holdt_ute_efc_seier_andel": h["efc_seier_andel"],
                      "holdt_ute_nfw_seier_andel": h["nfw_seier_andel"],
                      "median_delta_aic": md, "k": r["rar"]["k"]}
        ok = ok and md is not None and (md > 0 if modell == "efc" else md < 0)
    ut["ok"] = bool(ok)
    return ut


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--utvalg", choices=R.UTVALG, default="alle")
    ap.add_argument("--regime", choices=R.REGIMER, default="alle")
    ap.add_argument("--regimekilde", choices=R.REGIMEKILDER, default="baryon")
    ap.add_argument("--halvdel", choices=HALVDELER, default="holdout_ab")
    ap.add_argument("--frihet", choices=FRIHET, default="ups")
    ap.add_argument("--ydisk", type=float, default=0.5)
    ap.add_argument("--ybul", type=float, default=0.7)
    ap.add_argument("--selvtest", action="store_true")
    a = ap.parse_args(argv)
    t0 = time.time()
    kt = K.last_kt()

    if a.selvtest:
        row = selvtest(kt)
        row["seconds"] = round(time.time() - t0, 1)
        print("RESULTAT_JSON " + json.dumps(R.endelig(row), allow_nan=False), flush=True)
        if not row["ok"]:
            raise SystemExit(1)
        return row

    if not (0.1 <= a.ydisk <= 1.5 and 0.1 <= a.ybul <= 1.5):
        raise SystemExit("ydisk og ybul må ligge i [0.1, 1.5]")
    kurver, katalog = R.les_kurver(), R.les_katalog()
    regimer = R.les_baryonregimer(kurver) if a.regimekilde == "baryon" else R.les_regimer()
    row = {
        "job": "sparc_nfw",
        "script_sha256": R.sha256(os.path.abspath(__file__)),
        "data_sha256": {"kurver": R.sha256(R.RC_PATH), "katalog": R.sha256(R.CAT_PATH),
                        "killtest": R.sha256(R.KT_PATH),
                        "regime_baryon": R.sha256(R.BARYON_PREREG),
                        "killtest_skript": R.sha256(K.KT_SCRIPT),
                        "pool_rar": R.sha256(R.__file__),
                        "pool_killtest": R.sha256(K.__file__)},
        "versjoner": {"numpy": np.__version__, "scipy": __import__("scipy").__version__},
        "utvalg": a.utvalg, "regime": a.regime, "regimekilde": a.regimekilde,
        "halvdel": a.halvdel, "frihet": a.frihet, "ydisk": a.ydisk, "ybul": a.ybul,
        "ups_grenser": list(UPS_GRENSER),
        "regimefordeling": {r: sum(v == r for v in regimer.values()) for r in R.REGIMER[1:]},
        **analyse(kurver, katalog, regimer, a, kt),
    }
    row["konklusjon"] = konklusjon(row, row.pop("_holdt_ute_navn", None))
    row["seconds"] = round(time.time() - t0, 1)
    print("RESULTAT_JSON " + json.dumps(R.endelig(row), allow_nan=False), flush=True)
    return row


if __name__ == "__main__":
    main()
