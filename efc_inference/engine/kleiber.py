"""Metabolic scaling: basal metabolic rate B(M) from body mass, with a refusal.

The first biology engine whose parameters have a named external source instead
of a synthetic test value. It computes one observable — basal metabolic rate in
watts — from body mass in kilograms, and answers NaN outside the mass window the
caller declares. It does not look up a table, infer a mass, or convert units.

    B(M) = normalization_w_per_kg_exp * M ** scaling_exponent

WHAT IS SOURCED AND WHAT IS NOT. This distinction is the point of the module,
so it is written out rather than implied:

  * The exponent VALUE 3/4 comes from the allometric-scaling literature.
    Model: West, Brown & Enquist 1997, doi:10.1126/science.276.5309.122 ("A
    General Model for the Origin of Allometric Scaling Laws in Biology").
    Measurement across taxa: Savage et al. 2004,
    doi:10.1111/j.0269-8463.2004.00856.x ("The predominance of quarter-power
    scaling in biology"). Both DOIs were resolved against Crossref on
    2026-12-26 before being written here: what is verified is their IDENTITY,
    that each points at the paper named.
  * THE WINDOW [0.71, 0.78] IS NOT QUOTED FROM EITHER PAPER. No page or table
    was read for those two endpoints; the pair is inherited from the line in
    supertedai/biology whose own DOI this module shows is wrong (below), and
    it is therefore OUR reading of the quarter-power literature, not a figure
    taken from it. Review caught the first draft calling it «the empirical
    window», which claimed more than was measured. Treat it as a caller
    parameter on the same footing as the mass window: tighten or replace it,
    and record the page if you have one.
  * The normalization is Kleiber's 70 kcal per day per kg^(3/4), converted to
    SI: 70 * 4184 / 86400 = 3.3898 W per kg^(3/4). The arithmetic is shown so
    the number can be re-derived rather than trusted.
  * The MASS WINDOW IS NOT SOURCED. It is a caller parameter, because no single
    published dataset covers every taxon a caller may ask about. The engine's
    contract is that it refuses outside the window it was given — it is not a
    claim that any particular window is the empirically covered one.

NOTE ON A WRONG DOI ELSEWHERE. supertedai/biology cites doi:10.1038/nature01457
for "confirmed across taxa with exponent 0.71-0.78" in
frameworks/Metabolism/tipping_criteria.md. That DOI resolves to a prion-antibody
paper (White et al. 2003), not to metabolic scaling. Measured against Crossref
2026-12-26. It is therefore deliberately NOT used here; the two DOIs above are.

THE EXPONENT GATE. If the declared exponent falls outside
[exponent_min, exponent_max], every sample is NaN — not just the ones out of
mass range. That is F2 of the Metabolism framework made operational: the engine
will not compute under an exponent the declared window excludes. The window
itself is the caller's (above), so the gate enforces a DECLARATION, not a
measurement — it cannot stop a caller who declares a window wide enough to
admit any exponent. Refusing is the whole answer; a number would be worse than
none.
"""
from __future__ import annotations

import numpy as np

from .base_engine import EFCEngine

#: Kleiber's normalization in SI: 70 kcal/day per kg^(3/4).
#: 70 * 4184 J / 86400 s = 3.3898148... W per kg^(3/4).
KLEIBER_NORMALIZATION_W = 70.0 * 4184.0 / 86400.0

#: Quarter-power exponent (West/Brown/Enquist 1997; Savage et al. 2004).
QUARTER_POWER_EXPONENT = 0.75


