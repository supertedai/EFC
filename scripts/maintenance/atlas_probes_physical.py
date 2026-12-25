"""Independent checks of the public compute outputs, using synthetic inputs."""
from __future__ import annotations

import numpy as np

from atlas_probe import Probe


def orbital(engine, params):
    p = Probe("orbital")
    a = params["a"]
    # Recover orbital energy from kinetic and potential energies on a circle.
    mu = params["G"] * (params["M_sentral"] + params["m_objekt"])
    speed = np.sqrt(mu / a)
    energy = speed**2 / 2 - mu / a
    axes = np.array([[a, 0.], [a, .7], [2*a, .3], [-a, 1.4], [0., 1.]])
    y = engine.compute(params, axes)
    p.require("one_energy_per_orbit", y.shape == (5,))
    p.close("single_pair", engine.compute(params, [a, .25]), [energy])
    scaled = dict(params, M_sentral=2 * params["M_sentral"], m_objekt=2 * params["m_objekt"])
    p.close("mass_scaling", engine.compute(scaled, axes[:1]), [2*energy])
    p.close("circular_energy", y[0], energy)
    p.close("eccentricity_invariance", y[1], energy)
    p.close("double_axis", y[2], energy / 2)
    p.close("unbound_sign", y[3], -energy)
    p.require("zero_axis_undefined", np.isnan(y[4]))
    heavier = dict(params, m_objekt=params["M_sentral"])
    p.close("equal_masses", engine.compute(heavier, axes[:1]),
            [-params["G"] * params["M_sentral"] / a])
    return p.report()


def tidevann(engine, params):
    p = Probe("tidevann")
    r = params["avstand"]
    # Differentiate point-mass gravity numerically, with h/r small enough
    # that the omitted O((h/r)^2) correction is below the tolerance.
    h = 1e-5 * r
    mu = params["G"] * params["m_objekt"]
    gradient = (mu / (r-h)**2 - mu / (r+h)**2) / (2*h)
    acceleration = gradient * params["radius_sentral"]
    y = engine.compute(params, np.array([r, 2*r, 0., -r]))
    p.require("batch_shape", y.shape == (4,))
    small = dict(params, radius_sentral=.5*params["radius_sentral"])
    p.close("smaller_radius", engine.compute(small, [r]), [.5*acceleration])
    p.close("gravity_gradient", y[0], acceleration, rtol=1e-8)
    p.close("double_distance", y[1], acceleration / 8, rtol=1e-8)
    p.require("nonpositive_distance", np.isnan(y[2:]).all())
    changed = dict(params, m_objekt=2*params["m_objekt"])
    p.close("double_attractor_mass", engine.compute(changed, [r]), [2*acceleration])
    return p.report()


def water(engine, params):
    p = Probe("water")
    # Reference points and calibration window from tests/test_water_engine.py.
    t = np.array([273.16, 300., 323.15, 373.15])
    pressures = engine.compute(params, t)
    p.close("triple_point", pressures[0], 611.657)
    p.close("vapour_reference", pressures[1:], [3536.9, 12352., 101325.], rtol=.02)
    p.require("strictly_increasing", np.all(np.diff(pressures) > 0))
    outside = engine.compute(params, np.array([273.15, 373.16]))
    p.require("no_extrapolation", outside.shape == (2,) and np.isnan(outside).all())
    mixed = engine.compute(params, np.r_[273.159, t, 373.151])
    p.require("mixed_domain", mixed.shape == (6,) and np.isnan(mixed[[0, -1]]).all())
    p.close("preserve_valid_samples", mixed[1:-1], pressures)

    # With constant latent heat the integral has an exact elementary form.
    # Allow for the engine's finite 400-point trapezoidal rule.
    fixed = dict(params, watson_exponent=0., latent_vaporization_ref=2.1e6)
    analytic = 611.657 * np.exp(2.1e6 / 461.5 * (1/t[0] - 1/t))
    p.close("constant_latent_heat", engine.compute(fixed, t), analytic, rtol=2e-6)
    scaled = dict(fixed, gas_constant=2*461.5, latent_vaporization_ref=4.2e6)
    p.close("specific_gas_constant", engine.compute(scaled, t), analytic, rtol=2e-6)

    # Recover latent heat from a local pressure slope in the active model.
    h = 1e-3
    lo, hi = engine.compute(params, np.array([300.-h, 300.+h]))
    inferred = 461.5 * 300**2 * np.log(hi / lo) / (2*h)
    expected = 2.257e6 * ((647.096-300.) / (647.096-373.15))**.33
    p.close("latent_heat_from_slope", inferred, expected, rtol=2e-6)
    return p.report()


