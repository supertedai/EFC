"""Join checked implementations to atlas nodes in a trusted local checkout.

Declared routes and an explicit offline candidate preview are separate.
A local module never authorizes a calculation for its neighbours.
"""
from __future__ import annotations

from copy import deepcopy
from decimal import Decimal, InvalidOperation
import re

import numpy as np

from scripts.maintenance import efc_atlas_check_engines as engines
from scripts.maintenance.atlas_homo_checks import check_homo

# This proposal is outside the atlas and its relation validator. The preview
# requires an explicit flag and cannot promote the CARRIES relationship.
WATER = ("h2o.liquid", "efc.water_phase_engine")
CANDIDATES = {
    ("h2o.liquid", "efc.water_phase_engine"): {
        "observable": "Saturation vapour pressure P_sat(T)",
        "unit": "Pa",
        "regime": ("Liquid-vapour boundary of water, 273.16 <= T <= 373.15 K. "
                   "Use the water reference parameters and Watson exponent 0.33."),
        "source": "efc_inference/engine/water.py#WaterPhaseEngine.compute",
        "check": ("P_sat must rise from 611.657 Pa at 273.16 K. Check the log pressure "
                  "ratio against independent Clausius-Clapeyron quadrature and reject "
                  "temperatures outside the calibration window."),
        "limits": ("This calculation gives the vapour curve only. It cannot assign a phase "
                   "from temperature alone or predict melting or sublimation. "
                   "The triple point is a calibration input."),
        "transfers_evidence": False,
    },
}

# Windows covered by the reference fixtures, not estimates of physical validity.
# Require a fresh review if the accepted pair or independent variable changes.
INPUTS = {
    ("efc.lag_d", "efc.efc_background_engine"): ("z", "1", "0", "2"),
    WATER: ("T", "K", "273.16", "373.15"),
}


def inventory(bank):
    """Run every check first. Return one local disposition for every atlas node."""
    report = engines.check_engines(bank)
    examples = check_homo(bank)
    bridges = report["bridges"]
    all_rows = [*bridges.values(), *examples.values(), *report["calculations"]]
    if any(row["transfers_evidence"] is not False for row in all_rows):
        raise ValueError("An implementation check cannot transfer evidence")

    modules = [row["module"] for row in (*bridges.values(), *examples.values())]
    files = {p.stem for p in (engines.ROOT / "efc_inference/engine").glob("*.py")
             if p.stem not in {"__init__", "base_engine"}}
    if len(set(modules)) != len(modules) or set(modules) != files:
        raise ValueError("Review missing, duplicate or unaccounted engine modules")

    pairs = {(r["subject"], r["object"]) for r in report["calculations"]}
    if (pairs & CANDIDATES.keys() or pairs | CANDIDATES.keys() != INPUTS.keys()
            or len({s for s, _ in INPUTS}) != len(INPUTS)):
        raise ValueError("Review the calculation inputs and routing")
    routes = {}
    for node in bank["nodes"]:
        name = node["id"]
        module = node["stipulasjoner"].get("motor")
        if name in bridges:
            row = bridges[name]
            routes[name] = dict(kind="engine", status=row["status"],
                                methods=row.get("checked_methods", []),
                                calculated_for=sorted(s for s, t in pairs if t == name))
        elif name in examples:
            routes[name] = dict(kind="synthetic_only", status=examples[name]["status"])
        elif name in engines.convention.MOTOR_DELT:
            target, rationale = engines.convention.MOTOR_DELT[name]
            if not module or module != bridges[target]["module"]:
                raise ValueError(f"{name}: inconsistent module association")
            pair = (name, target)
            if pair in pairs:
                if bridges[target]["status"] != "implementation_checked":
                    raise ValueError(f"{name}: blocked target")
                axis, unit, lo, hi = INPUTS[pair]
                routes[name] = dict(kind="calculation", target=target,
                                    input=dict(axis=axis, unit=unit, min=lo, max=hi),
                                    contract=deepcopy(engines.CALCULATIONS[pair]))
            else:
                routes[name] = dict(kind="association_only", reason=rationale)
        else:
            if module in files:
                raise ValueError(f"{name}: unreviewed module association")
            routes[name] = dict(kind="no_calculation")
    if {(s, r["target"]) for s, r in routes.items() if r["kind"] == "calculation"} != pairs:
        raise ValueError("Missing or ambiguous calculation route")
    source, target = WATER
    if (routes[source]["kind"] != "association_only"
            or engines.convention.MOTOR_DELT[source][0] != target
            or not any(r["subject"] == target and r["predicate"] == "CARRIES"
                       and r["object"] == source for r in bank["relations"])):
        raise ValueError("Review the candidate water association")
    return {**report, "examples": examples, "routes": routes}


