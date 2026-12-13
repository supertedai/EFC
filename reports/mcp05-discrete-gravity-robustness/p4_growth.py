"""P4 — the linear growth ODE behind the sealed prediction.

The paper (DOI 10.6084/m9.figshare.31348411, sect. 6, eq. 16) states

    delta_ddot + 2 H(a) delta_dot - (3/2) Omega_m H0^2 (1+z)^3 delta = 0     (16)

"solved with the modified H(a)" for "the background modification derived from
the same Lambda-locked coupling (with beta = 0.08, background channel only, no
Poisson modification)", and reports

    sigma8 = 0.805,  f sigma8(z=0.51) = 0.463,  eps0 = 0.8 %

against a LambdaCDM row of (0.811, 0.473).  P4 is the sealed prediction that
eps0 lies in 0.5-1.0 %.

`src/growth_check.py:background_modified()` returns that triple as a literal and
integrates nothing; `lcdm_baseline()` also returns literals.

What is missing is not only the integration.  Neither the paper nor
`data/parameters.json` defines

  * what `beta = 0.08` multiplies, or
  * what the modification of `H(a)` is.

Sect. 4 (eq. 7-10) introduces a *static* bulk term and a screening length; no
background expansion rate is derived from it.  So there is no specified
H(a) to integrate with.  This module therefore does two separate things:

  1. It integrates eq. (16) exactly as written, with mu_growth = 1 (the
     declared "no Poisson modification").  With an unmodified H this *is*
     LambdaCDM, so eps0 = 0 identically -- and the module verifies that the
     integrator reproduces the paper's own LambdaCDM row, so eps0 = 0 is a
     property of the equation and not of the code.
  2. It then asks the well-posed substitute question: for an explicit family of
     background modifications `H^2 -> H^2 [1 + beta X(a)]`, what eps0 does
     beta = 0.08 produce, and what modification amplitude is *required* to
     reach eps0 = 0.5-1.0 %?  Each family member is an ansatz, labelled as such.
     None of them is the paper's, because the paper's is not stated.

No parameter is fitted.  Every number below is an integration output.
"""
from __future__ import annotations

import argparse
import json
import math
import os

import numpy as np
from scipy.integrate import solve_ivp

HERE = os.path.dirname(os.path.abspath(__file__))

# Planck 2018 baseline, as used by both the paper and the package.
OMEGA_M = 0.315
OMEGA_L = 1.0 - OMEGA_M
H0 = 67.4          # km/s/Mpc
SIGMA8_LCDM = 0.811
Z_BOSS = 0.51


# --------------------------------------------------------------------------
# background
# --------------------------------------------------------------------------
def e2_lcdm(a, om=OMEGA_M, ol=OMEGA_L):
    """(H/H0)^2 for LambdaCDM."""
    return om * a ** -3 + ol


def e2_modified(a, beta, family, om=OMEGA_M, ol=OMEGA_L):
    """(H/H0)^2 with an explicit background modification of amplitude beta.

    ``family`` says *what* beta multiplies.  These are the candidate readings of
    an undefined multiplicative constant; they are not claims about the paper.

    ``extra_lambda``   H^2 = H0^2 [ om a^-3 + ol (1 + beta) ]      (extra vacuum)
    ``times_total``    H^2 = H0^2 [ om a^-3 + ol ] (1 + beta)      (uniform rescale)
    ``times_ol_a``     H^2 = H0^2 [ om a^-3 + ol (1 + beta * Om_L(a)) ]
    ``times_late``     H^2 = H0^2 [ om a^-3 + ol ] (1 + beta * Om_L(a))
    ``times_matter``   H^2 = H0^2 [ om a^-3 + ol ] (1 + beta * Om_m(a))

    with ``Om_L(a) = ol / (om a^-3 + ol)`` and ``Om_m(a) = 1 - Om_L(a)``.
    """
    f_ol = ol / (om * a ** -3 + ol)      # Om_L(a), the vacuum fraction
    f_m = (om * a ** -3) / (om * a ** -3 + ol)
    if family == "none":
        return e2_lcdm(a, om, ol)
    if family == "extra_lambda":
        return om * a ** -3 + ol * (1.0 + beta)
    if family == "times_total":
        return e2_lcdm(a, om, ol) * (1.0 + beta)
    if family == "times_ol_a":
        return om * a ** -3 + ol * (1.0 + beta * f_ol)
    if family == "times_late":
        return e2_lcdm(a, om, ol) * (1.0 + beta * f_ol)
    if family == "times_matter":
        return e2_lcdm(a, om, ol) * (1.0 + beta * f_m)
    raise ValueError(family)


