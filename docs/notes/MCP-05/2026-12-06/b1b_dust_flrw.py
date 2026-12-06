"""
MCP-05 pilot / GitHub issue #719
B1b: kovariant materievariasjon og selvkonsistent FLRW-bakgrunn.

Pinnet kilde: docs/papers/efc/efc-weak-lensing-phenomenology/docs/efc_weak_lensing_paper.tex:73-100
EFC @ bbe78fc0.  Korrigerte feltligninger (5'),(6') jf. MCP05-BIANCHI-rev3-20261206.md.

RUTE A: kovariant T_mu_nu = g_mu_nu L - 2 dL/dg^{mu nu}   (1. orden om eta)
RUTE B: redusert FLRW-virkning, Euler-Lagrange i (N, a, S, J^0, lambda)

Stov = betinget testfixture: 3-labels Lagrangian dust,
       rho_m = m sqrt(det(g^{mn} d_m psi^a d_n psi^b)) ;  psi^a = x^a  =>  rho_m = m/a^3.
Ingen nye EFC-premisser.
"""
import sympy as sp

t = sp.Symbol('t', real=True)
a, N, S, q, lam = (sp.Function(f)(t) for f in ('a', 'N', 'S', 'q', 'lam'))
kapS, kapJ, gam = sp.symbols('kappa_S kappa_J gamma', real=True)
GN = sp.Symbol('G_N', positive=True)
mS = sp.Symbol('m_S', positive=True); S0 = sp.Symbol('S_0', real=True); V0 = sp.Symbol('V_0', real=True)
mc = sp.Symbol('m_c', positive=True)
Gb = sp.Function('Gamma_bar')
Sdot, qv, Sval = sp.symbols('Sdot q S', real=True)


def Vpot(Sv):
    return V0 + sp.Rational(1, 2) * mS ** 2 * (Sv - S0) ** 2


print("#" * 78)
print("# RUTE A -- kovariant T_mu_nu = g L - 2 dL/dg^{mu nu}")
print("#" * 78)
eta = sp.diag(-1, 1, 1, 1)
eps = sp.Symbol('epsilon')
Hm = sp.Matrix(4, 4, lambda i, j: sp.Symbol(f'h{i}{j}', real=True))
Gup = eta + eps * Hm
Gdn = eta - eps * (eta * Hm * eta)
svec = sp.Matrix(4, 1, lambda i, j: sp.Symbol(f's{i}', real=True))
jvec = sp.Matrix(4, 1, lambda i, j: sp.Symbol(f'j{i}', real=True))


def T_from_L(expr):
    L0 = sp.simplify(expr.subs(eps, 0))
    first = sp.expand(sp.diff(expr, eps).subs(eps, 0))
    A = sp.Matrix(4, 4, lambda i, j: sp.diff(first, Hm[i, j]))
    return sp.simplify(L0), sp.simplify(eta * L0 - 2 * A)


terms = {
    "S": -kapS / 2 * (svec.T * Gup * svec)[0, 0] - Vpot(S),
    "J": -kapJ / 2 * (jvec.T * Gdn * jvec)[0, 0],
    "x": gam * (svec.T * jvec)[0, 0],
}
flrw = {svec[0]: Sdot, svec[1]: 0, svec[2]: 0, svec[3]: 0,
        jvec[0]: qv, jvec[1]: 0, jvec[2]: 0, jvec[3]: 0}
resA = {}
for nm, L in terms.items():
    L0, T = T_from_L(L)
    Tn = T.subs(flrw)
    resA[nm] = (sp.simplify(Tn[0, 0].subs(S, Sval)),
                sp.simplify((Tn[1, 1] + Tn[2, 2] + Tn[3, 3]).subs(S, Sval) / 3))
    print(f"\n[{nm}]  rho = {resA[nm][0]}   p = {resA[nm][1]}   T_01 = {sp.simplify(Tn[0,1])}")

print("\n[TRYKT T^{(S,J)}] (paper linje 90-97) projisert  ->  differanse mot handlingen:")
Vv = Vpot(Sval)
pr = {
    "S": (kapS * Sdot ** 2 + sp.Rational(1, 2) * kapS * (-Sdot ** 2) + Vv,
          -sp.Rational(1, 2) * kapS * (-Sdot ** 2) - Vv),
    "J": (kapJ * qv ** 2 + sp.Rational(1, 2) * kapJ * (-qv ** 2),
          -sp.Rational(1, 2) * kapJ * (-qv ** 2)),
    "x": (gam * (-Sdot * qv) + sp.Rational(1, 2) * gam * (qv * Sdot),
          -sp.Rational(1, 2) * gam * (qv * Sdot)),
}
for nm in terms:
    r_p, p_p = (sp.simplify(z) for z in pr[nm])
    r_a, p_a = resA[nm]
    print(f"  {nm}: differanse rho = {sp.simplify(r_p - r_a)}   |   differanse p = {sp.simplify(p_p - p_a)}")

