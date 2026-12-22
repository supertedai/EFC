"""Reproduce the numbers in EFC_C_Ontological_Clarification_Ef_is_Consciousness_DRAFT_2026-12-21.md.

Illustrative models only. No EEG data are read. Run: python3 verify_efc_c_bridge.py
Requires NumPy and SciPy. Each check prints the computed value next to the value
written in the draft and fails loudly if they disagree at the printed precision.
"""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

FEIL = []


def sjekk(navn, verdi, skrevet, tol):
    ok = abs(verdi - skrevet) <= tol
    print(f"{'OK ' if ok else 'AVVIK'} {navn}: beregnet {verdi:.8f}  skrevet {skrevet}")
    if not ok:
        FEIL.append(navn)


def f(x, g):
    return x * (1 - np.exp(-g * x))


def fp(x, g):
    return 1 - np.exp(-g * x) + g * x * np.exp(-g * x)


# 7.1 Eq. (9) misprint
w, k, g = 0.5, 0.4, 1.0
x = w * k
trykt = k * (1 - np.exp(-g * x))
rettet = k * fp(x, g)
h = 1e-6
sentrert = (f((w + h) * k, g) - f((w - h) * k, g)) / (2 * h)
sjekk("dC/dw trykt Eq.9", trykt, 0.07250770, 5e-9)
sjekk("dC/dw rettet", rettet, 0.13800616, 5e-9)
sjekk("dC/dw sentrert differanse", sentrert, 0.13800616, 5e-8)

# 7.1 steady state of the demo
for wi in (0.5, 0.6, 0.7, 0.8, 0.9):
    kstar = 0.5 / (1.0 * wi)
    sjekk(f"C* ved w={wi}", f(wi * kstar, 5.0), 0.45895750, 5e-9)

# 7.2 instantaneous return: J0/mu = x - beta f(x)
sjekk("maks f' = 1+e^-2 ved gamma x = 2", fp(2.0, 1.0), 1 + np.exp(-2), 1e-12)


def folds_instant(beta, g):
    # folds where 1 - beta f'(x) = 0; f' rises to its max at gamma x = 2, then falls to 1
    d = lambda x: 1 - beta * fp(x, g)
    x1 = brentq(d, 1e-9, 2.0 / g)
    x2 = brentq(d, 2.0 / g, 50.0 / g)
    q = lambda x: x - beta * f(x, g)
    return q(x1), q(x2)  # rising switch = local max, falling switch = local min


opp, ned = folds_instant(0.95, 5.0)
sjekk("momentan retur, stigende (J0, mu=1)", opp, 0.080695, 5e-7)
sjekk("momentan retur, fallende (J0, mu=1)", ned, 0.053906, 5e-7)
sjekk("Hermes-plan u stigende (J0/mu=0.1u)", opp / 0.1, 0.806946, 5e-6)
sjekk("Hermes-plan u fallende", ned / 0.1, 0.539058, 5e-6)

# Hermes example at u = 0.673: mu=1+u, w=0.5+0.25u, a=0.95 mu, J0=0.1 u mu, gamma=5
u = 0.673
q = lambda x: x - 0.95 * f(x, 5.0) - 0.1 * u
grid = np.linspace(1e-6, 3.0, 300001)
s = np.sign(q(grid))
rot = [brentq(q, grid[i], grid[i + 1]) for i in np.nonzero(s[:-1] * s[1:] < 0)[0]]
for r, skrevet in zip(rot, (0.115269, 0.453445, 1.310476)):
    sjekk(f"Hermes likevekt x", r, skrevet, 5e-7)
sjekk("antall likevekter", len(rot), 3, 0)
sjekk("uten retur x = 0.1u", 0.1 * u, 0.06730, 5e-6)
# stability: dx/dt sign is -(mu w) q(x) at fixed w, so stable where q' > 0
qp = lambda x: 1 - 0.95 * fp(x, 5.0)
stab = [bool(qp(r) > 0) for r in rot]
print("     stabilitet (q'>0 er stabil):", stab)
sjekk("Hermes: ytre stabile, midtre ustabil", float(stab == [True, False, True]), 1.0, 0)

# 7.2 delayed, saturating return
H = lambda x: x * x / (0.04 + x * x)
Hp = lambda x: 2 * x * 0.04 / (0.04 + x * x) ** 2
mu = lambda u: 1.04 - 0.08 * u


def F(x, u, a):
    return 0.01 + 0.04 * u + a * H(x) - mu(u) * x


def folds_delayed(a):
    # solve F = 0 and a H'(x) = mu(u) jointly; F is linear in u
    def u_of_x(x):
        return (0.01 + a * H(x) - 1.04 * x) / (-0.04 - 0.08 * x)

    def gap(x):
        return a * Hp(x) - mu(u_of_x(x))

    xs = np.linspace(1e-4, 1.0, 200001)
    gs = gap(xs)
    idx = np.nonzero(gs[:-1] * gs[1:] < 0)[0]
    return sorted(u_of_x(brentq(gap, xs[i], xs[i + 1])) for i in idx)


