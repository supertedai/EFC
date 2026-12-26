#!/usr/bin/env python3
"""Calculate a restricted operator on explicit inputs from a trusted atlas checkout.

Use --list for input units, vector fields and required regime declarations.
Use --diagnose to rerun the checks and explain the four blocked defaults.
Otherwise read one JSON object with node, method, regime, inputs and units
from stdin. Declaring the regime attests to its assumptions, including k/a >> H
for the field operators. The caller must establish those conditions separately.
No units are inferred or converted. M denotes one common natural mass unit.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from decimal import Decimal
from typing import NamedTuple, TypedDict

import numpy as np

if __package__:
    from . import efc_atlas_check_engines as checks
else:
    import efc_atlas_check_engines as checks


class Request(TypedDict):
    node: str
    method: str
    regime: str
    inputs: dict[str, float | list[float] | str]
    units: dict[str, str]


class Operator(NamedTuple):
    node: str
    regime: str
    units: dict[str, str]
    vectors: tuple[str, ...]
    output_unit: str


_HALO = dict(mass="Msun/h", rho_m="h^2 Msun/Mpc^3", sigma="1", dlnsigma_dlnm="1")
_SAMPLES = ("mass", "sigma", "dlnsigma_dlnm")
_FIELD = dict(a="1", k="M", rho_bar="M^4", rho_crit="M^4", gamma0="M^2", alpha="1", phi_bar="1")
OPERATORS = {
    "piemd_kappa": Operator(
        "efc.lensing_engine", "circular_projected_lens",
        dict(radius_kpc="kpc", sigma0_km_s="km/s", core_kpc="kpc", cut_kpc="kpc",
             sigma_crit="Msun/kpc^2"), ("radius_kpc",), "1"),
    "efc_r_velocity": Operator(
        "efc.rotation_engine", "galaxy",
        dict(r_kpc="kpc", phi_n="(km/s)^2", dphi_n_dr="(km/s)^2/kpc", alpha="1",
             S_c="1", S_inf="1", r_S="kpc", potential_reference="kpc"),
        ("r_kpc", "phi_n", "dphi_n_dr"), "km/s"),
    "dn_dln_mass": Operator("efc.cluster_engine", "one_redshift", _HALO, _SAMPLES, "h^3/Mpc^3"),
    "dn_dmass": Operator("efc.cluster_engine", "one_redshift", _HALO, _SAMPLES, "h^4/(Mpc^3 Msun)"),
    "delta_phi": Operator("efc.mu_kz_engine", "quasi_static_subhorizon",
                          dict(_FIELD, delta_rho="M^4"), (), "1"),
    "mu_zero_source": Operator("efc.mu_kz_engine", "quasi_static_subhorizon", _FIELD, (), "1"),
}


def _registry(bank=None):
    if bank is None:
        bank = checks.convention.les_atlas(checks.ROOT)
    checks.validate_relations(bank["nodes"], bank["relations"])
    nodes = {row["id"]: row for row in bank["nodes"]}
    scopes = checks.load_scopes()
    reviewed = {(module, method) for module, names in checks.CONDITIONAL_METHODS.items()
                for method in names}
    if {(scopes[op.node]["module"], name) for name, op in OPERATORS.items()} != reviewed:
        raise ValueError("Restricted operators and the atlas disagree")
    return nodes, scopes


def catalogue() -> list[dict]:
    nodes, scopes = _registry()
    rows = []
    for method, op in OPERATORS.items():
        view = checks.engine_view(nodes[op.node], scopes[op.node])
        row = dict(method=method, **op._asdict(), assumptions=view["regime"], limits=view["limits"])
        row["units"] = op.units.copy()
        if op.node == "efc.cluster_engine":
            row["required_choice"] = {"prescription": ["PS", "ST"]}
        if method == "efc_r_velocity":
            row["reference"] = 'potential_reference in kpc or the string "infinity"'
        rows.append(row)
    return rows


# These are missing model inputs or laws, not values the runner can infer
# from units, node names or the fixtures used for implementation checks.
_REVIEW = {
    "efc.rotation_engine": (
        "blocked_parameter_blind",
        ("a parameter-dependent radial profile", "an acceleration law with units",
         "a signed potential and its zero for the EFC-R alternative")),
    "efc.lensing_engine": (
        "blocked_stub",
        ("projected mass profile", "distance geometry", "EFC contribution to convergence")),
    "efc.cluster_engine": (
        "blocked_stub",
        ("spectrum and slope at redshift z", "collapse threshold model",
         "multiplicity prescription and dependence on alpha_cluster")),
    "efc.mu_kz_engine": (
        "blocked_units",
        ("dimensionless active response derived from the field equations",
         "independent solution for the background and perturbations")),
}


def _poisson_control():
    """Extract mu from supplied synthetic fields instead of predicting it.

    The action paper's core_equations.mu_sigma_eta_defs gives
    mu = -(k/a)^2 Psi / (4 pi G delta_rho_m). With dimensionless Psi,
    G scales as M^-2 and delta_rho_m as M^4. The result must be invariant.
    These are algebraic inputs, not a solution of the perturbation equations.
    """
    def extract(scale):
        a, psi = 0.5, -1 / 32
        k, gravity, delta_rho_m = 2 * scale, 1 / (8 * math.pi * scale**2), scale**4
        return -(k/a)**2 * psi / (4 * math.pi * gravity * delta_rho_m)

    original, converted = extract(1.), extract(2.)
    if not all(math.isclose(v, 1., rel_tol=1e-13) for v in (original, converted)):
        raise ValueError("Poisson definition failed the mass-unit control")
    return dict(doi="10.6084/m9.figshare.31876324", definition="mu_sigma_eta_defs",
                original=original, converted=converted, mass_rescaling=2.,
                uses_supplied_potential=True)


def diagnose() -> dict:
    """Show what the supplied baselines leave undetermined, with live checks."""
    bank = checks.convention.les_atlas(checks.ROOT)
    _registry(bank)
    bridges = checks.check_engines(bank)["bridges"]
    blocked = {k for k, v in bridges.items() if v["status"].startswith("blocked_")}
    if blocked != _REVIEW.keys():
        raise ValueError("Review the changed set of blocked defaults")
    result = {}
    for node, (expected, missing) in _REVIEW.items():
        report = bridges[node]
        methods = [name for name, op in OPERATORS.items() if op.node == node]
        if (report["status"] != expected or set(methods) != set(report["checked_methods"])
                or report["transfers_evidence"] is not False):
            raise ValueError(f"Review the blocked contract for {node}")
        path, cls, _ = checks.sync.BROER[node]
        engine = checks.sync.motoren(path, cls)
        if node == "efc.rotation_engine":
            example = dict(branch=report["branch"], multiplier=2,
                           unchanged_when_varied_individually=report["insensitive"])
        elif node == "efc.lensing_engine":
            # Hold the projected lens fixed and vary the external geometry.
            lens = dict(radius_kpc=[4.], sigma0_km_s=180., core_kpc=3., cut_kpc=12.)
            densities = [2e9, 4e9]
            values = [float(engine.piemd_kappa(**lens, sigma_crit=x)[0]) for x in densities]
            example = dict(inputs=lens, sigma_crit_Msun_per_kpc2=densities, kappa=values)
        elif node == "efc.cluster_engine":
            # Same spectrum and slope, two allowed multiplicity prescriptions.
            sample = dict(mass=[1e11], sigma=[1.686], rho_m=4e10, dlnsigma_dlnm=[-.25])
            values = {p: float(engine.dn_dln_mass(**sample, prescription=p)[0])
                      for p in ("PS", "ST")}
            example = dict(inputs=sample, dn_dln_mass=values, unit=OPERATORS["dn_dln_mass"].output_unit)
        else:
            example = dict(active_equation_28=report["unit_audit"],
                           poisson_definition_control=_poisson_control())
        result[node] = dict(default_status=expected, source=f"{path}#{cls}.compute",
                            missing=list(missing), checked_methods=methods,
                            synthetic_example=example, transfers_evidence=report["transfers_evidence"])
    return result


def _number(x):
    # Avoid implicit conversion of mixed boolean/numeric lists by NumPy.
    if type(x) not in (float, int, Decimal):
        raise ValueError("Expected a real number")
    try:
        value = float(x)
    except OverflowError as exc:
        raise ValueError("Number out of range") from exc
    if not math.isfinite(value) or (value == 0 and x != 0):
        raise ValueError("Number out of range")
    return value


def _arguments(op, inputs):
    halo = op.node == "efc.cluster_engine"
    required = set(op.units) | ({"prescription"} if halo else set())
    if not isinstance(inputs, dict) or inputs.keys() != required:
        raise ValueError(f"Expected inputs {sorted(required)}")
    args = {}
    for name in op.units:
        x = inputs[name]
        if name in op.vectors:
            if not isinstance(x, list) or not x:
                raise ValueError(f"Expected nonempty array for {name}")
            args[name] = [_number(n) for n in x]
        elif name == "potential_reference" and x == "infinity":
            args[name] = math.inf
        else:
            args[name] = _number(x)
    if halo:
        if inputs["prescription"] not in ("PS", "ST"):
            raise ValueError("Choose PS or ST explicitly")
        args["prescription"] = inputs["prescription"]
    if op.node == "efc.mu_kz_engine":
        params = {name: args.pop(name) for name in ("rho_bar", "rho_crit", "gamma0", "alpha", "phi_bar")}
        coupling = 1 + params["alpha"] * params["phi_bar"]
        if not math.isfinite(coupling) or coupling <= 0:
            raise ValueError("Expected finite F > 0")
        args["params"] = params
    return args


def calculate(request: Request) -> dict:
    if not isinstance(request, dict) or request.keys() != Request.__annotations__.keys():
        raise ValueError("Expected node, method, regime, inputs and units")
    method = request["method"]
    op = OPERATORS.get(method) if isinstance(method, str) else None
    if op is None or request["node"] != op.node or request["regime"] != op.regime:
        raise ValueError("Unknown or mismatched node, restricted method or regime")
    if request["units"] != op.units:
        raise ValueError(f"Expected units {op.units}")
    args = _arguments(op, request["inputs"])

    # Reuse the same implementation probes as the atlas. No synthetic fixture
    # supplies any field in the requested calculation.
    nodes, scopes = _registry()
    node, scope = nodes[op.node], scopes[op.node]
    path, cls, fixture = checks.sync.BROER[op.node]
    engine = checks.sync.motoren(path, cls)
    _, params = checks.convention.kanoniske_parametre(checks.ROOT, path, cls, fixture)
    report = checks.check_local(node, scope, engine, params)
    if method not in report.get("checked_methods", ()) or not report["status"].startswith("blocked_"):
        raise ValueError("Review the engine contract before using this operator")
    value = np.asarray(getattr(engine, method)(**args))
    shape = (len(args[op.vectors[0]]),) if op.vectors else ()
    if value.shape != shape or value.dtype.kind not in "fiu" or not np.isfinite(value).all():
        raise ValueError("Unexpected output shape or non-finite value")
    return dict(node=op.node, method=method, regime=op.regime, value=value.tolist(),
                unit=op.output_unit, source=f"{path}#{cls}.{method}",
                default_status=report["status"], limits=scope["limits"], transfers_evidence=False)


def _strict_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return obj


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true")
    mode.add_argument("--diagnose", action="store_true")
    options = parser.parse_args()
    try:
        if options.list:
            result = catalogue()
        elif options.diagnose:
            result = diagnose()
        else:
            result = calculate(
                json.load(sys.stdin, object_pairs_hook=_strict_object, parse_float=Decimal))
        print(json.dumps(result, allow_nan=False, indent=2))
    except (ValueError, ArithmeticError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
