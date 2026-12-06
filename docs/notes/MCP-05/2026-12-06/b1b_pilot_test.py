"""
MCP-05 pilot / GitHub issue #719 -- reproduserbar test.
Kjor:  <venv>/bin/python b1b_pilot_test.py
Krever: sympy, numpy, scipy.  Skriver b1b_pilot_test.log.

Hver assertions er en PAASTAND i rapporten B1B-STOV-FLRW-20261206.md.
Ingen nye EFC-premisser; stov er betinget testfixture.
"""
import sys
import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp

LOG = []


def ok(name, cond, detail=""):
    LOG.append(f"{'PASS' if cond else 'FAIL'}  {name}  {detail}")
    print(LOG[-1])
    return cond


# ---------------------------------------------------------------- symbolsk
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


# --- RUTE A: kovariant T_mu_nu
eta = sp.diag(-1, 1, 1, 1)
eps = sp.Symbol('epsilon')
Hm = sp.Matrix(4, 4, lambda i, j: sp.Symbol(f'h{i}{j}', real=True))
Gup, Gdn = eta + eps * Hm, eta - eps * (eta * Hm * eta)
svec = sp.Matrix(4, 1, lambda i, j: sp.Symbol(f's{i}', real=True))
jvec = sp.Matrix(4, 1, lambda i, j: sp.Symbol(f'j{i}', real=True))


def T_from_L(expr):
    L0 = sp.simplify(expr.subs(eps, 0))
    first = sp.expand(sp.diff(expr, eps).subs(eps, 0))
    A = sp.Matrix(4, 4, lambda i, j: sp.diff(first, Hm[i, j]))
    return sp.simplify(L0), sp.simplify(eta * L0 - 2 * A)


terms = {"S": -kapS / 2 * (svec.T * Gup * svec)[0, 0] - Vpot(S),
         "J": -kapJ / 2 * (jvec.T * Gdn * jvec)[0, 0],
         "x": gam * (svec.T * jvec)[0, 0]}
flrw = {svec[0]: Sdot, svec[1]: 0, svec[2]: 0, svec[3]: 0,
        jvec[0]: qv, jvec[1]: 0, jvec[2]: 0, jvec[3]: 0}
resA = {}
for nm, L in terms.items():
    L0, T = T_from_L(L)
    Tn = T.subs(flrw)
    resA[nm] = (sp.simplify(Tn[0, 0].subs(S, Sval)),
                sp.simplify((Tn[1, 1] + Tn[2, 2] + Tn[3, 3]).subs(S, Sval) / 3))

Vv = Vpot(Sval)
trykt = {"S": (kapS * Sdot ** 2 + sp.Rational(1, 2) * kapS * (-Sdot ** 2) + Vv,
               -sp.Rational(1, 2) * kapS * (-Sdot ** 2) - Vv),
         "J": (kapJ * qv ** 2 + sp.Rational(1, 2) * kapJ * (-qv ** 2),
               -sp.Rational(1, 2) * kapJ * (-qv ** 2)),
         "x": (gam * (-Sdot * qv) + sp.Rational(1, 2) * gam * (qv * Sdot),
               -sp.Rational(1, 2) * gam * (qv * Sdot))}

ok("A1  T_S: trykt == handling (rho og p)",
   sp.simplify(trykt["S"][0] - resA["S"][0]) == 0 and sp.simplify(trykt["S"][1] - resA["S"][1]) == 0)
ok("A2  T_J: rho_trykt - rho_handling == 2*kappa_J*q^2",
   sp.simplify((trykt["J"][0] - resA["J"][0]) - 2 * kapJ * qv ** 2) == 0)
ok("A3  T_J: p_trykt == p_handling",
   sp.simplify(trykt["J"][1] - resA["J"][1]) == 0)
ok("A4  T_x: rho_trykt - rho_handling == (1/2)*gamma*q*Sdot",
   sp.simplify((trykt["x"][0] - resA["x"][0]) - sp.Rational(1, 2) * gam * qv * Sdot) == 0)
ok("A5  T_x: p_trykt - p_handling == -(3/2)*gamma*q*Sdot",
   sp.simplify((trykt["x"][1] - resA["x"][1]) + sp.Rational(3, 2) * gam * qv * Sdot) == 0)

# --- stov
m_rho = sp.Symbol('m_rho', positive=True)
L0_d, T_d = T_from_L(-m_rho * sp.sqrt(Gup[1:4, 1:4].det()))
uu = sp.zeros(4, 4); uu[0, 0] = 1
drdg = sp.simplify((T_d - eta * L0_d) / 2)
ok("A6  stov: T_mu_nu == rho_m u_mu u_nu", sp.simplify(T_d - m_rho * uu) == sp.zeros(4, 4))
ok("A7  stov: delta rho/delta g == 1/2 rho (g + uu)",
   sp.simplify(drdg - m_rho * (eta + uu) / 2) == sp.zeros(4, 4))
