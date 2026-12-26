#!/usr/bin/env python3
"""Run trusted bridge code against local synthetic inputs. Never promotes evidence.

The checked-out bank, bridge modules and parameter fixtures must belong to
the same revision. Only BROER determines which classes get imported.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts"), str(ROOT / "scripts/maintenance")]

from atlas_contracts import (  # noqa: E402
    CALCULATIONS, CONDITIONAL_METHODS, ENGINE_OUTPUTS, SCOPE_FILE, engine_view,
    scope_method, validate_relations,
)
from atlas_probes_balance import PROBES as BALANCE  # noqa: E402
from atlas_probes_biology import PROBES as BIOLOGY  # noqa: E402
from atlas_probes_conditional import PROBES as CONDITIONAL  # noqa: E402
from atlas_probes_cosmos import PROBES as COSMOS, mu_unit_audit  # noqa: E402
from atlas_probes_physical import PROBES as PHYSICAL  # noqa: E402
from atlas_probes_release import PROBES as RELEASE  # noqa: E402
import efc_bro_konvensjon as convention  # noqa: E402
import efc_bro_synk as sync  # noqa: E402


# Coordinates for smoke tests. Parameter values belong to the fixtures in BROER.
_COORDS = {
    "cluster": [1e13, 1e14, 1e15],
    "efc_background": [0., .5, 1., 2.],
    "enerflyt": [[100, 90], [90, 100]],
    "grid_mikro": [.1, 1., 3.],
    "growth": [0., .5, 1., 2.],
    "hubble": [0., .5, 1., 2.],
    "jordskjelv": [1e6, 4e6, 6e6],
    "kleiber": [1e-3, 1., 70., 4000.],
    "klima": [.15, .25, .3],
    "lensing": [.5, 1., 3.],
    "mu_kz": [[.7, .1], [.9, .2]],
    "oekonomi": [1, 3, 6],
    "orbital": [[384400000, .0549], [1e8, .2]],
    "romvaer": [[-8., 450.], [-2., 600.]],
    "rotation": [1, 5, 10, 20],
    "samfunn": [[.3, .1], [.1, .2]],
    "solar_flare": [.1, .4, .7],
    "tidevann": [3.844e8, 5e8],
    "transient": [1e30, 3e30, 5e30],
    "water": [273.16, 300, 373.15],
}
_STUBS = {"cluster", "lensing"}


def _expansion(engine, params):
    """Test the H(z) observable independently of the solver's internal E array."""
    from efc_inference.engine.efc_background import gamma_of_rho, gamma_prime_of_rho

    z = np.array([0., .5, 1., 2.])
    p = dict(params, H0=67., alpha=0., gamma0=0., V0=None,
             phi0=0., phi_dot0=0., lam0=0., lam_dot0=0.)
    expected = p["H0"] * np.sqrt(p["Omega_m"] * (1 + z)**3 + 1 - p["Omega_m"])
    if not np.allclose(engine.compute(p, z), expected, rtol=1e-8, atol=0):
        raise ValueError("H(z) violates the flat zero-coupling limit or output scale")

    # Check the local derivative and separately activate both couplings
    # in the public H(z) interface. At flat closure, eq. 7 fixes E'(0).
    p.update(alpha=.04, gamma0=.05, omega_crit=3., nonminimal_sign=1.)
    x = p["Omega_m"] / p["omega_crit"]
    g = p["gamma0"]
    if (not np.isclose(gamma_of_rho(g, x), g * x / (1 + x), rtol=1e-10, atol=0)
            or not np.isclose(gamma_prime_of_rho(g, x), g / (1 + x)**2, rtol=1e-10, atol=0)):
        raise ValueError("Gamma or its local derivative differs from the contract")
    h = 1e-4
    y = engine.compute(p, np.array([0., h, 2*h])) / p["H0"]
    slope = (-3*y[0] + 4*y[1] - y[2]) / (2*h)
    predicted = (3*p["Omega_m"] - p["alpha"]*g*x/(1+x)) / 2
    if not np.isclose(slope, predicted, rtol=0, atol=1e-8):
        raise ValueError("H(z) violates the active initial slope")
    if not np.isnan(engine.compute(dict(p, omega_crit=p["Omega_m"]), z)).all():
        raise ValueError("H(z) returned values at the closed density wall")
    return {"initial_slope_error": float(abs(slope - predicted))}


