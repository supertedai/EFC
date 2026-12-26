"""EFC mu(k,z) module — fixed-unit arithmetic and restricted limits (L-029).

Ports the closed expressions from the action paper
(docs/papers/efc/EFC_Relativistic_Action_Field_Equations_Perturbation_
Theory_and_Extraction, eq. 2, 17, 24-31, 47-48) into the engine layer.
The growth engine does not consume this module's output.

Action (the paper's eq. 1):
    S = ∫ d4x sqrt(-g) [ M_Pl^2/2 F(phi) R
                       - 1/2 K(rho) d_mu phi d^mu phi - V(phi)
                       - lambda (box phi - Gamma(rho)) ]

Quasi-static sub-horizon regime (the paper's eq. 24-31):
    eps_F      = F' a^2 Gamma' / (F k^2)                       (24)
    eps_lambda = lambda_dot a^2 Gamma' / (M_Pl^2 F k^2)        (25)
    eps_K      = K phi_dot a^2 Gamma' / (M_Pl^2 F k^2)         (26)
    R          = K a^4 (Gamma')^2 phi_dot^2 / (M_Pl^2 F k^4)   (29)
    mu         = (1 + eps_F + eps_K) / (F (1 + R))             (28)
    eta        = 1 + 2 (eps_F + eps_lambda + eps_lambda_resp)  (27)
    Sigma      = mu (1 + eta) / 2                              (31)

The background is supplied. Under the dimensionless-phi convention of
efc_background.py, Eq. 1 requires [K]=[lambda]=[Gamma]=M^2 and
[dGamma/d(rho)]=M^-2 in natural units. As printed, eps_F has units
M^-4, eps_lambda and eps_K have M^-3 and R has M^-6. Their k power
laws alone cannot establish a dimensionless physical mu. Keep compute()
as a reproduction of the reference arithmetic in fixed code units.
delta_phi() evaluates Eq. 17 with an explicit density perturbation.
mu_zero_source() evaluates the source-free limit of Eq. 28 only.
"""
from __future__ import annotations

import math
from fractions import Fraction
from numbers import Real

import numpy as np

from .base_engine import EFCEngine


# ---------------------------------------------------------------------------
# The action's response functions (eq. 2, 47-48)
# ---------------------------------------------------------------------------

def k_rho(params: dict, rho: float) -> float:
    """Eq. 2: K(rho) = K0 / (1 - rho/rho_crit).

    UNITS (natural units, c = 1; the action paper's convention):
        M_Pl : mass (Planck mass)
        k    : 1/length (comoving wavenumber)
        rho  : mass^4 (energy density)
        Gamma and Gamma' : dimensions fixed by the flow condition
        phi_dot, lambda_dot : background derivatives
    The unit restriction on Eqs. 24-29 is described above.

    Boundary behaviour (as in the reference code efc_relativistic.py:26-29):
    for rho >= rho_crit +inf is returned — the stiffness diverges at
    critical density, and the model is not defined beyond it.
    """
    if rho >= params["rho_crit"]:
        return np.inf
    return params["K0"] / (1.0 - rho / params["rho_crit"])


def gamma_rho(params: dict, rho: float) -> float:
    """Eq. 47: Gamma(rho) = gamma0 (rho/rho_crit) / (1 + rho/rho_crit)."""
    x = rho / params["rho_crit"]
    return params["gamma0"] * x / (1.0 + x)


def gamma_prime_rho(params: dict, rho: float) -> float:
    """Eq. 48: Gamma'(rho) = gamma0 / (rho_crit (1 + rho/rho_crit)^2)."""
    x = rho / params["rho_crit"]
    denominator = params["rho_crit"] * (1.0 + x) ** 2
    if np.ndim(denominator) == 0 and math.isinf(denominator) and 0 <= x < 1.0:
        # A finite, nonzero derivative can otherwise appear source-free.
        return (params["gamma0"] / params["rho_crit"]) / (1.0 + x) ** 2
    return params["gamma0"] / denominator


def f_phi(params: dict, phi: float) -> float:
    """F(phi) = 1 + alpha*phi (non-minimal coupling)."""
    return 1.0 + params["alpha"] * phi


# ---------------------------------------------------------------------------
# Perturbation parameters (eq. 24-26, 29)
# ---------------------------------------------------------------------------

def compute_epsilon_F(alpha: float, phi_bar: float, F_bar: float,
                      Gamma_prime: float, a: float, k: float) -> float:
    """Eq. 24: eps_F = F'(phi_bar) a^2 Gamma' / (F k^2)."""
    return alpha * a ** 2 * Gamma_prime / (F_bar * k ** 2)


