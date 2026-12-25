"""EFC Jordskjelv Engine — the Earth's holding->release engine (L-028).

Codes the form that was found in the reconnaissance of kosmos.jord
(the USGS catalogue): the fault is a buffer that is CHARGED slowly (the
plates move) and RELEASED suddenly when the stress exceeds the friction
threshold — elastic rebound.

The model is IDEALIZED (Burridge-Knopoff-style charging): the stress
accumulates at a charge rate, and is released at the threshold with a
stress drop. The observables are recurrence time, seismic moment and
moment magnitude (the Gutenberg-Richter framework). It does NOT CLAIM
predictive power for single earthquakes — it computes the observables of
the form.

Moment magnitude: Mw = (2/3)(log10 M0 - 9.1), M0 = mu * A * D in N m.
D is mean slip in metres, supplied independently. Stress drop / mu is
strain. No fault geometry or slip law is assumed here.
https://www.usgs.gov/programs/earthquake-hazards/earthquake-magnitude-energy-release-and-shaking-intensity
"""
from __future__ import annotations

import numpy as np

from .base_engine import EFCEngine


class JordskjelvEngine(EFCEngine):
    """Holding->release engine for the fault's stress buffer (idealized)."""

    REQUIRED_PARAMS = [
        "skjaermodul",   # Pa — mu, the shear modulus of the crust
        "lade_rate",     # Pa/year — stress accumulation
        "terskel",       # Pa — the stress drop at release
        "areal",         # m^2 — rupture area
        "slip_m",        # m — mean slip over the rupture, supplied independently
    ]

    @property
    def name(self) -> str:
        return "jordskjelv"

    @staticmethod
    def _positive(params: dict, *names: str) -> bool:
        for name in names:
            value = params.get(name)
            if (isinstance(value, (bool, np.bool_))
                    or not isinstance(value, (int, float, np.integer, np.floating))
                    or value <= 0):
                return False
            try:
                if not np.isfinite(float(value)):
                    return False
            except OverflowError:
                return False
        return True

    def validate_params(self, params_dict: dict) -> bool:
        return self._positive(params_dict, *self.REQUIRED_PARAMS)

    # ------------------------------------------------------------------
    # Physics
    # ------------------------------------------------------------------

    def _gyldig_spenning(self, spenning: np.ndarray) -> np.ndarray:
        """The engine's fail-closed contract for stress — ONE source.

        Valid stress is FINITE and NON-NEGATIVE: the buffer charges from
        stress = 0 and upwards, so negative stress is outside the
        model's state space. Split out because the contract must have
        one place, not one per call. Same form as
        TransientEngine._gyldig_masse() (L-036).
        """
        return np.isfinite(spenning) & (spenning >= 0.0)

    def gjentakelsestid(self, params: dict) -> float:
        """Time between releases at a constant charge rate (idealized)."""
        if not self._positive(params, "terskel", "lade_rate"):
            return float("nan")
        years = float(params["terskel"]) / float(params["lade_rate"])
        return years if np.isfinite(years) and years > 0 else float("nan")

    def seismisk_moment(self, params: dict) -> float:
        """M0 in N m, conditional on a positive mean slip in metres."""
        if not self._positive(params, "skjaermodul", "areal", "slip_m"):
            return float("nan")
        mu, area, slip = (float(params[key]) for key in ("skjaermodul", "areal", "slip_m"))
        moment = mu * area * slip
        return moment if np.isfinite(moment) and moment > 0 else float("nan")

    def magnitude(self, params: dict) -> float:
        """Moment magnitude Mw = (2/3)(log10 M0 - 9.1)."""
        m0 = self.seismisk_moment(params)
        if not np.isfinite(m0) or m0 <= 0:
            return float("nan")
        return float((2 / 3) * (np.log10(m0) - 9.1))

    # ------------------------------------------------------------------
    # The EFCEngine contract
    # ------------------------------------------------------------------

    def compute(self, params_dict: dict, coordinates: np.ndarray) -> np.ndarray:
        """Given stress (Pa), return the released moment (N*m).

        Holding: stress < threshold -> the buffer holds, release = 0.
        Release: stress >= threshold -> the moment is released
        with the supplied mean slip. Missing slip invalidates the moment
        computation. Recurrence time is available independently.

        Invalid input (negative or non-finite stress) is outside the
        window and gives NaN — never a guess. Previously NaN, -1 and
        -inf were reported as «holding» (0.0) and +inf as a release.
        """
        spenning = np.asarray(coordinates, dtype=float)
        ut = np.full(spenning.shape, np.nan)
        if not self.validate_params(params_dict):
            return ut
        gyldig = self._gyldig_spenning(spenning)
        ut[gyldig] = 0.0
        kritisk = gyldig & (spenning >= params_dict["terskel"])
        ut[kritisk] = self.seismisk_moment(params_dict)
        return ut

    # ------------------------------------------------------------------
    # Self-description
    # ------------------------------------------------------------------

    def regime_node(self, params: dict) -> dict:
        terskel = params["terskel"]
        validity = (
            "holding: stress < " + str(terskel) + " Pa — the fault "
            "charges, no release; release: stress >= " + str(terskel)
            + " Pa — the buffer is released. IDEALIZED regime model "
            "(Burridge-Knopoff-style charging): the release happens at "
            "a fixed threshold. Moment and magnitude require independently "
            "supplied mean slip in metres (slip_m). Missing or nonpositive "
            "slip gives NaN. Stress drop divided by rigidity is strain. "
            "Invalid input (negative or non-finite stress) is outside "
            "the window and gives NaN — never a guess: the buffer "
            "charges from stress = 0. Does NOT predict single "
            "earthquakes."
        )
        law_form = ("recurrence time = threshold / charge rate; "
                    "M0 [N m] = mu [Pa] * A [m^2] * slip_m [m]; "
                    "Mw = (2/3)(log10 M0 - 9.1)")
        return {
            "id": "efc.jordskjelv_engine",
            "synlighet": self.SYNLIGHET,
            "perspektiv": "paradigme",
            "stipulasjoner": {"stipulert_av_oss": True,
            "terskler": ["the elastic-rebound assumption — idealized model — model boundary, not predictor"],
            "motor": "jordskjelv"},
            "epistemikk": {
                "sannhetsstatus": "hypotese",
                "evidensstatus": "proxy",
                "konsensusstatus": "minoritet",
                "sosial_mekanisme": "Seismology carries the physics (Reid, Burridge-Knopoff) and has learned not to promise timing; our threshold model is our own — a false «prediction» would damage the field more than us.",
                "konsensus_er_ikke_sannhet": True
            },
            "maale_paradigme": {
                "koordinater": ["energi", "rom", "tid"],
                "enheter": "Pa, Pa/year, years, m^2, slip in m, seismic moment in N m",
                "status": "avledet",
                "alternativer": ["coordinate-free formulations"]
            },
            # The placement is owned by the ATLAS (scripts/maintenance/efc_bro_konvensjon.py):
            # the engine cannot know where in the ladder its node belongs. The field must
            # nonetheless stand here because RegimeNode requires it — the test binds them.
            "nivaa": {
                "indeks": 1,
                "forelder": None,
                "tidsskala": "motor time",
                "lengdeskala": "domain"
            },            "regime": {
                "name": "The Earth's holding->release (fault buffer)",
                "validity": validity,
                "law_form": law_form,
            },
            "phase": "computation_engine",
            "measure": {
                "target": "recurrence time, seismic moment, moment magnitude",
                "measurer": "analytic elastic-rebound model",
                "instrument": "JordskjelvEngine (efc_inference/engine/jordskjelv.py)",
                "proxy_chain": [
                    "charge rate -> recurrence time",
                    "rigidity + rupture area + supplied mean slip -> M0 -> Mw (Kanamori)",
                ],
                "placement": "the fault's stress buffer — the engine computes one stress point at a time",
                "compression": "charge rate + threshold -> t_rep, rigidity + area + slip_m -> M0, Mw",
            },
            "episenter": "the threshold: the point where the fault releases what it has held — the analogy to the neuron's V_th and the sun's b_crit is the form's own",
            "buffer": {
                "role": "the fault is the buffer: the stress charges and is held until the threshold is crossed",
                "note": "ANALOGY to homo.aksjonspotensial and the Sun's magnetic buffer — holding->release, three domains, not identity.",
            },
            "ontology": {
                "assumes": [
                    "elastic rebound applies: the stress accumulates elastically and is released abruptly",
                    "triggering occurs at a fixed threshold (idealization: real friction is velocity- and state-dependent)",
                ],
                "source": "elastic rebound (Reid), the Burridge-Knopoff tradition, Kanamori's Mw; the idealisations are the engine's own",
            },
            "observer": {
                "bandwidth": "supplied stress, loading, rigidity, area and slip — no friction law, no pore pressure",
                "awareness": "instrument_window",
                "er_del_av_systemet": True,
            },
            "emergence": {
                "loop": "plate drift -> stress builds -> threshold -> release -> stress builds again — the earthquake cycle",
                "properties": ["t_rep", "M0", "Mw"],
            },
            "fractal": {
                "pattern": "holding->release: the fault's earthquake, the sun's flares, the neuron's spike — the same form, three domains (analogy)",
                "note": "one pattern, three domains.",
            },
            "coupling": {
                "local": "one fault, one buffer",
                "global": "quake is kosmos.jord's regime shift — ANALOGOUS_TO homo.aksjonspotensial and efc.solar_flare_engine",
                "empathy_note": "the Earth holds and holds — until it slips. Like all buffers.",
            },
        }
