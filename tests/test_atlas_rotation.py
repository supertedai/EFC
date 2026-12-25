"""The EFC-R projection and legacy diagnostics exercise different equations."""
import builtins
import sys

import numpy as np
import pytest

from efc_inference.engine.rotation import EFCRotation


LEGACY = dict(length_scale=8., flow_constant=1., entropy_scale=1.e-24,
              velocity_scale=200.)
INPUTS = dict(phi_n=[-2., -1.], dphi_n_dr=[1., 1.], potential_reference=3.,
              alpha=.5, S_c=.2, S_inf=.8, r_S=1.)


def projection(**changes):
    return EFCRotation.efc_r_velocity([1., 2.], **{**INPUTS, **changes})


def test_product_rule_and_newtonian_limit():
    # Phi_N = r - 3. This gives a(r) = 1.4 + 0.3 (r - 4) exp(-r).
    np.testing.assert_allclose(projection()**2, [1.4 - .9/np.e, 2.8 - 1.2/np.e**2],
                               rtol=1e-13)
    np.testing.assert_allclose(projection(alpha=0.)**2, [1., 2.], rtol=1e-13)


@pytest.mark.parametrize("core,outer", [(.7, .1), (0., 1.)])
def test_signed_derivative_against_point_mass(core, outer):
    # Independently differentiate the entire product. No absolute value of S'.
    r = np.array([.1, 1., 8., 11.])

    def potential(t):
        return -500. / t * (1 + .35 * (outer + (core - outer)*np.exp(-t / 2.)))

    h = r * 1.e-5
    expected = r * (potential(r+h) - potential(r-h)) / (2*h)
    v = EFCRotation.efc_r_velocity(
        r, phi_n=-500./r, dphi_n_dr=500./r**2, potential_reference=np.inf,
        alpha=.35, S_c=core, S_inf=outer, r_S=2.)
    np.testing.assert_allclose(v**2, expected, rtol=2e-9)


def test_identical_curves_do_not_determine_the_three_amplitudes():
    # Phi_eff depends on the two products alpha*S_c and alpha*S_inf.
    a = projection(alpha=.5, S_c=.2, S_inf=.8)
    b = projection(alpha=1., S_c=.1, S_inf=.4)
    np.testing.assert_array_equal(a, b)
    assert not np.allclose(a, projection(alpha=1., S_c=.2, S_inf=.8))


def test_reference_shift_has_the_predicted_effect():
    # Phi_N = r - 2. The slope is unchanged, but the speed depends on the zero.
    changed = projection(phi_n=[-1., 0.], potential_reference=2.)
    r = np.array([1., 2.])
    np.testing.assert_allclose(changed**2 - projection()**2, .3*r*np.exp(-r), rtol=1e-13)
    with pytest.raises(ValueError, match="reference"):
        projection(potential_reference=2.)


def test_invalid_squared_speed_is_never_clipped_or_reflected():
    # Phi_N = r - 100, so the gradient term dominates and both v^2 are negative.
    with pytest.raises(ValueError, match="real circular"):
        projection(phi_n=[-99., -98.], potential_reference=100.)


@pytest.mark.parametrize("bad", [
    dict(phi_n=[-1.]), dict(phi_n=[-1., np.nan]), dict(dphi_n_dr=[1.]),
    dict(dphi_n_dr=[1., np.inf]), dict(phi_n=[-1.j, -1.]), dict(alpha=True),
    dict(alpha=np.nan), dict(S_c=-.01), dict(S_inf=1.01), dict(S_c=.8),
    dict(S_c=1.1), dict(S_inf=-.1), dict(r_S=0.), dict(r_S=-1.), dict(r_S=np.inf),
    dict(r_S=1.e-8), dict(potential_reference=0.), dict(potential_reference=np.nan),
])
def test_undeclared_or_nonphysical_inputs_are_rejected(bad):
    with pytest.raises(ValueError):
        projection(**bad)


@pytest.mark.parametrize("r", [[], [0., 1.], [-1., 2.], [np.nan, 2.], [[1., 2.]]])
def test_positive_radii_required(r):
    with pytest.raises(ValueError):
        EFCRotation.efc_r_velocity(r, **INPUTS)


def test_legacy_is_still_parameter_blind_and_cannot_select_efc_r():
    engine = EFCRotation()
    r = np.array([1., 4., 16.])
    # This is a code-unit identity, not a velocity scale in km/s.
    np.testing.assert_allclose(engine.compute(LEGACY, r), np.sqrt(5.e-25*r),
                               atol=0., rtol=1e-14)
    assert engine.last_branch == "efc_core"
    assert np.isnan(engine.compute(INPUTS, r.astype(int))).all()
    assert engine.last_branch == "invalid"


def test_only_a_missing_core_can_select_the_flagged_fallback(monkeypatch):
    engine = EFCRotation()
    with monkeypatch.context() as missing:
        missing.setitem(sys.modules, "efc.core.efc_core", None)
        with pytest.warns(RuntimeWarning, match="fell back"):
            v = engine.compute(LEGACY, np.array([8., 24.]))
        assert engine.last_branch == "fallback"
        np.testing.assert_allclose(v**2, [20000., 30000.])

    from efc.core.efc_core import EFCModel

    def unavailable(*args):
        raise ModuleNotFoundError("missing dependency", name="dependency")

    monkeypatch.setattr(EFCModel, "rotation_velocity", unavailable)
    with pytest.raises(ModuleNotFoundError, match="dependency"):
        engine.compute(LEGACY, np.array([1., 2.]))
    assert engine.last_branch == "invalid"


def test_dependency_missing_during_import_cannot_change_the_rotation_law(monkeypatch):
    original = builtins.__import__

    def missing_dependency(name, *args, **kwargs):
        if name == "efc.core.efc_core":
            raise ModuleNotFoundError("missing dependency", name="dependency")
        return original(name, *args, **kwargs)

    engine = EFCRotation()
    with monkeypatch.context() as patch:
        patch.setattr(builtins, "__import__", missing_dependency)
        with pytest.raises(ModuleNotFoundError, match="dependency"):
            engine.compute(LEGACY, np.array([1., 2.]))
    assert engine.last_branch == "invalid"


def test_reading_the_legacy_curve_preserves_the_callers_random_stream():
    before = np.random.get_state()
    try:
        np.random.seed(214)
        EFCRotation().compute(LEGACY, np.array([1., 2.]))
        np.testing.assert_array_equal(np.random.random(4), np.random.RandomState(214).random(4))
    finally:
        np.random.set_state(before)