def _vapour_boundary(engine, params):
    """Check P_sat in Pa against a separate integral on each subinterval."""
    t = np.array([273.16, 295., 335., 373.15])
    y = np.asarray(engine.compute(params, np.r_[273.159, t, 373.151]))
    if y.shape != (6,) or not np.isnan(y[[0, -1]]).all():
        raise ValueError("P_sat must reject extrapolation")
    pressure = y[1:-1]
    if (not np.isfinite(pressure).all() or pressure[0] != 611.657
            or not np.all(np.diff(pressure) > 0)):
        raise ValueError("P_sat failed the Pa anchor or monotonicity check")

    # The engine integrates from the triple point using a trapezoidal rule.
    # Compare adjacent ratios with Gauss-Legendre quadrature, using the
    # reference constants independently of the engine's parameter mapping.
    x, weights = np.polynomial.legendre.leggauss(8)
    half = np.diff(t) / 2
    temp = t[:-1, None] + half[:, None] * (1 + x)
    latent = 2.257e6 * ((647.096 - temp) / (647.096 - 373.15))**0.33
    integral = half * ((latent / (461.5 * temp**2)) @ weights)
    error = np.max(np.abs(np.diff(np.log(pressure)) - integral))
    if not error < 2e-6:
        raise ValueError("P_sat violates the reference Clausius-Clapeyron integral")
    return {"max_log_pressure_ratio_error": float(error)}


# One executable physical check per allowed pair. New entries require review.
_CHECKS = {("efc.lag_d", "efc.efc_background_engine"): _expansion}


def _smoke(module, engine, params):
    coords = (np.arange(len(params["v_series"]), dtype=float) if module == "victron"
              else np.asarray(_COORDS[module], dtype=float))

    def run(p):
        y = np.asarray(engine.compute(p, coords.copy()))
        if y.shape != (len(coords),) or not np.isfinite(y).all():
            raise ValueError(f"{module}: unexpected shape or non-finite synthetic result")
        return y.copy()

    if module in _STUBS:
        try:
            run(params)
        except NotImplementedError:
            return {"status": "blocked_stub"}
        raise ValueError(f"{module}: review the new implementation before enabling it")

    y = run(params)
    if not np.array_equal(y, run(params)):
        raise ValueError(f"{module}: non-repeatable synthetic result")
    if module == "rotation":
        if engine.last_branch != "efc_core":
            raise ValueError("rotation: unexpected fallback")
        blind = []
        for name in engine.REQUIRED_PARAMS:
            changed = run({**params, name: params[name] * 2})
            if engine.last_branch == "efc_core" and np.array_equal(y, changed):
                blind.append(name)
        if len(blind) != 4:
            raise ValueError("rotation: parameter response changed, review before fitting")
        return {"status": "blocked_parameter_blind", "branch": engine.last_branch,
                "insensitive": blind}
    return {"status": "smoke_only"}


PROBES = {**BALANCE, **BIOLOGY, **COSMOS, **PHYSICAL, **RELEASE, **CONDITIONAL}


def load_scopes():
    scopes = json.loads((ROOT / SCOPE_FILE).read_text(encoding="utf-8"))
    targets = {key for key, (path, _, _) in sync.BROER.items()
               if Path(path).stem != "efc_background"}
    modules = {Path(sync.BROER[key][0]).stem for key in targets}
    if (scopes.keys() != targets or PROBES.keys() != modules
            or ENGINE_OUTPUTS.keys() != modules or len(targets) != len(modules)):
        raise ValueError("Local scopes, engine bridges and numerical probes differ")
    return scopes


