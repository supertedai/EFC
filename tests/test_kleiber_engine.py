"""Tests for the metabolic-scaling engine (first biology engine with a DOI source).

The references here are the power law's own algebra and the cited exponent
VALUE 3/4 — never the engine's own output, and never the window [0.71, 0.78],
which is our reading and not a figure quoted from either paper (engine header).
Each test states what it binds:

  K1: the observable is the power law, and the normalization is Kleiber's
      70 kcal/day/kg^(3/4) converted to SI by arithmetic shown in the engine.
  K2: scaling invariance — doubling the mass multiplies B by 2**b. This holds
      for any b, so it binds the law's FORM without assuming the value 3/4.
  K3: the declared mass window is a refusal, not a clamp: NaN outside, and the
      samples inside keep the value they had.
  K4: the exponent gate refuses the WHOLE sample when the declared exponent
      falls outside the DECLARED window — F2 of the Metabolism framework made
      operational. The window is the caller's, so this binds a declaration,
      not a measurement.
  K5: invalid parameters and coordinate shapes are rejected deterministically,
      without raising.
  K6: mass_specific_rate is B/M with the same refusal, not a second model.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

_REPO = Path(__file__).resolve().parents[1]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

from efc_inference.engine.kleiber import (  # noqa: E402
    KLEIBER_NORMALIZATION_W,
    QUARTER_POWER_EXPONENT,
    KleiberEngine,
)

# Canonical parameters. The exponent VALUE 3/4 is sourced
# (doi:10.1126/science.276.5309.122, doi:10.1111/j.0269-8463.2004.00856.x — what
# is verified is their identity). Its WINDOW is not: no page or table was read
# for 0.71 and 0.78, so that pair is our reading, exactly like the mass window,
# and neither claims dataset coverage. See the engine header.
PARAMS = {
    "normalization_w_per_kg_exp": KLEIBER_NORMALIZATION_W,  # W per kg**b
    "scaling_exponent": QUARTER_POWER_EXPONENT,             # 3/4
    "mass_min_kg": 1e-3,                                    # kg — declared
    "mass_max_kg": 1e4,                                     # kg — declared
    "exponent_min": 0.71,                                   # declared window
    "exponent_max": 0.78,
}

#: The bridge convention reads this name when a module holds several dicts.
BRO_KANONISKE = PARAMS

MASSES = np.array([1e-3, 0.02, 1.0, 70.0, 4000.0])


@pytest.fixture()
def engine() -> KleiberEngine:
    return KleiberEngine()


# ---------------------------------------------------------------- K1


def test_normalization_is_kleibers_value_in_si() -> None:
    """70 kcal/day/kg^(3/4) in SI, re-derived rather than trusted."""
    assert KLEIBER_NORMALIZATION_W == pytest.approx(3.3898148148, rel=1e-9)
    assert KLEIBER_NORMALIZATION_W == pytest.approx(70 * 4184 / 86400, rel=0)


def test_quarter_power_exponent_is_three_quarters() -> None:
    """The cited exponent is 3/4 exactly — the constant is a claim, so bind it."""
    assert QUARTER_POWER_EXPONENT == 0.75
    assert QUARTER_POWER_EXPONENT == 3 / 4


def test_observable_is_the_power_law(engine: KleiberEngine) -> None:
    expected = PARAMS["normalization_w_per_kg_exp"] * MASSES ** PARAMS["scaling_exponent"]
    assert engine.compute(PARAMS, MASSES) == pytest.approx(expected, rel=1e-12)


def test_unit_anchor_one_kilogram_is_the_normalization(engine: KleiberEngine) -> None:
    """At M = 1 kg the power law returns B0 for every exponent — a unit check."""
    for b in (0.71, 0.75, 0.78):
        got = engine.compute({**PARAMS, "scaling_exponent": b}, np.array([1.0]))
        assert got[0] == pytest.approx(KLEIBER_NORMALIZATION_W, rel=1e-12)


# ---------------------------------------------------------------- K2


@pytest.mark.parametrize("b", [0.71, 0.75, 0.78])
def test_scaling_invariance_holds_for_any_exponent(engine: KleiberEngine, b: float) -> None:
    """Doubling the mass multiplies B by 2**b. Binds the form, not the value."""
    params = {**PARAMS, "scaling_exponent": b}
    base = engine.compute(params, MASSES[:-1])
    doubled = engine.compute(params, 2 * MASSES[:-1])
    assert doubled == pytest.approx(base * 2**b, rel=1e-12)


def test_normalization_scales_the_whole_curve(engine: KleiberEngine) -> None:
    doubled = {**PARAMS, "normalization_w_per_kg_exp": 2 * KLEIBER_NORMALIZATION_W}
    assert engine.compute(doubled, MASSES) == pytest.approx(
        2 * engine.compute(PARAMS, MASSES), rel=1e-12
    )


def test_rate_grows_slower_than_mass(engine: KleiberEngine) -> None:
    """b < 1 is the whole content of the law: bigger bodies, less per kilogram."""
    rate = engine.mass_specific_rate(PARAMS, MASSES)
    assert np.all(np.diff(rate) < 0)
    assert np.all(np.diff(engine.compute(PARAMS, MASSES)) > 0)


# ---------------------------------------------------------------- K3


def test_mass_window_refuses_instead_of_clamping(engine: KleiberEngine) -> None:
    outside = np.array([PARAMS["mass_min_kg"] / 2, PARAMS["mass_max_kg"] * 2])
    assert np.isnan(engine.compute(PARAMS, outside)).all()


def test_window_bounds_are_inclusive(engine: KleiberEngine) -> None:
    edges = np.array([PARAMS["mass_min_kg"], PARAMS["mass_max_kg"]])
    assert np.isfinite(engine.compute(PARAMS, edges)).all()


def test_mixed_domain_keeps_the_valid_samples(engine: KleiberEngine) -> None:
    """A refused neighbour must not change an accepted sample's value."""
    mixed = np.r_[0.0, MASSES, 1e9]
    got = engine.compute(PARAMS, mixed)
    assert np.isnan(got[[0, -1]]).all()
    assert got[1:-1] == pytest.approx(engine.compute(PARAMS, MASSES), rel=0)


