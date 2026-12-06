"""
MCP-05 pilot / GitHub issue #719 -- numerisk aktiv FLRW-test.
Tilstand: y = (a, H, S, Sdot, q, lambda).  H er DYNAMISK (Raychaudhuri).
Hamilton-skranken H^2 = rho palegges BARE ved t0 og MALES deretter.
Enheter: 8*pi*G/3 = 1  =>  8*pi*G = 3, 4*pi*G = 3/2 ;  rho_c = 1.
"""
import json
import numpy as np
from scipy.integrate import solve_ivp

P = dict(kapS=1.0, kapJ=-1.0, gam=0.5, mS=1.0, S0=0.5, V0=0.5, G0=0.2, rho_c=1.0, mc=0.3)


def V(S, p=P):
    return p["V0"] + 0.5 * p["mS"] ** 2 * (S - p["S0"]) ** 2


def Vp(S, p=P):
    return p["mS"] ** 2 * (S - p["S0"])


def Gam(rho, p=P):
    x = rho / p["rho_c"]
    return p["G0"] * x ** 1.5 / (1.0 + x)


def dGam_drho(rho, p=P):
    x = rho / p["rho_c"]
    return p["G0"] * (1.5 * x ** 0.5 * (1 + x) - x ** 1.5) / (1 + x) ** 2 / p["rho_c"]


def rho_of(a, S, Sd, q, p=P):
    return (p["mc"] / a ** 3 + 0.5 * p["kapS"] * Sd ** 2 + V(S, p)
            - 1.5 * p["kapJ"] * q ** 2 - p["gam"] * Sd * q)


def p_of(a, S, Sd, q, lam, const_pressure=True, p=P):
    rho_m = p["mc"] / a ** 3
    pr = 0.5 * p["kapS"] * Sd ** 2 - V(S, p) + 0.5 * p["kapJ"] * q ** 2 + p["gam"] * Sd * q
    if const_pressure and lam != 0.0:
        pr += lam * rho_m * dGam_drho(rho_m, p)
    return pr


def rhs(t, y, const_pressure=True, p=P):
    a, H, S, Sd, q, lam = y
    rho_m = p["mc"] / a ** 3
    G = Gam(rho_m, p)
    rho = rho_of(a, S, Sd, q, p)
    pr = p_of(a, S, Sd, q, lam, const_pressure, p)
    return [H * a, -1.5 * (rho + pr), Sd,
            -3 * H * Sd - (Vp(S, p) + p["gam"] * G) / p["kapS"],
            G - 3 * H * q,
            p["gam"] * Sd + p["kapJ"] * q]


def run(p, rtol=1e-10, atol=1e-12, a_end=3.0, lam0=1.0, const_pressure=True, npts=400):
    a0 = 1.0
    S_i, Sd_i, q_i = 0.6, 0.0, 0.0
    rho_i = rho_of(a0, S_i, Sd_i, q_i, p)
    H_i = np.sqrt(rho_i)                                   # skranken palagt HER
    y0 = [a0, H_i, S_i, Sd_i, q_i, lam0]

    def ev(t, y, *a):
        return y[0] - a_end
    ev.terminal = True
    ev.direction = 1
    sol = solve_ivp(rhs, (0.0, 500.0 / max(H_i, 1e-3)), y0, method='DOP853',
                    rtol=rtol, atol=atol, dense_output=True, events=ev,
                    args=(const_pressure, p), max_step=1.0)
    tend = sol.t_events[0][0] if sol.t_events[0].size else sol.t[-1]
    ts = np.linspace(0, tend, npts)
    ys = sol.sol(ts)
    rec = []
    for k, tk in enumerate(ts):
        a, H, S, Sd, q, lam = ys[:, k]
        rho = rho_of(a, S, Sd, q, p)
        pr = p_of(a, S, Sd, q, lam, const_pressure, p)
        rho_m = p["mc"] / a ** 3
        rho_J = -1.5 * p["kapJ"] * q ** 2
        rho_x = -p["gam"] * Sd * q
        lhs = -3 * H * rho_m                                # rho_mdot + 3H rho_m
        rhs_c = 3 * H * rho_m * lam * dGam_drho(rho_m, p)    # -lam Gam' rho_mdot
        rec.append(dict(t=tk, a=a, H=H, S=S, Sdot=Sd, q=q, lam=lam, rho=rho, p=pr,
                        rho_m=rho_m, rho_J=rho_J, rho_x=rho_x,
                        resid=H ** 2 - rho, claim_lhs=lhs, claim_rhs=rhs_c,
                        claim_gap=lhs - rhs_c))
    return sol, rec


