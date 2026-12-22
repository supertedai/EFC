#!/usr/bin/env python3
"""Monte Carlo av hele domsregelen i PREREG_fase12 §3.3, paa syntetiske kurver. Ingen data.

Sann kurve f = c + C h^p (C = 1), c = crel * f(61). Maalt f_i = f_true_i (1 + eps z_i),
z ~ N(0, 1) uavhengig. Regelen kjoeres slik §3.3 staar:

  1. vekter 1/(eps f_i)^2 med den maalte f_i, faste;
  2. tilpasningen er det globale minimum av chi2 over p i (0, 6]: profil i p
     (for fast p er c og C lineaere), deretter gyllent snitt rundt beste gitterpunkt;
     minimum paa gitterets ytterpunkt = p paa en grense = trinn 2 feilet;
  3. chi2 over 1 %-grensen (9.21 for 5 pkt) -> DROPP-21 paa N = 31-61 (grense 6.63);
     feiler den ogsaa -> MODELLBRUDD;
  4. dom fra den tilpasningen som besto trinn 2, med f(61) som skala:
     KONSTANT hvis c - 2s > 0, ellers NULL-FORENLIG hvis c + 2s < 0.25 f(61), ellers UAVKLART.
  s = sigma_c fra den lineariserte kovariansen inv(J^T W J), J = [1, h^p, C h^p ln h];
  kondisjonstall for J^T W J over 1e12 = singulaer = trinn 2 feilet. Alt regnes
  paa f / maalt f(fineste), saa regelen er uavhengig av enheten til f.

Funksjonene tilpass_full() og regel_full() (kortformer tilpass() og regel()) er den
normative implementasjonen av §3.3, ogsaa RESERVE og aarsakskodene: analyseskriptet
skal importere og bruke regel_full uendret (filen hashes ved laasing).

Bruk: python3 styrke_mc.py [--n 20000] [--seed 20261210]
Utdata: tabellene i §3.5 (stdout) og styrke_mc.json ved siden av skriptet.
"""
import argparse
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.stats import chi2 as chi2dist

NS = np.array([21, 31, 41, 51, 61])
H = 20.0 / (NS - 1)
P_GRID = np.linspace(0.005, 6.0, 241)
GRENSE5 = float(chi2dist.ppf(0.99, 2))  # 9.21
GRENSE4 = float(chi2dist.ppf(0.99, 1))  # 6.63
DOMMER = ("KONSTANT", "NULL-FORENLIG", "UAVKLART", "MODELLBRUDD")


def _lin(fo, w, hp):
    """Vektet minste kvadrater for f = c + C hp ved fast p. fo, w: (n, k); hp: (k,) eller (n, k)."""
    hp = np.broadcast_to(hp, fo.shape)
    s0, s1, s2 = w.sum(1), (w * hp).sum(1), (w * hp * hp).sum(1)
    t0, t1 = (w * fo).sum(1), (w * fo * hp).sum(1)
    det = s0 * s2 - s1 * s1
    c = (s2 * t0 - s1 * t1) / det
    C = (s0 * t1 - s1 * t0) / det
    r = fo - c[:, None] - C[:, None] * hp
    return c, C, (w * r * r).sum(1)


def tilpass(fo, eps, h):
    """Globalt chi2-minimum over p i (0, 6]. Returnerer c, sigma_c, p, chi2, feil
    (feil = p paa grense eller singulaer; se tilpass_full for aarsaken)."""
    c, sc, p, x2, grense, singul = tilpass_full(fo, eps, h)
    return c, sc, p, x2, grense | singul


