"""Regression tests for runtime capability labels and active COMPUTED_BY checks."""
from __future__ import annotations

from collections import Counter
from copy import deepcopy
import math
from pathlib import Path
import sys

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/maintenance"))

import efc_atlas_check_engines as checks  # noqa: E402
from efc_inference.engine.cluster import EFCCluster
from efc_inference.engine.lensing import EFCLensing
from efc_inference.engine.mu_kz import MuKZEngine
from efc_inference.engine.rotation import EFCRotation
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


@pytest.mark.parametrize("fault", ["pressure_scale", "flat_tail", "right_scale_wrong_curve"])
def test_water_contract_rejects_unit_domain_and_shape_drift(fault):
    path, cls, fixture = checks.sync.BROER["efc.water_phase_engine"]
    _, params = checks.convention.kanoniske_parametre(ROOT, path, cls, fixture)
    engine = checks.sync.motoren(path, cls)

    class WrongCurve:
        def compute(self, p, t):
            if fault == "flat_tail":
                return engine.compute(p, np.clip(t, 273.16, 373.15))
            if fault == "pressure_scale":
                return engine.compute(p, t) / 1000
            # A positive, monotone curve in Pa with the correct anchor.
            return engine.compute(dict(p, watson_exponent=0.), t)

    with pytest.raises(ValueError, match="P_sat"):
        checks._vapour_boundary(WrongCurve(), params)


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


def test_decreasing_entropy_preserves_the_tail_at_the_potential_zero():
    # S = exp(-40), so alpha*S = 1. The Phi_N*S' term is zero here.
    v = EFCRotation.efc_r_velocity(
        [40.], phi_n=[0.], dphi_n_dr=[1.], potential_reference=40.,
        alpha=math.exp(40.), S_c=1., S_inf=0., r_S=1.)
    assert v[0] ** 2 == pytest.approx(80., rel=1e-14)


def test_piemd_preserves_a_finite_ratio_when_the_sum_of_lengths_overflows():
    # PIEMD is unchanged when lengths and critical density scale inversely.
    def convergence(scale):
        return EFCLensing.piemd_kappa(
            [scale], core_kpc=.1*scale, cut_kpc=.4*scale,
            sigma0_km_s=1., sigma_crit=1.e8/scale)[0]

    assert convergence(1.e308) == pytest.approx(convergence(1.), rel=1e-12, abs=0)


def test_lens_zero_dispersion_is_distinct_from_numerical_underflow():
    lens = dict(radius_kpc=[1.e150], core_kpc=1., cut_kpc=2., sigma_crit=1.e9)
    assert EFCLensing.piemd_kappa(**lens, sigma0_km_s=0.)[0] == 0.
    with pytest.raises(ValueError, match="numerical range"):
        EFCLensing.piemd_kappa(**lens, sigma0_km_s=180.)


@pytest.mark.parametrize("prescription", ["PS", "ST"])
@pytest.mark.parametrize("linear", [False, True])
def test_rare_halo_exponential_can_underflow_before_the_final_abundance(prescription, linear):
    # Choose sqrt(q)=39. Split the exponential into two representable
    # factors to evaluate the reference independently of the log fallback.
    st = prescription == "ST"
    sigma = 1.686 * math.sqrt(.707 if st else 1.) / 39
    mass = 1.e-15
    op = EFCCluster.dn_dmass if linear else EFCCluster.dn_dln_mass
    result = op([mass, 1.], rho_m=1.e10, sigma=[sigma, sigma],
                dlnsigma_dlnm=[-.5, 0.], prescription=prescription)
    half = math.exp(-39**2 / 4)
    ref = (1.e10 / mass) * 39 / math.sqrt(2*math.pi) * half * half
    if st:
        ref *= .3222 * (1 + 39**-.6)
    assert result[0] == pytest.approx(ref / mass if linear else ref, rel=2e-12, abs=0)
    assert result[1] == 0.


@pytest.mark.parametrize("op", [EFCCluster.dn_dmass, EFCCluster.dn_dln_mass])
def test_unrepresentable_halo_abundance_is_not_a_flat_spectrum(op):
    with pytest.raises(ValueError, match="numerical range"):
        op([1.e12], rho_m=1.e10, sigma=[.01], dlnsigma_dlnm=[-.5], prescription="PS")


