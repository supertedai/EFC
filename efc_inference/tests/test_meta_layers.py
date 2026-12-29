"""Tests for meta-control layers (L0-L3, EBE, RBC)."""

import json
from pathlib import Path

import numpy as np
import pytest

from efc_inference.meta.epistemic_levels import (
    EpistemicWeighting, EpistemicLevel, LEVEL_MULTIPLIERS, LEVEL_PENALTIES
)
from efc_inference.meta.ebe_boundary import EBEBoundary
from efc_inference.meta.rbc_regime import RBCRegime


class TestEpistemicLevels:
    def test_default_level(self):
        ew = EpistemicWeighting(default_level=EpistemicLevel.L1)
        assert ew.get_level("unknown_param") == EpistemicLevel.L1

    def test_set_and_get(self):
        ew = EpistemicWeighting()
        ew.set_level("entropy_scale", EpistemicLevel.L0)
        ew.set_level("length_scale", EpistemicLevel.L3)

        assert ew.get_level("entropy_scale") == EpistemicLevel.L0
        assert ew.get_level("length_scale") == EpistemicLevel.L3

    def test_multipliers(self):
        assert LEVEL_MULTIPLIERS[EpistemicLevel.L0] == 10.0
        assert LEVEL_MULTIPLIERS[EpistemicLevel.L3] == 1.0
        # L0 should have widest priors
        assert LEVEL_MULTIPLIERS[EpistemicLevel.L0] > LEVEL_MULTIPLIERS[EpistemicLevel.L3]

    def test_log_penalty(self):
        ew = EpistemicWeighting()
        ew.set_level("x", EpistemicLevel.L0)
        ew.set_level("y", EpistemicLevel.L3)

        penalty = ew.log_penalty({"x": 1.0, "y": 2.0})
        # L0 has penalty -2.0, L3 has 0.0
        expected = LEVEL_PENALTIES[EpistemicLevel.L0] + LEVEL_PENALTIES[EpistemicLevel.L3]
        assert penalty == pytest.approx(expected)

    def test_scale_prior_bounds(self):
        ew = EpistemicWeighting()
        ew.set_level("x", EpistemicLevel.L0)  # 10x

        original = (0.0, 10.0)
        scaled = ew.scale_prior_bounds("x", original)
        # Center = 5.0, half_width = 5.0, scaled = 50.0
        assert scaled[0] == pytest.approx(-45.0)
        assert scaled[1] == pytest.approx(55.0)

    def test_l3_no_scaling(self):
        ew = EpistemicWeighting()
        ew.set_level("x", EpistemicLevel.L3)  # 1x

        original = (0.0, 10.0)
        scaled = ew.scale_prior_bounds("x", original)
        assert scaled[0] == pytest.approx(original[0])
        assert scaled[1] == pytest.approx(original[1])

    def test_summary(self):
        ew = EpistemicWeighting()
        ew.set_level("x", EpistemicLevel.L2)
        s = ew.summary()
        assert "x" in s
        assert s["x"]["level"] == "L2"
        assert s["x"]["multiplier"] == 1.5
        assert s["x"]["namespace"] == "prior.confidence"

    def test_scale_is_not_the_ebe_l_axis(self):
        """The prior-confidence scale runs opposite to the EBE L-layers.

        EBE: L0 has the highest confidence_factor. Here: L0 gets the widest
        prior. If someone "aligns" one with the other, this fails.
        """
        from efc_inference.meta.epistemic_levels import CANONICAL_LAYERS
        ebe = [CANONICAL_LAYERS[f"L{i}"]["confidence_factor"] for i in range(4)]
        widths = [LEVEL_MULTIPLIERS[EpistemicLevel(i)] for i in range(4)]
        assert ebe == sorted(ebe, reverse=True)
        assert widths == sorted(widths, reverse=True)


