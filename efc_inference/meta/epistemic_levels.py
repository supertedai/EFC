"""
L0-L3 prior-confidence weighting

Controls prior width based on how well-established a parameter is:
  L0 (speculative):  10x wider priors — parameter barely constrained
  L1 (preliminary):  3x wider priors — some evidence but weak
  L2 (established):  1.5x wider priors — reasonable evidence
  L3 (confirmed):    1x priors (nominal) — strong empirical support

NAMESPACE: these levels are ``prior.confidence.L0`` .. ``prior.confidence.L3``.
They are NOT the EBE epistemic L-layers (EBE Core Principles,
``l_layers.json``), which run the opposite way: EBE L0 is Raw Measurement
(confidence_factor 1.0) and EBE L3 is Theoretical Constructs (0.4). Here L0
is the LEAST established level and L3 the MOST. Never pass an EBE L-layer
(or an RCMP epistemic layer, an atlas regime class or an EFC level, which
reuse the same labels) into this enum: the weighting would be inverted.

The multipliers and penalties below are hand-set; they are not derived from
the EBE confidence_factor.

This is a META-CONTROL layer, not a data module.
It modifies the effective prior width, not the data or physics.

Usage:
    from efc_inference.meta.epistemic_levels import EpistemicWeighting

    ew = EpistemicWeighting()
    ew.set_level("entropy_scale", EpistemicLevel.L1)
    ew.set_level("length_scale", EpistemicLevel.L3)

    # Add to MetaController
    meta.add_layer("epistemic", ew.log_penalty)
"""

import json
import numpy as np
from enum import IntEnum
from pathlib import Path
from typing import Optional


# Qualified name for these levels, so they cannot be read as EBE L-layers.
NAMESPACE = "prior.confidence"


class EpistemicLevel(IntEnum):
    """Prior-confidence level (``prior.confidence.L*``), not an EBE L-layer."""
    L0 = 0  # Speculative
    L1 = 1  # Preliminary
    L2 = 2  # Established
    L3 = 3  # Confirmed


# Prior width multiplier per level (hand-set; least established = widest).
# Not derived from the EBE confidence_factor, which orders L0..L3 the
# opposite way (see module docstring).
LEVEL_MULTIPLIERS = {
    EpistemicLevel.L0: 10.0,
    EpistemicLevel.L1: 3.0,
    EpistemicLevel.L2: 1.5,
    EpistemicLevel.L3: 1.0,
}

# Log-penalty per level (softer priors get a small penalty
# to prefer simpler, better-constrained models)
# Hand-set; not scaled by the EBE proximity.
LEVEL_PENALTIES = {
    EpistemicLevel.L0: -2.0,   # Strong penalty for speculative params
    EpistemicLevel.L1: -0.5,   # Mild penalty
    EpistemicLevel.L2: -0.1,   # Near-zero
    EpistemicLevel.L3: 0.0,    # No penalty
}

# Canonical EBE L-layer definitions (from l_layers.json), kept as reference
# data for load_canonical_layers(). They are a DIFFERENT axis from
# EpistemicLevel above and run the opposite way; nothing in this module
# maps one onto the other.
CANONICAL_LAYERS = {
    "L0": {"proximity": 1.0, "confidence_factor": 1.0},
    "L1": {"proximity": 0.75, "confidence_factor": 0.9},
    "L2": {"proximity": 0.5, "confidence_factor": 0.7},
    "L3": {"proximity": 0.25, "confidence_factor": 0.4},
}


def load_canonical_layers(path: str) -> dict:
    """
    Load canonical EBE L-layer definitions from JSON.

    Parameters:
        path: Path to l_layers.json

    Returns:
        Dict of layer definitions with proximity and confidence_factor
    """
    p = Path(path)
    if not p.exists():
        return CANONICAL_LAYERS

    with open(p) as f:
        data = json.load(f)

    result = {}
    for layer in data.get("layers", []):
        lid = layer.get("id", "")
        result[lid] = {
            "proximity": layer.get("proximity", 0.5),
            "confidence_factor": layer.get("confidence_factor", 0.5),
            "name": layer.get("name", ""),
            "description": layer.get("description", ""),
        }
    return result if result else CANONICAL_LAYERS


class EpistemicWeighting:
    """
    Epistemic level controller for EFC parameters.

    Assigns L0-L3 levels to parameters and computes a combined
    log-penalty that feeds into the MetaController.
    """

    def __init__(self, default_level: EpistemicLevel = EpistemicLevel.L1):
        self._levels: dict[str, EpistemicLevel] = {}
        self._default = default_level

    def set_level(self, param_name: str, level: EpistemicLevel):
        self._levels[param_name] = level

    def get_level(self, param_name: str) -> EpistemicLevel:
        return self._levels.get(param_name, self._default)

    def get_multiplier(self, param_name: str) -> float:
        """Prior width multiplier for a parameter."""
        level = self.get_level(param_name)
        return LEVEL_MULTIPLIERS[level]

    def log_penalty(self, params_dict: dict) -> float:
        """
        Combined epistemic log-penalty.
        Sum of per-parameter penalties based on their epistemic level.

        This is called by MetaController during sampling.
        """
        total = 0.0
        for name in params_dict:
            level = self.get_level(name)
            total += LEVEL_PENALTIES[level]
        return total

    def scale_prior_bounds(self, param_name: str,
                           original_bounds: tuple) -> tuple:
        """
        Widen prior bounds based on epistemic level.

        For a parameter at L0, bounds are widened 10x from center.
        At L3, bounds are unchanged.
        """
        lo, hi = original_bounds
        center = (lo + hi) / 2.0
        half_width = (hi - lo) / 2.0
        mult = self.get_multiplier(param_name)
        new_half = half_width * mult
        return (center - new_half, center + new_half)

    def summary(self) -> dict:
        return {
            name: {
                "level": f"L{level.value}",
                "namespace": NAMESPACE,
                "multiplier": LEVEL_MULTIPLIERS[level],
                "penalty": LEVEL_PENALTIES[level],
            }
            for name, level in self._levels.items()
        }