# --------------------------------------------------------------------------
# growth ODE
# --------------------------------------------------------------------------
def growth(beta=0.0, family="none", om=OMEGA_M, ol=OMEGA_L, mu_growth=1.0,
           a_start=1e-3, a_end=1.0, source_om_modified=False, rtol=1e-10):
    """Integrate  delta'' + (2 + H'/H) delta' - (3/2) Om(a) mu delta = 0.

    Primes are d/d ln a.  ``mu_growth = 1`` is the paper's "no Poisson
    modification".  ``Om(a)`` in the source term is `om a^-3 / (H/H0)^2`; with
    ``source_om_modified`` the *modified* H enters that ratio, otherwise the
    LambdaCDM denominator is used (the paper writes the source as
    `(3/2) Om H0^2 a^-3`, i.e. the LambdaCDM Omega_m(a); the two readings differ
    only at second order in beta, and the difference is reported).
    """
    def e2(a):
        return e2_modified(a, beta, family, om, ol)

    def h2_for_om(a):
        return e2(a) if source_om_modified else e2_lcdm(a, om, ol)

    def hprime_over_h(a):
        # d ln H / d ln a = -(3/2) om a^-3 / (H/H0)^2   (for any H^2 = sum of a^-n)
        return -1.5 * om * a ** -3 / e2(a)

    def rhs(x, y):
        a = math.exp(x)
        d, dp = y
        om_a = om * a ** -3 / h2_for_om(a)
        dd = -(2.0 + hprime_over_h(a)) * dp + 1.5 * om_a * mu_growth * d
        return [dp, dd]

    # matter-era initial condition: delta = a, delta' = a
    y0 = [a_start, a_start]
    sol = solve_ivp(rhs, (math.log(a_start), math.log(a_end)), y0,
                    method="DOP853", rtol=rtol, atol=1e-14, dense_output=True)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol


def growth_at(sol, a):
    """(D, f) from the solution, normalised so D(a_start) = a_start."""
    x = math.log(a)
    d, dp = sol.sol(x)
    return float(d), float(dp / d)


def report_point(beta=0.0, family="none", **kw):
    sol = growth(beta=beta, family=family, **kw)
    d0, f0 = growth_at(sol, 1.0)
    a51 = 1.0 / (1.0 + Z_BOSS)
    d51, f51 = growth_at(sol, a51)
    return {"beta": beta, "family": family,
            "D0": d0, "f0": f0, "D51": d51, "f51": f51}


def eps_of(model, lcdm, z):
    """Total growth suppression 1 - D_mod/D_LCDM at redshift z (exact fraction)."""
    a = 1.0 / (1.0 + z)
    return 1.0 - model["D_at"](a) / lcdm["D_at"](a)


def scenario(beta, family, om=OMEGA_M, ol=OMEGA_L, mu_growth=1.0, **kw):
    """One model: sigma8(0), f sigma8(z=0.51) and eps at z=0 and z=0.51."""
    sol = growth(beta=beta, family=family, om=om, ol=ol, mu_growth=mu_growth, **kw)
    d_at = lambda a: float(sol.sol(math.log(a))[0])
    f_at = lambda a: float(sol.sol(math.log(a))[1] / sol.sol(math.log(a))[0])
    ref = growth(beta=0.0, family="none", om=om, ol=ol, mu_growth=1.0, **kw)
    d_ref = lambda a: float(ref.sol(math.log(a))[0])
    f_ref = lambda a: float(ref.sol(math.log(a))[1] / ref.sol(math.log(a))[0])

    D0 = d_at(1.0)
    a51 = 1.0 / (1.0 + Z_BOSS)
    sigma8_0 = SIGMA8_LCDM * D0 / d_ref(1.0)
    sigma8_51 = SIGMA8_LCDM * d_at(a51) / d_ref(1.0)
    fs8_51 = f_at(a51) * sigma8_51
    fs8_51_lcdm = f_ref(a51) * SIGMA8_LCDM * d_ref(a51) / d_ref(1.0)
    return {
        "beta": beta, "family": family, "mu_growth": mu_growth,
        "sigma8_0": sigma8_0,
        "fsigma8_051": fs8_51,
        "f_051": f_at(a51),
        "eps_z0": 1.0 - d_at(1.0) / d_ref(1.0),
        "eps_z051": 1.0 - d_at(a51) / d_ref(a51),
        "lcdm_sigma8_0": SIGMA8_LCDM,
        "lcdm_fsigma8_051": fs8_51_lcdm,
        "lcdm_f_051": f_ref(a51),
        "ratio_sigma8": sigma8_0 / SIGMA8_LCDM,
        "ratio_fsigma8": fs8_51 / fs8_51_lcdm,
        "_D_at": d_at, "_D_ref": d_ref,
    }


