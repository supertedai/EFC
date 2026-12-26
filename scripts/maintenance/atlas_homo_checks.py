"""Exercise named homo.* implementations without declaring new physical edges.

The parameter examples are checked against literal dictionaries in three unit
test modules. Test code is never imported. The atlas's broader proxy coordinates
are not the inputs of compute(). Each case describes only that one interface.
None provides an empirical calibration or parameters for the bridge sync.
"""
from __future__ import annotations

import ast
from hashlib import sha256
from math import exp, sqrt
from pathlib import Path
from typing import NamedTuple

import numpy as np

from efc_inference.engine.aksjonspotensial import ActionPotentialEngine
from efc_inference.engine.cellesyklus import CellCycleEngine
from efc_inference.engine.evolusjon import EvolusjonEngine
from efc_inference.engine.feber_regime import FeberRegimeEngine
from efc_inference.engine.fluxus import FluxusEngine
from efc_inference.engine.genregulering import GenreguleringEngine
from efc_inference.engine.hjerte_syklus import CardiacCycleEngine
from efc_inference.engine.homeostase_buffer import HomeostaseBufferEngine
from efc_inference.engine.immunologi import ImmunologiEngine
from efc_inference.engine.metabolisme import MetabolismEngine
from efc_inference.engine.okologi import OkologiEngine
from efc_inference.engine.sovn_vaaken import SovnVaakenEngine
from scripts.maintenance import efc_bro_konvensjon as convention
from scripts.maintenance.atlas_probe import Probe, ProbeMismatch


class Case(NamedTuple):
    engine: type
    source: str
    observable: str
    unit: str
    params: dict
    coordinates: list  # final row is outside the implementation's domain
    expected: list
    test: str
    axes: dict[str, str | None]  # ordered columns of compute(), not atlas axes
    units: dict[str, str | None]  # None means unspecified or non-numeric


_FLOW = "tests/test_biology_engines.py"
_CYCLE = "tests/test_biologi_motorer.py"
_CURVE = "tests/test_biologi_engines.py"
_ROOT = Path(__file__).resolve().parents[2]