def tilpass_full(fo, eps, h):
    """Globalt chi2-minimum over p i (0, 6]. Returnerer c, sigma_c, p, chi2, p-grense, singulaer.

    Enhetsuavhengig: f deles paa den maalte f(fineste) foer tilpasningen, og c og
    sigma_c skaleres tilbake. Dom, chi2, p og singulaerflagg endres ikke naar alle
    f ganges med en konstant.
    """
    skala = fo[:, -1:].copy()
    fo = fo / skala
    w = 1.0 / (eps * fo) ** 2
    lnh = np.log(h)
    hp = h[None, :] ** P_GRID[:, None]  # (G, k)
    wf = w * fo
    s0, t0 = w.sum(1)[:, None], wf.sum(1)[:, None]
    s1, s2, t1 = w @ hp.T, w @ (hp * hp).T, wf @ hp.T  # (n, G)
    det = s0 * s2 - s1 * s1
    c = (s2 * t0 - s1 * t1) / det
    C = (s0 * t1 - s1 * t0) / det
    x2 = (wf * fo).sum(1)[:, None] - c * t0 - C * t1
    k = np.argmin(x2, 1)
    grense = (k == 0) | (k == P_GRID.size - 1)
    a = P_GRID[np.clip(k - 1, 0, None)]
    b = P_GRID[np.clip(k + 1, None, P_GRID.size - 1)]
    g = (np.sqrt(5) - 1) / 2
    for _ in range(30):
        x1, x3 = b - g * (b - a), a + g * (b - a)
        f1 = _lin(fo, w, h[None, :] ** x1[:, None])[2]
        f3 = _lin(fo, w, h[None, :] ** x3[:, None])[2]
        lo = f1 < f3
        b = np.where(lo, x3, b)
        a = np.where(lo, a, x1)
    p = 0.5 * (a + b)
    hp = h[None, :] ** p[:, None]
    c, C, x2min = _lin(fo, w, hp)
    J = np.stack([np.ones_like(hp), hp, C[:, None] * hp * lnh[None, :]], 2)
    A = np.einsum("nki,nk,nkj->nij", J, w, J)
    # Singulaer kovarians (kondisjonstall > 1e12 eller ikke-endelig) = trinn 2 feilet.
    with np.errstate(all="ignore"):
        kond = np.linalg.cond(A)
        singul = ~np.isfinite(kond) | (kond > 1e12)
        cov = np.linalg.inv(np.where(singul[:, None, None], np.eye(3), A))
        sc = np.sqrt(cov[:, 0, 0])
    singul |= ~np.isfinite(sc) | ~np.isfinite(c)
    sc = np.where(singul, np.nan, sc)  # ingen meningsloes sigma_c fra en erstattet matrise
    singul &= ~grense  # p paa grense rapporteres som det, selv om kovariansen ogsaa er daarlig
    return c * skala[:, 0], sc * skala[:, 0], p, x2min, grense, singul


# Aarsakskoder for en tilpasning; rapporteres med hvert MODELLBRUDD (§3.3)
AARSAKER = ("ok", "chi2", "p-grense", "singulaer")


def _vurder(fo, eps, h, chi2grense):
    c, sc, p, x2, gr, si = tilpass_full(fo, eps, h)
    kode = np.where(gr, 2, np.where(si, 3, np.where(x2 <= chi2grense, 0, 1)))
    return c, sc, p, x2, kode


def dom(c, sc, ff):
    return np.where(c - 2 * sc > 0, 0, np.where(c + 2 * sc < 0.25 * ff, 1, 2))


def regel_full(fo, eps):
    """Hele §3.3. fo har fem kolonner (N = 21-61) eller fire (RESERVE, N = 21-51).

    Returnerer en dict med arrays: dom (indeks i DOMMER), tilpasning brukt
    ("fem", "dropp21", "reserve" eller "ingen"), aarsakskode for hver tilpasning
    (indeks i AARSAKER, -1 = ikke regnet), og c, sigma_c, p, chi2 og f(fineste)
    fra den tilpasningen som gir dommen (nan ved MODELLBRUDD), samt
    c_max = c + 2 sigma_c uklippet og flagget negativ_grense (c_max < 0, §3.4).
    """
    n, k = fo.shape
    ff = fo[:, -1]  # maalt f(fineste): f(61), ogsaa etter DROPP-21; f(51) i RESERVE
    nan = np.full(n, np.nan)
    if k == 4:
        c, s, p, x, a = _vurder(fo, eps, H[:4], GRENSE4)
        ok = a == 0
        brukt = np.where(ok, "reserve", "ingen")
        aarsak = {"reserve": a}
        cu, su, pu, xu = (np.where(ok, v, nan) for v in (c, s, p, x))
    elif k == 5:
        c5, s5, p5, x5, a5 = _vurder(fo, eps, H, GRENSE5)
        c4, s4, p4, x4, a4 = _vurder(fo[:, 1:], eps, H[1:], GRENSE4)
        ok5, ok4 = a5 == 0, a4 == 0
        a4 = np.where(ok5, -1, a4)  # DROPP-21 regnes bare naar femtpunkt feiler
        brukt = np.where(ok5, "fem", np.where(ok4, "dropp21", "ingen"))
        aarsak = {"fem": a5, "dropp21": a4}

        def velg(v5, v4):
            return np.where(ok5, v5, np.where(ok4, v4, nan))
        cu, su, pu, xu = velg(c5, c4), velg(s5, s4), velg(p5, p4), velg(x5, x4)
        ok = ok5 | ok4
    else:
        raise ValueError("forventer 5 punkter (N = 21-61) eller 4 (RESERVE)")
    d = np.where(ok, dom(np.nan_to_num(cu), np.nan_to_num(su), ff), 3)
    cmax = cu + 2 * su
    return {"dom": d, "brukt": brukt, "aarsak": aarsak, "c": cu, "sigma_c": su, "p": pu,
            "chi2": xu, "f_fineste": ff, "c_max": cmax,
            "negativ_grense": ok & (cmax < 0)}


def regel(fo, eps):
    """Kort form av regel_full paa fem punkter: domskode per drag og om DROPP-21 ble brukt."""
    r = regel_full(fo, eps)
    return r["dom"], r["brukt"] == "dropp21"