class KleiberEngine(EFCEngine):
    """Basal metabolic rate as a power law in body mass, bounded by declaration."""

    REQUIRED_PARAMS = [
        "normalization_w_per_kg_exp",  # W per kg**scaling_exponent
        "scaling_exponent",            # dimensionless
        "mass_min_kg",                 # kg — declared lower bound, inclusive
        "mass_max_kg",                 # kg — declared upper bound, inclusive
        "exponent_min",                # dimensionless — declared window, inclusive
        "exponent_max",                # dimensionless — declared window, inclusive
    ]
    SYNLIGHET = "offentlig"

    @property
    def name(self) -> str:
        return "biology.kleiber"

    def validate_params(self, params_dict: dict) -> bool:
        """Reject parameters that would make the power law meaningless."""
        if not super().validate_params(params_dict):
            return False
        try:
            return bool(
                params_dict["normalization_w_per_kg_exp"] > 0
                and 0 < params_dict["mass_min_kg"] <= params_dict["mass_max_kg"]
                and params_dict["exponent_min"] <= params_dict["exponent_max"]
            )
        except (TypeError, KeyError):
            return False

    def exponent_supported(self, params_dict: dict) -> bool:
        """True when the declared exponent lies inside the declared window.

        The window is the CALLER's (see the module header), so this answers
        whether the exponent is inside what was declared — not whether any
        measurement supports it. Separate from validate_params on purpose: a
        parameter set can be structurally sound and still carry an exponent
        the declared window excludes, and the caller can ask which of the two
        it is.
        """
        if not self.validate_params(params_dict):
            return False
        b = params_dict["scaling_exponent"]
        return bool(params_dict["exponent_min"] <= b <= params_dict["exponent_max"])

    def in_domain(self, params_dict: dict, masses) -> np.ndarray:
        """Boolean mask of the samples the engine will answer for.

        The two bounds are the whole filter, and no separate finiteness guard
        is needed: NaN compares False against both, +inf fails the upper bound
        and -inf the lower. A redundant ``np.isfinite`` stood here until
        mutation testing showed it was dead — a guard no test can distinguish
        from its own absence is documentation pretending to be a check.
        """
        m = np.asarray(masses, dtype=float)
        with np.errstate(invalid="ignore"):
            return (m >= params_dict["mass_min_kg"]) & (m <= params_dict["mass_max_kg"])

    def compute(self, params_dict: dict, coordinates: np.ndarray) -> np.ndarray:
        """B(M) in watts for each body mass in kg; NaN where it refuses.

        Refuses (NaN) for: a mass outside [mass_min_kg, mass_max_kg], a
        non-finite mass, an invalid parameter set, and — for every sample at
        once — an exponent outside the declared window.
        """
        x = np.asarray(coordinates, dtype=float)
        out = np.full(x.shape, np.nan)
        try:
            if x.ndim != 1 or not self.exponent_supported(params_dict):
                return out
            ok = self.in_domain(params_dict, x)
            out[ok] = (
                params_dict["normalization_w_per_kg_exp"]
                * x[ok] ** params_dict["scaling_exponent"]
            )
            return out
        except (TypeError, ValueError, KeyError, IndexError):
            return out

    def mass_specific_rate(self, params_dict: dict, coordinates: np.ndarray) -> np.ndarray:
        """B(M)/M in W/kg — the same refusal, divided by the same mass."""
        x = np.asarray(coordinates, dtype=float)
        rate = self.compute(params_dict, x)
        with np.errstate(divide="ignore", invalid="ignore"):
            return rate / x

    def regime_node(self, p: dict) -> dict:
        """The engine's self-description, which the atlas node is derived from.

        The engine owns the fields in ``MOTOR_EIDE``
        (scripts/maintenance/efc_bro_konvensjon.py) and writes them into the
        bank through ``efc_bro_synk.py --skriv``. The placement fields
        (``nivaa``, ``perspektiv``) are ATLAS-owned and stand here only because
        the RegimeNode schema requires them — they are corrected in the atlas,
        not here. The engine issues no COMPUTED_BY relation: whether metabolic
        scaling follows from an EFC regime is a separate, human decision.
        """
        lo, hi = p["mass_min_kg"], p["mass_max_kg"]
        b_lo, b_hi = p["exponent_min"], p["exponent_max"]
        return {
            "id": "efc.kleiber_engine",
            "synlighet": self.SYNLIGHET,
            "phase": "computation_engine",
            "perspektiv": "paradigme",
            "regime": {
                "name": "Metabolic scaling computation",
                "validity": (
                    f"body mass inside the window the caller declares (the fixture "
                    f"declares [{lo:g}, {hi:g}] kg and claims no dataset coverage); "
                    f"scaling exponent inside the window the caller declares "
                    f"(the fixture declares [{b_lo:g}, {b_hi:g}], our reading of "
                    "the quarter-power literature rather than an endpoint quoted "
                    "from it); NaN outside either"
                ),
                "law_form": (
                    "B(M) = B0 * M**b — power law evaluated directly, no table "
                    "lookup and no mass inference"
                ),
            },
            "episenter": (
                "The body-mass axis — the engine reads mass alone, and declares "
                "the window outside which it will not answer"
            ),
            "buffer": {
                "role": (
                    "the two declared windows are the buffer: outside the mass "
                    "window a sample is NaN, and outside the exponent window "
                    "EVERY sample is NaN rather than a number computed under an "
                    "unsupported exponent"
                ),
                "note": (
                    "the refusal is the answer — the engine damps its own "
                    "overreach instead of extrapolating."
                ),
            },
            "measure": {
                "target": "basal metabolic rate B(M)",
                "measurer": "direct evaluation of the power law",
                "instrument": "KleiberEngine (efc_inference/engine/kleiber.py)",
                "proxy_chain": [
                    "B(M) = B0 * M**b",
                    "B(M)/M via the same refusal, divided by the same mass",
                ],
                "placement": "mass axis — the engine computes one body mass at a time",
                "compression": "one rate per mass, plus the declared windows that bound it",
            },
            "emergence": {
                "loop": "mass -> distribution network -> metabolic rate -> growth -> mass",
                "properties": [
                    "B(M) in W",
                    "B(M)/M in W/kg",
                    "the declared exponent window",
                ],
            },
            "fractal": {
                "pattern": (
                    "one power law at every body mass — the quarter-power "
                    "exponent is the claim that the same branching pattern "
                    "repeats across scales"
                ),
                "note": "the engine is an instance of the pattern; it does not derive it.",
            },
            "coupling": {
                "local": "each mass is evaluated on its own, with no coupling between samples",
                "global": (
                    "NOT measured here. Whether metabolic scaling follows from "
                    "an EFC flow regime is a hypothesis this engine neither "
                    "tests nor carries."
                ),
                "empathy_note": (
                    "the engine issues no COMPUTED_BY edge: it computes an "
                    "established biological law, and the link to EFC is a "
                    "separate, human decision."
                ),
            },
            "observer": {
                "bandwidth": (
                    "the engine sees one number — body mass in kg. No "
                    "temperature, no taxon, no activity state."
                ),
                "awareness": "instrument_window",
                "er_del_av_systemet": True,
            },
            "stipulasjoner": {
                "stipulert_av_oss": True,
                "terskler": [
                    f"{b_lo:g} and {b_hi:g} — the exponent window the fixture "
                    "declares; outside it the engine refuses every sample",
                    "the mass window is declared per call, not fixed here",
                ],
                "motor": "kleiber",
            },
            "epistemikk": {
                # These fields grade OUR reading, not the field's standing.
                # Allometric scaling is canonized biology; this engine is our
                # recomputation of it, and the twelve sibling computation
                # engines — the water-phase engine included, which recomputes a
                # stronger standard (IAPWS-95) — all stand here. Review found
                # the first draft graded itself stottet/replikert/institusjonell
                # while its own social mechanism said the EFC reading is not
                # carried by the field. The prose was right.
                "sannhetsstatus": "hypotese",
                "evidensstatus": "proxy",
                "konsensusstatus": "minoritet",
                "sosial_mekanisme": (
                    "Allometric scaling is canonized in biology and has been "
                    "measured across taxa for ninety years. The EFC reading of "
                    "it is OURS and is not carried by the field — an error in "
                    "this engine hits only us, and nobody in biology gains from "
                    "re-checking it."
                ),
                "konsensus_er_ikke_sannhet": True,
            },
            "maale_paradigme": {
                "koordinater": ["masse", "energi", "tid"],
                "enheter": "kg, W (J/s)",
                "status": "avledet",
                "alternativer": [
                    "field or active metabolic rate instead of basal",
                    "cell-count rather than mass normalization",
                ],
            },
            # Placement is owned by the ATLAS: the engine cannot know where in
            # the ladder its node belongs. Present because the schema requires it.
            "nivaa": {
                "indeks": 0,
                "forelder": None,
                "tidsskala": "day (basal turnover)",
                "lengdeskala": "organism",
            },
        }