# Explicit class allowlist. No string in the atlas can choose an import.
CASES = {
    "homo.fluxus": Case(
        FluxusEngine, _FLOW, "Hypothetical flow ratio R", "model units",
        dict(energy_density=2., entropy_production=1., tau_leak=10., kappa=1.),
        [1, 2, -1], [.1, .2],
        "test_fluxus_uses_efc_flow_law_and_nan_outside_domain",
        dict(energy_density=None),
        dict(energy_density=None, entropy_production=None, tau_leak=None, kappa=None)),
    "homo.homeostase_buffer": Case(
        HomeostaseBufferEngine, _FLOW, "Scaled distance from reference", "1", {},
        [[37, 5.5, 7.4], [37, 5, 7.4], [37.5, 4, 7.4], [20, 5, 7.4]],
        [0, 1/3, sqrt(2)],
        "test_homeostasis_measured_reference_bands_and_regimes",
        dict(temperature="degC", glucose="mmol/L", ph="pH"), {}),
    "homo.feber_regime": Case(
        FeberRegimeEngine, _FLOW, "Setpoint difference", "degC",
        dict(setpoint_c=37.), [35, 37, 39, 20], [-2, 0, 2],
        "test_fever_separates_pyrogenic_fever_from_hyperthermia",
        dict(temperature="degC"), dict(setpoint_c="degC")),
    "homo.evolusjon": Case(
        EvolusjonEngine, _FLOW, "One-step frequency", "1",
        dict(selection_coefficient=.1, population_size=1000.),
        [0, .5, 1, 1.2], [0, 11/21, 1],
        "test_evolution_calculates_hardy_weinberg_selection_and_fixation",
        dict(frequency="1"), dict(selection_coefficient="1", population_size="count")),
    "homo.aksjonspotensial": Case(
        ActionPotentialEngine, _CYCLE, "Piecewise voltage", "mV",
        dict(resting_potential_mv=-70., threshold_mv=-55., peak_potential_mv=30.,
             depolarization_ms=1., repolarization_ms=2., refractory_ms=3.),
        [0, .5, 1, 2, 3, 6.1], [-70, -20, 30, -20, -70],
        "test_action_potential_measured_anchors_and_nan_outside_regime",
        dict(time="ms"),
        dict(resting_potential_mv="mV", threshold_mv="mV", peak_potential_mv="mV",
             depolarization_ms="ms", repolarization_ms="ms", refractory_ms="ms")),
    "homo.hjerte_syklus": Case(
        CardiacCycleEngine, _CYCLE, "Single-cycle volume", "mL",
        dict(heart_rate_bpm=75., stroke_volume_ml=70., ejection_fraction=.60,
             end_diastolic_volume_ml=117., end_systolic_volume_ml=47., systole_fraction=.40),
        [0, .16, .32, .56, .8, .81], [117, 82, 47, 82, 117],
        "test_cardiac_cycle_measured_references_and_nan_outside_cycle",
        dict(time="s"),
        dict(heart_rate_bpm="beats/min", stroke_volume_ml="mL", ejection_fraction="1",
             end_diastolic_volume_ml="mL", end_systolic_volume_ml="mL", systole_fraction="1")),
    "homo.cellesyklus": Case(
        CellCycleEngine, _CYCLE, "Phase code and checkpoint stops", "category",
        dict(g1_hours=8., s_hours=7., g2_hours=4., m_hours=1.,
             g1_checkpoint_passed=True, g2_checkpoint_passed=True, spindle_checkpoint_passed=True),
        [1, 8, 15, 19, 20, 21], [0, 1, 2, 3, 3],
        "test_cell_cycle_checkpoints_can_stop_cycle_and_nan_outside",
        dict(time="h"),
        dict(g1_hours="h", s_hours="h", g2_hours="h", m_hours="h",
             g1_checkpoint_passed=None, g2_checkpoint_passed=None, spindle_checkpoint_passed=None)),
    "homo.metabolisme": Case(
        MetabolismEngine, _CYCLE, "Thresholded yield", "ATP/glucose",
        dict(aerobic_atp_per_glucose=31., anaerobic_atp_per_glucose=2.,
             carbohydrate_rq=1., oxygen_fraction=.21, anaerobic_intensity_threshold=.85),
        [0, .5, .85, .9, 1.1], [31, 31, 2, 2],
        "test_metabolism_measured_references_and_regime_boundary",
        dict(intensity="1"),
        dict(aerobic_atp_per_glucose="ATP/glucose", anaerobic_atp_per_glucose="ATP/glucose",
             carbohydrate_rq="1", oxygen_fraction="1", anaerobic_intensity_threshold="1")),
    "homo.genregulering": Case(
        GenreguleringEngine, _CURVE, "Static Hill curve", "model units",
        dict(basal_expression=1., max_expression=100., activation_threshold=2.,
             repression_threshold=20., hill_coefficient=2., repression_coefficient=2.),
        [0, 2, 20, -1], [1, 1+4950/101, 1+4950/101],
        "test_genregulering_hill_regimer_and_nan",
        dict(tf_concentration=None),
        dict(basal_expression=None, max_expression=None, activation_threshold=None,
             repression_threshold=None, hill_coefficient="1", repression_coefficient="1")),
    "homo.immunologi": Case(
        ImmunologiEngine, _CURVE, "Prescribed symmetric curve", "model units",
        dict(antigen_threshold=1., exposure="secondary", peak_day=2.,
             peak_titer=100., baseline_titer=1., decay_rate=.1),
        [1, 2, 3, -1], [1+99*exp(-.1), 100, 1+99*exp(-.1)],
        "test_immunologi_measured_response_anchors_and_domain",
        dict(time="day"),
        # The exponent in this interface contains the square of the day offset.
        dict(antigen_threshold=None, exposure=None, peak_day="day",
             peak_titer=None, baseline_titer=None, decay_rate="1/day^2")),
    "homo.sovn_vaaken": Case(
        SovnVaakenEngine, _CURVE, "Homeostatic pressure during wakefulness", "model units",
        dict(circadian_period=24.2, sleep_pressure_max=1., sleep_pressure_decay=.2,
             wake_pressure_gain=.1, sleep_threshold=.7, rem_fraction=.2, nrem_fraction=.78),
        [0, 10, 20, -1], [0, 1-exp(-1), 1-exp(-2)],
        "test_sleep_measured_cycle_and_nrem_reference",
        dict(time="h"),
        dict(circadian_period="h", sleep_pressure_max=None, sleep_pressure_decay=None,
             wake_pressure_gain="1/h", sleep_threshold=None, rem_fraction="1", nrem_fraction="1")),
    "homo.okologi": Case(
        OkologiEngine, _CURVE, "Logistic curve", "count",
        dict(growth_rate=.5, carrying_capacity=100., initial_population=10.,
             prey_growth_rate=1., predation_rate=.1, predator_growth_rate=.1,
             predator_death_rate=.5),
        [0, 2, -1], [10, 100/(1+9*exp(-1))],
        "test_ecology_measured_logistic_and_lotka_volterra_period",
        dict(time=None),
        dict(growth_rate=None, carrying_capacity="count", initial_population="count",
             prey_growth_rate=None, predation_rate=None, predator_growth_rate=None,
             predator_death_rate=None)),
}


def _fixture_sources():
    """Parse the three pinned source paths once per inspection, without imports."""
    result = {}
    for path in (_FLOW, _CYCLE, _CURVE):
        try:
            data = (_ROOT / path).read_bytes()
            result[path] = (ast.parse(data, filename=path), sha256(data).hexdigest())
        except (OSError, SyntaxError, ValueError) as exc:
            raise ProbeMismatch(f"Cannot read synthetic fixture source {path}") from exc
    return result


