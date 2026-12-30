"""
EFC Rotation Velocity Engine

compute() retains the uniform efc_core diagnostic. Its four supplied
coefficients cannot be estimated from that curve. efc_r_velocity() evaluates
the distinct EFC-R product rule only with explicit baryonic inputs. Neither
method is the screening law used by reports/sparc-rar/pool_nfw.py.
"""

import numpy as np
import sys
import warnings
from pathlib import Path

from .base_engine import EFCEngine


def _real(value, name, ndim):
    array = np.asarray(value)
    if array.ndim != ndim or array.dtype.kind not in "fiu":
        raise ValueError(f"{name} needs real values of rank {ndim}")
    return array.astype(float, copy=False)


# Add src/ to path so we can import efc_core
_src_path = str(Path(__file__).resolve().parents[2] / "src")
if _src_path not in sys.path:
    sys.path.insert(0, _src_path)


class EFCRotation(EFCEngine):
    """
    Compute EFC rotation velocity profile v(r).

    Uses EFCParameters and EFCModel from src/efc/core/efc_core.py.

    Required parameters:
        - entropy_scale (S0): entropy normalization
        - length_scale (Ls): characteristic length scale
        - flow_constant: energy flow coupling
        - velocity_scale: velocity normalization
    """

    REQUIRED_PARAMS = ["entropy_scale", "length_scale",
                       "flow_constant", "velocity_scale"]

    # Set by compute(): "efc_core", "fallback" or "invalid" (None before use).
    last_branch = None

    @property
    def name(self) -> str:
        return "rotation"

    def compute(self, params_dict: dict, coordinates: np.ndarray) -> np.ndarray:
        """
        Compute rotation velocity at radii r.

        Parameters:
            params_dict:  Must contain entropy_scale, length_scale,
                         flow_constant, velocity_scale
            coordinates:  (N,) array of radii in kpc

        Returns:
            Legacy diagnostic curve. The uniform core fixes rho and S and
            supplies no conversion from energy density to acceleration.
            Never use either legacy branch for parameter estimation.
        """
        # Which branch produced the last curve: "efc_core", "fallback" or
        # "invalid". The fallback ignores entropy_scale and flow_constant.
        # Check last_branch before interpreting any curve.
        self.last_branch = "invalid"
        coordinates = _real(coordinates, "radii", 1)
        if (not self.validate_params(params_dict)
                or not np.isfinite(coordinates).all() or np.any(coordinates < 0)):
            return np.full_like(coordinates, np.nan)

        try:
            from efc.core.efc_core import EFCParameters, EFCModel
        except ModuleNotFoundError as exc:
            # The flagged legacy fallback is only for an absent core.
            # Dependency failures inside a present core must remain visible.
            if exc.name not in {"efc", "efc.core", "efc.core.efc_core"}:
                raise
            Ls = params_dict["length_scale"]
            Vs = params_dict["velocity_scale"]
            if Ls <= 0 or Vs < 0:
                return np.full_like(coordinates, np.nan)
            self.last_branch = "fallback"
            warnings.warn(
                "EFCRotation fell back to the parametric curve "
                "v = velocity_scale*sqrt(r/(r+length_scale)); entropy_scale "
                "and flow_constant have no effect on this branch",
                RuntimeWarning, stacklevel=2,
            )
            return Vs * np.sqrt(coordinates / (coordinates + Ls))

        parameters = EFCParameters(**{k: params_dict[k] for k in self.REQUIRED_PARAMS})
        model = EFCModel(parameters, seed_global=False)
        v_rot = model.rotation_velocity(coordinates)
        self.last_branch = "efc_core"
        return v_rot

    @staticmethod
    def efc_r_velocity(r_kpc, *, phi_n, dphi_n_dr, alpha, S_c, S_inf, r_S,
                       potential_reference) -> np.ndarray:
        """Conditional circular speeds (km/s), theory/formal/efc-r-model/minimal_spec.tex.

        Supply equal-length vectors for radius (kpc), the signed Newtonian
        potential ((km/s)^2) and its radial derivative ((km/s)^2/kpc).
        potential_reference is the declared zero radius in kpc or +infinity.
        The caller supplies *already referenced* values. A constant shift of
        phi_n affects the prediction, so we never select or subtract a zero.
        Only a sampled zero can be checked here. The caller must establish
        that the derivative and potential describe the same baryonic model.

        The exponential closure is empirical. Both gradient signs are allowed.
        The unmodified circular speed at alpha=0 is a consistency limit.
        No identification of these inputs with compute() parameters is made.
        """
        r = _real(r_kpc, "r_kpc", 1)
        phi = _real(phi_n, "phi_n", 1)
        grad = _real(dphi_n_dr, "dphi_n_dr", 1)
        if (not r.size or phi.shape != r.shape or grad.shape != r.shape
                or not np.isfinite([r, phi, grad]).all() or np.any(r <= 0)):
            raise ValueError("Expected aligned finite profiles at positive radii")
        zero = float(_real(potential_reference, "potential_reference", 0))
        if not zero > 0 or np.any(phi[r == zero] != 0):
            raise ValueError("Declare a positive reference radius where phi_n is zero")
        alpha, S_c, S_inf, r_S = (
            float(_real(v, name, 0)) for name, v in
            (("alpha", alpha), ("S_c", S_c), ("S_inf", S_inf), ("r_S", r_S)))
        if (not np.isfinite([alpha, r_S]).all() or r_S <= 0
                or not 0 <= S_c <= 1 or not 0 <= S_inf <= 1):
            raise ValueError("Expected finite alpha, positive r_S and entropy endpoints in [0,1]")
        with np.errstate(over="ignore", invalid="ignore", under="ignore"):
            x = r / r_S
            delta = S_inf - S_c
            # Preserve both endpoint weights. Subtracting from S_c can
            # round a decreasing exponential tail to zero even while S'
            # is resolved and alpha*S is appreciable.
            entropy = S_c * np.exp(-x) - S_inf * np.expm1(-x)
            slope = delta * np.exp(-x) / r_S
            if not np.isfinite(slope).all() or np.any(slope == 0):
                raise ValueError("EFC-R requires a resolved nonzero entropy gradient")
            speed2 = r * (gradient := grad * (1 + alpha * entropy) + alpha * phi * slope)
        # A tiny product may round to either sign of zero. Check the
        # derivative before taking roots of the two factors separately.
        if np.any((speed2 == 0) & (gradient < 0)):
            raise ValueError("No real circular velocity for a negative effective gradient")
        if not np.isfinite(speed2).all() or np.any(speed2 < 0):
            # A positive product of finite factors may overflow even when
            # its square root fits. Keep rejecting invalid gradients.
            if not np.isfinite(gradient).all() or np.any(gradient < 0):
                raise ValueError("No finite real circular velocity for the supplied profiles")
        split = (speed2 < np.finfo(float).tiny) | np.isposinf(speed2)
        speed = np.sqrt(speed2)
        speed[split] = np.sqrt(r[split]) * np.sqrt(gradient[split])
        return speed

    # ------------------------------------------------------------------
    # regime_node() bridge (step 11): the engine describes itself in the atlas
    # ------------------------------------------------------------------
    def regime_node(self, params_dict: dict) -> dict:
        es = params_dict["entropy_scale"]
        ls = params_dict["length_scale"]
        vs = params_dict["velocity_scale"]
        validity = (
            f"Uniform kernel diagnostic (entropy scale {es}, length scale {ls}, "
            f"velocity scale {vs}). Neither legacy branch permits a four-parameter "
            "fit. Separate EFC-R calculation requires a referenced baryonic potential, "
            "its derivative and a nonzero entropy gradient at galaxy scales."
        )
        law_form = ("Legacy efc_core with fixed density and entropy, flagged fallback "
                    "v = vs*sqrt(r/(r+ls)). Conditional efc_r_velocity uses "
                    "v^2 = r d[Phi_N (1 + alpha S)]/dr.")
        return {
            "id": "efc.rotation_engine",
            "synlighet": self.SYNLIGHET,
            "perspektiv": "paradigme",
            "stipulasjoner": {"stipulert_av_oss": True,
            "terskler": ["PPN gamma=1 — leading order — validity boundary"],
            "motor": "rotation"},
            "epistemikk": {
                "sannhetsstatus": "hypotese",
                "evidensstatus": "proxy",
                "konsensusstatus": "minoritet",
                "sosial_mekanisme": "The rotation curves are the observers' measurement; the explanation «flat curve WITHOUT dark matter» is OURS — the dark-matter tradition's careers and funding rest on the opposite reading, so nobody carries ours.",
                "konsensus_er_ikke_sannhet": True
            },
            "maale_paradigme": {
                "koordinater": ["rom", "masse", "tid"],
                "enheter": "legacy diagnostic in code units, EFC-R in kpc and km/s",
                "status": "avledet",
                "alternativer": ["coordinate-free formulations"]
            },
            # The placement is owned by the ATLAS (scripts/maintenance/efc_bro_konvensjon.py):
            # the engine cannot know where in the ladder its node belongs. The field must
            # nevertheless stand here because RegimeNode requires it — the test binds them.
            "nivaa": {
                "indeks": 1,
                "forelder": None,
                "tidsskala": "motor time",
                "lengdeskala": "domain"
            },            "regime": {"name": "The rotation engine — galaxy rotation",
                       "validity": validity, "law_form": law_form},
            "phase": "regime_engine",
            "measure": {
                "target": "v(r) — rotation velocity as a function of radius",
                "measurer": "EFCRotation.compute (legacy) or explicit efc_r_velocity",
                "instrument": "the observation side is galaxy spectra; the "
                              "engine computes the curve",
                "proxy_chain": ["spectral lines -> v(r) (observation)",
                                "referenced potential and entropy profile -> v(r) (conditional)"],
                "placement": "the engine classifies the local "
                             "structure of the L2 regime — the galaxy as "
                             "gravitational space",
                "compression": "one speed per radius, no fitted parameters",
            },
            "episenter": "the radius framework: the flatness of the curve "
                         "is the test — hypothesis, not a verdict",
            "buffer": {
                "role": "The baryonic potential is supplied. A flat curve is not guaranteed",
                "note": "the buffer belongs to the model, not to the engine.",
            },
            "ontology": {
                "assumes": ["rotation curves are a pure gravitational measurement",
                            "the EFC core is correct for the "
                            "galaxy scale"],
                "source": "efc_inference/engine/rotation.py and "
                          "theory/formal/efc-r-model/minimal_spec.tex",
            },
            "observer": {
                "er_del_av_systemet": True,"bandwidth": "the engine sees only v(r) — one channel "
                                     "of the galaxy's full dynamics",
                         "awareness": "instrument_window"},
            "emergence": {
                "loop": "Potential and empirical entropy profile -> conditional speed",
                "properties": ["v(r)"],
            },
            "fractal": {
                "pattern": "flatness as regime — the same observation pattern "
                           "as the CC plateau and water's phase plateaus (analogy)",
                "note": "one pattern, three domains — not identity.",
            },
            "coupling": {
                "local": "the engine works on one galaxy at a time",
                "global": "rotation curves are the L2 regime's local read-out "
                          "— coupled to the growth and hubble engines via "
                          "the regime (COUPLED_TO)",
                "empathy_note": "every galaxy carries the whole regime in its "
                                "own curve.",
            },
        }