ok("A8  stov: delta rho/delta g == 1/2 rho (g - uu)  [STROMKOBLING-Q §7] er FEIL",
   sp.simplify(drdg - m_rho * (eta - uu) / 2) != sp.zeros(4, 4))

# --- RUTE B
ad, Sd = sp.diff(a, t), sp.diff(S, t)
Lred = (-3 * a * ad ** 2 / (8 * sp.pi * GN * N)
        + N * a ** 3 * (kapS / 2 * Sd ** 2 / N ** 2 - Vpot(S) + kapJ / 2 * N ** 2 * q ** 2 + gam * Sd * q)
        + lam * sp.diff(N * a ** 3 * q, t) - N * a ** 3 * lam * Gb(a) - mc * N)
EL = lambda L, Q: sp.simplify(sp.diff(L, Q) - sp.diff(L, sp.diff(Q, t), t))
Nb = {N: 1, sp.Derivative(N, t): 0, sp.Derivative(N, (t, 2)): 0}
fN = sp.simplify(sp.diff(Lred, N).subs(Nb) / a ** 3)
fL = sp.simplify(EL(Lred, lam).subs(Nb) / a ** 3)
fq = sp.simplify(EL(Lred, q).subs(Nb) / a ** 3)
fS = sp.simplify(EL(Lred, S).subs(Nb) / a ** 3)
fa = sp.simplify(EL(Lred, a).subs(Nb) / a ** 2)
H, Hdot = sp.symbols('H Hdot', real=True)
Sddot, qdot, lamdot = sp.symbols('Sddot qdot lamdot', real=True)
repl = {sp.Derivative(a, t): H * a, sp.Derivative(a, (t, 2)): (Hdot + H ** 2) * a,
        sp.Derivative(S, t): Sdot, sp.Derivative(S, (t, 2)): Sddot,
        sp.Derivative(q, t): qdot, sp.Derivative(lam, t): lamdot}
fN, fL, fq, fS, fa = (sp.simplify(sp.expand(e.subs(repl))) for e in (fN, fL, fq, fS, fa))

ok("B1  [lambda]: qdot + 3Hq - Gamma_bar == 0",
   sp.simplify(fL - (qdot + 3 * H * q - Gb(a))) == 0)
ok("B2  [q]: lamdot - gamma*Sdot - kappa_J*q == 0",
   sp.simplify(fq + (lamdot - gam * Sdot - kapJ * q)) == 0)

H2 = sp.solve(sp.Eq(fN, 0), H ** 2)[0]
qdot_s = sp.solve(sp.Eq(fL, 0), qdot)[0]
rho_B = sp.simplify((3 * H2 / (8 * sp.pi * GN)).subs(qdot, qdot_s))
rho_A = sp.simplify(mc / a ** 3 + resA["S"][0] + resA["J"][0] + resA["x"][0]
                    ).subs({qv: q, Sval: S})
ok("B3  rho fra T_mu_nu (Rute A) == rho fra Friedmann (Rute B)",
   sp.simplify(rho_B - rho_A) == 0, f"  rho = {sp.simplify(rho_B)}")
ok("B4  lambda*Gamma og lambda*Gamma'*rho_m faller UT av Friedmann",
   sp.simplify(sp.diff(rho_B, lam)) == 0)

Hd = sp.solve(sp.Eq(fa, 0), Hdot)[0]
p_B = sp.simplify((-rho_B - Hd / (4 * sp.pi * GN)).subs(H ** 2, 8 * sp.pi * GN * rho_B / 3))
pA = (resA["S"][1] + resA["J"][1] + resA["x"][1]
      - lam * sp.Derivative(Gb(a), a) * a / 3).subs({qv: q, Sval: S})
dp = sp.simplify(p_B - pA)
ok("B5  p_B - p_A == -(lamdot*q + lam*Gamma_bar)  [totalderivert]",
   sp.simplify(dp - (-(lamdot * q + Gb(a) * lam))) == 0,
   f"  p_B - p_A = {dp}")
ok("B6  ... dvs. -(1/a^3) d/dt(a^3 lam q)  (bruker Gamma = qdot+3Hq)",
   sp.simplify(dp.subs(Gb(a), qdot + 3 * H * q)
               + (lamdot * q + 3 * H * lam * q + lam * qdot)) == 0)

# --- KRAVET Q-UTVEKSLING
rho_m = mc / a ** 3
rhodot = -3 * H * rho_m
gp_times_rho = -a / 3 * sp.Derivative(Gb(a), a)
lhs = sp.simplify(rhodot + 3 * H * rho_m)
rhs = sp.simplify(-lam * (gp_times_rho / rho_m) * rhodot)
ok("C1  LHS (rho_mdot + 3H rho_m) == 0 for standard geometrisk stov", lhs == 0)
ok("C2  kravet LHS = RHS tvinger lambda*Gamma' == 0  (dvs. lambda = 0)",
   sp.solve(sp.Eq(lhs, rhs), lam) == [0])

