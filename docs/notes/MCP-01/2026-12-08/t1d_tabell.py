#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T1d — eksakt tabell for rapporten: verdier ved foerste forskjell (m=2..5)."""
from fractions import Fraction as F
import importlib.util, sys

spec = importlib.util.spec_from_file_location("t1", "t1_paritet.py")
t1 = importlib.util.module_from_spec(spec)
sys.modules["t1"] = t1
spec.loader.exec_module(t1)

print("m | n=m-1: W_eff(+ / -)            | Phi_{m-1}(+ / -)        | n=m: q_1(+ / -)")
print("-" * 100)
for m in (2, 3, 4, 5, 6):
    rows, W, p0, q0, u, eps = t1.build(m)
    M, Q, PH = {}, {}, {}
    for s in (1, -1):
        p, q = list(p0[s]), list(q0)
        M[s], Q[s], PH[s] = [], [], []
        for n in range(m + 2):
            M[s].append(t1.moment(p, rows, (0,)))
            Q[s].append(list(q))
            Wq = [sum(W[i][j] * q[j] for j in range(len(q))) for i in range(len(p))]
            PH[s].append(sum(p[i] * Wq[i] for i in range(len(p))))
            p, q, _ = t1.step(p, q, W)
    n1 = m - 1
    print(f"{m} | {M[1][n1]} / {M[-1][n1]} | {PH[1][n1]} / {PH[-1][n1]} | {Q[1][m][0]} / {Q[-1][m][0]}")
print()
print("differanser ved n=m-1 (W_eff) og n=m (q_1), eksakt:")
for m in (2, 3, 4, 5):
    rows, W, p0, q0, u, eps = t1.build(m)
    M, Q = {}, {}
    for s in (1, -1):
        p, q = list(p0[s]), list(q0)
        M[s], Q[s] = [], []
        for n in range(m + 2):
            M[s].append(t1.moment(p, rows, (0,)))
            Q[s].append(list(q))
            p, q, _ = t1.step(p, q, W)
    dW = M[1][m - 1] - M[-1][m - 1]
    dq = Q[1][m][0] - Q[-1][m][0]
    print(f"  m={m}: W_eff-diff = {dW}   q_1-diff = {dq}")
