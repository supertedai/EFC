#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T1b — oppklaring av GPT-parentesen «(m2:1/2; m3:2/3; m4:3/4; m5:4/5)»
og reproduksjon av det arkiverte m=2-resultatet (P4d.2c §1.1-1.2).

Eksakt rasjonell regning. Ingen tredjepart.
"""
from fractions import Fraction as F
from itertools import product
import importlib.util, sys

spec = importlib.util.spec_from_file_location("t1", "t1_paritet.py")
t1 = importlib.util.module_from_spec(spec)
sys.modules["t1"] = t1
spec.loader.exec_module(t1)


def diagnose(m, n):
    rows, W, p0, q0, u, eps = t1.build(m)
    out = {}
    for s in (1, -1):
        p, q = list(p0[s]), list(q0)
        for _ in range(n):
            p, q, _ = t1.step(p, q, W)
        Wq = [sum(W[i][j] * q[j] for j in range(len(q))) for i in range(len(p))]
        out[s] = dict(p=p, q=q, Phi=sum(p[i] * Wq[i] for i in range(len(p))),
                      m1=t1.moment(p, rows, (0,)))
    return out


print("=== jakt paa hva (m-1)/m kan bety ===")
for m in (2, 3, 4, 5):
    target = F(m - 1, m)
    cands = {}
    for n in range(m + 2):
        d = diagnose(m, n)
        for s in (1, -1):
            lab = "+" if s == 1 else "-"
            cands[f"Phi_{n}^{lab}"] = d[s]["Phi"]
            cands[f"m1_{n}^{lab}"] = d[s]["m1"]
            cands[f"qU_{n}^{lab}"] = d[s]["q"][-1]
            cands[f"q1_{n}^{lab}"] = d[s]["q"][0]
            cands[f"1-Phi_{n}^{lab}"] = 1 - d[s]["Phi"]
    hits = [k for k, v in cands.items() if v == target]
    print(f"m={m}: maal (m-1)/m = {target}; treff: {hits if hits else 'INGEN'}")

print()
print("=== arkivert m=2-algebra (P4d.2c §1.1-1.2) reprodusert ===")
# fire atomer med moenster (x,y,1) som i den frosne 5x3-insidensen (gruppe A)
pats = [(1, 1), (1, 0), (0, 1), (0, 0)]
monos = [(), (0,), (1,), (0, 1)]  # 1, x, y, xy som indeksmengder
Mb = [[F(1) if not I else F(1) * (1 if all(pats_row[i] == 1 for i in I) else 0) for I in monos]
      for pats_row in pats]
print("  rang av {1,x,y,xy} over de fire atomene =", t1.rank_frac(Mb), "(ventet 4)")

# momentkartet er bijektivt: rekonstruer fordelingen fra (x,y,xy)
for a in ([F(2, 5), F(1, 10), F(1, 10), F(2, 5)], [F(1, 10), F(2, 5), F(2, 5), F(1, 10)]):
    mx = sum(a[i] * pats[i][0] for i in range(4))
    my = sum(a[i] * pats[i][1] for i in range(4))
    mxy = sum(a[i] * pats[i][0] * pats[i][1] for i in range(4))
    rec = [mxy, mx - mxy, my - mxy, 1 - mx - my + mxy]
    print(f"  a={a} -> (x,y,xy)=({mx},{my},{mxy}) -> rekonstruert {rec} lik={rec == a}")

# og paritetsfamilien for m=2 ER den samme algebraen (4 atomer, 3 kolonner)
print("  m=2 i paritetsfamilien: 2^2 = 4 atomer, 3 kolonner -> samme objektfamilie")
