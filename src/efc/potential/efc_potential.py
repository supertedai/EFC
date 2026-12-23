"""
efc_potential.py
Energy-flow potential for EFC.
"""

import numpy as np


class EntropyOutOfRange(ValueError):
    """S lies outside the normalized domain 0 <= S <= 1.

    The domain is the formal definition, not a numerical convenience:
    theory/formal/efc-header/index.tex ("Entropy is defined over a normalized
    domain: 0 <= S(x,t) <= 1"), repeated in theory/formal/notation/index.tex
    and theory/formal/parameters/index.tex. Outside it, (1 - S) changes sign
    and E_f = rho (1 - S) flips sign with it, and the EFC-S density
    rho = E_0 / (1 - S) becomes singular (S = 1) or negative (S > 1).

    Values are rejected, never clipped: a clipped S would hide that the
    profile that produced it is outside the theory's domain (t_3ba9a04d).
    """


def check_entropy_range(S, source="S"):
    """Return S as an array, or raise EntropyOutOfRange if any value is
    outside [0, 1] or not finite."""
    S = np.asarray(S, dtype=float)
    bad = ~np.isfinite(S) | (S < 0.0) | (S > 1.0)
    if np.any(bad):
        vals = S[bad]
        raise EntropyOutOfRange(
            f"{source}: {int(bad.sum())} value(s) outside the defined domain "
            f"0 <= S <= 1 (first: {vals.ravel()[:3].tolist()}); "
            "rejected, not clipped"
        )
    return S


def compute_energy_flow(rho, S):
    """
    Energistrømpotensial:
    Ef = ρ * (1.0 - S),  with 0 <= S <= 1 (rejected otherwise)
    """
    S = check_entropy_range(S, "compute_energy_flow")
    return rho * (1.0 - S)


def energy_density(mass, volume):
    """
    ρ = m / V
    """
    return mass / volume


def energy_flow_rate(Ef, t):
    """
    dEf/dt beregnet numerisk langs t.
    """
    return np.gradient(Ef, t)