def kjoer(p, crel, eps, n, rng, reserve=False):
    """reserve=False: fem punkter, crel mot f(61). reserve=True: N = 21-51, crel mot f(51)."""
    h = H[:4] if reserve else H
    ff = h[-1] ** p / (1 - crel)
    ft = crel * ff + h ** p
    fo = ft[None, :] * (1 + eps * rng.standard_normal((n, h.size)))
    r = regel_full(fo, eps)
    return (np.bincount(r["dom"], minlength=4) / n, (r["brukt"] == "dropp21").mean(),
            r["negativ_grense"].mean())


def _kurve(arg):
    p, e, CR, n, frø, reserve = arg
    rng = np.random.default_rng(frø)
    return [[float(cr)] + [float(x) for x in fr] + [float(b21), float(neg)]
            for cr in CR for fr, b21, neg in [kjoer(p, cr, e, n, rng, reserve)]]


def demo_dropp21(faktor=1.9):
    """Gjennomgangens type eksempel: c = 0, p = 1, eps = 3e-3, N = 21-punktet for hoeyt, ingen stoey."""
    eps = 3e-3
    fo = (H ** 1.0)[None, :].copy()
    fo[0, 0] *= faktor
    ff = fo[0, -1]
    ut = {"faktor_N21": faktor}
    for navn, sl, gr in (("fem_punkter", slice(None), GRENSE5), ("dropp21", slice(1, None), GRENSE4)):
        c, s, p, x, g = tilpass(fo[:, sl], eps, H[sl])
        ut[navn] = {"c/f61": float(c[0] / ff), "2s/f61": float(2 * s[0] / ff), "p": float(p[0]),
                    "chi2": float(x[0]), "grense": gr, "p_paa_grense": bool(g[0]),
                    "dom_hvis_denne_brukes": DOMMER[int(dom(c, s, ff)[0])]}
    ut["regelens_dom"] = DOMMER[int(regel(fo, eps)[0][0])]
    return ut


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=20261210)
    a = ap.parse_args()
    PS, EPS = (0.5, 0.7, 1.0, 1.5, 2.0), (1e-3, 3e-3, 1e-2)
    CR = np.round(np.arange(0.0, 0.96, 0.01), 2)
    ut = {"n": a.n, "seed": a.seed, "grenser": [GRENSE5, GRENSE4],
          "kolonner": ["c/f61", "KONSTANT", "NULL-FORENLIG", "UAVKLART", "MODELLBRUDD", "DROPP-21 brukt",
                      "negativ grense (c_max < 0)"],
          "kurver": {}}
    jobber = [(p, e) for p in PS for e in EPS]
    frø = np.random.SeedSequence(a.seed).spawn(len(jobber))
    frø_r = np.random.SeedSequence(a.seed + 1).spawn(len(jobber))
    ut["reserve"] = {}
    with ProcessPoolExecutor() as ex:
        res = ex.map(_kurve, [(p, e, CR, a.n, f, False) for (p, e), f in zip(jobber, frø)])
        res_r = ex.map(_kurve, [(p, e, CR, a.n, f, True) for (p, e), f in zip(jobber, frø_r)])
        for (p, e), rad in zip(jobber, res):
            ut["kurver"]["%g|%g" % (p, e)] = rad
        for (p, e), rad in zip(jobber, res_r):
            ut["reserve"]["%g|%g" % (p, e)] = rad
    ut["demo_dropp21"] = demo_dropp21()

    def intervall(rad, mal):
        over = [r[0] for r in rad if r[1] >= mal]
        mx = max(rad, key=lambda r: r[1])
        if not over:
            return "uoppn. (maks %d %% ved %.2f)" % (round(100 * mx[1]), mx[0])
        lo, hi = min(over), max(over)
        return "%.2f–%s" % (lo, "%.2f" % hi if hi < CR[-1] else "")

    for navn in ("kurver", "reserve"):
        print("==", navn)
        print("c = 0: andel falsk KONSTANT / NULL-FORENLIG / DROPP-21 brukt / negativ grense, per eps")
        for p in PS:
            print(p, ["%.3f/%.3f/%.3f/%.3f" % (r[1], r[2], r[5], r[6]) for r in
                      (ut[navn]["%g|%g" % (p, e)][0] for e in EPS)])
        for mal in (0.5, 0.8):
            print("P(KONSTANT) >= %d %%: c/f(fineste) der det holder, per eps" % (100 * mal))
            for p in PS:
                print(p, [intervall(ut[navn]["%g|%g" % (p, e)], mal) for e in EPS])
    print("DROPP-21-demo:", json.dumps(ut["demo_dropp21"], indent=1, ensure_ascii=False))
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "styrke_mc.json"), "w") as fh:
        json.dump(ut, fh, indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