def test_ebe_source_and_prior_confidence_remain_separate():
    """Guard the label fix in 46943636 against regression (t_ff2095c6).

    EBE L-layers describe proximity to measurement; prior.confidence levels
    describe parameter certainty. Identical L labels do not map the axes.
    """
    from efc_inference.meta import epistemic_levels as levels

    root = Path(__file__).resolve().parents[2]
    source = root / "docs/papers/efc/EBE-Core-Principles/data/l_layers.json"
    layers = json.loads(source.read_text(encoding="utf-8"))["layers"]
    expected_names = ["Raw Measurement", "Calibrated Data", "Derived Quantities", "Theoretical Constructs"]
    assert [row["id"] for row in layers] == ["L0", "L1", "L2", "L3"]
    assert [row["name"] for row in layers] == expected_names
    loaded = levels.load_canonical_layers(str(source))
    for row in layers:
        assert loaded[row["id"]] == {key: row[key] for key in (
            "name", "description", "proximity", "confidence_factor"
        )}
        assert levels.CANONICAL_LAYERS[row["id"]] == {
            key: row[key] for key in ("proximity", "confidence_factor")
        }

    # Pin all four prior settings independently of the EBE values, and the
    # namespace visible to callers; neither data axis is a conversion table.
    ew = levels.EpistemicWeighting()
    for i, (width, penalty) in enumerate(zip((10.0, 3.0, 1.5, 1.0), (-2.0, -0.5, -0.1, 0.0))):
        ew.set_level(f"p{i}", levels.EpistemicLevel(i))
        assert ew.summary()[f"p{i}"] == {
            "level": f"L{i}", "namespace": "prior.confidence",
            "multiplier": width, "penalty": penalty,
        }

    # The original defect was in source comments, not runtime arithmetic.
    # Check the class declaration itself so reintroducing those labels fails.
    import inspect
    import re
    enum_source = inspect.getsource(levels.EpistemicLevel)
    for i, label in enumerate(("Speculative", "Preliminary", "Established", "Confirmed")):
        assert re.search(rf"(?m)^\s*L{i}\s*=\s*{i}\s*#\s*{label}\s*$", enum_source)
    assert "not an EBE L-layer" in levels.EpistemicLevel.__doc__


class TestEBEBoundary:
    def test_stub_returns_zero(self):
        ebe = EBEBoundary()
        assert ebe.log_penalty({"x": 1.0}) == 0.0

    def test_disabled(self):
        ebe = EBEBoundary()
        ebe.enabled = False
        assert ebe.log_penalty({"x": 1.0}) == 0.0

    def test_check_constraints_stub(self):
        ebe = EBEBoundary()
        report = ebe.check_constraints({"x": 1.0})
        assert report["all_satisfied"] is True


class TestRBCRegime:
    def test_known_scales(self):
        for scale in ["planetary", "stellar", "galactic", "cluster", "cosmological"]:
            rbc = RBCRegime(scale=scale)
            assert rbc.scale == scale

    def test_unknown_scale_raises(self):
        with pytest.raises(ValueError, match="Unknown scale"):
            RBCRegime(scale="quantum")

    def test_stub_returns_zero(self):
        rbc = RBCRegime(scale="galactic")
        assert rbc.log_penalty({"x": 1.0}) == 0.0

    def test_disabled(self):
        rbc = RBCRegime(scale="galactic")
        rbc.enabled = False
        assert rbc.log_penalty({"x": 1.0}) == 0.0

    def test_compute_alpha_raises(self):
        rbc = RBCRegime(scale="galactic")
        with pytest.raises(NotImplementedError):
            rbc.compute_alpha({"x": 1.0})

    def test_alpha_ranges(self):
        """Galactic alpha range should be wider than planetary."""
        rbc_gal = RBCRegime(scale="galactic")
        rbc_plan = RBCRegime(scale="planetary")

        gal_width = rbc_gal.alpha_range[1] - rbc_gal.alpha_range[0]
        plan_width = rbc_plan.alpha_range[1] - rbc_plan.alpha_range[0]
        assert gal_width > plan_width
