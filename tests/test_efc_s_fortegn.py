"""Sign, S-domain and fit-sensitivity checks for EFC-S/H and EFC-R (t_3ba9a04d).

DRAFT — not adopted. The science is the owner's; see
docs/notes/efc_s_sign_draft_t_3ba9a04d.md for what these tests decide and
what they leave open.

Definition measured against (quoted in the note):
  * S domain: theory/formal/efc-header/index.tex, "0 <= S(x,t) <= 1"
    (also notation/index.tex and parameters/index.tex).

Left as strict xfail on purpose, because the sources do not settle them:
the sign of Delta Phi_N in EFC-R (EFC_R_CORE_V1_STATUS.md:9 vs :22), the
EFC-H S profile, and the EFC-S/H rotation law. No sign or formula is
chosen here. The v^2 < 0 rejection tests do not depend on the sign.
"""

import importlib.util
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from efc.potential.efc_potential import (  # noqa: E402
    EntropyOutOfRange,
    compute_energy_flow,
)
from efc.entropy.efc_entropy import entropy_field  # noqa: E402
from efc.core.efc_core import EFCModel, EFCParameters  # noqa: E402
from efc_inference.engine.rotation import EFCRotation  # noqa: E402
from efc_inference.runs.run_sparc import (  # noqa: E402
    InsensitiveFitError,
    build_parameters,
    guard_fit_sensitivity,
)

EFC_R_FILE = (
    ROOT / "docs/papers/efc"
    / "Comprehensive-analysis-of-175-SPARC-galaxies-demonstrating-"
      "regime-dependent-validity-in-rotation-curve-modeling"
    / "efc_r_correct.py"
)
H_MODEL = ROOT / "theory/formal/efc-h-model/index.json"


