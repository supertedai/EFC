#!/usr/bin/env python3
"""Richardson-dommen for D1 i fase 1.3, sjekket paa syntetiske kurver (PREREG_fase13 §3.2).

To tripletter med fast forfiningsforhold r = 1.5 i h = 20/(N-1):
    T1: N = 21, 31, 46   (h = 1, 0.667, 0.444)
    T2: N = 25, 37, 55   (h = 0.833, 0.556, 0.370)
For en triplett (f1, f2, f3) fra grov til fin:
    d1 = f1 - f2, d2 = f2 - f3
    p_hat = ln(d1/d2) / ln r          (bare naar d1/d2 > 1, ellers ugyldig)
    c_hat = f3 - d2 / (r^p_hat - 1)
Dom per modus, fra u_k = c_hat_k / f3_k for k = T1, T2, etter vinglingsporten
    vingling(f) > W_max (stoerste relative avvik fra en ikke-stigende tilpasning
    over N = 21, 25, 31, 37, 41, 46, 51, 55, 61; FORSLAG W_max = 0.02) -> IKKE SKILT:
    ugyldig triplett (d1/d2 <= 1, eller p_hat > 6 eller < 0.3) -> IKKE SKILT
    (p-vinduet [0.3, 6] er FORSLAG.  En stigende kurve som konvergerer, har
    d1/d2 > 1 med begge negative og gir gyldig p_hat; det er med vilje: den
    ekstrapolerte c_hat er da konstanten kurven stiger mot.)
    |u_1 - u_2| > G_lo                               -> IKKE SKILT (vingling)
    begge u_k >= G_hi                                -> KONSTANT
    begge u_k i [-G_lo, G_lo]                        -> FALLENDE
    ellers                                           -> IKKE SKILT
med FORSLAG G_lo = 0.10, G_hi = 0.50.  Merk: d1/d2 <= 1 betyr at kurven ikke
avtar geometrisk.  En flat kurve (d1 = d2 = 0) og en stigende kurve er
dermed IKKE SKILT, ikke KONSTANT; regelen for «flat» staar under (Q).

    (Q) flat: max_k |d1_k| + |d2_k| <= G_flat * f3_k for begge tripletter
        (FORSLAG G_flat = 0.05) -> KONSTANT, foer Richardson.

Skriptet kjoerer regelen paa f = c + (1 - c)(h/h_fin)^p (1 + a h)/(1 + a h_fin)
(normert f(55) = 1) uten stoey, og paa samme kurve med deterministisk
«vingling» w * sin(N) i relativ stoerrelse, og skriver richardson13.json.
"""
from __future__ import annotations

import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
R = 1.5
T1 = (21, 31, 46)
T2 = (25, 37, 55)
G_LO, G_HI, G_FLAT, W_MAX = 0.10, 0.50, 0.05, 0.02
STIGE = (21, 25, 31, 37, 41, 46, 51, 55, 61)


def h(N):
    return 20.0 / (N - 1)


def richardson(f1, f2, f3):
    d1, d2 = f1 - f2, f2 - f3
    if d2 == 0 or d1 / d2 <= 1:
        return None
    p = math.log(d1 / d2) / math.log(R)
    if p > 6:
        return None
    return {"p": p, "c": f3 - d2 / (R ** p - 1), "f3": f3}


def vingling(f):
    """Stoerste relative avvik fra en ikke-stigende (isoton) tilpasning over STIGE."""
    y = [f[n] for n in STIGE]
    blokker = []                       # pool-adjacent-violators for ikke-stigende
    for v in y:
        blokker.append([v, 1])
        while len(blokker) > 1 and blokker[-2][0] < blokker[-1][0]:
            v2, n2 = blokker.pop()
            v1, n1 = blokker.pop()
            blokker.append([(v1 * n1 + v2 * n2) / (n1 + n2), n1 + n2])
    fit = [v for v, n in blokker for _ in range(n)]
    return max(abs(a - b) / b for a, b in zip(y, fit))