def _inputs(key, case, sources, probe):
    """Bind only the initializer of p in the named test, not its assertions."""
    try:
        tree, digest = sources[case.source]
        test, = [f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == case.test]
        literal, = [s.value for s in test.body if isinstance(s, ast.Assign)
                    and len(s.targets) == 1 and isinstance(s.targets[0], ast.Name)
                    and s.targets[0].id == "p"]
        if not isinstance(literal, ast.Dict):
            raise ValueError("Expected a literal dictionary")
        params = ast.literal_eval(literal)
    except (KeyError, ValueError, TypeError) as exc:
        raise ProbeMismatch(f"{key}: review fixture source {case.source}#{case.test}") from exc
    # Reject duplicate keys and coercions such as True == 1.0.
    types = {float: "number", bool: "boolean", str: "string"}
    probe.require("fixture_source", len(literal.keys) == len(params)
                  and params == case.params
                  and all(type(v) in types and type(v) is type(case.params[k])
                          for k, v in params.items()))
    probe.require("input_units", case.units.keys() == params.keys()
                  and all(u is None or (isinstance(u, str) and bool(u.strip()))
                          for u in [*case.units.values(), *case.axes.values()]))
    return {
        "fixture": {"kind": "test_literal", "path": case.source, "sha256": digest,
                    "test": case.test, "variable": "p", "line": literal.lineno},
        "coordinates": [{"name": name, "type": "number", "unit": unit}
                        for name, unit in case.axes.items()],
        "required_parameters": {k: {"type": types[type(v)], "unit": case.units[k]}
                                for k, v in params.items()},
        "canonical_parameter_source": None,
        "uncalibrated_parameters": sorted(params),
    }


def _check(node, case, sources):
    key = node["id"]
    engine = case.engine()
    module = case.engine.__module__.split(".")[-1]
    probe = Probe(key)
    probe.require("module", node["stipulasjoner"]["motor"] == module)
    probe.require("required_keys", len(engine.REQUIRED_PARAMS) == len(case.params)
                  and set(engine.REQUIRED_PARAMS) == set(case.params))
    inputs = _inputs(key, case, sources, probe)
    probe.require("fixture", engine.validate_params(case.params.copy()))
    declaration = engine.regime_node(case.params.copy())
    probe.require("identity", declaration["id"] == key)
    probe.require("visibility", declaration["synlighet"] == node["synlighet"] == "offentlig")
    probe.require("phase", declaration["phase"] == node["phase"] == "regime_engine")
    if key == "homo.fluxus":
        probe.require("hypothesis", node["epistemikk"]["sannhetsstatus"]
                      == declaration["epistemikk"]["sannhetsstatus"] == "hypotese")

    x = np.asarray(case.coordinates, dtype=float)
    probe.require("input_shape", x.shape[1:] == (() if len(case.axes) == 1 else (len(case.axes),)))
    y = np.asarray(engine.compute(case.params.copy(), x.copy()))
    probe.require("shape", y.shape == (len(x),) and y.dtype.kind == "f")
    probe.close("anchors", y[:-1], case.expected, rtol=1e-12)
    probe.require("outside_domain", np.isnan(y[-1]))
    second = engine.compute(case.params.copy(), x.copy())
    probe.require("repeat", np.array_equal(y, second, equal_nan=True))
    if case.params:
        probe.require("missing_parameters", not engine.validate_params({}))
        for name in case.params:
            partial = case.params.copy()
            del partial[name]
            result = np.asarray(engine.compute(partial, x.copy()))
            probe.require(f"missing_{name}", result.shape == y.shape and np.isnan(result).all())
    if key == "homo.cellesyklus":
        for gate, expected in (("g1", [4, 4, 4, 4]), ("g2", [0, 1, 4, 4]),
                               ("spindle", [0, 1, 2, 4])):
            blocked = {**case.params, f"{gate}_checkpoint_passed": False}
            probe.close(f"{gate}_stop", engine.compute(blocked, np.array([1, 9, 16, 20])),
                        expected, rtol=0.)

    drift = [k for k in ("name", "validity")
             if node["regime"][k] != declaration["regime"][k]]
    if not case.params:
        probe.require("known_curated_difference", "validity" in drift)
    return {
        "module": module, "status": "synthetic_checked",
        "source": f"efc_inference/engine/{module}.py#{case.engine.__name__}.compute",
        "inputs": inputs,
        "parameters_from": case.source,
        "parameter_status": "no_canonical_source" if case.params else "none_required",
        "text_status": "curated_difference" if drift else "matched",
        "different_regime_fields": drift,
        "observable": case.observable, "unit": case.unit,
        "checks": probe.report(), "transfers_evidence": False,
    }


def check_homo(bank):
    """Read an atlas bank and verify only the twelve scoped example bindings."""
    nodes = [n for n in bank["nodes"] if n["id"].startswith("homo.")]
    if len(nodes) != len(CASES) or {n["id"] for n in nodes} != CASES.keys():
        raise ValueError("Review missing, duplicate or new homo.* nodes")
    required = {k for k, case in CASES.items() if case.params}
    if (required != convention.MOTOR_UTEN_PARAMKILDE.keys()
            or CASES.keys() - required != convention.MOTOR_TEKSTAVVIK.keys()):
        raise ValueError("Review changed parameter sources and text ownership")
    sources = _fixture_sources()
    return {n["id"]: _check(n, CASES[n["id"]], sources) for n in nodes}
