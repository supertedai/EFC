#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T1c — robusthet: gjelder diagonalen k+n=m ogsaa for andre q0 (alle q>0)?
Teoremet krever bare q>0, ikke q0=(1/2m,...,1/2m,1/2). Eksakt regning."""
from fractions import Fraction as F
import importlib.util, sys

spec = importlib.util.spec_from_file_location("t1", "t1_paritet.py")
t1 = importlib.util.module_from_spec(spec)
sys.modules["t1"] = t1
spec.loader.exec_module(t1)


def run(m, q0):
    rows, W, p0, q0_std, u, eps = t1.build(m)
    subs = t1.subsets(m)
    M = {1: [], -1: []}
    Q = {1: [], -1: []}
    PH = {1: [], -1: []}
    for s in (1, -1):
        p, q = list(p0[s]), list(q0)
        for n in range(m + 3):
            M[s].append({I: t1.moment(p, rows, I) for I in subs})
            Q[s].append(list(q))
            Wq = [sum(W[i][j] * q[j] for j in range(len(q))) for i in range(len(p))]
            PH[s].append(sum(p[i] * Wq[i] for i in range(len(p))))
            p, q, _ = t1.step(p, q, W)
    first = {}
    for k in range(m + 1):
        Is = [I for I in subs if len(I) == k]
        fn = None
        for n in range(m + 3):
            if any(M[1][n][I] != M[-1][n][I] for I in Is):
                fn = n
                break
        first[k] = fn
    viol = [(n, I) for n in range(m + 3) for I in subs
            if len(I) + n < m and M[1][n][I] != M[-1][n][I]]
    qf = next((n for n in range(m + 3) if Q[1][n] != Q[-1][n]), None)
    pf = next((n for n in range(m + 3) if PH[1][n] != PH[-1][n]), None)
    return first, viol, qf, pf


variants = {
    "q0_standard": None,
    "q0_lik_1/3": None,
    "q0_asym": None,
}
print("T1c — q0-robusthet (diagonalen skal vaere k+n=m uansett q0 med alle q>0)")
allok = True
for m in (2, 3, 4):
    for name in variants:
        if name == "q0_standard":
            q0 = [F(1, 2 * m)] * m + [F(1, 2)]
        elif name == "q0_lik_1/3":
            q0 = [F(1, m + 1)] * (m + 1)
        else:
            q0 = [F(1, 2 * m + 3) + F(1, 7 * (j + 1)) for j in range(m)] + [F(1, 2)]
            s = sum(q0)
            q0 = [x / s for x in q0]
        first, viol, qf, pf = run(m, q0)
        exp = {k: (m - k if k >= 1 else (0 if m - k == 0 else None)) for k in range(m + 1)}
        # forventning: grad k skiller seg foerste gang ved n = m-k for k>=1; grad 0 aldri
        ok = all(first[k] == m - k for k in range(1, m + 1)) and first[0] is None \
            and not viol and qf == m and pf == m - 1
        allok &= ok
        print(f"  m={m} {name:14s} q0={[str(x) for x in q0]}")
        print(f"     foerste forskjell per grad: {first}  (ventet: grad k -> n = m-k = {m}-k)")
        print(f"     D3-brudd={len(viol)}  q foerst={qf} (ventet {m})  Phi foerst={pf} (ventet {m-1})  -> {'OK' if ok else 'AVVIK'}")
print("\nSAMLET T1c:", "OK" if allok else "AVVIK")
