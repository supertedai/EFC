#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T1e — lukket form, presist indeksert.

For |I| = k, n = m-k (k>=1), felles Z_n (n<=m-1):

    D(I,n) = E_+[m_I] - E_-[m_I] = 2*eps*(-1)^m * P_n([m]\\I) / Z_n

    P_n(S) = sum over bijeksjoner sigma: {0..n-1} -> S av prod_t q_{sigma(t),t}   (> 0)

Fölger: D != 0, fortegn (-1)^m, SAMME for alle I av grad k bare naar q_t er
koordinatsymmetrisk (q_{a,t} = q_{b,t}); ellers avhenger |D| av S.
Testes her for standard q0 (symmetrisk) og en asymmetrisk q0.
"""
from fractions import Fraction as F
from itertools import permutations
import importlib.util, sys

spec = importlib.util.spec_from_file_location("t1", "t1_paritet.py")
t1 = importlib.util.module_from_spec(spec)
sys.modules["t1"] = t1
spec.loader.exec_module(t1)


def kjor(m, q0, label):
    rows, W, p0, q0_std, u, eps = t1.build(m)
    subs = t1.subsets(m)
    M, Q, PH = {}, {}, {}
    for s in (1, -1):
        p, q = list(p0[s]), list(q0)
        M[s], Q[s], PH[s] = [], [], []
        for n in range(m + 1):
            M[s].append({I: t1.moment(p, rows, I) for I in subs})
            Q[s].append(list(q))
            Wq = [sum(W[i][j] * q[j] for j in range(len(q))) for i in range(len(p))]
            PH[s].append(sum(p[i] * Wq[i] for i in range(len(p))))
            p, q, _ = t1.step(p, q, W)
    Z = [F(1)]
    for n in range(1, m + 1):
        Z.append(Z[n - 1] * PH[1][n - 1])
    print(f"\n--- m={m}, {label}: q0={[str(x) for x in q0]} ---")
    ok = True
    for n in range(0, m):
        k = m - n
        Is = [I for I in subs if len(I) == k]
        dev = []
        for I in Is:
            S = tuple(i for i in range(m) if i not in I)
            P = F(1) if n == 0 else sum(
                (lambda sig: __import__("functools").reduce(lambda a, b: a * b,
                                                            [Q[1][t][sig[t]] for t in range(n)], F(1)))(sig)
                for sig in permutations(S, n))
            pred = 2 * eps * ((-1) ** m) * P / Z[n]
            got = M[1][n][I] - M[-1][n][I]
            dev.append((I, got, pred, got == pred))
        allmatch = all(d[3] for d in dev)
        mags = {abs(d[1]) for d in dev}
        signs = {1 if d[1] > 0 else -1 for d in dev}
        ok &= allmatch
        print(f"  n={n} k={k}: lukket form holder for alle {len(Is)} I: {allmatch}; "
              f"fortegn entydig: {len(signs)==1}; |D| felles: {len(mags)==1}")
        if len(mags) > 1:
            print(f"     |D| varierer: {sorted(str(x) for x in mags)[:3]} ...")
    print(f"  --> {'OK' if ok else 'AVVIK'}")
    return ok


allok = True
for m in (2, 3, 4, 5, 6):
    allok &= kjor(m, [F(1, 2 * m)] * m + [F(1, 2)], "standard q0 (koordinatsymmetrisk)")

# asymmetrisk q0: samme objekt, men q_t er ikke koordinatsymmetrisk
allok &= kjor(4, [F(3, 10), F(1, 5), F(1, 10), F(2, 5)], "asymmetrisk q0")
print("\nSAMLET T1e:", "OK" if allok else "AVVIK")