ned36, opp36 = folds_delayed(0.36)
sjekk("forsinket a=0.36 stigende u", opp36, 0.515631, 5e-7)
sjekk("forsinket a=0.36 fallende u", ned36, 0.294251, 5e-7)
for a, (so, sn) in ((0.34, (0.56736, 0.44905)), (0.38, (0.47125, 0.13092))):
    n, o = folds_delayed(a)
    sjekk(f"forsinket a={a} stigende", o, so, 5e-6)
    sjekk(f"forsinket a={a} fallende", n, sn, 5e-6)


def roots_delayed(u, a):
    xs = np.linspace(0.0, 1.5, 300001)
    v = F(xs, u, a)
    return [brentq(lambda x: F(x, u, a), xs[i], xs[i + 1]) for i in np.nonzero(v[:-1] * v[1:] < 0)[0]]


for a, skrevet in ((0.0, [0.025794]), (0.20, [0.030224]), (0.36, [0.038653, 0.117916, 0.226367])):
    r = roots_delayed(0.4, a)
    sjekk(f"likevekter ved u=0.4, a={a}: antall", len(r), len(skrevet), 0)
    for ri, si in zip(r, skrevet):
        sjekk(f"  x", ri, si, 5e-7)

# eigenvalue claim: at fixed w the (x,z) block has determinant w[mu - aH']/2
fortegn = []
for ri in roots_delayed(0.4, 0.36):
    d = mu(0.4) - 0.36 * Hp(ri)
    fortegn.append(d > 0)
    print(f"     x={ri:.6f}: mu-aH' = {d:+.5f} ({'stabil' if d > 0 else 'ustabil'})")
sjekk("forsinket a=0.36: ytre stabile, midtre ustabil", float(fortegn == [True, False, True]), 1.0, 0)


def rhs(t, y, a, ufun):
    w, k, z = y
    uu = ufun(t)
    x = w * k
    return [0.50 + 0.40 * uu - w, 0.01 + 0.04 * uu + a * z - mu(uu) * w * k, (H(x) - z) / 2]


def sweep_area(a, T, method="LSODA", n=30001):
    up = lambda t: min(max(t / T, 0.0), 1.0)
    dn = lambda t: min(max(1 - t / T, 0.0), 1.0)
    w0 = 0.5
    x0 = roots_delayed(0.0, a)[0]
    y0 = [w0, x0 / w0, H(x0)]
    te = np.linspace(0, T, n)
    s1 = solve_ivp(rhs, (0, T), y0, t_eval=te, args=(a, up), method=method, rtol=1e-10, atol=1e-12)
    s2 = solve_ivp(rhs, (0, T), s1.y[:, -1], t_eval=te, args=(a, dn), method=method, rtol=1e-10, atol=1e-12)
    us = te / T
    xu = s1.y[0] * s1.y[1]
    xd = (s2.y[0] * s2.y[1])[::-1]
    return np.trapz(np.abs(xu - xd), us), xu


print("     sløyfeareal (dette tar litt tid):")
for a, (s300, s3e5) in ((0.0, (0.000255, 0.00000026)), (0.20, (0.001461, 0.00000157)), (0.36, (0.110884, 0.041393))):
    a300, _ = sweep_area(a, 300.0)
    a3e5, _ = sweep_area(a, 300000.0)
    sjekk(f"areal a={a} T=300", a300, s300, 5e-7)
    sjekk(f"areal a={a} T=300000", a3e5, s3e5, max(5e-9, 0.05 * s3e5) if a < 0.3 else 5e-7)

_, x_l = sweep_area(0.36, 3000.0, "LSODA")
_, x_r = sweep_area(0.36, 3000.0, "Radau")
avvik = float(np.max(np.abs(x_l - x_r)))
print(f"     LSODA mot Radau, 3000-enheters sveip a=0.36: maks |dx| = {avvik:.2e} (skrevet < 7e-9)")
sjekk("LSODA mot Radau innenfor 7e-9", float(avvik < 7e-9), 1.0, 0)

# Section 8: crossed preparations, initial slope of k
u, w, x, a = 0.4, 0.66, 0.12, 0.36
k = x / w
base = 0.01 + 0.04 * u - mu(u) * w * k
for z, skrevet in ((0.2, -0.02296), (0.8, 0.19304)):
    sjekk(f"startstigning med minne {z}", base + a * z, skrevet, 5e-6)
sjekk("momentan retur", base + a * f(x, 5.0), -0.07547, 5e-6)
sjekk("kontrast a(0.8-0.2)", a * 0.6, 0.216, 1e-12)
sjekk("avlesning lav gren gamma=5", f(0.038653, 5.0), 0.006793, 5e-7)
sjekk("avlesning høy gren gamma=5", f(0.226367, 5.0), 0.153377, 5e-6)

print()
print("ALT STEMMER" if not FEIL else f"{len(FEIL)} AVVIK: {FEIL}")
raise SystemExit(1 if FEIL else 0)