def check_local(node, spec, engine, params):
    """Run the node's reviewed implementation checks without creating an edge."""
    view = engine_view(node, spec)
    target = node["id"]
    path, cls, _ = sync.BROER[target]
    module = Path(path).stem
    if (spec["module"] != module or spec["source"] != f"{path}#{cls}.{scope_method(module)}"
            or type(engine).__name__ != cls
            or type(engine).__module__ != f"efc_inference.engine.{module}"):
        raise ValueError(f"{target}: mismatched implementation")
    rows = PROBES[module](engine, params)
    if (not isinstance(rows, list) or [r["name"] for r in rows] != spec["cases"]
            or not any(r["kind"] == "numeric" for r in rows)):
        raise ValueError(f"{target}: incomplete numerical checks")
    # Keep the default interface and the narrower operation in separate fields.
    status = {"mu_kz": "blocked_units", "rotation": "blocked_parameter_blind",
              "cluster": "blocked_stub", "lensing": "blocked_stub"}.get(
                  module, "implementation_checked")
    result = {"status": status, "scope": view, "checks": rows}
    if module in CONDITIONAL_METHODS:
        result["checked_methods"] = list(CONDITIONAL_METHODS[module])
    if module == "mu_kz":
        result["unit_audit"] = mu_unit_audit(engine, params)
    elif module == "jordskjelv":
        result["unit_audit"] = {"declared": "N m", "derived": "Pa m^2 m",
                                "required_input": "slip_m", "consistent": True}
    return result


def check_engines(bank):
    """Raise on drift. A returned blocked status keeps that engine unavailable."""
    validate_relations(bank["nodes"], bank["relations"])
    nodes = {n["id"]: n for n in bank["nodes"]}
    pairs = {(r["subject"], r["object"]): r["calculation"]
             for r in bank["relations"] if r["predicate"] == "COMPUTED_BY"}
    if pairs.keys() != CALCULATIONS.keys() or pairs.keys() != _CHECKS.keys():
        raise ValueError("COMPUTED_BY declarations, contracts and probes differ")
    modules = {Path(path).stem for path, _, _ in sync.BROER.values()}
    if modules != _COORDS.keys() | {"victron"}:
        raise ValueError("Bridge registry and synthetic inputs differ")

    scopes = load_scopes()
    bridges, bound = {}, {}
    for target, (path, cls, fixture) in sorted(sync.BROER.items()):
        module = Path(path).stem
        source, p = convention.kanoniske_parametre(ROOT, path, cls, fixture)
        engine = sync.motoren(path, cls)
        live = engine.regime_node(p)
        if (live["id"] != target or nodes[target]["stipulasjoner"]["motor"] != module
                or live["stipulasjoner"]["motor"] != module):
            raise ValueError(f"{target}: engine self-description and atlas disagree")
        report = _smoke(module, engine, p)
        if target in scopes:
            expected = ("blocked_stub" if module in _STUBS else
                        "blocked_parameter_blind" if module == "rotation" else "smoke_only")
            if report["status"] != expected:
                raise ValueError(f"{target}: unexpected capability before numerical checks")
            if (live["measure"]["target"] != nodes[target]["measure"]["target"]
                    or live["synlighet"] != nodes[target]["synlighet"]):
                raise ValueError(f"{target}: inconsistent target or visibility")
            local = check_local(nodes[target], scopes[target], engine, p)
            if expected != "smoke_only" and local["status"] != expected:
                raise ValueError(f"{target}: conditional method promoted to full computation")
            report.update(local)
        bridges[target] = {"module": module, "parameters_from": source,
                           **report, "transfers_evidence": False}
        bound[target] = engine, p

    calculations = []
    for (subject, target), scope in pairs.items():
        path, cls, _ = sync.BROER[target]
        if (convention.MOTOR_DELT[subject][0] != target
                or scope["source"] != f"{path}#{cls}.compute"
                or bridges[target]["status"].startswith("blocked")):
            raise ValueError(f"{subject}: unavailable or mismatched calculation")
        results = _CHECKS[subject, target](*bound[target])
        bridges[target]["status"] = "implementation_checked"
        calculations.append({"subject": subject, "object": target,
                             "observable": scope["observable"], "unit": scope["unit"],
                             "source": scope["source"], "transfers_evidence": False,
                             **results})
    if any(r["status"] == "smoke_only" for r in bridges.values()):
        raise ValueError("Missing scientific check for a runnable engine")
    return {"bridges": bridges, "calculations": calculations}


if __name__ == "__main__":
    try:
        print(json.dumps(check_engines(convention.les_atlas(ROOT)), indent=2,
                         ensure_ascii=False, allow_nan=False))
    except (KeyError, ValueError, NotImplementedError) as exc:
        sys.exit(f"Atlas engine check failed: {exc}")
