"""Descriptive grouped rank statistic and deterministic synthetic comparisons."""
from __future__ import annotations

from collections import Counter
from math import isfinite, lcm, sqrt

import numpy as np


class ProbeMismatch(ValueError):
    """A named scientific comparison failed on valid test inputs."""


class Probe:
    """Require finite, shape-matched results and record the tolerance actually used."""

    def __init__(self, module):
        self.module = module
        self._rows = {}

    def _add(self, label, **record):
        if not label or label in self._rows:
            raise ValueError(f"{self.module}: missing or duplicate check {label!r}")
        self._rows[label] = {"name": label, **record}

    def close(self, label, actual, expected, *, rtol=1e-8, atol=0.):
        a, b = np.asarray(actual), np.asarray(expected)
        if (not np.isfinite([rtol, atol]).all() or min(rtol, atol) < 0
                or a.shape != b.shape or not a.size
                or a.dtype.kind not in "fiu" or b.dtype.kind not in "fiu"
                or not np.isfinite(a).all() or not np.isfinite(b).all()):
            raise ProbeMismatch(f"{self.module}: {label} invalid values, shape or tolerance")
        error = np.abs(a.astype(float) - b.astype(float))
        if not np.all(error <= atol + rtol * np.abs(b.astype(float))):
            raise ProbeMismatch(f"{self.module}: {label} failed, max abs error {error.max():.6g}")
        self._add(label, kind="numeric", count=int(a.size),
                  max_abs_error=float(error.max()), rtol=float(rtol), atol=float(atol))

    def require(self, label, condition):
        if not isinstance(condition, (bool, np.bool_)) or not condition:
            raise ProbeMismatch(f"{self.module}: {label} failed")
        self._add(label, kind="invariant")

    def raises(self, label, exception, call):
        try:
            call()
        except exception as exc:
            self._add(label, kind="rejection", exception=type(exc).__name__)
        else:
            raise ProbeMismatch(f"{self.module}: {label} did not reject the input")

    def report(self):
        if not self._rows:
            raise ValueError(f"{self.module}: no checks")
        return list(self._rows.values())


CLUSTER_RANK_DOI = "10.1002/sim.10326"


def _centered(values, weights):
    """Return 2 * total weight * (weighted mid-distribution - 1/2)."""
    masses = Counter()
    for value, weight in zip(values, weights, strict=True):
        masses[value] += weight
    below = 0
    total = sum(weights)
    centered = {}
    for value, mass in sorted(masses.items()):
        centered[value] = 2 * below + mass - total
        below += mass
    return [centered[x] for x in values]


def cluster_rank(rows, *, expected_rows, expected_clusters):
    """Calculate an equal-cluster Spearman coefficient on complete triples.

    Tu, Li & Shepherd (2025), doi:10.1002/sim.10326, Eq. (3). Estimate the
    total rank association. This is not a within-cluster or causal effect.
    Give each group equal mass, shared equally among its measurements.

    rows is a list or tuple of (cluster ID, x, y). Supply expected counts
    from the input contract. No row is dropped. Repeated measurements and
    ties are allowed. Each axis must already use one consistent unit.
    """
    if (type(expected_rows) is not int or type(expected_clusters) is not int
            or not 2 <= expected_clusters <= expected_rows):
        raise ValueError("Expected at least two clusters and a feasible row count")
    if type(rows) not in (list, tuple) or len(rows) != expected_rows:
        raise ValueError("Wrong number of paired measurements")
    sizes = Counter()
    for row in rows:
        if type(row) not in (tuple, list) or len(row) != 3:
            raise ValueError("Each row must be a triple")
        group, x, y = row
        if type(group) is not str or not group or group.strip() != group:
            raise ValueError("Missing or ambiguous cluster ID")
        for v in (x, y):
            if type(v) is not int and not (type(v) is float and isfinite(v)):
                raise ValueError("Expected finite real measurements")
        sizes[group] += 1
    if len(sizes) != expected_clusters:
        raise ValueError("Unexpected number of clusters")

    # Multiply all 1/(number of clusters * size) weights by the same
    # constant. Integer ranks preserve exact ties and the sign at zero.
    common = lcm(*sizes.values())
    weights = [common // sizes[g] for g, _, _ in rows]
    rx = _centered([x for _, x, _ in rows], weights)
    ry = _centered([y for _, _, y in rows], weights)
    xy = sum(w * x * y for w, x, y in zip(weights, rx, ry, strict=True))
    xx = sum(w * x * x for w, x in zip(weights, rx, strict=True))
    yy = sum(w * y * y for w, y in zip(weights, ry, strict=True))
    if not xx or not yy:
        raise ValueError("Rank correlation requires variation on both axes")
    # Convert a bounded ratio, never a possibly huge integer, to float.
    magnitude = sqrt((xy * xy) / (xx * yy))
    if xy and not magnitude:
        raise ValueError("Correlation below supported numeric precision")
    return {
        "observable": "equal_cluster_total_spearman", "unit": "1",
        "value": -magnitude if xy < 0 else magnitude,
        "rows": len(rows), "clusters": len(sizes), "method_doi": CLUSTER_RANK_DOI,
        "transfers_evidence": False, "eligible_for_training": False,
    }