print("\n" + "#" * 78)
print("# STOV-FIXTUR  (3-labels Lagrangian dust)")
print("#" * 78)
m_rho = sp.Symbol('m_rho', positive=True)
L0_d, T_d = T_from_L(-m_rho * sp.sqrt(Gup[1:4, 1:4].det()))
uu = sp.zeros(4, 4); uu[0, 0] = 1
print("  T_00 =", sp.simplify(T_d[0, 0]), " T_11 =", sp.simplify(T_d[1, 1]),
      " T_01 =", sp.simplify(T_d[0, 1]))
drdg = sp.simplify((T_d - eta * L0_d) / 2)
print("  delta rho_m/delta g^{mu nu} == (1/2) rho (g+uu)   [korrekt]        :",
      sp.simplify(drdg - m_rho * (eta + uu) / 2) == sp.zeros(4, 4))
print("  delta rho_m/delta g^{mu nu} == (1/2) rho (g-uu)   [STROMKOBLING-Q §7]:",
      sp.simplify(drdg - m_rho * (eta - uu) / 2) == sp.zeros(4, 4))
print("  T_mu_nu == rho_m u_mu u_nu :", sp.simplify(T_d - m_rho * uu) == sp.zeros(4, 4))

print("\n" + "#" * 78)
print("# RUTE B -- redusert FLRW-virkning, Euler-Lagrange (N beholdt)")
print("#" * 78)
ad, Sd = sp.diff(a, t), sp.diff(S, t)
Lred = (-3 * a * ad ** 2 / (8 * sp.pi * GN * N)
        + N * a ** 3 * (kapS / 2 * Sd ** 2 / N ** 2 - Vpot(S) + kapJ / 2 * N ** 2 * q ** 2 + gam * Sd * q)
        + lam * sp.diff(N * a ** 3 * q, t)
        - N * a ** 3 * lam * Gb(a)
        - mc * N)


def EL(L, Q):
    return sp.simplify(sp.diff(L, Q) - sp.diff(L, sp.diff(Q, t), t))


Nbar = {N: 1, sp.Derivative(N, t): 0, sp.Derivative(N, (t, 2)): 0}
EqN = sp.simplify(sp.diff(Lred, N).subs(Nbar))
EqS = sp.simplify(EL(Lred, S).subs(Nbar))
Eqq = sp.simplify(EL(Lred, q).subs(Nbar))
Eql = sp.simplify(EL(Lred, lam).subs(Nbar))
Eqa = sp.simplify(EL(Lred, a).subs(Nbar))

H, Hdot = sp.symbols('H Hdot', real=True)
Sddot, qdot, lamdot, qddot = sp.symbols('Sddot qdot lamdot qddot', real=True)
repl = {sp.Derivative(a, t): H * a, sp.Derivative(a, (t, 2)): (Hdot + H ** 2) * a,
        sp.Derivative(S, t): Sdot, sp.Derivative(S, (t, 2)): Sddot,
        sp.Derivative(q, t): qdot, sp.Derivative(lam, t): lamdot}


def tidy(e):
    return sp.factor(sp.simplify(sp.expand(e.subs(repl))))


fN, fL, fq, fS, fa = (tidy(x / d) for x, d in
                      ((EqN, a ** 3), (Eql, a ** 3), (Eqq, a ** 3), (EqS, a ** 3), (Eqa, a ** 2)))

H2 = sp.solve(sp.Eq(fN, 0), H ** 2)[0]
Hd = sp.solve(sp.Eq(fa, 0), Hdot)[0]
qdot_s = sp.solve(sp.Eq(fL, 0), qdot)[0]
lamdot_s = sp.solve(sp.Eq(fq, 0), lamdot)[0]
Sddot_s = sp.solve(sp.Eq(fS, 0), Sddot)[0]

print("\n[N]      :", sp.simplify(fN))
print("\n[lambda] :", sp.simplify(fL))
print("\n[q]      :", sp.simplify(fq))
print("\n[S]      :", sp.simplify(fS))
print("\n[a]      :", sp.simplify(fa))

