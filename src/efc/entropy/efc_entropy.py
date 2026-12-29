import numpy as np
from ..core.efc_core import EFCParameters
from ..potential.efc_potential import check_entropy_range


def entropy_field(x, params: EFCParameters) -> np.ndarray:
    """
    EFC-S: S(r) = S0 * (1 - exp(-r/Ls))

    S must stay in the defined domain 0 <= S <= 1 (efc-header); a value
    outside it is rejected with EntropyOutOfRange, not clipped.
    """
    r = np.linalg.norm(x, axis=-1)
    S0 = params.entropy_scale
    Ls = params.length_scale

    return check_entropy_range(S0 * (1.0 - np.exp(-r / Ls)), "entropy_field")


def entropy_gradient(x, params: EFCParameters) -> np.ndarray:
    """
    ∇S(r) = (S0/Ls) * exp(-r/Ls) * r̂
    """
    r = np.linalg.norm(x, axis=-1)
    S0 = params.entropy_scale
    Ls = params.length_scale

    dSdr = (S0 / Ls) * np.exp(-r / Ls)

    # enhetvektor i radial retning
    direction = np.zeros_like(x)
    mask = r > 0
    direction[mask] = x[mask] / r[mask][:, None]

    return dSdr[:, None] * direction
