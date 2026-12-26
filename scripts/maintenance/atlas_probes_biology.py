"""Independent checks of the biology engines' public compute output.

Separate from the physical probes because the biology surface is new and its
own: this is the first biology engine registered as a bridge, and the checks
recompute the power law through exp/log rather than the engine's ** operator,
so a mistake in one does not hide in the other.
"""
from __future__ import annotations

import numpy as np

from atlas_probe import Probe


def kleiber(engine, params):
    p = Probe("kleiber")
    b = params["scaling_exponent"]
    b0 = params["normalization_w_per_kg_exp"]
    masses = np.array([1e-3, 1.0, 70.0, 4000.0])

    # Recompute through exp/log — a different code path from x ** b.
    expected = b0 * np.exp(b * np.log(masses))
    y = engine.compute(params, masses)
    p.require("one_rate_per_mass", y.shape == masses.shape)
    p.close("power_law", y, expected, rtol=1e-12)
    p.close("unit_anchor_one_kilogram", engine.compute(params, [1.0]), [b0], rtol=1e-12)
    p.close("scaling_invariance", engine.compute(params, 2 * masses), y * 2**b, rtol=1e-12)

    louder = dict(params, normalization_w_per_kg_exp=2 * b0)
    p.close("normalization_scaling", engine.compute(louder, masses), 2 * y, rtol=1e-12)
    p.require("sublinear_in_mass",
              bool(np.all(np.diff(y) > 0))
              and bool(np.all(np.diff(y / masses) < 0)))

    outside = np.array([params["mass_min_kg"] / 2, params["mass_max_kg"] * 2, 0., np.nan])
    p.require("mass_window_refused", bool(np.isnan(engine.compute(params, outside)).all()))

    mixed = np.r_[0., masses, np.inf]
    got = engine.compute(params, mixed)
    p.require("mixed_domain", bool(np.isnan(got[[0, -1]]).all()))
    p.close("valid_samples_preserved", got[1:-1], y, rtol=0.)

    # The exponent gate withholds the WHOLE sample, not only the edges.
    for label, exponent in (("exponent_below_window", params["exponent_min"] - .01),
                            ("exponent_above_window", params["exponent_max"] + .01)):
        unsupported = dict(params, scaling_exponent=exponent)
        p.require(label,
                  not engine.exponent_supported(unsupported)
                  and bool(np.isnan(engine.compute(unsupported, masses)).all()))

    p.close("mass_specific_rate", engine.mass_specific_rate(params, masses),
            y / masses, rtol=1e-12)
    return p.report()


PROBES = {"kleiber": kleiber}
