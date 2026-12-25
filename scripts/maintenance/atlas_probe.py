"""Comparisons for deterministic synthetic checks, independent of Python assert."""
from __future__ import annotations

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