def compute_epsilon_lambda(lambda_dot_bar: float, Gamma_prime: float,
                           M_Pl: float, F_bar: float, a: float,
                           k: float) -> float:
    """Eq. 25: eps_lambda = lambda_dot a^2 Gamma' / (M_Pl^2 F k^2)."""
    return lambda_dot_bar * a ** 2 * Gamma_prime / (M_Pl ** 2 * F_bar * k ** 2)


def compute_epsilon_K(K_bar: float, phi_dot_bar: float,
                      Gamma_prime: float, M_Pl: float, F_bar: float,
                      a: float, k: float) -> float:
    """Eq. 26: eps_K = K phi_dot a^2 Gamma' / (M_Pl^2 F k^2)."""
    return K_bar * phi_dot_bar * a ** 2 * Gamma_prime / (M_Pl ** 2 * F_bar * k ** 2)


def compute_stiffness_response(K_bar: float, Gamma_prime: float,
                               phi_dot_bar: float, M_Pl: float,
                               F_bar: float, a: float, k: float) -> float:
    """Eq. 29: R = K a^4 (Gamma')^2 phi_dot^2 / (M_Pl^2 F k^4)."""
    return (K_bar * a ** 4 * Gamma_prime ** 2 * phi_dot_bar ** 2
            / (M_Pl ** 2 * F_bar * k ** 4))


# ---------------------------------------------------------------------------
# Observables (eq. 27, 28, 31)
# ---------------------------------------------------------------------------

def compute_mu(eps_F: float, eps_K_resp: float, F_bar: float,
               R: float) -> float:
    """Eq. 28: mu = (1 + eps_F + eps_K_resp) / (F (1 + R))."""
    return (1.0 + eps_F + eps_K_resp) / (F_bar * (1.0 + R))


def compute_eta(eps_F: float, eps_lambda: float,
                eps_lambda_resp: float) -> float:
    """Eq. 27: eta = 1 + 2 (eps_F + eps_lambda + eps_lambda_resp)."""
    return 1.0 + 2.0 * (eps_F + eps_lambda + eps_lambda_resp)


def compute_sigma(mu: float, eta: float) -> float:
    """Eq. 31: Sigma = mu (1 + eta) / 2."""
    return mu * (1.0 + eta) / 2.0


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

