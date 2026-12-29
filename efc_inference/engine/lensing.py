"""Circular lensing baseline and separate, unresolved EFC angular contract.

The PIEMD operator takes radii and a specified lens model. Deriving an
angular map from the two EFC parameters still needs a mass profile,
distance geometry and a law for the field contribution to convergence.
"""

import numpy as np
from .base_engine import EFCEngine


class EFCLensing(EFCEngine):
    """Use piemd_kappa for the baseline. compute() stays unavailable."""

    REQUIRED_PARAMS = ["alpha_lens", "kappa_EFC"]

    @property
    def name(self) -> str:
        return "lensing"

    @staticmethod
    def piemd_kappa(radius_kpc, *, sigma0_km_s, core_kpc, cut_kpc, sigma_crit) -> np.ndarray:
        """Dimensionless circular PIEMD convergence for one supplied lens.

        Source: docs/papers/efc/bullet_cluster_efc/src/asig_2d_piemd.py,
        piemd_kappa at zero ellipticity. Supply projected radii in kpc,
        dispersion in km/s and critical surface density in Msun/kpc^2.
        This is the baseline of the residual test, with no EFC correction.
        """
        radius = np.asarray(radius_kpc)
        if radius.ndim != 1 or not radius.size or radius.dtype.kind not in "uif":
            raise ValueError("Expected a nonempty real vector of radii")
        radius = radius.astype(float, copy=False)
        if not np.isfinite(radius).all() or np.any(radius < 0):
            raise ValueError("Radii must be finite and nonnegative")
        scalars = (sigma0_km_s, core_kpc, cut_kpc, sigma_crit)
        if any(np.ndim(v) or np.asarray(v).dtype.kind not in "uif" for v in scalars):
            raise ValueError("Expected real scalar lens parameters")
        dispersion, core, cut, critical = map(float, scalars)
        if (not np.isfinite([dispersion, core, cut, critical]).all()
                or dispersion < 0 or not 0 < core < cut or critical <= 0):
            raise ValueError("Require 0 < core < cut, nonnegative dispersion and positive Sigma_crit")

        # Rationalize the difference of reciprocal distances before dividing
        # by cut - core. This retains the tail and the close-radius limit.
        gravity = 4.3009e-6  # kpc (km/s)^2 / Msun
        if dispersion == 0:
            return np.zeros_like(radius)
        with np.errstate(over="ignore", invalid="ignore", divide="ignore", under="ignore"):
            inner = np.hypot(radius, core)
            outer = np.hypot(radius, cut)
            # Divide each sum by the outer length before addition. A
            # finite pair of lengths may otherwise sum to +inf.
            radial = (cut / outer) * ((cut / outer + core / outer) / (1 + inner / outer)) / inner
            numerator = radial * dispersion * dispersion
            denominator = (2 * gravity * critical)
            kappa = numerator / denominator
            # A far-tail radius can round the radial factor to a subnormal
            # before divide-by-density or dispersion restores a normal result.
            # Retry only affected samples using the same rationalized formula.
            tiny = np.finfo(float).tiny
            retry = ((radial < tiny) | (radial * dispersion < tiny)
                     | (numerator < tiny) | (denominator < tiny)
                     | (kappa == 0) | ~np.isfinite(kappa))
            if retry.any():
                log_r = np.log(radius[retry])
                log_a = .5 * np.logaddexp(2 * log_r, 2 * np.log(core))
                log_b = .5 * np.logaddexp(2 * log_r, 2 * np.log(cut))
                log_radial = (np.log(cut) + np.logaddexp(np.log(cut), np.log(core))
                              - log_a - log_b - np.logaddexp(log_a, log_b))
                kappa[retry] = np.exp(log_radial + 2 * np.log(dispersion)
                                      - np.log(2 * gravity) - np.log(critical))
        if not np.isfinite(kappa).all() or np.any(kappa == 0):
            raise ValueError("Convergence outside numerical range")
        return kappa

    def compute(self, params_dict: dict, coordinates: np.ndarray) -> np.ndarray:
        """The EFC angular prediction requires an independently specified closure."""
        raise NotImplementedError(
            "EFCLensing.compute() is a stub. The EFC parameters do not specify "
            "a projected mass or lens geometry. piemd_kappa is a separate baseline."
        )

    def regime_node(self, params_dict: dict) -> dict:
        al = params_dict["alpha_lens"]
        kk = params_dict["kappa_EFC"]
        validity = (
            f"EFC angular prediction stub (alpha_lens={al}, kappa_EFC={kk}). "
            "piemd_kappa computes a circular baseline for a supplied lens at "
            "projected radii R >= 0 with 0 < core < cut and Sigma_crit > 0."
        )
        law_form = "PIEMD baseline kappa(R) = Sigma(R)/Sigma_crit. No EFC angular closure."
        return {
            "id": "efc.lensing_engine",
            "synlighet": self.SYNLIGHET,
            "perspektiv": "paradigme",
            "stipulasjoner": {"stipulert_av_oss": True,
            "terskler": ["The EFC angular map is unresolved."],
            "motor": "lensing"},
            "epistemikk": {
                "sannhetsstatus": "hypotese",
                "evidensstatus": "proxy",
                "konsensusstatus": "minoritet",
                "sosial_mekanisme": "Lensing is measured by Planck/ACT/SPT and carried by them; this node is our CONTRACT (a stub) — it claims no measurement, and nobody in the field gains from reading it as one.",
                "konsensus_er_ikke_sannhet": True
            },
            "maale_paradigme": {
                "koordinater": ["rom", "tid"],
                "enheter": "R in kpc, dispersion in km/s, Sigma_crit in Msun/kpc^2, kappa dimensionless",
                "status": "avledet",
                "alternativer": ["coordinate-free formulations"]
            },
            # The placement is owned by the ATLAS (scripts/maintenance/efc_bro_konvensjon.py):
            # the engine cannot know where in the ladder its node belongs. The field must
            # nevertheless stand here because RegimeNode requires it — the test binds them.
            "nivaa": {
                "indeks": 0,
                "forelder": None,
                "tidsskala": "—",
                "lengdeskala": "—"
            },
            "regime": {"name": "The lensing engine — kappa(theta) [stub]",
                       "validity": validity, "law_form": law_form},
            "phase": "regime_engine",
            "measure": {
                "target": "kappa(theta) — convergence as a function of "
                          "angular position",
                "measurer": "EFCLensing (stub — compute() raises "
                            "NotImplementedError)",
                "instrument": "Weak lensing. piemd_kappa evaluates a circular single-lens baseline.",
                "proxy_chain": ["lens parameters -> Sigma(R)", "Sigma(R)/Sigma_crit -> kappa(R)"],
                "placement": "No prediction for the CMB lensing potential.",
                "compression": "Circular symmetry excludes directional structure.",
            },
            "episenter": "Projected radius in the lens plane.",
            "buffer": {
                "role": "The supplied lens sets the surface density",
                "note": "No change in the mass distribution is inferred.",
            },
            "ontology": {
                "assumes": ["weak lensing is a valid imaging instrument", "The EFC deformation can be "
                            "translated into kappa — unverified"],
                "source": "Conditional baseline in "
                          "docs/papers/efc/bullet_cluster_efc/src/asig_2d_piemd.py. "
                          "EFC lensing parameters alone are insufficient.",
            },
            "observer": {
                "er_del_av_systemet": True,"bandwidth": "none — the engine does not observe "
                                     "yet",
                         "awareness": "instrument_window"},
            "emergence": {
                "loop": "The PIEMD baseline specifies the mass profile externally.",
                "properties": [],
            },
            "fractal": {
                "pattern": "Observed projection of a spatial distribution.",
                "note": "No inter-regime inference.",
            },
            "coupling": {
                "local": "Convergence per supplied radius.",
                "global": "The CMB lensing observation has an OBSERVED_THROUGH link only.",
                "empathy_note": "The EFC contribution remains unspecified.",
            },
        }
