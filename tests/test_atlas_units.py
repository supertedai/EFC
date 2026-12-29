"""Dimensional checks independent of the fixed-unit arithmetic probes."""
import numpy as np
import pytest

from efc_inference.engine.jordskjelv import JordskjelvEngine
from efc_inference.engine.mu_kz import MuKZEngine


FAULT = dict(skjaermodul=4e10, areal=3e6, slip_m=.25, terskel=2e6, lade_rate=12500.)
FIELD = dict(alpha=.05, phi_bar=.5, rho_bar=2., rho_crit=4., gamma0=9.)


def test_supplied_slip_sets_moment_and_magnitude():
    engine = JordskjelvEngine()
    # 40 GPa, 3 square kilometres, 25 cm of slip.
    moment = 3e16
    assert engine.seismisk_moment(FAULT) == moment
    np.testing.assert_array_equal(engine.compute(FAULT, [1e6, 2e6, 8e6]), [0., moment, moment])
    assert engine.magnitude(FAULT) == pytest.approx(4.91808083648)
    assert engine.magnitude(dict(FAULT, slip_m=250.)) - engine.magnitude(FAULT) == pytest.approx(2.)
    for key in ("skjaermodul", "areal", "slip_m"):
        doubled = {**FAULT, key: 2 * FAULT[key]}
        assert engine.seismisk_moment(doubled) == 2 * moment
        assert engine.gjentakelsestid(doubled) == engine.gjentakelsestid(FAULT)
    # A trigger change affects recurrence and release timing, not slip.
    changed = dict(FAULT, terskel=4e6)
    assert engine.gjentakelsestid(changed) == 320.
    np.testing.assert_array_equal(engine.compute(changed, [2e6, 4e6]), [0., moment])


def test_recurrence_does_not_require_a_slip_assumption():
    engine = JordskjelvEngine()
    legacy = FAULT.copy()
    del legacy["slip_m"]
    assert engine.gjentakelsestid(legacy) == 160.
    assert not engine.validate_params(legacy)
    assert np.isnan(engine.seismisk_moment(legacy))
    assert np.isnan(engine.magnitude(legacy))
    assert np.isnan(engine.compute(legacy, [0., 2e6])).all()


@pytest.mark.parametrize("key", list(FAULT))
def test_invalid_fault_inputs_do_not_masquerade_as_holding(key):
    engine = JordskjelvEngine()
    for value in (0., -1., np.inf, np.nan, True, None, "1", [1.]):
        params = {**FAULT, key: value}
        assert not engine.validate_params(params)
        assert np.isnan(engine.compute(params, [0., 4e6])).all()
        if key in ("slip_m", "areal", "skjaermodul"):
            assert np.isnan(engine.seismisk_moment(params))
            assert np.isnan(engine.magnitude(params))
        else:
            assert np.isnan(engine.gjentakelsestid(params))


def test_eq17_signed_density_and_mass_unit_invariance():
    engine = MuKZEngine()
    # Eq. 48 gives Gamma' = 1 here. Eq. 17 is linear in signed delta_rho.
    assert engine.delta_phi(FIELD, 1., 2., .125) == pytest.approx(1 / 32)
    assert engine.delta_phi(FIELD, 1., 2., -.125) == pytest.approx(-1 / 32)
    assert engine.delta_phi(FIELD, .5, 2., .125) == pytest.approx(1 / 128)
    assert engine.delta_phi(FIELD, 1., 4., .125) == pytest.approx(1 / 128)
    assert engine.delta_phi(FIELD, 1., 2., 0.) == 0.
    assert engine.delta_phi(dict(FIELD, gamma0=0.), 1., 2., .125) == 0.
    # With dimensionless phi, Gamma scales as mass squared and rho as mass^4.
    for scale in (.125, 2., 31.):
        p = dict(FIELD, rho_bar=2 * scale**4, rho_crit=4 * scale**4,
                 gamma0=9 * scale**2)
        assert engine.delta_phi(p, 1., 2 * scale, .125 * scale**4) == pytest.approx(1 / 32)
        assert engine.mu_zero_source(dict(p, gamma0=0.), 1., 2 * scale) == pytest.approx(40 / 41)


def test_zero_source_is_exact_and_keeps_nonminimal_coupling():
    engine = MuKZEngine()
    params = dict(FIELD, gamma0=0.)
    assert engine.mu_zero_source(params, .4, 2.) == pytest.approx(40 / 41)
    assert engine.mu_zero_source(dict(params, alpha=0.), .4, 2.) == 1.
    for amplitude in (9., 1e-25, -1e-25):
        with pytest.raises(ValueError, match="gamma0"):
            engine.mu_zero_source(dict(params, gamma0=amplitude), 1., 2.)
    for alpha in (-2., -3., np.nan):
        with pytest.raises(ValueError):
            engine.mu_zero_source(dict(params, alpha=alpha), 1., 2.)