# --------------------------------------------------------------------------
# stages
# --------------------------------------------------------------------------
def stage_baseline(out):
    """Does the integrator reproduce the paper's own LambdaCDM row?"""
    s = scenario(0.0, "none")
    row = {k: v for k, v in s.items() if not k.startswith("_")}
    row["paper_lcdm"] = {"sigma8": 0.811, "fsigma8_051": 0.473,
                         "source": "sect. 6 table, data/kill_test_results.json"}
    row["dev_fsigma8_vs_paper"] = s["fsigma8_051"] / 0.473 - 1.0
    out["baseline_lcdm"] = row
    print(f"  LambdaCDM: sigma8={s['sigma8_0']:.4f} fsigma8(0.51)={s['fsigma8_051']:.4f} "
          f"(paper 0.473, dev {100*row['dev_fsigma8_vs_paper']:+.2f}%)")

    # sanity: is the integrator's answer stable under tolerance and a_start?
    conv = []
    for rtol, a0 in ((1e-8, 1e-2), (1e-10, 1e-3), (1e-12, 1e-4)):
        t = scenario(0.0, "none", rtol=rtol, a_start=a0)
        conv.append({"rtol": rtol, "a_start": a0, "fsigma8_051": t["fsigma8_051"]})
    out["baseline_convergence"] = conv
    spread = max(c["fsigma8_051"] for c in conv) - min(c["fsigma8_051"] for c in conv)
    out["baseline_convergence_spread"] = spread
    print(f"  convergence spread over rtol 1e-8..1e-12 and a_start 1e-2..1e-4: {spread:.2e}")


def stage_as_written(out):
    """eq. (16) exactly: mu_growth = 1, H unmodified.  eps0 must be exactly 0."""
    s = scenario(0.0, "none")
    out["eq16_as_written"] = {
        "eps_z0": s["eps_z0"], "eps_z051": s["eps_z051"],
        "note": "mu_growth=1 and H=LambdaCDM => the equation is LambdaCDM's; "
                "eps0 = 0 to integrator precision",
    }
    print(f"  eq.(16) as written: eps0(z=0)={s['eps_z0']:.3e} eps(z=0.51)={s['eps_z051']:.3e}")


def stage_families(out, betas=(0.02, 0.04, 0.08, 0.12, 0.16)):
    """eps0 for each candidate reading of beta, at several amplitudes."""
    fams = ("extra_lambda", "times_total", "times_ol_a", "times_late", "times_matter")
    rows = []
    for fam in fams:
        for b in betas:
            s = scenario(b, fam)
            rows.append({k: v for k, v in s.items() if not k.startswith("_")})
        print(f"  {fam:<14} " + "  ".join(
            f"b={r['beta']:g}:{100*r['eps_z0']:+.2f}%" for r in rows[-len(betas):]))
    out["families"] = {"betas": list(betas), "rows": rows}


def stage_required(out, targets=(0.005, 0.008, 0.010), fams=("extra_lambda", "times_total", "times_late")):
    """The inverse question: what amplitude is needed for eps0 = target?"""
    rows = []
    for fam in fams:
        for target in targets:
            lo, hi = 0.0, 5.0
            flo = scenario(lo, fam)["eps_z0"] - target
            fhi = scenario(hi, fam)["eps_z0"] - target
            if flo * fhi > 0:
                rows.append({"family": fam, "target": target, "beta_required": None,
                             "note": "not bracketed in 0 <= beta <= 5"})
                continue
            for _ in range(60):
                mid = 0.5 * (lo + hi)
                fm = scenario(mid, fam)["eps_z0"] - target
                if fm * flo <= 0:
                    hi, fhi = mid, fm
                else:
                    lo, flo = mid, fm
            rows.append({"family": fam, "target": target, "beta_required": 0.5 * (lo + hi)})
            print(f"  {fam:<14} eps0={100*target:.1f}% needs beta={rows[-1]['beta_required']:.4f}")
    out["required_amplitude"] = {"rows": rows,
                                 "note": "beta_required solves eps_z0(beta) = target for that family"}