@pytest.mark.parametrize("bad", [0.0, -1.0, np.nan, np.inf, -np.inf])
def test_nonphysical_mass_is_refused(engine: KleiberEngine, bad: float) -> None:
    assert np.isnan(engine.compute(PARAMS, np.array([bad]))).all()


# ---------------------------------------------------------------- K4


@pytest.mark.parametrize("b", [0.70, 0.79, 1.0, 0.0, -0.75])
def test_exponent_outside_the_window_refuses_everything(
    engine: KleiberEngine, b: float
) -> None:
    """Not just out-of-range samples: the whole answer is withheld."""
    params = {**PARAMS, "scaling_exponent": b}
    assert not engine.exponent_supported(params)
    assert np.isnan(engine.compute(params, MASSES)).all()


@pytest.mark.parametrize("b", [0.71, 0.75, 0.78])
def test_exponent_window_is_inclusive(engine: KleiberEngine, b: float) -> None:
    params = {**PARAMS, "scaling_exponent": b}
    assert engine.exponent_supported(params)
    assert np.isfinite(engine.compute(params, MASSES)).all()


def test_exponent_gate_is_separate_from_parameter_validity(engine: KleiberEngine) -> None:
    """A sound parameter set with an unsupported exponent: valid, still refused."""
    params = {**PARAMS, "scaling_exponent": 1.0}
    assert engine.validate_params(params)
    assert not engine.exponent_supported(params)


# ---------------------------------------------------------------- K5


