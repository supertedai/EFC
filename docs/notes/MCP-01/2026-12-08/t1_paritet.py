#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
T1 — uavhengig kontroll av paritetsfamilien (MCP-01 P4d.2c / P4d.2e).

Kort: t_f1cfb3ee.  Egen implementasjon, EKSAKT rasjonell regning (fractions.Fraction),
ingen tredjepart, ingen RNG, ingen klokke, ingen nettverk.

Objekt (som i kilden, efc-bank f47a552a-...):
  W_b = (b_1,...,b_m,1) for b in {0,1}^m  (2^m x (m+1), binær, siste kolonne universal)
  q0  = (1/(2m),...,1/(2m),1/2)
  p0^±(b) = 2^{-m}(1 ± (1/2)(-1)^{|b|})
  frosset SYNKRON lov:  Phi = p^T W q ; p'_i = p_i (Wq)_i/Phi ; q'_j = q_j (W^T p)_j/Phi
  (begge fra GAMMEL p,q og SAMME Phi — jf. addendum 2 §2)

Dommer som testes:
  D1  p0^± er sannsynlighetsvektorer, q0 likeså; Phi_0 = 3/4 for m=3.
  D2  ved n=0 er alle momenter av grad < m like; fullt moment ulikt.
  D3  generelt: moment av grad k ved tid n skiller ikke armene naar k+n < m.
  D4  foerste forskjell i W_eff (grad-1-momenter) ved n=m-1; i q ved n=m; i Phi ved n=m-1.
  D5  paa diagonalen k+n=m: fortegn like over alle I, |D| like over alle I, D != 0.
  D6  lukket form: D(I,n) = 2*eps*2^{-k}*(-1)^k*Rhat([m]\\I)/Z_n  (utledet her, sjekkes eksakt).
  D7  GPT-tallene for m=3 (n=1..4) reproduseres eksakt.
  D8  momenthierarkiet: monomibasis av grad <= m har rang 2^m (hele fordelingen);
      for m=2 er det samme 4-atom-algebra som P4d.2c §1.1 (rang 4).