def stage_internal_consistency(out):
    """Is the paper's own (sigma8, f sigma8) pair reachable by a background-only
    modification?  A background modification suppresses D more at late times, so
    eps(z=0.51) < eps(z=0); the table has 2.1% at z=0.51 against 0.74% at z=0.
    """
    rows = []
    for fam in ("extra_lambda", "times_total", "times_late", "times_matter"):
        for b in (0.08, 0.16, 0.32, 0.64):
            s = scenario(b, fam)
            rows.append({"family": fam, "beta": b,
                         "eps_z0": s["eps_z0"], "eps_z051": s["eps_z051"],
                         "ratio_sigma8": s["ratio_sigma8"],
                         "ratio_fsigma8": s["ratio_fsigma8"],
                         "suppression_ratio_051_over_0": s["eps_z051"] / s["eps_z0"] if s["eps_z0"] else None})
    out["internal_consistency"] = {
        "rows": rows,
        "paper_table": {"sigma8_ratio": 0.805 / 0.811, "fsigma8_ratio": 0.463 / 0.473,
                        "eps0_declared": 0.008},
        "note": "for any background-only modification eps(z=0.51) < eps(z=0); check whether "
                "the paper's f sigma8 ratio (0.979) is compatible with its sigma8 ratio (0.993)",
    }
    t = out["internal_consistency"]["paper_table"]
    print(f"  paper table: sigma8 ratio {t['sigma8_ratio']:.4f} ({100*(1-t['sigma8_ratio']):.2f}% suppression) "
          f"vs fsigma8 ratio {t['fsigma8_ratio']:.4f} ({100*(1-t['fsigma8_ratio']):.2f}%)")


def stage_sensitivity(out):
    """Omega_m and the source-term reading: how much do they move eps0?"""
    rows = []
    for om in (0.30, 0.315, 0.33):
        for smod in (False, True):
            s = scenario(0.08, "times_late", om=om, ol=1.0 - om, source_om_modified=smod)
            rows.append({"om": om, "source_om_modified": smod,
                         "eps_z0": s["eps_z0"], "fsigma8_051": s["fsigma8_051"]})
    out["sensitivity"] = rows
    print("  Omega_m 0.30/0.315/0.33 x source reading: eps0 = " +
          " ".join(f"{100*r['eps_z0']:.3f}%" for r in rows))


def stage_mu_channel(out):
    """What the *disabled* channel would do: mu_growth = 1 + delta.

    delta > 0 enhances growth (eps0 < 0); a suppression needs delta < 0, i.e. the
    "mu(a) < 1 channel" the paper declares disabled.  Both are measured, and the
    required delta for the sealed band is solved for.
    """
    rows = []
    for dmu in (1e-4, 3e-4, 1e-3, 3e-3, 1e-2, -1e-3, -3e-3):
        s = scenario(0.0, "none", mu_growth=1.0 + dmu)
        rows.append({"mu_growth": 1.0 + dmu, "eps_z0": s["eps_z0"],
                     "sigma8_0": s["sigma8_0"]})
    out["mu_channel_sensitivity"] = rows
    print("  Poisson-channel mu-1 = 1e-4..1e-2, -1e-3, -3e-3: eps0 = " +
          " ".join(f"{100*r['eps_z0']:.2f}%" for r in rows))

    req = []
    for target in (0.005, 0.008, 0.010):
        a, b = 1e-6, 0.2
        for _ in range(80):
            mid = 0.5 * (a + b)
            if scenario(0.0, "none", mu_growth=1.0 - mid)["eps_z0"] < target:
                a = mid
            else:
                b = mid
        req.append({"eps_target": target, "mu_minus_1_required": -0.5 * (a + b)})
        print(f"  eps0={100*target:.1f}% needs mu_growth-1 = {req[-1]['mu_minus_1_required']:.5f}")
    out["mu_channel_required"] = req


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "results_p4.json"))
    args = ap.parse_args()
    out = {"what": "P4 growth check, re-derived from eq. (16)",
           "paper_claim": {"sigma8": 0.805, "fsigma8_051": 0.463, "eps0": 0.008,
                           "beta": 0.08, "beta_definition": None,
                           "H_modification": None,
                           "p4_band": [0.005, 0.010]},
           "cosmology": {"Omega_m": OMEGA_M, "Omega_L": OMEGA_L, "H0": H0,
                         "sigma8_lcdm": SIGMA8_LCDM, "z_boss": Z_BOSS}}
    print("stage: baseline")
    stage_baseline(out)
    print("stage: eq (16) as written")
    stage_as_written(out)
    print("stage: families")
    stage_families(out)
    print("stage: required amplitude")
    stage_required(out)
    print("stage: internal consistency")
    stage_internal_consistency(out)
    print("stage: sensitivity")
    stage_sensitivity(out)
    print("stage: Poisson-channel sensitivity")
    stage_mu_channel(out)
    json.dump(out, open(args.out, "w"), indent=1)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