def dom(f):
    """f: dict N -> f.  Returnerer (dom, detaljer)."""
    w = vingling(f)
    if w > W_MAX:
        return "IKKE SKILT", {"vingling": w}
    tr = [tuple(f[n] for n in t) for t in (T1, T2)]
    flat = all(abs(a - b) + abs(b - c) <= G_FLAT * c for a, b, c in tr)
    if flat:
        return "KONSTANT", {"flat": True}
    rs = [richardson(*t) for t in tr]
    if any(r is None or r["p"] < 0.3 for r in rs):
        return "IKKE SKILT", {"ugyldig": [r is None for r in rs]}
    u = [r["c"] / r["f3"] for r in rs]
    det = {"u": u, "p": [r["p"] for r in rs]}
    if abs(u[0] - u[1]) > G_LO:
        return "IKKE SKILT", dict(det, vingling=True)
    if min(u) >= G_HI:
        return "KONSTANT", det
    if max(u) <= G_LO and min(u) >= -G_LO:
        return "FALLENDE", det
    return "IKKE SKILT", det


def kurve(c, p, a, w=0.0):
    hf = h(55)
    out = {}
    for n in STIGE:
        x = c + (1 - c) * (h(n) / hf) ** p * (1 + a * h(n)) / (1 + a * hf)
        out[n] = x * (1 + w * math.sin(n))
    return out


def styrke(n=400, seed=20261218):
    """Monte Carlo med tilfeldig relativ vingling (normalfordelt, sd = w) paa hvert punkt.
    Edge-celler: andel KONSTANT for sann c i {0.5, 0.75, 0.9, 1.0}.
    Face-celler: andel FALLENDE for sann c i {0, 0.05}.
    P(K5 FORENLIG) ~ P(edge KONSTANT) * P(face FALLENDE) naar modusene er uavhengige."""
    import random
    rng = random.Random(seed)
    ut = []
    for w in (0.0, 0.005, 0.01, 0.02):
        for p in (0.5, 1.0, 2.0):
            for a in (0.0, 0.5):
                for c in (0.0, 0.05, 0.5, 0.75, 0.9, 1.0):
                    base = kurve(c, p, a)
                    teller = {"KONSTANT": 0, "FALLENDE": 0, "IKKE SKILT": 0}
                    for _ in range(n if w > 0 else 1):
                        f = {k: v * (1 + w * rng.gauss(0, 1)) for k, v in base.items()}
                        teller[dom(f)[0]] += 1
                    tot = sum(teller.values())
                    ut.append({"w": w, "p": p, "a": a, "c_rel": c,
                               **{k: v / tot for k, v in teller.items()}})
    return ut


def main():
    rader = []
    for w in (0.0, 0.01, 0.03):
        for p in (0.5, 1.0, 1.5, 2.0, 3.0):
            for a in (-0.5, 0.0, 0.5, 1.0):
                for c in (0.0, 0.05, 0.1, 0.25, 0.5, 0.75, 1.0):
                    d, det = dom(kurve(c, p, a, w))
                    rader.append({"vingling": w, "p": p, "a": a, "c_rel": c, "dom": d,
                                  "u": det.get("u"), "p_hat": det.get("p")})
    st = styrke()
    with open(os.path.join(HERE, "richardson13.json"), "w") as fh:
        json.dump({"T1": T1, "T2": T2, "r": R, "G_lo": G_LO, "G_hi": G_HI, "G_flat": G_FLAT,
                   "W_max": W_MAX, "rader": rader, "styrke": st}, fh, indent=1, ensure_ascii=False)
    for r in st:
        print("S", r["w"], r["p"], r["a"], r["c_rel"], round(r["KONSTANT"], 3), round(r["FALLENDE"], 3))
    from collections import Counter
    for w in (0.0, 0.01, 0.03):
        for c in (0.0, 0.05, 0.1, 0.25, 0.5, 0.75, 1.0):
            print(w, c, dict(Counter(r["dom"] for r in rader if r["vingling"] == w and r["c_rel"] == c)))


if __name__ == "__main__":
    main()
