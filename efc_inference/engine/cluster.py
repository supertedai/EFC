"""Conditional halo mass functions and a separate, unresolved EFC contract.

The sigma(M,z) samples and their slopes must come from a specified model.
The EFC cluster parameters alone do not specify this spectrum or select a
multiplicity prescription.
"""

import numpy as np
from .base_engine import EFCEngine


class EFCCluster(EFCEngine):
    """Use the conditional mass functions explicitly. compute() stays unavailable."""

    REQUIRED_PARAMS = ["Omega_m", "sigma8", "alpha_cluster"]

    @property
    def name(self) -> str:
        return "cluster"

    @staticmethod
    def dn_dln_mass(mass, *, rho_m, sigma, dlnsigma_dlnm, prescription) -> np.ndarray:
        """Return dn/dlnM in h^3/Mpc^3 for supplied samples at a single redshift.

        Source: docs/papers/efc/jwst_hmf_prereg_v4/src/jwst_hmf_prereg_v4.py,
        step 5. M in Msun/h, comoving mean rho_m in h^2 Msun/Mpc^3. Sigma
        is the dimensionless rms density fluctuation. Supply its logarithmic
        slope at the same masses and choose Press-Schechter (PS) or
        Sheth-Tormen (ST). The collapse threshold is fixed at 1.686.
        """
        return EFCCluster._abundance(mass, rho_m, sigma, dlnsigma_dlnm, prescription, linear=False)

    @classmethod
    def dn_dmass(cls, mass, *, rho_m, sigma, dlnsigma_dlnm, prescription) -> np.ndarray:
        """Return dn/dM in h^4/(Mpc^3 Msun) using dlnM/dM = 1/M."""
        return cls._abundance(mass, rho_m, sigma, dlnsigma_dlnm, prescription, linear=True)

    @staticmethod
    def _abundance(mass, rho_m, sigma, dlnsigma_dlnm, prescription, *, linear):
        if (np.ndim(rho_m) or np.asarray(rho_m).dtype.kind not in "uif"
                or not np.isfinite(float(rho_m)) or rho_m <= 0):
            raise ValueError("Expected a finite positive mean density")
        samples = [np.asarray(x) for x in (mass, sigma, dlnsigma_dlnm)]
        if any(v.ndim != 1 or not v.size or v.shape != samples[0].shape
               or v.dtype.kind not in "uif" or not np.isfinite(v).all() for v in samples):
            raise ValueError("Expected aligned, nonempty finite real sample vectors")
        masses, rms, slope = (v.astype(float, copy=False) for v in samples)
        if np.any(masses <= 0) or np.any(rms <= 0):
            raise ValueError("Masses and rms fluctuations must be positive")

        with np.errstate(over="ignore", invalid="ignore", divide="ignore", under="ignore"):
            nu = 1.686 / rms
            if prescription == "PS":
                f = np.sqrt(2 / np.pi) * nu * np.exp(-0.5 * nu**2)
            elif prescription == "ST":
                q = 0.707 * nu**2
                f = 0.3222 * np.sqrt(2 * q / np.pi) * (1 + q**-0.3) * np.exp(-0.5 * q)
            else:
                raise ValueError("Choose PS or ST explicitly")
            density_ratio = float(rho_m) / masses
            per_log = density_ratio * f * np.abs(slope)
            result = per_log / np.asarray(mass, dtype=float) if linear else per_log
            # A rare halo's exponential can underflow before the density
            # and mass factors restore a representable abundance. Combine
            # all factors in log space for affected samples only.
            result[slope == 0] = 0.
            tiny = np.finfo(float).tiny
            # A later multiplier can amplify rounding of a subnormal
            # intermediate even if the final sample looks normal.
            unsafe = ((density_ratio < tiny) | (density_ratio * f < tiny)
                      | (np.abs(per_log) < tiny) | (f < tiny) | ~np.isfinite(result))
            peak = q if prescription == "ST" else nu**2
            retry = (slope != 0) & (unsafe | (peak < tiny) | (peak > -2*np.log(tiny)))
            if retry.any():
                log_nu = np.log(1.686) - np.log(rms[retry])
                log_q = 2 * log_nu
                if prescription == "ST":
                    log_q += np.log(.707)
                log_f = .5 * (np.log(2 / np.pi) + log_q - np.exp(log_q))
                if prescription == "ST":
                    log_f += np.log(.3222) + np.logaddexp(0, -.3 * log_q)
                result[retry] = np.exp(log_f + np.log(float(rho_m)) + np.log(np.abs(slope[retry]))
                                       - (2 if linear else 1) * np.log(masses[retry]))
        if not np.isfinite(result).all() or np.any((slope != 0) & (result == 0)):
            raise ValueError("Mass function outside numerical range")
        return result

    def compute(self, params_dict: dict, coordinates: np.ndarray) -> np.ndarray:
        """The parameter-only cluster prediction requires an EFC closure."""
        raise NotImplementedError(
            "EFCCluster.compute() is a stub. Supply the spectrum, its slope "
            "and a prescription to the conditional dn_dln_mass or dn_dmass."
        )

    def regime_node(self, params_dict: dict) -> dict:
        om = params_dict["Omega_m"]
        s8 = params_dict["sigma8"]
        ac = params_dict["alpha_cluster"]
        validity = (
            f"EFC cluster prediction stub (Omega_m={om}, sigma8={s8}, alpha_cluster={ac}). "
            "Conditional PS or ST at one redshift requires supplied positive masses, "
            "mean density, rms fluctuations and their signed logarithmic slopes."
        )
        law_form = ("dn/dlnM = (rho_m/M) f(sigma) |d ln sigma/d ln M|. "
                    "dn/dM = (dn/dlnM)/M. No alpha_cluster closure.")
        return {
            "id": "efc.cluster_engine",
            "synlighet": self.SYNLIGHET,
            "perspektiv": "paradigme",
            "stipulasjoner": {"stipulert_av_oss": True,
            "terskler": ["No EFC collapse threshold is inferred."],
            "motor": "cluster"},
            "epistemikk": {
                "sannhetsstatus": "hypotese",
                "evidensstatus": "proxy",
                "konsensusstatus": "minoritet",
                "sosial_mekanisme": "The halo mass function is calibrated in the simulation tradition and carried by it; only OUR contract stands here — no measurement, and nobody in the structure field would use it to decide anything.",
                "konsensus_er_ikke_sannhet": True
            },
            "maale_paradigme": {
                "koordinater": ["rom", "masse", "tid"],
                "enheter": "M in Msun/h, dn/dlnM in h^3/Mpc^3, dn/dM in h^4/(Mpc^3 Msun)",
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
            },
            "regime": {"name": "The cluster engine — n(M,z) [stub]",
                       "validity": validity, "law_form": law_form},
            "phase": "regime_engine",
            "measure": {
                "target": "n(M,z) — the halo mass function",
                "measurer": "EFCCluster (stub — compute() raises "
                            "NotImplementedError)",
                "instrument": "Halo counts. Conditional mass functions require a supplied spectrum.",
                "proxy_chain": ["sigma and slope -> dn/dlnM with PS or ST", "dn/dlnM -> dn/dM"],
                "placement": "No EFC growth or collapse model is selected.",
                "compression": "Each sample specifies an abundance per logarithmic or linear mass.",
            },
            "episenter": "The chosen mass coordinate sets the abundance units.",
            "buffer": {
                "role": "The mean density sets the abundance scale",
                "note": "No halo formation history is inferred.",
            },
            "ontology": {
                "assumes": ["the halo mass function is a valid structure instrument", "The EFC deformation "
                            "can be translated into n(M,z) — unverified"],
                "source": "Conditional baseline in "
                          "docs/papers/efc/jwst_hmf_prereg_v4/src/jwst_hmf_prereg_v4.py. "
                          "EFC cluster parameters alone are insufficient.",
            },
            "observer": {
                "er_del_av_systemet": True,"bandwidth": "none — the engine does not observe "
                                     "yet",
                         "awareness": "instrument_window"},
            "emergence": {
                "loop": "Growth and the spectrum are external inputs.",
                "properties": [],
            },
            "fractal": {
                "pattern": "Abundance as a function of halo mass.",
                "note": "No inter-regime inference.",
            },
            "coupling": {
                "local": "The conditional abundance is local per mass sample.",
                "global": "The cluster observations have OBSERVED_THROUGH links only.",
                "empathy_note": "The EFC contribution remains unspecified.",
            },
        }