def klima(engine, params):
    p = Probe("klima")
    # Check net radiative power at the returned temperatures instead of
    # solving for temperature by the production fourth-root expression.
    albedos = np.array([.15, .30, .35])
    temp = engine.compute(params, albedos)
    eps_sigma = params["emissivitet"] * params["stefan_boltzmann"]
    solar = params["solarkonstant"]
    p.close("radiative_balance", 4*eps_sigma*temp**4, solar*(1-albedos))
    p.require("albedo_cooling", np.all(np.diff(temp) < 0))
    modified = dict(params, solarkonstant=solar * 1.1**4)
    changed = dict(params, emissivitet=.9*params["emissivitet"])
    p.close("emissivity", engine.compute(changed, albedos), temp / .9**.25)
    p.close("solar_scaling", engine.compute(modified, albedos), 1.1*temp)
    inertia = dict(params, hav_varmekapasitet=2*params["hav_varmekapasitet"])
    p.close("equilibrium_independent_of_capacity", engine.compute(inertia, albedos), temp)
    threshold = 1 - 4*eps_sigma*273.15**4 / solar
    warm, cold = engine.compute(params, [threshold-1e-5, threshold+1e-5])
    p.require("freezing_boundary", not engine.har_varm_likevekt(dict(params, albedo=threshold))
              and np.isnan(engine.compute(params, [threshold])[0]))
    near = np.nextafter(threshold, 0.)
    p.require("consistent_rounding", engine.har_varm_likevekt(dict(params, albedo=near))
              == np.isfinite(engine.compute(params, [near])[0]))
    p.require("physical_albedo", np.isnan(engine.compute(params, [-.2, 1.1, np.nan])).all())
    p.require("warm_branch_only", warm > 273.15 and np.isnan(cold))
    return p.report()


def victron(engine, params):
    p = Probe("victron")
    # An imposed knee at sample 8. Voltage reaches a plateau there and
    # current switches from constant to a steady decline. No site data.
    t = np.arange(16, dtype=float)
    v = np.minimum(3.6, 2.8 + .1*t)
    i = 20. - 2*np.maximum(t-8, 0)
    curve = dict(params, v_series=v, i_series=i)
    expected = (t >= 8).astype(int)
    p.close("imposed_knee", engine.compute(curve, t), expected)
    p.close("time_origin", engine.compute(curve, t+100), expected)
    # Slower decay per second cannot meet the original rate threshold.
    # Converting both rate thresholds to the new time unit restores labels.
    p.require("slow_decay", not engine.compute(curve, 100*t).any())
    scaled = dict(curve, di_threshold=curve["di_threshold"]/100,
                  cc_flat_threshold=curve["cc_flat_threshold"]/100)
    p.close("time_unit_conversion", engine.compute(scaled, 100*t), expected)
    for label, change in (
        ("current_rise", dict(i_series=40.-i)),
        ("no_plateau", dict(i_series=20.-t)),
        ("one_sample_dip", dict(i_series=20.-3*(t == 9))),
        ("voltage_still_rising", dict(v_series=2.8+.1*t)),
    ):
        p.require(label, not engine.compute({**curve, **change}, t).any())
    # Move the knee off the first test index. A valid candidate needs
    # five preceding bins and confirmation in at least two of three bins.
    for k, n in ((6, 1), (6, 2), (4, 2)):
        synthetic = dict(curve, i_series=20.-2*np.maximum(t-k, 0),
                         v_series=np.where((t >= k) & (t <= k+n), 3.6, 3.3))
        target = (t >= 6).astype(int) if (k, n) == (6, 2) else np.zeros_like(t)
        p.close(f"confirmation_{k}_{n}", engine.compute(synthetic, t), target)
    p.require("unordered_times", not engine.compute(curve, -t).any())
    return p.report()


PROBES = {
    "orbital": orbital, "tidevann": tidevann, "water": water,
    "klima": klima, "victron": victron,
}