"""
from fractions import Fraction as F
from itertools import product


def cube(m):
    return list(product((0, 1), repeat=m))


def build(m):
    rows = cube(m)
    W = [[F(b[j]) for j in range(m)] + [F(1)] for b in rows]
    q0 = [F(1, 2 * m)] * m + [F(1, 2)]
    u = F(1, 2 ** m)
    eps = u / 2
    p0 = {}
    for s in (1, -1):
        p0[s] = [u + s * eps * ((-1) ** sum(b)) for b in rows]
    return rows, W, p0, q0, u, eps


def step(p, q, W):
    n, k = len(p), len(q)
    Wq = [sum(W[i][j] * q[j] for j in range(k)) for i in range(n)]
    Wtp = [sum(W[i][j] * p[i] for i in range(n)) for j in range(k)]
    Phi = sum(p[i] * Wq[i] for i in range(n))
    p2 = [p[i] * Wq[i] / Phi for i in range(n)]
    q2 = [q[j] * Wtp[j] / Phi for j in range(k)]
    return p2, q2, Phi


def subsets(m):
    out = []
    for r in range(m + 1):
        for c in product((0, 1), repeat=m):
            if sum(c) == r:
                out.append(tuple(i for i in range(m) if c[i]))
    return out


def moment(p, rows, I):
    tot = F(0)
    for pb, b in zip(p, rows):
        pr = F(1)
        for i in I:
            pr *= b[i]
        tot += pb * pr
    return tot


def char(b, S):
    return (-1) ** sum(b[i] for i in S)


def rank_frac(M):
    """Eksakt rang over Q for en matrise av Fraction (eller int)."""
    A = [[F(x) for x in row] for row in M]
    if not A:
        return 0
    nr, nc = len(A), len(A[0])
    r = 0
    for c in range(nc):
        piv = None
        for i in range(r, nr):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(nr):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(nc)]
        r += 1
        if r == nr:
            break
    return r


def run_m(m, nmax, verbose=True):
    rows, W, p0, q0, u, eps = build(m)
    subs = subsets(m)
    lines = []
    ok = True

    # D1
    for s in (1, -1):
        assert sum(p0[s]) == 1, (m, s, sum(p0[s]))
        assert all(x > 0 for x in p0[s])
    assert sum(q0) == 1 and all(x > 0 for x in q0)

    M = {s: [] for s in (1, -1)}
    Q = {s: [] for s in (1, -1)}
    PH = {s: [] for s in (1, -1)}
    for s in (1, -1):
        p, q = list(p0[s]), list(q0)
        for n in range(nmax + 1):
            M[s].append({I: moment(p, rows, I) for I in subs})
            Q[s].append(list(q))
            PH[s].append(None)
            p, q, Phi = step(p, q, W)
            PH[s][n] = Phi
    # PH[s][n] skal vaere Phi ved tid n: vi lagret etter steget -> rett opp
    for s in (1, -1):
        p, q = list(p0[s]), list(q0)
        for n in range(nmax + 1):
            # Phi_n = p_n^T W q_n
            Wq = [sum(W[i][j] * q[j] for j in range(len(q))) for i in range(len(p))]
            PH[s][n] = sum(p[i] * Wq[i] for i in range(len(p)))
            p, q, _ = step(p, q, W)

    if verbose:
        lines.append(f"=== m={m}  (2^m={2**m} rader, {m+1} kolonner) ===")
        lines.append(f"Phi_0 = {PH[1][0]}  (lik begge armer: {PH[1][0]==PH[-1][0]})")
        lines.append("n=0 momenter (grad: + arm / - arm):")
        for k in range(m + 1):
            Is = [I for I in subs if len(I) == k]
            vals_p = [M[1][0][I] for I in Is]
            vals_m = [M[-1][0][I] for I in Is]
            same = all(a == b for a, b in zip(vals_p, vals_m))
            lines.append(f"  grad {k}: {len(Is)} stk, like={same}, eks={vals_p[0]} / {vals_m[0]}")

    # D2/D3/D4: foerste n der momenter av grad k skiller seg
    first = {}
    for k in range(m + 1):
        Is = [I for I in subs if len(I) == k]
        fn = None
        for n in range(nmax + 1):
            if any(M[1][n][I] != M[-1][n][I] for I in Is):
                fn = n
                break
        first[k] = fn
        if verbose:
            lines.append(f"  foerste n med forskjell i grad {k}: {fn}")

    # sjekk D3 og D5/D6
    Z = {s: [F(1)] for s in (1, -1)}
    for s in (1, -1):
        for n in range(1, nmax + 1):
            Z[s].append(Z[s][n - 1] * PH[s][n - 1])

    violations = []
    diag = []
    for n in range(nmax + 1):
        # R_n(b) = prod_{t<n} (W q_t)_b ; q_t antas felles til og med n-1 (sjekkes separat)
        R = [F(1)] * len(rows)
        qcur = list(q0)
        common_q = all(Q[1][t] == Q[-1][t] for t in range(min(n, nmax + 1)))
        for t in range(n):
            Wq = [sum(W[i][j] * Q[1][t][j] for j in range(len(qcur))) for i in range(len(rows))]
            R = [R[i] * Wq[i] for i in range(len(rows))]
        for I in subs:
            k = len(I)
            a, b = M[1][n][I], M[-1][n][I]
            if k + n < m:
                if a != b:
                    violations.append(("D3", n, I))
            if k + n == m and k >= 1:
                # lukket form: D = 2*eps*2^-k*(-1)^k*Rhat([m]\\I)/Z_n
                # (gjelder bare naar Z_n er felles, dvs. n <= m-1; k>=1 utelukker
                #  den trivielle grad-0-cellen som alltid er 1 i begge armer)
                S = tuple(i for i in range(m) if i not in I)
                Rhat = F(0)
                for idx, bb in enumerate(rows):
                    Rhat += R[idx] * char(bb, S)
                Rhat = Rhat / (2 ** m)
                pred = 2 * eps * (2 ** n) * ((-1) ** k) * Rhat / Z[1][n]
                diag.append((n, I, a, b, a - b, pred, (a - b) == pred, common_q))

    # D5: fortegn og |D| over I paa diagonalen
    diag_groups = {}
    for (n, I, a, b, D, pred, match, cq) in diag:
        diag_groups.setdefault(n, []).append((I, D))
    sign_ok = True
    mag_ok = True
    nz_ok = True
    for n, lst in diag_groups.items():
        signs = set(1 if D > 0 else (-1 if D < 0 else 0) for _, D in lst)
        mags = set(abs(D) for _, D in lst)
        if len(signs) != 1:
            sign_ok = False
        if len(mags) != 1:
            mag_ok = False
        if 0 in signs:
            nz_ok = False

    # D4
    qfirst = None
    for n in range(nmax + 1):
        if Q[1][n] != Q[-1][n]:
            qfirst = n
            break
    phifirst = None
    for n in range(nmax + 1):
        if PH[1][n] != PH[-1][n]:
            phifirst = n
            break

    # D8: rang av monomibasis grad <= m
    monos = [tuple(sorted(I)) for r in range(m + 1) for I in subsets(m) if len(I) == r]
    monobasis = [[F(1) if not I else F(1) * (1 if all(b[i] == 1 for i in I) else 0) for I in monos] for b in rows]
    rk = rank_frac(monobasis)

    if verbose:
        lines.append(f"  D3-brudd (k+n<m men ulikt): {len(violations)}")
        lines.append(f"  D5: fortegn like over I={sign_ok}, |D| like={mag_ok}, D!=0={nz_ok}")
        lines.append(f"  D6 (lukket form) likt for alle diag-celler: {all(d[6] for d in diag)}")
        lines.append(f"  D4: foerste q-forskjell n={qfirst} (ventet {m}); foerste Phi-forskjell n={phifirst} (ventet {m-1})")
        lines.append(f"  D8: rang(monomibasis grad<=m) = {rk} (ventet {2**m})")
        if diag:
            n0 = min(diag_groups)
            lines.append(f"  diagonal n={n0}: D = {diag_groups[n0][0][1]} for alle {len(diag_groups[n0])} I av grad {m-n0}")

    hard_ok = (not violations) and sign_ok and mag_ok and nz_ok and all(d[6] for d in diag) \
        and qfirst == m and phifirst == m - 1 and rk == 2 ** m
    return hard_ok, lines, dict(M=M, Q=Q, PH=PH, first=first, subs=subs, rows=rows, W=W)


if __name__ == "__main__":
    print("T1 — paritetsfamilien, eksakt rasjonell regning")
    print("kjoeremiljo: ren stdlib (fractions), deterministic\n")
    allok = True
    res = {}
    for m in (2, 3, 4, 5):
        ok, lines, r = run_m(m, nmax=2 * m + 2)
        res[m] = r
        allok &= ok
        print("\n".join(lines))
        print(f"  --> m={m}: {'OK' if ok else 'AVVIK'}\n")

    # ekstra: m=6 utenfor mandatet, som stotte for vilkaarlig m (kortere horisont)
    ok6, lines6, _ = run_m(6, nmax=6, verbose=True)
    print("--- ekstra m=6 (n<=6) ---")
    print("\n".join(lines6))
    print(f"  --> m=6: {'OK' if ok6 else 'AVVIK'}\n")
    allok &= ok6

    # D7: GPT-tallene for m=3
    print("=== D7: GPT-tallene for m=3, eksakt sammenligning ===")
    r = res[3]
    rows, subs, M, Q, PH = r["rows"], r["subs"], r["M"], r["Q"], r["PH"]
    I1 = (0,)
    I2 = (0, 1)
    I3 = (0, 1, 2)
    exp = {
        0: dict(first=(F(1, 2), F(1, 2)), pair=(F(1, 4), F(1, 4)), triple=(F(1, 16), F(3, 16)), Phi=(F(3, 4), F(3, 4))),
        1: dict(first=(F(5, 9), F(5, 9)), q=(F(1, 9), F(2, 3)), qkind="q1qU", Phi=(F(23, 27), F(23, 27))),
        2: dict(first=(F(7, 12), F(163, 276)), q=(F(5, 69), F(18, 23)), qkind="q1qU", Phi=(F(251, 276), F(5783, 6348))),
        3: dict(first=(F(10369, 17319), F(10627, 17349)), q=(F(35, 753), F(815, 17349)), qkind="q1arms"),
        4: dict(first=(F(7481237, 12311457), F(178242283, 284552511))),
    }
    gpt_ok = True
    for n, d in exp.items():
        if "first" in d:
            got = (M[1][n][I1], M[-1][n][I1])
            m_ok = got == d["first"]
            gpt_ok &= m_ok
            print(f"  n={n} first moment: faatt {got[0]} / {got[1]}  == GPT {d['first'][0]} / {d['first'][1]}  -> {m_ok}")
        if "pair" in d:
            got = (M[1][n][I2], M[-1][n][I2])
            m_ok = got == d["pair"]
            gpt_ok &= m_ok
            print(f"  n={n} par-moment:   faatt {got[0]} / {got[1]}  == GPT {d['pair'][0]} / {d['pair'][1]}  -> {m_ok}")
        if "triple" in d:
            got = (M[1][n][I3], M[-1][n][I3])
            m_ok = got == d["triple"]
            gpt_ok &= m_ok
            print(f"  n={n} trippel:      faatt {got[0]} / {got[1]}  == GPT {d['triple'][0]} / {d['triple'][1]}  -> {m_ok}")
        if "q" in d:
            if d.get("qkind") == "q1arms":
                got = (Q[1][n][0], Q[-1][n][0])
            else:
                got = (Q[1][n][0], Q[1][n][-1])
            m_ok = got == d["q"]
            gpt_ok &= m_ok
            print(f"  n={n} q ({d.get('qkind','q1qU')}): faatt {got[0]} / {got[1]}  == GPT {d['q'][0]} / {d['q'][1]}  -> {m_ok}")
        if "Phi" in d:
            got = (PH[1][n], PH[-1][n])
            m_ok = got == d["Phi"]
            gpt_ok &= m_ok
            print(f"  n={n} Phi:          faatt {got[0]} / {got[1]}  == GPT {d['Phi'][0]} / {d['Phi'][1]}  -> {m_ok}")
    print(f"  --> GPT-tallene for m=3: {'ALLE LIK' if gpt_ok else 'AVVIK FUNNET'}")

    # hva sier GPT om «pairs 7/24 vs 23/72» ved n=1?
    print("\n=== kontroll av GPT-linjen «n1 ... pairs 7/24 vs 23/72» (m=3) ===")
    print(f"  mitt par-moment m=3 n=1: {M[1][1][I2]} / {M[-1][1][I2]}")
    print(f"  GPT skrev 7/24 = {F(7,24)} og 23/72 = {F(23,72)}")
    # hvor hoerer tallene hjemme? soek i m=2..5, n<=6, alle I
    hits = []
    for mm in (2, 3, 4, 5):
        rr = res[mm] if mm != 5 else res[5]
        for s in (1, -1):
            for n in range(2 * mm + 3):
                for I in rr["subs"]:
                    if rr["M"][s][n][I] in (F(7, 24), F(23, 72)):
                        hits.append((mm, s, n, I, rr["M"][s][n][I]))
    for h in hits:
        print(f"  treff: m={h[0]} arm={'+' if h[1]==1 else '-'} n={h[2]} I={h[3]} verdi={h[4]}")

    print()
    print("SAMLET T1:", "OK" if allok and gpt_ok else "AVVIK")