def test_restricted_limits_reject_invalid_modes_and_backgrounds():
    engine = MuKZEngine()
    params = dict(FIELD, gamma0=0.)
    for value in (0., -1., np.inf, np.nan, True, None):
        for a, k in ((value, 2.), (1., value)):
            with pytest.raises(ValueError):
                engine.delta_phi(FIELD, a, k, .125)
            with pytest.raises(ValueError):
                engine.mu_zero_source(params, a, k)
    for invalid in (dict(rho_bar=-1.), dict(rho_bar=4.), dict(rho_bar=5.),
                    dict(rho_crit=np.inf), dict(rho_crit=0.), dict(gamma0=None)):
        with pytest.raises(ValueError):
            engine.delta_phi({**FIELD, **invalid}, 1., 2., .125)
        with pytest.raises(ValueError):
            engine.mu_zero_source({**params, **invalid}, 1., 2.)
    for value in (np.nan, np.inf, True, "0", None):
        with pytest.raises(ValueError):
            engine.delta_phi(FIELD, 1., 2., value)
    for key in params:
        missing = params.copy()
        del missing[key]
        with pytest.raises(ValueError):
            engine.mu_zero_source(missing, 1., 2.)
        if key in ("gamma0", "rho_bar", "rho_crit"):
            with pytest.raises(ValueError):
                engine.delta_phi(missing, 1., 2., .125)


def test_reference_diagnostic_rejects_invalid_domains_and_shape():
    engine = MuKZEngine()
    params = dict(FIELD, K0=2., M_Pl=2., phi_dot_bar=1., lambda_dot_bar=0.)
    result = engine.compute(params, [(1., 2.), (0., 1.), (1., 0.), (1., np.nan), (1., -1.)])
    assert np.isfinite(result[0]) and np.isnan(result[1:]).all()
    for change in (dict(rho_bar=-1.), dict(rho_bar=4.), dict(alpha=-2.),
                   dict(M_Pl=0.), dict(gamma0=None), dict(K0=True)):
        bad = {**params, **change}
        assert np.isnan(engine.compute(bad, (1., 2.))).all()
        assert np.isnan(engine.mu_at(bad, 1., 2.))
    with pytest.raises(ValueError):
        engine.compute(params, [1., 2., 3.])


def test_invalid_numerical_mode_does_not_erase_other_modes():
    engine = MuKZEngine()
    params = dict(FIELD, K0=2., M_Pl=2., phi_dot_bar=1., lambda_dot_bar=0.)
    y = engine.compute(params, [(1., 2.), (1., 1.e-90), (1., 1.e80), (1., 4.)])
    assert np.isnan(y[1:3]).all()
    np.testing.assert_allclose(y[[0, 3]], engine.compute(params, [(1., 2.), (1., 4.)]))
    assert np.isfinite(y[[0, 3]]).all()
    assert not engine.validate_params(dict(params, K0=-4.))
    assert np.isnan(engine.mu_at(dict(params, K0=-4.), 1., 1.))


def test_integer_inputs_do_not_break_finite_check():
    e = JordskjelvEngine()
    assert e.seismisk_moment(dict(FAULT, areal=10**20)) == pytest.approx(1.e30)
    assert np.isnan(e.seismisk_moment(dict(FAULT, areal=10**500)))


def test_eq17_extreme_intermediate_ratios_keep_the_signed_result():
    engine = MuKZEngine()
    field = dict(FIELD, rho_crit=1e300, rho_bar=5e299, gamma0=1e300)
    # A density ratio of 1e-400 rounds to zero in binary64. The complete
    # expression still has a representable value and must keep its sign.
    for sign in (-1., 1.):
        value = engine.delta_phi(field, 1., 1., sign * 1e-100)
        assert value == pytest.approx(sign * 1e-100 / 2.25, abs=0., rel=1e-14)
    assert engine.delta_phi(field, 1., 1e-150, 0.) == 0.
    assert engine.delta_phi(field, 1e-150, 1e-150, 1e-100) == pytest.approx(
        1e-100 / 2.25, abs=0., rel=1e-14)
    with pytest.raises(ValueError):
        engine.delta_phi(field, 1e-300, 1., 1e-100)
    with pytest.raises(ValueError):
        engine.delta_phi(field, 1., 1e-300, 1e-100)