rho_B = sp.simplify((3 * H2 / (8 * sp.pi * GN)).subs(qdot, qdot_s))
p_B = sp.simplify((-rho_B - Hd / (4 * sp.pi * GN)).subs(qdot, qdot_s))
print("\nrho_B = 3H^2/(8 pi G) =", sp.simplify(rho_B))
print("p_B   = -rho_B - Hdot/(4 pi G) =", sp.simplify(p_B))

rhoA = sp.simplify(mc / a ** 3 + resA["S"][0] + resA["J"][0] + resA["x"][0]).subs({qv: q, Sval: S})
pA = (resA["S"][1] + resA["J"][1] + resA["x"][1]
      - lam * sp.Derivative(Gb(a), a) * a / 3).subs({qv: q, Sval: S})
print("\nrho_A (T_mu_nu, rho_lambda = 0) =", sp.simplify(rhoA))
print("p_A   (T_mu_nu, p_lambda = -(a/3) lambda dGamma/da) =", sp.simplify(pA))
print("\nrho_B - rho_A =", sp.simplify(rho_B - rhoA))
p_B2 = sp.simplify(p_B.subs(H ** 2, 8 * sp.pi * GN * rho_B / 3))
print("p_B (H^2 eliminert) =", sp.simplify(p_B2))
dpB = sp.simplify(p_B2 - pA)
print("p_B - p_A     =", dpB)
print("p_B - p_A  ==  -(lamdot*q + lam*Gamma_bar) ?",
      sp.simplify(dpB + (lamdot_s * qval if False else 0)) == 0 or sp.simplify(
          dpB - (-(lamdot_s * q + lam * Gb(a)))) == 0)
print("  innsatt Gamma_bar = qdot+3Hq:  restledd =",
      sp.simplify(dpB.subs(Gb(a), qdot + 3 * H * q).subs(qdot, qdot_s)
                  - (-(sp.diff(lam * q, t) + 3 * H * lam * q))))

print("\n" + "#" * 78)
print("# KRAVET Q-UTVEKSLING  (MCP05-STROMKOBLING-Q §7)")
print("#" * 78)
rho_m = mc / a ** 3
rhodot = sp.diff(rho_m, a) * H * a
lhs = sp.simplify(rhodot + 3 * H * rho_m)
gamprime_times_rho = -a / 3 * sp.Derivative(Gb(a), a)
rhs = sp.simplify(-lam * (gamprime_times_rho / rho_m) * rhodot)
print("  LHS = rho_mdot + 3H rho_m =", lhs)
print("  RHS = -lambda Gamma'_rho rho_mdot =", rhs)
print("  LHS - RHS =", sp.simplify(lhs - rhs))
print("  ligningen tvinger:", sp.solve(sp.Eq(sp.simplify(lhs - rhs), 0), lam))

print("\n" + "#" * 78)
print("# SKRANKE-PROPAGASJON (symbolsk kjederegel):  d/dt([N]) =? 0 mod EOM")
print("#" * 78)
asym, Ssym, qsym, lamsym, Gbsym, Gbpsym, Sdotsym, qdotsym, Hsym = sp.symbols(
    'A Ssym qsym lamsym Gbsym Gbpsym Sdotsym qdotsym Hsym', real=True)
sub = {a: asym, S: Ssym, q: qsym, lam: lamsym, Gb(a): Gbsym,
       sp.Derivative(Gb(a), a): Gbpsym, Sdot: Sdotsym, qdot: qdotsym, H: Hsym}
F = fN.subs(sub)
dF = (sp.diff(F, Hsym) * Hdot + sp.diff(F, Ssym) * Sdotsym + sp.diff(F, Sdotsym) * Sddot
      + sp.diff(F, qsym) * qdotsym + sp.diff(F, qdotsym) * qddot + sp.diff(F, lamsym) * lamdot
      + sp.diff(F, asym) * Hsym * asym + sp.diff(F, Gbsym) * Gbpsym * Hsym * asym)
sub2 = {asym: a, Hsym: H, Ssym: S, qsym: q, lamsym: lam, Gbsym: Gb(a),
        Gbpsym: sp.Derivative(Gb(a), a), Sdotsym: Sdot, qdotsym: qdot}
dF = dF.subs(sub2)
qddot_expr = (sp.diff(qdot_s, t).subs(repl)).subs(qdot, qdot_s)
resid = sp.simplify(dF.subs({Hdot: Hd, Sddot: Sddot_s, lamdot: lamdot_s,
                            qdot: qdot_s, qddot: qddot_expr}))
print("  restledd =", resid)