def _coordinate(token, lo, hi):
    if not isinstance(token, str) or not re.fullmatch(
            r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", token):
        raise ValueError("Expected a decimal coordinate")
    try:
        x = Decimal(token)
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError("Expected a decimal coordinate") from exc
    if not x.is_finite() or not Decimal(lo) <= x <= Decimal(hi):
        raise ValueError(f"Coordinate outside the checked window [{lo}, {hi}]")
    if x and not float(x):
        raise ValueError("Coordinate underflow")
    return float(x)


def inspect_node(bank, name, values=None, unit=None, *, preview_water=False):
    """Resolve by exact subject only. Never dispatch on a search result or file name."""
    report = inventory(bank)
    if name not in report["routes"]:
        raise ValueError(f"Unknown atlas node {name}")
    route = report["routes"][name]
    if preview_water:
        source, target = WATER
        if name != source or report["bridges"][target]["status"] != "implementation_checked":
            raise ValueError("Preview requires the liquid node and the checked water engine")
        axis, required, lo, hi = INPUTS[WATER]
        route = dict(kind="candidate_preview", target=target, declared=False,
                     input=dict(axis=axis, unit=required, min=lo, max=hi),
                     contract=deepcopy(CANDIDATES[WATER]))
        path, cls, fixture = engines.sync.BROER[target]
        if (route["contract"]["source"] != f"{path}#{cls}.compute"
                or route["contract"]["unit"] != "Pa"
                or route["contract"]["transfers_evidence"] is not False):
            raise ValueError("Invalid preview scope")
        _, params = engines.convention.kanoniske_parametre(engines.ROOT, path, cls, fixture)
        route["checks"] = engines._vapour_boundary(engines.sync.motoren(path, cls), params)
    answer = dict(node=name, route=route, transfers_evidence=False)
    if values is None and unit is None:
        if name in report["examples"]:
            answer["example"] = report["examples"][name]
        if name in report["bridges"]:
            answer["bridge"] = report["bridges"][name]
        return answer
    if ((route["kind"] != "calculation" and not preview_water)
            or not isinstance(values, (list, tuple)) or not values):
        raise ValueError("An explicit computation edge and input values are required")
    target = route["target"]
    axis, required, lo, hi = INPUTS[name, target]
    if unit != required:
        raise ValueError(f"Expected {axis} in {required}")
    coordinates = np.array([_coordinate(t, lo, hi) for t in values])
    path, cls, fixture = engines.sync.BROER[target]
    source, params = engines.convention.kanoniske_parametre(engines.ROOT, path, cls, fixture)
    engine = engines.sync.motoren(path, cls)
    y = np.asarray(engine.compute(params, coordinates.copy()))
    if y.shape != coordinates.shape or not np.isfinite(y).all() or not (y > 0).all():
        raise ValueError("Invalid result for a positive scalar observable")
    answer["calculation"] = dict(kind="candidate_preview" if preview_water else "reference_fixture",
                                 parameters_from=source,
                                 coordinate=axis, input_unit=unit, inputs=coordinates.tolist(),
                                 output_unit=route["contract"]["unit"], values=y.tolist())
    return answer
