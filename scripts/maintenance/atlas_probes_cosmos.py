"""Synthetic checks of the default cosmology engines and the grid source."""
import math

import numpy as np
from scipy.integrate import solve_ivp

from atlas_probe import Probe


def _hubble(engine, params):
    p = Probe("hubble")
    base = dict(params, H0=67., Omega_m=.3, alpha_cosmo=0.)
    z = np.array([0., 1., 3.])
    p.close("matter_only", engine.compute(dict(base, Omega_m=1.), z),
            67. * np.array([1., math.sqrt(8.), 8.]), rtol=1e-12)
    flat = engine.compute(base, z)
    p.close("flat_lcdm", flat, 67. * np.sqrt([1., 3.1, 19.9]), rtol=1e-12)
    p.close("H0_scale", engine.compute(dict(base, H0=73.), z),
            flat * (73. / 67.), rtol=1e-12)

    # At a=1/2 the logistic equals 1/2. Its offset from today is -tanh(5/2)/2.
    for label, alpha in (("positive_gate", .4), ("negative_gate", -.4)):
        y = engine.compute(dict(base, alpha_cosmo=alpha), z[:2])
        expected = 67. * np.sqrt([1., 3.1 - .5 * alpha * math.tanh(2.5)])
        p.close(label, y, expected, rtol=1e-12)
    with np.errstate(invalid="ignore"):
        y = engine.compute(dict(base, alpha_cosmo=8.), z[:2])
    p.require("nonpositive_E2", y[0] == 67. and np.isnan(y[1]))
    mixed = engine.compute(base, [0., -1., -.25, np.nan, np.inf, 1.])
    p.close("valid_prefix_and_suffix", mixed[[0, -1]], flat[:2])
    p.require("past_only", np.isnan(mixed[1:-1]).all())
    p.require("positive_scale", np.isnan(engine.compute(dict(base, H0=0.), z)).all())
    return p.report()


def _growth_reference(z, amplitude):
    """Independent flux form of the Variant A growth equation at Om=.3, alpha=.4.

    Multiply the growth equation by a^3 E and write P = a^3 E dD/da.
    Integrate (D,P) in log(a) without invoking the engine's E, dE or source.
    """
    def expansion(a):
        return np.sqrt(.3 / a**3 + .7 + .2 * (np.tanh(5 * (a - .5)) - np.tanh(2.5)))

    def rhs(log_a, state):
        a = math.exp(log_a)
        e = expansion(a)
        d, flux = state
        return [flux / (a*a*e), .45 * d / (a*e)]

    a0 = .001
    result = solve_ivp(rhs, (math.log(a0), 0.), [a0, a0**3 * expansion(a0)],
                       method="DOP853", dense_output=True, rtol=1e-11, atol=1e-14)
    if not result.success:
        raise RuntimeError("growth reference integration failed")
    a = 1. / (1. + z)
    flux = result.sol(np.log(a))[1]
    return amplitude * flux / (a**2 * expansion(a) * result.y[0, -1])


def _growth(engine, params):
    p = Probe("growth")
    base = dict(params, H0=67., sigma8=.79, Omega_m=1., alpha_cosmo=0.)
    z = np.array([0., 1., 3., 999.])
    # Exact matter-only solution D=a has f=1.
    p.close("matter_only", engine.compute(base, z), .79 / (1. + z), rtol=1e-7)
    active = dict(base, Omega_m=.3, alpha_cosmo=.4)
    z = np.array([1., .25, 0., 2.])
    y = engine.compute(active, z)
    p.close("active_flux", y, _growth_reference(z, .79), rtol=5e-7)
    p.close("sigma8_scale", engine.compute(dict(active, sigma8=.395), z),
            .5 * y, rtol=1e-10)
    p.close("H0_independence", engine.compute(dict(active, H0=73.), z),
            y, rtol=1e-10)
    outside = engine.compute(base, np.array([-.01, 1000.]))
    p.require("integration_range", np.isnan(outside).all())
    return p.report()


