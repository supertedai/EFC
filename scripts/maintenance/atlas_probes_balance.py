"""Synthetic checks of three different balance and classification models."""
from __future__ import annotations

import numpy as np

from atlas_probe import Probe


def _energy(engine, params):
    p = Probe("enerflyt")
    base = dict(params, produksjon=18., forbruk=12., tap=3., buffer=10., terskel=7.)
    rows = np.array([[18., 12.], [15., 12.], [11., 12.], [12., 12.]])
    drift = engine.compute(base, rows)
    p.close("net_flows", drift, [3., 0., -4., -3.], rtol=0.)
    p.close("offset_invariance", engine.compute(base, rows + 17), drift, rtol=0.)
    p.close("extensive_scaling", engine.compute(dict(base, tap=12., buffer=40.), rows * 4),
            [12., 0., -16., -12.], rtol=0.)
    states = [engine.vurder(dict(base, produksjon=a, forbruk=b)) for a, b in rows]
    p.close("one_step_stores", [s["buffer_etter"] for s in states],
            [13., 10., 6., 7.], rtol=0.)
    p.require("regime_sign", [s["regime"] for s in states] ==
              ["abundance", "balance", "scarcity", "scarcity"])
    p.require("strict_threshold", [s["under_terskel"] for s in states] ==
              [False, False, True, False])
    empty = engine.vurder(dict(base, buffer=0., produksjon=0.))
    p.require("threshold_moves", engine.vurder(dict(base, terskel=14.))["under_terskel"])
    p.close("refill", engine.vurder(dict(base, buffer=0.))["buffer_etter"], 3.)
    # The declared one-step balance is linear. A deficit is not physical stock.
    p.close("unfunded_deficit", engine.vurder(dict(base, buffer=1., produksjon=11.))[
        "buffer_etter"], -3.)
    p.require("no_empty_store_withdrawal", np.isnan(empty["buffer_etter"]))
    return p.report()


def _leverage(engine, params):
    p = Probe("oekonomi")
    base = dict(params, rente=.05, inntektsavkastning=.08,
                gjeldsgrad_hedge=1.25, gjeldsgrad_ponzi=3.75)
    # Exact thresholds belong to the next regime. Probe both left limits.
    points = np.array([0., np.nextafter(1.25, 0.), 1.25, np.nextafter(3.75, 0.), 3.75, 8.])
    p.close("boundary_codes", engine.compute(base, points), [0, 0, 1, 1, 2, 2], rtol=0.)
    shifted = dict(base, gjeldsgrad_hedge=2., gjeldsgrad_ponzi=5.)
    p.close("shifted_thresholds", engine.compute(shifted, points), [0, 0, 0, 1, 1, 2], rtol=0.)
    # The stated 6 percentage point convention gives 3% linear, uncompounded drift.
    forecast = [engine.gjeldsgrad_drift(base, 2., years) for years in (0, 1, 10)]
    p.close("linear_years", forecast, [2., 2.06, 2.60])
    increased = dict(base, rente=.08, inntektsavkastning=.04)
    p.close("changed_rate_and_base", engine.gjeldsgrad_drift(increased, 1.5, 4), 2.1)
    p.close("equal_rate_shift", engine.gjeldsgrad_drift(
        dict(base, rente=.07, inntektsavkastning=.10), 2., 10), 2.60)
    for case, rate in enumerate((.06, .08)):
        bad = dict(base, rente=0., inntektsavkastning=rate)
        p.require(f"nonpositive_drift_{case}", np.isnan(engine.gjeldsgrad_drift(bad, 2., 10)))
    return p.report()


def _fractions(engine, params):
    p = Probe("samfunn")
    rows = np.array([[0., .25], [.125, .25], [.25, .25], [.5, .25]])
    p.close("dimensionless_ratio", engine.compute(params, rows), [0., .5, 1., 2.])
    p.close("common_time_unit", engine.compute(dict(params, N=100.), 4 * rows),
            [0., .5, 1., 2.])
    p.require("threshold_equality",
              [engine.utbrudds_status(dict(params, beta=b, gamma=g)) for b, g in rows] ==
              ["dempet", "dempet", "terskel", "utbrudd"])
    # In the zero-transfer limit Euler decay is a geometric sequence.
    t = np.arange(5.)
    s, i, r = engine.sir_bane(dict(params, beta=0., gamma=.25), t, s0=.5, i0=.25)
    p.close("geometric_decay", i, .25 * .75 ** t)
    p.close("fixed_fraction", s, np.full_like(t, .5))
    p.close("closed_fraction_sum", s + i + r, np.ones_like(t))
    # Verify each compartment, since a residual third component always closes the sum.
    active = engine.sir_bane(dict(params, beta=.5, gamma=.125), np.array([0., .5]),
                             s0=.5, i0=.25)
    p.close("nonzero_transfer", [v[-1] for v in active], [30/64, 17/64, 17/64])
    return p.report()


PROBES = {"enerflyt": _energy, "oekonomi": _leverage, "samfunn": _fractions}