def _load_efc_r():
    spec = importlib.util.spec_from_file_location("efc_r_correct_t3ba", EFC_R_FILE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


efc_r = _load_efc_r()

SIGN_OPEN = (
    "sign of Delta Phi_N is not settled by the sources: "
    "EFC_R_CORE_V1_STATUS.md:9 'Delta Phi_N(r) = Phi_N(r) - Phi_N(r_max)' "
    "(negative) vs EFC_R_CORE_V1_STATUS.md:22 'Delta Phi_N(r) = "
    "integral[r to r_max] (v_b^2/r')dr'' (positive); also "
    "EFC_R_COMPLETE_ASSESSMENT.md:57 and the Regime B text read it as "
    "positive. Owner's call — see docs/notes/efc_s_sign_draft_t_3ba9a04d.md")




# ---------------------------------------------------------------------------
# EFC-R: sign of Delta Phi_N, synthetic g_N = 1
# ---------------------------------------------------------------------------

@pytest.mark.xfail(strict=True, reason=SIGN_OPEN)
@pytest.mark.parametrize("r_max, expected", [(4.0, -3.0), (8.0, -7.0)])
@pytest.mark.parametrize("n", [4, 8, 50])
def test_delta_phi_matches_definition_for_unit_g(r_max, expected, n):
    # g_N = V_b^2 / r = 1  =>  Phi_N(r) = r + const
    # Delta Phi_N(1) = Phi_N(1) - Phi_N(r_max) = 1 - r_max
    r = np.linspace(1.0, r_max, n)
    v_b = np.sqrt(r)
    d = efc_r.compute_phi_N(r, v_b)
    assert d[-1] == 0.0
    assert d[0] == pytest.approx(expected, abs=1e-12)


@pytest.mark.xfail(strict=True, reason=SIGN_OPEN)
def test_delta_phi_is_consistent_with_the_first_term():
    # velocity_efc_r uses dPhi_N/dr = +V_b^2/r. Delta Phi_N must then have
    # the derivative +g_N as well, whatever the profile.
    r = np.linspace(0.5, 20.0, 400)
    v_b = 120.0 * np.sqrt(r / (r + 3.0))
    d = efc_r.compute_phi_N(r, v_b)
    slope = np.gradient(d, r)
    g = v_b ** 2 / r
    assert np.allclose(slope[5:-5], g[5:-5], rtol=1e-3)


# Independent of the Delta Phi_N sign: S_c = S_inf gives dS/dr = 0 exactly,
# so v^2 = r g_N (1 + alpha S) = r g_N (1 - 2*0.9) < 0 for alpha = -2.
_NEG = dict(alpha=-2.0, S_c=0.9, S_inf=0.9, r_S=2.0)


def test_negative_v_squared_is_rejected_not_clipped():
    r = np.linspace(1.0, 8.0, 8)
    v_b = 100.0 * np.ones(8)
    assert np.all(efc_r.dS_dr(r, 0.9, 0.9, 2.0) == 0.0)
    with pytest.raises(efc_r.NegativeVSquared):
        efc_r.velocity_efc_r(r, v_b, *_NEG.values())


def test_chi_squared_rejects_point_with_negative_v_squared():
    r = np.linspace(1.0, 8.0, 8)
    v_b = 100.0 * np.ones(8)
    chi = efc_r.chi_squared(list(_NEG.values()), r, np.ones(8), np.ones(8), v_b)
    assert chi == np.inf


def test_efc_r_rejects_s_outside_domain():
    r = np.linspace(1.0, 8.0, 8)
    v_b = 100.0 * np.ones(8)
    with pytest.raises(efc_r.EntropyOutOfRange):
        efc_r.velocity_efc_r(r, v_b, 0.5, 0.1, 1.2, 2.0)


# ---------------------------------------------------------------------------
# EFC-S: S domain
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("S", [1.05021, -0.01, np.nan])
def test_energy_flow_rejects_s_outside_domain(S):
    with pytest.raises(EntropyOutOfRange):
        compute_energy_flow(np.ones(3), np.full(3, S))


@pytest.mark.parametrize("S", [0.0, 0.5, 1.0])
def test_energy_flow_accepts_domain_edges(S):
    ef = compute_energy_flow(np.ones(3), np.full(3, S))
    assert np.all(ef >= 0.0)


def test_entropy_field_rejects_s0_above_one():
    p = EFCParameters(entropy_scale=1.5, length_scale=1.0,
                      flow_constant=1.0, velocity_scale=1.0)
    x = np.array([[5.0, 0.0, 0.0]])
    with pytest.raises(EntropyOutOfRange):
        entropy_field(x, p)


def test_h_profile_value_quoted_in_review():
    # The review figure: S = S0 + 1 - exp(-r/rs) at S0 = 0.1, r/rs = 3.
    assert 0.1 + 1.0 - np.exp(-3.0) == pytest.approx(1.05021, abs=5e-6)
    with pytest.raises(EntropyOutOfRange):
        compute_energy_flow(1.0, 0.1 + 1.0 - np.exp(-3.0))


@pytest.mark.xfail(strict=True, reason=(
    "theory/formal/efc-h-model/index.json defines S(r) = 'S0 + 1 - exp(-r/rs)', "
    "which leaves 0 <= S <= 1 (efc-header) for r > rs*ln(1/S0); the intended "
    "profile is not stated anywhere, so it is not chosen here — owner's call"))
def test_h_model_profile_stays_in_domain():
    spec = json.loads(H_MODEL.read_text(encoding="utf-8"))
    assert spec["profiles"]["S(r)"] == "S0 + 1 - exp(-r/rs)"
    x = np.linspace(0.0, 10.0, 101)
    for S0 in (0.0, 0.1, 0.5):
        S = S0 + 1.0 - np.exp(-x)
        assert np.all((S >= 0.0) & (S <= 1.0))


@pytest.mark.xfail(strict=True, reason=(
    "efc_core.rotation_velocity computes v^2 = |E_f| * r; efc-h-model/index.json "
    "defines v2(r) = r * dEf/dr, which is 0 for the constant baseline and < 0 "
    "for the H profiles themselves. Form and sign are not settled by any "
    "definition in the repo — owner's call"))
def test_core_rotation_matches_h_model_dynamics():
    r = np.linspace(1.0, 20.0, 50)
    model = EFCModel(EFCParameters(entropy_scale=0.1, length_scale=8.0,
                                   flow_constant=1.0, velocity_scale=200.0))
    x = np.stack([r, np.zeros_like(r), np.zeros_like(r)], axis=1)
    ef = model._compute_Ef(x)
    v2_def = r * np.gradient(ef, r)
    assert np.allclose(model.rotation_velocity(r) ** 2, v2_def, rtol=1e-9, atol=0.0)


# ---------------------------------------------------------------------------
# Fit guard: insensitive rotation branch, entropy_scale without effect
# ---------------------------------------------------------------------------

def test_entropy_scale_cannot_act_through_one_minus_s_in_float64():
    lo, hi = build_parameters().free_params[0].bounds
    assert build_parameters().free_params[0].name == "entropy_scale"
    assert 1.0 - lo == 1.0
    assert 1.0 - hi == 1.0


def test_core_branch_ignores_every_fitted_parameter():
    eng = EFCRotation()
    r = np.array([1.0, 4.0, 8.0, 20.0])
    pv = build_parameters()
    lo = {p.name: p.bounds[0] for p in pv.free_params}
    hi = {p.name: p.bounds[1] for p in pv.free_params}
    a, b = eng.compute(lo, r), eng.compute(hi, r)
    assert eng.last_branch == "efc_core"
    assert np.array_equal(a, b)


def test_guard_refuses_fit_on_core_branch():
    with pytest.raises(InsensitiveFitError, match="entropy_scale"):
        guard_fit_sensitivity(EFCRotation(), build_parameters(),
                              np.linspace(1.0, 20.0, 10))


def test_fallback_branch_is_flagged_and_guard_refuses(monkeypatch):
    # None in sys.modules makes the import raise ImportError -> fallback.
    monkeypatch.setitem(sys.modules, "efc.core.efc_core", None)
    eng = EFCRotation()
    r = np.linspace(1.0, 20.0, 10)
    with pytest.warns(RuntimeWarning, match="fell back"):
        v = eng.compute(build_parameters().to_dict(), r)
    assert eng.last_branch == "fallback"
    assert np.all(np.isfinite(v))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        with pytest.raises(InsensitiveFitError, match="fallback"):
            guard_fit_sensitivity(eng, build_parameters(), r)


class _NanEngine:
    last_branch = "efc_core"

    def compute(self, p, r):
        if p["length_scale"] == 100.0:
            return np.full_like(r, np.nan)
        return p["velocity_scale"] * np.sqrt(r / (r + p["length_scale"]))


def test_guard_reports_nan_separately():
    with pytest.raises(InsensitiveFitError, match="not finite"):
        guard_fit_sensitivity(_NanEngine(), build_parameters(),
                              np.linspace(1.0, 20.0, 10))


class _TinyEffectEngine:
    """flow_constant moves the curve by ~1e-9 relative: below the 1e-6 floor."""

    last_branch = "efc_core"

    def compute(self, p, r):
        return (p["velocity_scale"] * np.sqrt(r / (r + p["length_scale"]))
                * (1.0 + np.log10(p["entropy_scale"]) / 100.0)
                * (1.0 + 1e-11 * p["flow_constant"]))


def test_guard_treats_sub_tolerance_effect_as_none():
    with pytest.raises(InsensitiveFitError, match="flow_constant"):
        guard_fit_sensitivity(_TinyEffectEngine(), build_parameters(),
                              np.linspace(1.0, 20.0, 10))


class _SensitiveEngine:
    """Positive control: a curve that depends on every free parameter."""

    last_branch = "efc_core"

    def compute(self, p, r):
        return (p["velocity_scale"] * np.sqrt(r / (r + p["length_scale"]))
                * (1.0 + np.log10(p["entropy_scale"]) / 100.0)
                * (1.0 + p["flow_constant"] / 1000.0))


def test_guard_allows_a_sensitive_engine():
    effect = guard_fit_sensitivity(_SensitiveEngine(), build_parameters(),
                                   np.linspace(1.0, 20.0, 10))
    assert set(effect) == {"entropy_scale", "length_scale",
                           "flow_constant", "velocity_scale"}
    assert all(e > 1e-6 for e in effect.values())