def _scalar(value, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{name} must be a finite real scalar")
    try:
        number = float(value)
    except OverflowError as exc:
        raise ValueError(f"{name} exceeds floating-point range") from exc
    if not math.isfinite(number) or (number == 0 and value != 0):
        raise ValueError(f"{name} is outside the range of finite floats")
    return number


def _check_mode(params: dict, a: float, k: float) -> tuple[float, float, float]:
    """The caller must independently establish the quasi-static regime k/a >> H."""
    rho = _scalar(params.get("rho_bar"), "rho_bar")
    critical = _scalar(params.get("rho_crit"), "rho_crit")
    amplitude = _scalar(params.get("gamma0"), "gamma0")
    if not 0 <= rho < critical:
        raise ValueError("Expected 0 <= rho_bar < rho_crit")
    if _scalar(a, "a") <= 0 or _scalar(k, "k") <= 0:
        raise ValueError("Expected positive a and k")
    return rho, critical, amplitude


class MuKZEngine(EFCEngine):
    """Evaluate the printed expressions with externally supplied background inputs."""

    REQUIRED_PARAMS = [
        "alpha",           # non-minimal coupling F = 1 + alpha*phi
        "K0",              # kinetic stiffness K(rho) = K0/(1-rho/rho_crit)
        "rho_crit",        # critical density in K and Gamma
        "gamma0",          # the flow condition's amplitude
        "M_Pl",            # Planck mass (scales the eps terms)
        "phi_bar",         # background phi — INPUT, not derived
        "phi_dot_bar",     # background phi_dot — INPUT
        "lambda_dot_bar",  # background lambda_dot — INPUT
        "rho_bar",         # background density — INPUT
    ]

    @property
    def name(self) -> str:
        return "mu_kz"

    def validate_params(self, params_dict: dict) -> bool:
        try:
            for key in self.REQUIRED_PARAMS:
                _scalar(params_dict.get(key), key)
        except ValueError:
            return False
        return (params_dict["M_Pl"] > 0 and params_dict["K0"] >= 0
                and 0 <= params_dict["rho_bar"] < params_dict["rho_crit"])

    def delta_phi(self, params: dict, a: float, k: float, delta_rho: float) -> float:
        """Eq. 17 for a signed linear density perturbation in the same units as rho.

        Uses the sign printed in Eq. 17. Requires a quasi-static
        sub-horizon mode. Use k in mass units and
        gamma0 in mass squared. This gives a field perturbation, not mu.
        """
        rho, critical, amplitude = _check_mode(params, a, k)
        perturbation = _scalar(delta_rho, "delta_rho")
        if amplitude == 0 or perturbation == 0:
            return 0.
        # Fast path in ordinary units. Two ratios can separately underflow
        # and overflow although their product is well within float range.
        response = (amplitude / float(k) / float(k)) * (perturbation / critical)
        scale = float(a) / (1.0 + rho / critical)
        value = response * scale * scale
        tiny = np.finfo(float).tiny
        if (not math.isfinite(value) or abs(value) < tiny or abs(response) < tiny
                or abs(perturbation) / critical < tiny or scale < tiny
                or abs(amplitude / float(k) / float(k)) < tiny):
            # Preserve the exact float inputs and round only the final
            # scalar. _scalar rejects nonzero results outside float range.
            value = (Fraction(amplitude) * Fraction(perturbation) * Fraction(critical)
                     * (Fraction(float(a)) / Fraction(float(k))
                        / (Fraction(critical) + Fraction(rho))) ** 2)
        return _scalar(value, "delta_phi")

    def mu_zero_source(self, params: dict, a: float, k: float) -> float:
        """Exact Eq. 28 limit with Gamma' = 0 and a regular finite background.

        The caller supplies a quasi-static sub-horizon mode. There is no
        small-amplitude tolerance. Active sources lack a unit closure.
        """
        _, _, amplitude = _check_mode(params, a, k)
        if amplitude != 0:
            raise ValueError("mu_zero_source requires gamma0 = 0")
        alpha = _scalar(params.get("alpha"), "alpha")
        phi = _scalar(params.get("phi_bar"), "phi_bar")
        coupling = _scalar(1.0 + alpha * phi, "F")
        if coupling <= 0:
            raise ValueError("Expected F > 0")
        # Preserve the input floats when the rounded product nearly
        # cancels 1. Keep the same rejection at an unresolved zero.
        if coupling < 0.5:
            coupling = float(1 + Fraction(alpha) * Fraction(phi))
        return _scalar(1.0 / coupling, "mu")

    def mu_at(self, params: dict, a: float, k: float) -> float:
        """Reference arithmetic at one (a, k) point, in fixed code units."""
        if not self.validate_params(params):
            return float("nan")
        try:
            a, k = _scalar(a, "a"), _scalar(k, "k")
            if not (a > 0 and k > 0):
                return float("nan")
            p = {key: float(params[key]) for key in self.REQUIRED_PARAMS}
            return self._evaluate(p, a, k)
        except (ArithmeticError, ValueError):
            # An out-of-range mode must not invalidate its neighbours.
            return float("nan")

    @staticmethod
    def _evaluate(params, a, k):
        F_bar = f_phi(params, params["phi_bar"])
        if not np.isfinite(F_bar) or F_bar <= 0:
            return float("nan")
        K_bar = k_rho(params, params["rho_bar"])
        gp = gamma_prime_rho(params, params["rho_bar"])
        eps_F = compute_epsilon_F(params["alpha"], params["phi_bar"],
                                  F_bar, gp, a, k)
        eps_K = compute_epsilon_K(K_bar, params["phi_dot_bar"], gp,
                                  params["M_Pl"], F_bar, a, k)
        R = compute_stiffness_response(K_bar, gp, params["phi_dot_bar"],
                                       params["M_Pl"], F_bar, a, k)
        if not np.isfinite([K_bar, gp, eps_F, eps_K, R, F_bar * (1. + R)]).all():
            return float("nan")
        return _scalar(compute_mu(eps_F, eps_K, F_bar, R), "mu")

    def compute(self, params_dict: dict,
                coordinates: np.ndarray) -> np.ndarray:
        """Given (a, k) pairs (N x 2), return the fixed-unit Eq. 28 diagnostic."""
        koord = np.asarray(coordinates, dtype=float)
        if koord.shape == (2,):
            koord = koord.reshape(1, 2)
        if koord.ndim != 2 or koord.shape[1] != 2:
            raise ValueError("Expected a pair (a, k) or an array of pairs")
        ut = np.array([
            self.mu_at(params_dict, float(rad[0]), float(rad[1]))
            for rad in koord
        ])
        return ut

    def regime_node(self, params: dict) -> dict:
        return {
            "id": "efc.mu_kz_engine",
            "synlighet": self.SYNLIGHET,
            "perspektiv": "paradigme",
            "stipulasjoner": {"stipulert_av_oss": True,
            "terskler": ["rho >= rho_crit -> K diverges — stiffness boundary", "regime condition: k/a >> H — validity boundary", "Active mu is a fixed-unit diagnostic only"],
            "motor": "mu_kz"},
            "epistemikk": {
                "sannhetsstatus": "hypotese",
                "evidensstatus": "proxy",
                "konsensusstatus": "minoritet",
                "sosial_mekanisme": "The equations come from our own action paper; the module is OUR port of them, and because the background is INPUT rather than derived, no external reader exists who would discover that the ansatz is wrong.",
                "konsensus_er_ikke_sannhet": True
            },
            "maale_paradigme": {
                "koordinater": ["rom", "masse", "tid"],
                "enheter": "fixed code units for active mu, natural units for Eq. 17",
                "status": "avledet",
                "alternativer": ["coordinate-free formulations"]
            },
            # The placement is owned by the ATLAS (scripts/maintenance/efc_bro_konvensjon.py):
            # the engine cannot know where in the staircase its node belongs. The field must
            # nevertheless stand here because RegimeNode requires it — the test binds them.
            "nivaa": {
                "indeks": 1,
                "forelder": None,
                "tidsskala": "motor time",
                "lengdeskala": "domain"
            },            "regime": {
                "name": "The action's Poisson coupling mu(k,z) in fixed code units",
                "validity": (
                    "Quasi-static sub-horizon regime (eq. 24-31), "
                    "condition: k/a >> H — the modes lie deep "
                    "inside the horizon so that time derivatives can "
                    "be neglected. THE BACKGROUND IS INPUT, NOT DERIVED: "
                    "phi_bar, phi_dot_bar, rho_bar and lambda_dot_bar "
                    "are parameters. The general expression changes with "
                    "the mass unit and is restricted to code diagnostics. "
                    "The separate Eq. 17 perturbation takes delta_rho. "
                    "For gamma0 = 0 and F > 0, Eq. 28 reduces to 1/F. "
                    "Growth uses its own source."
                ),
                "law_form": (
                    "mu = (1 + eps_F + eps_K) / (F (1 + R)) with "
                    "eps_F (24), eps_K (26), R (29); F = 1 + alpha*phi; "
                    "K = K0/(1-rho/rho_crit); Gamma' per eq. 48"
                ),
            },
            "phase": "computation_engine",
            "measure": {
                "target": "mu(k,z) — the effective Poisson coupling",
                "measurer": "closed quasi-static expressions (eq. 24-31)",
                "instrument": "MuKZEngine (efc_inference/engine/mu_kz.py)",
                "proxy_chain": [
                    "background inputs -> eps_F, eps_K, R",
                    "eps_F, eps_K, R -> mu (eq. 28)",
                ],
                "placement": "one (a, k) point at a time in the quasi-static regime",
                "compression": "background + (a,k) -> mu",
            },
            "episenter": "stiffness suppresses the fixed-unit response when the denominator dominates",
            "buffer": {
                "role": "the validity range is the module's buffer: quasi-static sub-horizon — outside it the module declares nothing",
                "note": "the module declares the background as input instead of pretending it is derived.",
            },
            "ontology": {
                "assumes": [
                    "the action (eq. 1) and the quasi-static expressions (eq. 24-31) are correctly derived in the paper",
                    "the background quantities are given from outside — the module does not derive them",
                ],
                "source": "EFC Relativistic Action (eq. 2, 17, 24-31, 47-48) — ported from the paper's src/efc_relativistic.py",
            },
            "observer": {
                "bandwidth": "the module sees only the background inputs and (a,k) — no field dynamics",
                "awareness": "instrument_window",
                "er_del_av_systemet": True,
            },
            "emergence": {
                "loop": "background -> eps terms -> fixed-unit mu, with no injection into growth",
                "properties": ["mu", "eta", "Sigma"],
            },
            "fractal": {
                "pattern": "the same law at every (a,k) point — the engine is an instance of the action's quasi-static regime",
                "note": "one law, all scales.",
            },
            "coupling": {
                "local": "each (a,k) point is computed locally",
                "global": "COUPLED_TO efc.growth_engine is a candidate link. No injection is implemented.",
                "empathy_note": "the module knows what it does not know: the background.",
            },
        }
