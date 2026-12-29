"""Retrospective checks of the declared expansion and a separate candidate curve. No network or graph writes."""
from __future__ import annotations

import hashlib
import json
import math

from efc_inference.engine.efc_background import EFCBackgroundSolver
from scripts.maintenance import efc_atlas_routes as routes


# Moresco et al. 2012, Table 4. Redshift, H and total error for each
# stellar-population reduction. Never stack the reductions as independent data.
CHRONOMETERS = (
    (0.1791, 75, 4, 81, 5), (0.1993, 75, 5, 81, 6), (0.3519, 83, 14, 88, 16),
    (0.5929, 104, 13, 110, 15), (0.6797, 92, 8, 98, 10), (0.7812, 105, 12, 88, 11),
    (0.8754, 125, 17, 124, 17), (1.037, 154, 20, 113, 15),
)
# NISTIR 5078 Table 1. Temperature in Celsius, pressure in MPa.
# The reference is a tabulation of IAPWS-95, not independent raw observations.
SATURATION = ((20, 0.0023393), (40, 0.0073849), (60, 0.019946),
              (80, 0.047414), (100, 0.10142))


def _read(bank, source, target, coordinates, unit, output):
    pair = source, target
    preview = pair == routes.WATER
    expected = routes.CANDIDATES[pair] if preview else routes.engines.CALCULATIONS[pair]
    kind = "candidate_preview" if preview else "calculation"
    result = routes.inspect_node(bank, source, [str(v) for v in coordinates], unit,
                                 preview_water=preview)
    calc, edge = result["calculation"], result["route"]
    axis, required, lo, hi = routes.INPUTS[source, target]
    if (result["node"] != source or edge["kind"] != kind or edge["target"] != target
            or edge["input"] != dict(axis=axis, unit=required, min=lo, max=hi)
            or calc["coordinate"] != axis or required != unit
            or edge["contract"] != expected
            or (preview and edge["declared"] is not False)
            or edge["contract"]["transfers_evidence"] is not False
            or result["transfers_evidence"] is not False or calc["kind"] != ("candidate_preview" if preview else "reference_fixture")
            or calc["output_unit"] != output or calc["input_unit"] != unit
            or calc["inputs"] != coordinates or len(calc["values"]) != len(coordinates)
            or any(not math.isfinite(v) or v <= 0 for v in calc["values"])):
        raise ValueError("Wrong source, regime, units or output")
    return dict(subject=source, engine=target, declared=not preview, scope=edge["contract"], calculation=calc)


def _score(rows, prediction, offset):
    errors = [(value - row[offset]) / row[offset + 1]
              for row, value in zip(rows, prediction, strict=True)]
    return dict(standardised_residuals=errors, sum_squares=math.fsum(v*v for v in errors))


def _expansion(bank):
    redshifts = [row[0] for row in CHRONOMETERS]
    target = "efc.efc_background_engine"
    report = _read(bank, "efc.lag_d", target, redshifts, "1", "km/s/Mpc")
    engine = routes.engines
    path, cls, fixture = engine.sync.BROER[target]
    origin, p = engine.convention.kanoniske_parametre(engine.ROOT, path, cls, fixture)
    if origin != report["calculation"]["parameters_from"]:
        raise ValueError("Changed background fixture")
    model = report["calculation"]["values"]
    baseline = [p["H0"] * math.sqrt(p["Omega_m"] * (1 + z)**3 + 1 - p["Omega_m"])
                for z in redshifts]
    solver = EFCBackgroundSolver(p)
    solution = solver.solve(z_max=max(redshifts))
    constraint = solution.diagnostics["constraint_residual_max"]
    if solution.status != "ok" or not math.isfinite(constraint):
        raise ValueError("Reference solution left the checked regime")
    reductions = {}
    for name, offset in (("BC03", 1), ("MaStro", 3)):
        reductions[name] = dict(
            H=[r[offset] for r in CHRONOMETERS], total_error=[r[offset + 1] for r in CHRONOMETERS],
            reference=_score(CHRONOMETERS, model, offset),
            flat_lcdm=_score(CHRONOMETERS, baseline, offset))
    report.update(
        question="Does the reference history reduce squared standardised residuals against flat LCDM?",
        dataset="https://arxiv.org/pdf/1201.3609#page=22", table=4,
        kind="published_chronometer_estimates", parameters=p, flat_lcdm=baseline,
        reductions=reductions, constraint_residual_max=float(constraint),
        max_relative_difference=max(abs(v / b - 1) for v, b in zip(model, baseline, strict=True)),
        limitations=("Two reductions of the same galaxies. Diagonal total errors only. "
                     "No covariance fit, model selection, blind test or inference of g or T. "
                     "The field constraint residual is not an observational error."))
    return report


def _water(bank):
    temperatures = [round(c + 273.15, 2) for c, _ in SATURATION]
    report = _read(bank, *routes.WATER, temperatures, "K", "Pa")
    pressure = [mpa * 1e6 for _, mpa in SATURATION]
    relative = [y / p - 1 for y, p in zip(report["calculation"]["values"], pressure, strict=True)]
    report.update(
        question="How far is the liquid boundary approximation from tabulated saturation pressures?",
        dataset="https://www.nist.gov/system/files/documents/srd/NISTIR5078-Tab1.pdf", table=1,
        kind="IAPWS95_reference_table", tabulated_Pa=pressure, relative_error=relative,
        max_absolute_relative_error=max(map(abs, relative)),
        limitations="Uses rounded reference values. No experimental likelihood or phase assignment.")
    return report


def compare(bank, revision):
    """Keep one record per source. No pass threshold or automatic training labels."""
    results = [_expansion(bank), _water(bank)]
    for record in results:
        record.update(revision=revision, selection="retrospective", transfers_evidence=False,
                      eligible_for_training=False, verdict=None)
        data = json.dumps(record, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()
        record["sha256"] = hashlib.sha256(data).hexdigest()
    return results