@pytest.mark.parametrize(
    "change",
    [
        {"normalization_w_per_kg_exp": 0.0},
        {"normalization_w_per_kg_exp": -1.0},
        {"mass_min_kg": 0.0},
        {"mass_min_kg": 10.0, "mass_max_kg": 1.0},
        {"exponent_min": 0.9, "exponent_max": 0.8},
        {"scaling_exponent": np.nan},
    ],
)
def test_invalid_parameters_are_refused_without_raising(
    engine: KleiberEngine, change: dict
) -> None:
    params = {**PARAMS, **change}
    assert np.isnan(engine.compute(params, MASSES)).all()


@pytest.mark.parametrize(
    "change",
    [
        {"mass_min_kg": 10.0, "mass_max_kg": 1.0},
        {"exponent_min": 0.9, "exponent_max": 0.8},
        {"normalization_w_per_kg_exp": 0.0},
    ],
)
def test_validate_params_itself_rejects_a_reversed_window(
    engine: KleiberEngine, change: dict
) -> None:
    """compute() refuses these anyway through an empty mask, so the gate must
    be bound where it lives — otherwise the ordering checks are untested."""
    assert not engine.validate_params({**PARAMS, **change})


def test_missing_parameter_is_refused(engine: KleiberEngine) -> None:
    params = {k: v for k, v in PARAMS.items() if k != "scaling_exponent"}
    assert not engine.validate_params(params)
    assert np.isnan(engine.compute(params, MASSES)).all()


def test_required_params_are_the_documented_six(engine: KleiberEngine) -> None:
    assert engine.REQUIRED_PARAMS == [
        "normalization_w_per_kg_exp",
        "scaling_exponent",
        "mass_min_kg",
        "mass_max_kg",
        "exponent_min",
        "exponent_max",
    ]


def test_two_dimensional_coordinates_are_refused(engine: KleiberEngine) -> None:
    grid = np.array([[1.0, 2.0], [3.0, 4.0]])
    got = engine.compute(PARAMS, grid)
    assert got.shape == grid.shape and np.isnan(got).all()


def test_result_is_repeatable_and_does_not_mutate_input(engine: KleiberEngine) -> None:
    masses = MASSES.copy()
    first = engine.compute(PARAMS, masses)
    second = engine.compute(PARAMS, masses)
    assert np.array_equal(first, second, equal_nan=True)
    assert np.array_equal(masses, MASSES)


# ---------------------------------------------------------------- K6


def test_mass_specific_rate_is_the_same_model_divided(engine: KleiberEngine) -> None:
    rate = engine.mass_specific_rate(PARAMS, MASSES)
    assert rate == pytest.approx(engine.compute(PARAMS, MASSES) / MASSES, rel=1e-12)


def test_mass_specific_rate_inherits_the_refusal(engine: KleiberEngine) -> None:
    outside = np.array([PARAMS["mass_max_kg"] * 2])
    assert np.isnan(engine.mass_specific_rate(PARAMS, outside)).all()
    unsupported = {**PARAMS, "scaling_exponent": 1.0}
    assert np.isnan(engine.mass_specific_rate(unsupported, MASSES)).all()


def test_name_and_visibility_are_declared(engine: KleiberEngine) -> None:
    assert engine.name == "biology.kleiber"
    assert engine.SYNLIGHET == "offentlig"


def test_regime_node_declares_the_window_and_no_edge(engine: KleiberEngine) -> None:
    node = engine.regime_node(PARAMS)
    assert node["id"] == "efc.kleiber_engine"
    assert node["phase"] == "computation_engine"
    assert "0.71" in node["regime"]["validity"] and "0.78" in node["regime"]["validity"]
    assert f"[{PARAMS['mass_min_kg']:g}, {PARAMS['mass_max_kg']:g}] kg" in node["regime"]["validity"]
    # The engine describes itself; it never asserts a COMPUTED_BY relation.
    # The word appears only in the empathy note, which says it issues none —
    # so bind the structure, not the prose: a node carries no relation keys.
    assert not {"relations", "predicate", "subject", "object"} & set(node)
    assert "issues no COMPUTED_BY edge" in node["coupling"]["empathy_note"]