# ---------------------------------------------------------------- numerisk
P0 = dict(kapS=1.0, kapJ=-1.0, gam=0.5, mS=1.0, S0=0.5, V0=0.5, G0=0.2, rho_c=1.0, mc=0.3)


def num(p, sigma_mode="A3", lam0=0.0, a_end=3.0, npts=500, rtol=1e-10, p_lambda=True):
    V = lambda s: p["V0"] + 0.5 * p["mS"] ** 2 * (s - p["S0"]) ** 2
    Vp = lambda s: p["mS"] ** 2 * (s - p["S0"])
    Gam = lambda r: p["G0"] * (r / p["rho_c"]) ** 1.5 / (1 + r / p["rho_c"])
    Gdr = lambda r: (p["G0"] * (1.5 * (r / p["rho_c"]) ** .5 * (1 + r / p["rho_c"])
                                - (r / p["rho_c"]) ** 1.5)
                     / (1 + r / p["rho_c"]) ** 2 / p["rho_c"])
    rho_of = lambda a_, S_, Sd_, q_: (p["mc"] / a_ ** 3 + .5 * p["kapS"] * Sd_ ** 2 + V(S_)
                                     - 1.5 * p["kapJ"] * q_ ** 2 - p["gam"] * Sd_ * q_)
    S_i, Sd_i, q_i = 0.6, 0.0, 0.0
    H_i = np.sqrt(rho_of(1.0, S_i, Sd_i, q_i))

    def rhs(tt, y):
        a_, H_, S_, Sd_, q_, lam_ = y
        rm = p["mc"] / a_ ** 3
        Sig = {"A3": Gam(rm), "konst": Gam(p["mc"]), "null": 0.0}[sigma_mode]
        pr = (.5 * p["kapS"] * Sd_ ** 2 - V(S_) + .5 * p["kapJ"] * q_ ** 2 + p["gam"] * Sd_ * q_)
        if p_lambda and sigma_mode != "null":
            pr += lam_ * rm * Gdr(rm)
        return [H_ * a_, -1.5 * (rho_of(a_, S_, Sd_, q_) + pr), Sd_,
                -3 * H_ * Sd_ - (Vp(S_) + p["gam"] * Sig) / p["kapS"],
                Sig - 3 * H_ * q_, p["gam"] * Sd_ + p["kapJ"] * q_]

    def ev(tt, y, *arg):
        return y[0] - a_end
    ev.terminal = True; ev.direction = 1
    sol = solve_ivp(rhs, (0, 500 / max(H_i, 1e-3)), [1.0, H_i, S_i, Sd_i, q_i, lam0],
                    method='DOP853', rtol=rtol, atol=1e-12, dense_output=True,
                    events=ev, max_step=1.0)
    ts = np.linspace(0, sol.t[-1], npts)
    ys = sol.sol(ts)
    r = [y[1] ** 2 - rho_of(y[0], y[2], y[3], y[4]) for y in ys.T]
    return max(abs(x) for x in r), ys[:, -1]


r_null, _ = num(dict(P0), "null")
r_a3, yend = num(dict(P0), "A3")
r_konst, _ = num(dict(P0), "konst")
ok("D1  Sigma = 0: Hamilton-skranken propagerer (restledd < 1e-9)", r_null < 1e-9, f"  {r_null:.3e}")
ok("D2  Sigma = Gamma(rho_m): skranken propagerer IKKE (restledd > 1e-6)", r_a3 > 1e-6, f"  {r_a3:.3e}")
ok("D3  Sigma = konst (ikke-A3): propagerer heller ikke", r_konst > 1e-6, f"  {r_konst:.3e}")
ok("D4  brudd/ren-forhold > 1e5", r_a3 / max(r_null, 1e-30) > 1e5,
   f"  ratio = {r_a3/max(r_null,1e-30):.2e}")

print("\n--- numerisk sammendrag ---")
for lab, p in (("kappa_J=-1 (kravd)", dict(P0)), ("kappa_J=+1", {**P0, "kapJ": 1.0})):
    V = lambda s: p["V0"] + 0.5 * p["mS"] ** 2 * (s - p["S0"]) ** 2
    rm = 0.3
    rho_J = -1.5 * p["kapJ"] * 0.0 ** 2
    print(f"  {lab}: rho_J = -3/2*kappa_J*q^2  -> fortegn {'+' if p['kapJ'] < 0 else '-'} for q!=0")

nfail = sum(1 for l in LOG if l.startswith("FAIL"))
open("b1b_pilot_test.log", "w").write("\n".join(LOG) + f"\n\n{nfail} FAIL av {len(LOG)}\n")
print(f"\n{nfail} FAIL av {len(LOG)}  -> b1b_pilot_test.log")
sys.exit(1 if nfail else 0)
