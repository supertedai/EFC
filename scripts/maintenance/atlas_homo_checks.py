"""Exercise named homo.* implementations without declaring new physical edges.

The parameter examples are copied from three existing unit-test modules. Values
below pin only the output of compute() on synthetic coordinates. A case may
answer much less than the curated atlas question. Its units apply only here.
This module neither loads datasets nor supplies parameters to the bridge sync.
"""
from __future__ import annotations

from math import exp, sqrt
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
from scripts.maintenance.atlas_probe import Probe


class Case(NamedTuple):
    engine: type
    source: str
    observable: str
    unit: str
    params: dict
    coordinates: list  # final row is outside the implementation's domain
    expected: list


_FLOW = "tests/test_biology_engines.py"
_CYCLE = "tests/test_biologi_motorer.py"
_CURVE = "tests/test_biologi_engines.py"

# Explicit class allowlist. No string in the atlas can choose an import.
CASES = {
    "homo.fluxus": Case(
        FluxusEngine, _FLOW, "Hypothetical flow ratio R", "model units",
        dict(energy_density=2., entropy_production=1., tau_leak=10., kappa=1.),
        [1, 2, -1], [.1, .2]),
    "homo.homeostase_buffer": Case(
        HomeostaseBufferEngine, _FLOW, "Scaled distance from reference", "1", {},
        [[37, 5.5, 7.4], [37, 5, 7.4], [37.5, 4, 7.4], [20, 5, 7.4]],
        [0, 1/3, sqrt(2)]),
    "homo.feber_regime": Case(
        FeberRegimeEngine, _FLOW, "Setpoint difference", "degC",
        dict(setpoint_c=37.), [35, 37, 39, 20], [-2, 0, 2]),
    "homo.evolusjon": Case(
        EvolusjonEngine, _FLOW, "One-step frequency", "1",
        dict(selection_coefficient=.1, population_size=1000.),
        [0, .5, 1, 1.2], [0, 11/21, 1]),
    "homo.aksjonspotensial": Case(
        ActionPotentialEngine, _CYCLE, "Piecewise voltage", "mV",
        dict(resting_potential_mv=-70., threshold_mv=-55., peak_potential_mv=30.,
             depolarization_ms=1., repolarization_ms=2., refractory_ms=3.),
        [0, .5, 1, 2, 3, 6.1], [-70, -20, 30, -20, -70]),
    "homo.hjerte_syklus": Case(
        CardiacCycleEngine, _CYCLE, "Single-cycle volume", "mL",
        dict(heart_rate_bpm=75., stroke_volume_ml=70., ejection_fraction=.60,
             end_diastolic_volume_ml=117., end_systolic_volume_ml=47., systole_fraction=.40),
        [0, .16, .32, .56, .8, .81], [117, 82, 47, 82, 117]),
    "homo.cellesyklus": Case(
        CellCycleEngine, _CYCLE, "Phase code and checkpoint stops", "category",
        dict(g1_hours=8., s_hours=7., g2_hours=4., m_hours=1.,
             g1_checkpoint_passed=True, g2_checkpoint_passed=True, spindle_checkpoint_passed=True),
        [1, 8, 15, 19, 20, 21], [0, 1, 2, 3, 3]),
    "homo.metabolisme": Case(
        MetabolismEngine, _CYCLE, "Thresholded yield", "ATP/glucose",
        dict(aerobic_atp_per_glucose=31., anaerobic_atp_per_glucose=2.,
             carbohydrate_rq=1., oxygen_fraction=.21, anaerobic_intensity_threshold=.85),
        [0, .5, .85, .9, 1.1], [31, 31, 2, 2]),
    "homo.genregulering": Case(
        GenreguleringEngine, _CURVE, "Static Hill curve", "model units",
        dict(basal_expression=1., max_expression=100., activation_threshold=2.,
             repression_threshold=20., hill_coefficient=2., repression_coefficient=2.),
        [0, 2, 20, -1], [1, 1+4950/101, 1+4950/101]),
    "homo.immunologi": Case(
        ImmunologiEngine, _CURVE, "Prescribed symmetric curve", "model units",
        dict(antigen_threshold=1., exposure="secondary", peak_day=2.,
             peak_titer=100., baseline_titer=1., decay_rate=.1),
        [1, 2, 3, -1], [1+99*exp(-.1), 100, 1+99*exp(-.1)]),
    "homo.sovn_vaaken": Case(
        SovnVaakenEngine, _CURVE, "Homeostatic pressure during wakefulness", "model units",
        dict(circadian_period=24.2, sleep_pressure_max=1., sleep_pressure_decay=.2,
             wake_pressure_gain=.1, sleep_threshold=.7, rem_fraction=.2, nrem_fraction=.78),
        [0, 10, 20, -1], [0, 1-exp(-1), 1-exp(-2)]),
    "homo.okologi": Case(
        OkologiEngine, _CURVE, "Logistic curve", "count",
        dict(growth_rate=.5, carrying_capacity=100., initial_population=10.,
             prey_growth_rate=1., predation_rate=.1, predator_growth_rate=.1,
             predator_death_rate=.5),
        [0, 2, -1], [10, 100/(1+9*exp(-1))]),
}


def _check(node, case):
    key = node["id"]
    engine = case.engine()
    module = case.engine.__module__.split(".")[-1]
    probe = Probe(key)
    probe.require("module", node["stipulasjoner"]["motor"] == module)
    probe.require("required_keys", set(engine.REQUIRED_PARAMS) == set(case.params))
    probe.require("fixture", engine.validate_params(case.params.copy()))
    declaration = engine.regime_node(case.params.copy())
    probe.require("identity", declaration["id"] == key)
    probe.require("visibility", declaration["synlighet"] == node["synlighet"] == "offentlig")
    probe.require("phase", declaration["phase"] == node["phase"] == "regime_engine")
    if key == "homo.fluxus":
        probe.require("hypothesis", node["epistemikk"]["sannhetsstatus"]
                      == declaration["epistemikk"]["sannhetsstatus"] == "hypotese")

    x = np.asarray(case.coordinates, dtype=float)
    y = np.asarray(engine.compute(case.params.copy(), x.copy()))
    probe.require("shape", y.shape == (len(x),) and y.dtype.kind == "f")
    probe.close("anchors", y[:-1], case.expected, rtol=1e-12)
    probe.require("outside_domain", np.isnan(y[-1]))
    second = engine.compute(case.params.copy(), x.copy())
    probe.require("repeat", np.array_equal(y, second, equal_nan=True))
    if case.params:
        probe.require("missing_parameters", not engine.validate_params({}))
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
    return {n["id"]: _check(n, CASES[n["id"]]) for n in nodes}