def summarize(label, rec, extra=""):
    r0, rN = rec[0], rec[-1]
    return dict(label=label + extra,
                a_end=rN["a"],
                rho0=r0["rho"], rho_min=min(r["rho"] for r in rec),
                rho_J_min=min(r["rho_J"] for r in rec),
                resid0=r0["resid"],
                resid_absmax=max(abs(r["resid"]) for r in rec),
                resid_relmax=max(abs(r["resid"]) / max(abs(r["H"] ** 2), 1e-30) for r in rec),
                claim_gap_max=max(abs(r["claim_gap"]) for r in rec),
                claim_rhs_max=max(abs(r["claim_rhs"]) for r in rec),
                lam0=r0["lam"], lam_end=rN["lam"])


rows = []
print("=== A3-grenen: Sigma = Gamma(rho_m) ===")
for lab, lam0 in (("lam0=+1", 1.0), ("lam0=0", 0.0), ("lam0=-1", -1.0)):
    sol, rec = run(dict(P), lam0=lam0)
    s = summarize(lab, rec)
    rows.append(s)
    print(f"  {s['label']:>10}: a_end={s['a_end']:.3f}  rho0={s['rho0']:.4e}  "
          f"rho_min={s['rho_min']:.4e}")
    print(f"              |H^2-rho| maks = {s['resid_absmax']:.3e}  (rel {s['resid_relmax']:.2e})")
    print(f"              kravet |LHS-RHS| maks = {s['claim_gap_max']:.3e}   |RHS| maks = {s['claim_rhs_max']:.3e}")
    print(f"              lambda: {s['lam0']:.3f} -> {s['lam_end']:.3f} ;  rho_J min = {s['rho_J_min']:.3e}")

print("\n=== kappa_J fortegn (energipositivitet i J-sektoren) ===")
for lab, kJ in (("kappa_J=-1 (kravd)", -1.0), ("kappa_J=+1", +1.0)):
    pp = dict(P); pp["kapJ"] = kJ
    sol, rec = run(pp, lam0=0.0)
    s = summarize(lab, rec)
    rows.append(s)
    print(f"  {s['label']:>18}: rho0={s['rho0']:.4e}  rho_min={s['rho_min']:.4e}  rho_J min={s['rho_J_min']:.3e}")

print("\n=== sterkere kobling Gamma_0 = 2 (J-sektoren teller) ===")
pp = dict(P); pp["G0"] = 2.0
sol, rec = run(pp, lam0=0.0)
s = summarize("Gamma_0=2", rec)
rows.append(s)
print(f"  rho0={s['rho0']:.4e}  rho_min={s['rho_min']:.4e}  rho_J min={s['rho_J_min']:.3e}"
      f"  |H^2-rho| maks={s['resid_absmax']:.3e}")
print(f"  kravet |LHS-RHS| maks = {s['claim_gap_max']:.3e} ; |RHS| maks = {s['claim_rhs_max']:.3e}")

print("\n=== apen Sigma: Sigma = 0 (uavhengig av rho_m; ingen A3) ===")
sol, rec = run(dict(P), lam0=0.0, const_pressure=False)
s = summarize("apen Sigma", rec)
rows.append(s)
print(f"  a_end={s['a_end']:.3f}  |H^2-rho| maks={s['resid_absmax']:.3e}"
      f"  |LHS-RHS| maks={s['claim_gap_max']:.3e}")

print("\n=== toleransesveip (konvergens) ===")
for rt in (1e-6, 1e-8, 1e-10, 1e-12):
    sol, rec = run(dict(P), rtol=rt, atol=rt * 1e-2, lam0=0.0)
    print(f"  rtol={rt:.0e}: a_end={rec[-1]['a']:.10f}  S_end={rec[-1]['S']:.10f}"
          f"  q_end={rec[-1]['q']:.10e}  lam_end={rec[-1]['lam']:.10f}"
          f"  |resid|maks={max(abs(r['resid']) for r in rec):.3e}")

json.dump(rows, open("b1b_flrw_numerikk.json", "w"), indent=1, default=float)
print("\nskrev b1b_flrw_numerikk.json")