def mu_unit_audit(engine, params):
    """Rescale mass units by two with dimensionless phi and c = hbar = 1.

    The action gives K0 and Gamma mass dimension 2. A derivative with respect
    to energy density lowers the dimension by four. This check is distinct
    from the fixed-parameter k-dependence tested by the algebraic probes.
    """
    base = dict(params, alpha=.5, phi_bar=2., phi_dot_bar=1., K0=2., gamma0=9.,
                M_Pl=2., rho_bar=2., rho_crit=4., lambda_dot_bar=0.)
    scaled = dict(base, phi_dot_bar=2., K0=8., gamma0=36., M_Pl=4.,
                  rho_bar=32., rho_crit=64.)
    original = float(engine.compute(base, [[1., 2.]])[0])
    converted = float(engine.compute(scaled, [[1., 4.]])[0])
    if not np.isfinite([original, converted]).all() or np.isclose(
            original, converted, rtol=1e-10, atol=0):
        raise ValueError("mu_kz: unit response changed, review the normalization block")
    return {"nominally_dimensionless": True, "mass_rescaling": 2.0,
            "original": original, "converted": converted, "invariant": False}


def _mu(engine, params):
    p = Probe("mu_kz")
    # Eqs. 24-29 at F=2, K=4, Gamma'=1 and M_Pl=2. With q=(a/k)^2
    # we get (1+3q/4)/(2+q^2). q=1/4, 1/16, 1/64 give exact fractions.
    active = dict(params, alpha=.5, phi_bar=2., phi_dot_bar=1., K0=2.,
                  gamma0=9., M_Pl=2., rho_bar=2., rho_crit=4.)
    ak = np.array([[1., 2.], [.5, 2.], [.5, 4.], [1., 4.]])
    p.close("GR_limit", engine.compute(dict(active, alpha=0., gamma0=0.), ak),
            np.ones(4), rtol=1e-12)
    p.close("inverse_F", engine.compute(dict(active, gamma0=0.), ak),
            np.full(4, .5), rtol=1e-12)
    p.close("wavenumber_response", engine.compute(active, ak),
            np.array([19/33, 268/513, 4144/8193, 268/513]), rtol=1e-12)
    # The velocity flips the kinetic numerator term but leaves stiffness unchanged.
    p.close("velocity_sign", engine.compute(dict(active, phi_dot_bar=-1.), ak[:1]),
            np.array([15/33]), rtol=1e-12)
    with np.errstate(invalid="ignore"):
        wall = engine.compute(dict(active, rho_bar=4.), ak)
    p.require("density_wall", np.isnan(wall).all())
    # Eq. 17 and the exact zero-source limit have independent unit tests.
    zero = dict(active, gamma0=0.)
    p.close("zero_source_mu", engine.mu_zero_source(zero, 1., 2.), .5)
    p.raises("no_active_source", ValueError, lambda: engine.mu_zero_source(active, 1., 2.))
    p.close("signed_perturbation", engine.delta_phi(active, 1., 2., -.125), -1/32)
    p.close("scale_factor", engine.delta_phi(active, .5, 2., .125), 1/128)
    scaled = dict(active, gamma0=36., rho_bar=32., rho_crit=64.)
    p.close("mass_unit_invariance", engine.delta_phi(scaled, 1., 4., 2.), 1/32)
    p.raises("perturbation_wall", ValueError,
             lambda: engine.delta_phi(dict(active, rho_bar=4.), 1., 2., .125))
    return p.report()


def _grid(engine, params):
    p = Probe("grid_mikro")
    base = dict(params, Gamma0=12., rho_crit=9.)
    rho = np.array([0., 1., 9., 81., 729.])
    # Square-root weights 0, 1/3, 1, 3, 9 for B+. A uses their squares.
    y = engine.compute(base, rho)
    p.close("B_plus", y, np.array([0., 3., 6., 9., 10.8]), rtol=1e-12)
    p.close("density_units", engine.compute(dict(base, rho_crit=90.), 10. * rho),
            y, rtol=1e-12)
    p.close("amplitude_scale", engine.compute(dict(base, Gamma0=4.), rho),
            y / 3., rtol=1e-12)
    a = [engine.gamma(dict(base, rho=v), scenario="A") for v in (1., 9., 81.)]
    p.close("scenario_A", np.array(a), np.array([1.2, 6., 10.8]), rtol=1e-12)
    p.close("density_of_states", engine.deff(dict(base, rho=81.)), 3., rtol=1e-12)
    p.require("negative_density", np.isnan(engine.compute(base, np.array([-1.]))[0]))
    p.require("invalid_scale", np.isnan(engine.compute(dict(base, rho_crit=0.), rho)).all())
    return p.report()


PROBES = {"hubble": _hubble, "growth": _growth, "mu_kz": _mu, "grid_mikro": _grid}