def test_source_free_mu_preserves_a_small_positive_coupling():
    # Exact binary inputs give F = 1 - (1+x)(1-x-2^-53).
    x = 2.**-27
    params = dict(gamma0=0., rho_bar=1., rho_crit=2.,
                  alpha=1+x, phi_bar=-(1-x-2.**-53))
    mu = MuKZEngine().mu_zero_source(params, 1., 1.)
    assert mu == pytest.approx(1 / (x*x + (1+x)*2.**-53), rel=1e-14)


def test_halo_density_and_slope_cancel_across_intermediate_underflow():
    kwargs = dict(mass=[1.], sigma=[1.686 / 23.98], prescription="PS")
    reference = EFCCluster.dn_dln_mass(**kwargs, rho_m=1., dlnsigma_dlnm=[-1.])
    scaled = EFCCluster.dn_dln_mass(**kwargs, rho_m=1.e-200, dlnsigma_dlnm=[-1.e200])
    assert scaled[0] == pytest.approx(reference[0], rel=2e-12, abs=0.)


def test_subnormal_st_peak_height_preserves_the_leading_term():
    sigma = 6.e161
    root_q = math.sqrt(.707) * 1.686 / sigma
    reference = .3222 * math.sqrt(2/math.pi) * (root_q + root_q**.4)
    actual = EFCCluster.dn_dln_mass([1.], rho_m=1., sigma=[sigma],
                                     dlnsigma_dlnm=[-1.], prescription="ST")
    assert actual[0] == pytest.approx(reference, rel=2e-12, abs=0.)


def test_cluster_rank_equal_mass_and_ties():
    from atlas_probe import cluster_rank
    # Independent oracle: repeat rows to give both groups six observations.
    from scipy.stats import spearmanr
    rows = [("a", 1, 5), ("a", 1, 1), ("b", 2, 4), ("b", 3, 1), ("b", 4, 3)]
    repeated = rows[:2] * 3 + rows[2:] * 2
    oracle = spearmanr([x for _, x, _ in repeated], [y for _, _, y in repeated])[0]
    assert oracle == pytest.approx(-104 / math.sqrt(496 * 520))
    for sample in (rows, rows[::-1], rows + rows[:2], repeated):
        result = cluster_rank(sample, expected_rows=len(sample), expected_clusters=2)
        assert result == {
            "observable": "equal_cluster_total_spearman", "unit": "1",
            "value": pytest.approx(oracle, abs=1e-14), "rows": len(sample),
            "clusters": 2, "method_doi": "10.1002/sim.10326",
            "transfers_evidence": False, "eligible_for_training": False,
        }


def test_cluster_rank_orientation_and_zero():
    from atlas_probe import cluster_rank
    for y, target in [([1, 2, 3, 4], 1), ([4, 3, 2, 1], -1), ([2, 4, 1, 3], 0)]:
        rows = [(str(i // 2), i, v) for i, v in enumerate(y)]
        result = cluster_rank(rows, expected_rows=4, expected_clusters=2)
        assert result["value"] == target


@pytest.mark.parametrize("row", [
    ("", 1, 2), (" g", 1, 2), ("g ", 1, 2), (None, 1, 2), (1, 1, 2),
    ("a", True, 2), ("a", 1, True), ("a", "1", 2), ("a", 1, None),
    ("a", float("inf"), 2), ("a", 1, float("nan")), ("a", 1),
    ("a", 1, 2, 3), None, ("a", 0, 2), ("a", 1, 0), ("b", 1, 2)])
def test_cluster_rank_rejects_invalid_measurements(row):
    from atlas_probe import cluster_rank
    with pytest.raises(ValueError):
        cluster_rank([row, ("b", 0, 0)], expected_rows=2, expected_clusters=2)


@pytest.mark.parametrize("n,k", [(2., 2), (2, 2.), (3, 2), (2, 1), (2, 3), (True, 2)])
def test_cluster_rank_rejects_bad_contract(n, k):
    from atlas_probe import cluster_rank
    with pytest.raises(ValueError):
        cluster_rank([("a", 1, 2), ("b", 0, 0)], expected_rows=n, expected_clusters=k)


def test_cluster_rank_requires_more_than_one_cluster():
    from atlas_probe import cluster_rank
    with pytest.raises(ValueError):
        cluster_rank([("a", 1, 2), ("a", 0, 0)], expected_rows=2, expected_clusters=1)
