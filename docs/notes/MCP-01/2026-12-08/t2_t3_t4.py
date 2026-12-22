#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
T2 — fire-noders ring-CTMC som referansefiksering (IKKE EFC-fysikk).
T3/T4 — C4 mot fylt 2-celle, randinsidens mot W_inc, topologisk syklus mot
        dynamisk feedback, og komposisjon av to orienterte naboceller.

Eksakt rasjonell/integer regning (fractions.Fraction). Ingen tredjepart, ingen RNG.
Kort: t_f1cfb3ee.
"""
from fractions import Fraction as F
from decimal import Decimal, getcontext
import math

getcontext().prec = 60


def rank_frac(M):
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


def matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))]
            for i in range(len(A))]


# =====================================================================
print("=" * 72)
print("T2 — fire-noders orientert ring-CTMC, rater (1,1) mot (1.5,0.5)")
print("=" * 72)

N = 4


def generator(c, cc):
    """Q med Q[i][j] = rate i->j. Ring 0->1->2->3->0 med medurs c, moturs cc."""
    Q = [[F(0)] * N for _ in range(N)]
    for i in range(N):
        Q[i][(i + 1) % N] = F(c)
        Q[i][(i - 1) % N] = F(cc)
        Q[i][i] = -(F(c) + F(cc))
    return Q


def stationary(Q):
    """Eksakt stasjonærfordeling: loes pi Q = 0, sum pi = 1 (Gauss over Q)."""
    # (N+1) ligninger: Q^T pi = 0 for rad 0..N-2 (siste er redundan), pluss sum = 1
    A = []
    for j in range(N - 1):
        A.append([Q[i][j] for i in range(N)] + [F(0)])
    A.append([F(1)] * N + [F(1)])
    # gauss
    nr, nc = len(A), N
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
                A[i] = [A[i][j] - f * A[r][j] for j in range(nc + 1)]
        r += 1
    return [A[i][nc] for i in range(N)]


def analyse(c, cc, label):
    Q = generator(c, cc)
    pi = stationary(Q)
    print(f"\n--- rater medurs={c}, moturs={cc}  [{label}] ---")
    print(f"  stasjonær pi = {pi}   uniform={all(x == F(1, 4) for x in pi)}")
    print(f"  escape-rate per node = {sum(-Q[i][i] for i in [0])} (skal vaere 2)")
    print("  udempet kanttrafikk (sum begge retninger) per kant:")
    traf = []
    for i in range(N):
        j = (i + 1) % N
        t = pi[i] * Q[i][j] + pi[j] * Q[j][i]
        traf.append(t)
        print(f"    kant {i}->{j}: {t}")
    print(f"  alle like: {len(set(traf)) == 1}  verdi={traf[0]}")
    cur = []
    for i in range(N):
        j = (i + 1) % N
        cur.append(pi[i] * Q[i][j] - pi[j] * Q[j][i])
        print(f"    netto stroem kant {i}->{j}: {cur[i]}")
    print(f"  alle netto like: {len(set(cur)) == 1}  verdi={cur[0]}")
    # entropiproduksjon (stokastisk-termodynamisk konvensjon, k_B = 1)
    # sigma = sum_{i!=j} pi_i k_ij ln(pi_i k_ij / pi_j k_ji)
    # eksakt: hvert rettet ledd parer seg; sigma = (c-cc) ln(c/cc)
    tot = Decimal(0)
    for i in range(N):
        for j in range(N):
            if i == j:
                continue
            kij = Decimal(Q[i][j].numerator) / Decimal(Q[i][j].denominator)
            kji = Decimal(Q[j][i].numerator) / Decimal(Q[j][i].denominator)
            pi_i = Decimal(pi[i].numerator) / Decimal(pi[i].denominator)
            pi_j = Decimal(pi[j].numerator) / Decimal(pi[j].denominator)
            if kij == 0:
                continue
            tot += pi_i * kij * (pi_i * kij / (pi_j * kji)).ln()
    closed = ((Decimal(1.5) - Decimal(0.5)) * Decimal(3).ln()) if (c, cc) == (1.5, 0.5) else Decimal(0)
    print(f"  entropiproduksjon sigma = {tot}")
    print(f"  lukket form (c-cc)ln(c/cc) = {closed}   avvik={abs(tot - closed)}")
    if (c, cc) == (1.5, 0.5):
        print(f"  ln 3 = {Decimal(3).ln()}")
    # syklusaffinitet: A = prod over kanten av k_medurs/k_moturs = (c/cc)^N
    if cc != 0:
        A = Decimal(Q[0][1].numerator) / Decimal(Q[0][1].denominator) / (
            Decimal(Q[1][0].numerator) / Decimal(Q[1][0].denominator))
        print(f"  syklusaffinitet per kant ln(c/cc) = {A.ln()}  (N*kant = {N * A.ln()})")
    return pi, traf, cur, tot


pi1, t1_, c1, s1 = analyse(F(1), F(1), "referanse: reversibel ring")
pi2, t2_, c2, s2 = analyse(F(3, 2), F(1, 2), "referanse: drevet ring")
print("\nKONTROLL T2:")
print(f"  samme stasjonærfordeling: {pi1 == pi2}")
print(f"  samme kanttrafikk:        {t1_ == t2_}")
print(f"  ulik netto stroem:        {c1 != c2}   ({c1[0]} mot {c2[0]})")
print(f"  ulik entropiproduksjon:   {s1 != s2}   (0 mot ln3 = {s2})")
print("  dette er ULIKE generatorer (ulike lover). Det som vises er at")
print("  opphold + udempet trafikk ikke identifiserer sirkulasjon.")

# =====================================================================
print()
print("=" * 72)
print("T3 — C4 mot fylt 2-celle: randinsidens, homologi, celleobservabel")
print("=" * 72)

# C4: 4 hjorner, 4 kanter bygget fra kantliste (ikke haandkodet)
edges4 = [(0, 1), (1, 2), (2, 3), (3, 0)]


def B1_from_edges(nv, edges):
    """(nv x ne) randoperator: -1 ved hale, +1 ved hode."""
    B = [[F(0)] * len(edges) for _ in range(nv)]
    for e, (a, b) in enumerate(edges):
        B[a][e] -= 1
        B[b][e] += 1
    return B


B1 = B1_from_edges(4, edges4)
print("B1 (C4), rader=hjørner, kolonner=kanter:")
for row in B1:
    print("   ", [int(x) for x in row])
c = [F(1)] * 4
B1c = [sum(B1[i][j] * c[j] for j in range(4)) for i in range(4)]
print(f"  B1 c for c=(1,1,1,1): {[int(x) for x in B1c]}  -> sykel i ker B1: {all(x == 0 for x in B1c)}")
print(f"  rang B1 = {rank_frac(B1)}  (ventet 3, sammenhengende)")
dimk = 4 - rank_frac(B1)
print(f"  dim ker B1 = {dimk}  (ventet 1)")

# fylt: legg til 2-cellen med rand e0+e1+e2+e3
B2_filled = [[F(1)] for _ in range(4)]
print(f"  fylt celle: B2 = {[int(r[0]) for r in B2_filled]}, rang = {rank_frac(B2_filled)}")
prod = matmul(B1, B2_filled)
print(f"  B1 B2 = {[int(r[0]) for r in prod]}  -> ∂∂=0: {all(x == 0 for r in prod for x in r)}")
h1_c4 = dimk - rank_frac(B2_filled) * 0 - 0  # ingen B2 for C4
h1_c4 = dimk
h1_fill = dimk - rank_frac(B2_filled)
print(f"  H1(C4) dim = {h1_c4};  H1(fylt) dim = {h1_fill}")
print(f"  Euler: C4 = 4-4+0 = 0 ; fylt = 4-4+1 = 1")
print("  1-skjelettet er IDENTISK (samme hjørner, kanter, B1) — likevel ulik H1.")
print("  => b1/H1 er IKKE en funksjon av 1-skjelettet: celleobservabelen er ikke avledbar.")

# W_inc mot B1: samme objekt?
print("\n  W_inc (5x3, frosset P4d.2c) mot B1 (4x4, geometrisk):")
W_inc = [[1, 1, 1], [1, 0, 1], [0, 1, 1], [0, 0, 1], [1, 1, 1]]
print(f"    W_inc fortegn: alle >=0 = {all(x >= 0 for r in W_inc for x in r)}; B1 har negative = {any(x < 0 for r in B1 for x in r)}")
print(f"    W_inc form: {len(W_inc)}x{len(W_inc[0])}; B1 form: {len(B1)}x{len(B1[0])}")
print("    rader: W_inc = modellmønstre; B1 = geometriske hjørner. Ingen mapping gitt -> UNMAPPED")

# topologisk sykel mot dynamisk feedback
print("\n  topologisk sykel mot dynamisk feedback:")
for k in (0, 1, 5, F(-3, 7)):
    j = [k * x for x in c]
    div = [sum(B1[i][e] * j[e] for e in range(4)) for i in range(4)]
    print(f"    j = {k}*c: B1 j = {[int(x) for x in div]}  (nodalbalanse alene skiller ikke k=0 fra k!=0)")
phi = [F(3), F(-2), F(5), F(1)]


def B1T(B, ne):
    return [[B[v][e] for v in range(len(B))] for e in range(ne)]


B1t = B1T(B1, 4)
jg = [sum(B1t[e][v] * phi[v] for v in range(4)) for e in range(4)]
circ = sum(c[e] * jg[e] for e in range(4))
print(f"    gradientstroem j = B1^T phi: cirkulasjon c^T j = {circ}  (eksakt 0 for alle phi)")

# Baerer den frosne loven sirkulasjon rundt sykler i sin egen (bipartite) kobling?
print("\n  frosset lov: syklusaffinitet i koblingsmatrisen J_ij = p_i q_j W_ij / Phi")
Wref = [[1, 1, 1], [1, 0, 1], [0, 1, 1], [0, 0, 1], [1, 1, 1]]
p1 = [F(1, 5), F(1, 20), F(1, 20), F(1, 5), F(1, 2)]
q = [F(1, 3), F(1, 3), F(1, 3)]
Phi = sum(p1[i] * Wref[i][j] * q[j] for i in range(5) for j in range(3))
J = [[p1[i] * q[j] * Wref[i][j] / Phi for j in range(3)] for i in range(5)]
print(f"    Phi = {Phi} (bare for normalisering; affiniteten er uavhengig av p,q,Phi)")
cnt = 0
bad = 0
for i in range(5):
    for k in range(i + 1, 5):
        for j in range(3):
            for l in range(j + 1, 3):
                if Wref[i][j] and Wref[i][l] and Wref[k][j] and Wref[k][l]:
                    aff = (J[i][j] * J[k][l]) / (J[i][l] * J[k][j])
                    cnt += 1
                    if aff != 1:
                        bad += 1
                    print(f"    4-sykel rader({i},{k}) kol({j},{l}): J_ij J_kl / (J_il J_kj) = {aff}")
print(f"    sykler i stoetten: {cnt}, med affinitet != 1: {bad}")
print("    algebra: forholdet = (W_ij W_kl)/(W_il W_kj); p,q,Phi kansellerer eksakt.")
print("    0/1-W => alle fire faktorer = 1 => affinitet 0 (Kolmogorov) => ingen sirkulasjon.")
print("    merknad: koblingen er et maal paa de bipartite kantene (i,j); det finnes")
print("    ingen «omvendt kant» (j,i) i samme graf, saa parvis detaljbalanse er ikke")
print("    definert paa kantnivaa. Den meningsfulle invarianten er syklusaffiniteten,")
print("    og den er 0 for 0/1-W. Sirkulasjon krever enten kontinuerlig W med")
print("    multiplikativ ubalanse, eller en egen stroem-/ratelov — ingen av dem er frigitt.")

# =====================================================================
print()
print("=" * 72)
print("T4 — to orienterte naboceller: B1 B2 = 0 og kansellering av felles rand")
print("=" * 72)
# kanter i rekkefoelge: 0->1, 1->2, 2->3, 3->0, 1->4, 4->5, 5->2
edges7 = [(0, 1), (1, 2), (2, 3), (3, 0), (1, 4), (4, 5), (5, 2)]
B1b = B1_from_edges(6, edges7)
print("B1 (6 hjørner x 7 kanter):")
for i, row in enumerate(B1b):
    print("   ", i, [int(x) for x in row])

# celler som orienterte kantlister (indekser i edges7, med fortegn)
face1 = [(0, +1), (1, +1), (2, +1), (3, +1)]          # 0-1-2-3
face2 = [(1, -1), (4, +1), (5, +1), (6, +1)]          # 2-1-4-5-2
B2b = [[F(0)] * 2 for _ in range(7)]
for (e, s) in face1:
    B2b[e][0] += s
for (e, s) in face2:
    B2b[e][1] += s
A = [B2b[e][0] for e in range(7)]
Bv = [B2b[e][1] for e in range(7)]
print(f"  A = {[int(x) for x in A]}")
print(f"  B = {[int(x) for x in Bv]}")
print(f"  A+B = {[int(x) for x in [A[e] + Bv[e] for e in range(7)]]}")
print(f"  felles kant (indeks 1) kansellerer: {A[1] + Bv[1] == 0}")

for nm, vec in (("A", A), ("B", Bv), ("A+B", [A[e] + Bv[e] for e in range(7)])):
    d = [sum(B1b[i][e] * vec[e] for e in range(7)) for i in range(6)]
    print(f"  B1 {nm} = {[int(x) for x in d]}   -> 0: {all(x == 0 for x in d)}")
prod = matmul(B1b, B2b)
print(f"  B1 B2 = 0: {all(x == 0 for r in prod for x in r)}")
print(f"  rang B1 = {rank_frac(B1b)}; dim ker B1 = {7 - rank_frac(B1b)}; rang B2 = {rank_frac(B2b)}")
print(f"  H1 (to celler) = {7 - rank_frac(B1b) - rank_frac(B2b)}  -> 0: alle divergensfrie stroemmer er cellestroemmer")

# mutasjonskontroll: vend siste kant i B1 (slik GPT rapporterte aa ha gjort feil)
B1feil = [row[:] for row in B1b]
a, b = edges7[6]
B1feil[a][6] = F(0)
B1feil[b][6] = F(0)
B1feil[b][6] = F(-1)   # feil orientering: hale/hode byttet
B1feil[a][6] = F(+1)
dA = [sum(B1feil[i][e] * A[e] for e in range(7)) for i in range(6)]
dB = [sum(B1feil[i][e] * Bv[e] for e in range(7)) for i in range(6)]
print(f"  mutasjon (siste kant vendt): B1 A = {[int(x) for x in dA]}, B1 B = {[int(x) for x in dB]}")
print(f"  mutasjonen FEILES av sjekken: {any(x != 0 for x in dA) or any(x != 0 for x in dB)}")

# algebraisk komposisjon er ikke fysikk: identiteten gjelder for vilkaarlige koeffisienter
print("\n  vilkaarlige koeffisienter paa cellene gir fortsatt B1 B2 = 0?")
for lam in ((F(0), F(0)), (F(7), F(-13, 5)), (F(1), F(1))):
    v = [lam[0] * A[e] + lam[1] * Bv[e] for e in range(7)]
    d = [sum(B1b[i][e] * v[e] for e in range(7)) for i in range(6)]
    print(f"    lam={lam}: B1 v = {[int(x) for x in d]} -> 0: {all(x == 0 for x in d)}")
print("  => B1 B2 = 0 er en algebraisk identitet (∂∂=0), ikke en bevaringslov:")
print("     den sier ingenting om hvilke cellestrømmer som er fysisk tillatt, og")
print("     gir ingen autonom makrolov. Fysisk bevaring krever en stroem-/ratelov")
print("     som ikke er frigitt (E2/E3, P4d.3).")
