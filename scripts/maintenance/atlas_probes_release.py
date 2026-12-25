"""Threshold, scaling and calibration checks for four idealized release models."""
from __future__ import annotations

import math

import numpy as np

from atlas_probe import Probe


def _release(probe, engine, params, threshold, at_threshold, at_double):
    """Check both sides of the trigger and invalid samples in the same batch."""
    inputs = np.array([0., np.nextafter(threshold, 0.), threshold, 2 * threshold,
                       -threshold, np.nan, np.inf, -np.inf])
    result = engine.compute(params, inputs)
    probe.require("batch_shape", result.shape == inputs.shape)
    probe.close("trigger_and_local_response", result[:4], [0., 0., at_threshold, at_double])
    probe.require("invalid_coordinates", np.isnan(result[4:]).all())


def _quake(engine, params):
    p = Probe("jordskjelv")
    q = dict(params, terskel=2e6, areal=3e6, lade_rate=12500., skjaermodul=4e10,
             slip_m=.25)
    # A 0.25 m mean slip over 3 km^2 at 40 GPa gives 3e16 N m.
    _release(p, engine, q, 2e6, 3e16, 3e16)
    p.close("double_area", engine.compute(dict(q, areal=6e6), [3e6]), [6e16])
    p.close("half_shear", engine.compute(dict(q, skjaermodul=2e10), [3e6]), [1.5e16])
    p.close("double_slip", engine.compute(dict(q, slip_m=.5), [3e6]), [6e16])
    p.close("trigger_only", engine.compute(dict(q, terskel=4e6), [3e6, 4e6]), [0., 3e16])
    p.close("magnitude", engine.magnitude(q), (math.log10(3e16) - 9.1) * 2/3)
    missing = {k: v for k, v in q.items() if k != "slip_m"}
    p.require("no_implied_slip", np.isnan(engine.compute(missing, [4e6])).all()
              and np.isnan(engine.magnitude(missing)))
    p.require("invalid_slip", np.isnan(engine.compute(dict(q, slip_m=-1.), [4e6])).all())
    p.close("recurrence_years", engine.gjentakelsestid(missing), 160.)
    p.close("double_loading_rate", engine.gjentakelsestid(dict(q, lade_rate=25000.)), 80.)
    return p.report()


def _flare(engine, params):
    p = Probe("solar_flare")
    # A synthetic permeability gives 16 kJ/m^3 at 0.2 T.
    q = dict(params, mu_0=1.25e-6, b_crit=.2, volum=5e17, oppladningsrate=2e-6)
    _release(p, engine, q, .2, 8e21, 3.2e22)
    p.close("double_volume", engine.compute(dict(q, volum=1e18), [.2]), [1.6e22])
    p.close("double_permeability", engine.compute(dict(q, mu_0=2.5e-6), [.2]), [4e21])
    p.close("raised_threshold", engine.compute(dict(q, b_crit=.4), [.2, .4]), [0., 3.2e22])
    p.close("charge_seconds", engine.oppladningstid(q), 1e5)
    p.close("threshold_energy", engine.utlost_energi(q), 8e21)
    p.require("energy_proxy_bins",
              "".join(engine.goes_klasse(e) for e in (8e19, 1e20, 1e21, 1e22, 1e23)) == "ABCMX")
    return p.report()


def _transient(engine, params):
    p = Probe("transient")
    # At 2e30 kg and 40 km the specific binding scale is 3.33715e15 J/kg.
    q = dict(params, G=6.67430e-11, terskelmasse=2e30, radius=4e4, vekstrate=5e19,
             stigningstid_dager=8., haletid_dager=30., stigningseksponent=3.)
    _release(p, engine, q, 2e30, 6.6743e45, 2.66972e46)
    p.close("double_radius", engine.compute(dict(q, radius=8e4), [2e30]), [3.33715e45])
    p.close("half_coupling", engine.compute(dict(q, G=3.33715e-11), [2e30]), [3.33715e45])
    p.close("raised_threshold", engine.compute(dict(q, terskelmasse=4e30), [2e30, 4e30]),
            [0., 2.66972e46])
    p.close("hold_seconds", engine.holdetid(q), 4e10)
    p.close("threshold_energy", engine.utlost_energi(q), 6.6743e45)
    p.close("lightcurve_days", engine.lettkurve(q, [0., 4., 8., 38., 68.]),
            [0., .125, 1., 1. / math.e, 1. / math.e**2])
    return p.report()


def _space_weather(engine, params):
    p = Probe("romvaer")
    q = dict(params, lade_koeffisient=.7, utladningsrate=.25, storm_terskel=5.)
    p.close("signed_field_and_speed",
            engine.compute(q, [[12., 600.], [0., 600.], [-12., 0.], [-12., 600.]]),
            [0., 0., 0., 5.04])
    p.close("equal_driving", engine.compute(q, [[-5., 400.], [-10., 200.]]), [1.4, 1.4])
    p.close("half_gain", engine.compute(dict(q, lade_koeffisient=.35), [-12., 600.]), [2.52])
    p.close("scale_ceiling", engine.compute(q, [[-20., 600.], [-30., 600.]]), [8.4, 9.])
    mixed = engine.compute(q, [[-12., 600.], [np.nan, 300.], [-2., np.nan],
                               [-2., np.inf], [-12., -100.], [2., np.nan], [2., 300.]])
    p.close("valid_neighbours", mixed[[0, -1]], [5.04, 0.])
    p.require("invalid_driving", np.isnan(mixed[1:-1]).all())
    p.require("unknown_storm", engine.storm_niva(q, np.nan) == "invalid")
    p.require("unknown_discharge", np.isnan(engine.utlad(np.nan, q)))
    p.require("threshold_domain", all(
        engine.storm_niva(dict(q, storm_terskel=k), 4.) == "invalid" for k in [4., 10., np.nan]))
    p.require("rate_domain", all(np.isnan(engine.utlad(8., dict(q, utladningsrate=k)))
                                  for k in (-.5, np.nan)))
    p.require("tick_domain", all(np.isnan(engine.utlad(8., q, tikk=k))
                                  for k in (-1, .5, np.nan)))
    p.raises("invalid_pair", ValueError, lambda: engine.compute(q, [-12., 600., -2., 500.]))
    p.close("discharge_three_hour_ticks", [engine.utlad(2., q, tikk=t) for t in (0, 4, 12)],
            [2., 1., 0.])
    levels = [engine.storm_niva(q, k) for k in (4.99, 5., 5.99, 6., 7., 8., 9.)]
    p.require("storm_bin_edges", levels == ["ingen", "G1", "G1", "G2", "G3", "G4", "G5"])
    return p.report()


PROBES = {
    "jordskjelv": _quake,
    "solar_flare": _flare,
    "transient": _transient,
    "romvaer": _space_weather,
}
