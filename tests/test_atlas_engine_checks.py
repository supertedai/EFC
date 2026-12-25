"""Regression tests for runtime capability labels and active COMPUTED_BY checks."""
from __future__ import annotations

from collections import Counter
from copy import deepcopy
from pathlib import Path
import sys

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/maintenance"))

import efc_atlas_check_engines as checks  # noqa: E402
from efc_inference.engine.efc_background import EFCBackgroundEngine  # noqa: E402


def test_registry_checks_every_bridge_without_promoting_smoke_or_evidence():
    bank = checks.convention.les_atlas(ROOT)
    original = deepcopy(bank)
    report = checks.check_engines(bank)
    assert bank == original
    bridges = report["bridges"]
    assert bridges.keys() == checks.sync.BROER.keys()
    assert Counter(row["status"] for row in bridges.values()) == {
        "blocked_units": 1, "blocked_stub": 2, "blocked_parameter_blind": 1,
        "implementation_checked": 16,
    }
    for node_id in ("efc.cluster_engine", "efc.lensing_engine"):
        assert bridges[node_id]["status"] == "blocked_stub"
    rotation = bridges["efc.rotation_engine"]
    assert rotation["status"] == "blocked_parameter_blind"
    assert rotation["branch"] == "efc_core"
    assert set(rotation["insensitive"]) == {
        "entropy_scale", "flow_constant", "velocity_scale", "length_scale"}
    assert bridges["efc.water_phase_engine"]["status"] == "implementation_checked"
    assert all(b["transfers_evidence"] is False for b in bridges.values())
    assert {b["module"] for b in bridges.values() if b["status"] == "blocked_units"} == {
        "mu_kz"}
    assert {v["module"]: v["checked_methods"] for v in bridges.values()
            if "checked_methods" in v} == {
        "rotation": ["efc_r_velocity"], "cluster": ["dn_dln_mass", "dn_dmass"],
        "mu_kz": ["delta_phi", "mu_zero_source"], "lensing": ["piemd_kappa"],
    }
    assert all(row["status"].startswith("blocked_") == ("checked_methods" in row)
               for row in bridges.values())
    assert {b["module"] for b in bridges.values() if b.get("checks")} == set(checks.PROBES)
    result, = report["calculations"]
    assert result["subject"] == "efc.lag_d"
    assert result["object"] == "efc.efc_background_engine"
    assert bridges[result["object"]]["status"] == "implementation_checked"
    assert result["observable"] == "H(z) = H0 E(z)"
    assert result["unit"] == "km/s/Mpc"
    assert result["transfers_evidence"] is False
    assert result["initial_slope_error"] < 1e-8


def test_release_requires_an_edge_for_every_check_and_vice_versa(monkeypatch):
    bank = checks.convention.les_atlas(ROOT)
    edges = [r for r in bank["relations"] if r["predicate"] != "COMPUTED_BY"]
    with pytest.raises(ValueError, match="declarations, contracts and probes"):
        checks.check_engines(dict(bank, relations=edges))
    monkeypatch.setattr(checks, "_CHECKS", {})
    with pytest.raises(ValueError, match="declarations, contracts and probes"):
        checks.check_engines(bank)


def test_numerical_probe_rejects_disabled_coupling(monkeypatch):
    # This mutation passes the zero-coupling Friedmann limit.
    original = EFCBackgroundEngine.compute

    def disabled(self, params, coordinates):
        return original(self, dict(params, gamma0=0.0), coordinates)

    monkeypatch.setattr(EFCBackgroundEngine, "compute", disabled)
    with pytest.raises(ValueError, match="active initial slope"):
        checks.check_engines(checks.convention.les_atlas(ROOT))


def test_new_results_from_an_unimplemented_engine_require_review():
    class PretendEngine:
        def compute(self, params, coords):
            return np.ones(len(coords))

    with pytest.raises(ValueError, match="review the new implementation"):
        checks._smoke("lensing", PretendEngine(), {})


def test_smoke_test_rejects_wrong_output_shape():
    class BadEngine:
        def compute(self, params, coords):
            return np.array([1.0])

    with pytest.raises(ValueError, match="unexpected shape"):
        checks._smoke("water", BadEngine(), {})


def test_plot_dependency_does_not_select_rotation_law():
    """A cold import must use the very same core on both calls, without plotting."""
    import subprocess

    script = """
import sys
import numpy as np
sys.modules['matplotlib'] = None
from efc_inference.engine.rotation import EFCRotation

engine = EFCRotation()
p = dict(entropy_scale=1., flow_constant=1., length_scale=1., velocity_scale=200.)
radii = np.array([1., 5., 10., 20.])
results, branches = [], []
for _ in range(2):
    results.append(engine.compute(p, radii))
    branches.append(engine.last_branch)
assert branches == ['efc_core', 'efc_core'], branches
np.testing.assert_array_equal(*results)
"""
    proc = subprocess.run([sys.executable, "-c", script], cwd=ROOT, capture_output=True,
                          text=True, timeout=30)
    assert proc.returncode == 0, proc.stderr
