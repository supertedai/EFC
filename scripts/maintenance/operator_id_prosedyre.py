#!/usr/bin/env python3
"""operator_id-prosedyre — S1 (t_b65a0409): instrument as a measurement procedure.

The S1 decision (MCP-00, t_f66aea38, Morten 2026-12-28) splits the free-text
``measure.instrument`` into a measurement PROCEDURE and a separate DEVICE, and
introduces ``operator_id`` as a CLOSED enum of procedure identities (name +
version + parameter regime) — not concrete runs, not broad uncontrolled classes.

This module is the single source of the PROPOSED enum and the free-text →
identity classification. The schema (``schema/regime_node.schema.json``)
carries the same list as its closed ``enum``; a test binds the two so they
cannot drift. The migration itself is NOT done here (S1 is schema-side only,
no data rewrite): the existing 128 free-text instruments stay in the bank, and
the mapping below is the deferred-migration proposal (see ``--rapport``).

Two measurements S1 asks for, both reported by ``--rapport``:

  1. "125/125 nodes can emit a structured instrument" — every node can EMIT a
     structured procedure (the free text is lifted to ``{navn, versjon,
     parameterregime}``). The lift is mechanical for every node; the honest
     split is HOW MANY of those lifts are tied to a procedure identity in the
     enum vs. description-only text (no direct instrument).
  2. "count the measurement chain links where a procedure exists" — how many of
     the typed chain steps (``measure.kjedeledd``) carry a procedure identity.
     Today that is 0: the 14 existing steps carry only free-text ``operator``,
     and S1 migrates nothing.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
ATLAS = _REPO / "schema" / "regime_nodes.jsonld"
SKJEMA = _REPO / "schema" / "regime_node.schema.json"


# ---------------------------------------------------------------------------
# The proposed closed enum: measurement-procedure identities.
#
# Built from the free-text instrument names in today's 128 nodes, measured and
# grouped (S1 clarification 2026-12-28). A string that cannot be tied to a
# named procedure — "none direct — model-dependent", "clinical measurement;
# here: description", "the frame of the reading", "waits for a connector" —
# is NOT an identity and is left out of the enum. Each value below is a
# procedure FAMILY at the granularity the data supports (name-level; the data
# carries no version or parameter regime, so those two fields stay empty until
# the deferred migration sources them).
# ---------------------------------------------------------------------------
OPERATOR_ID_ENUM: tuple[str, ...] = (
    # — engines (software procedures) —
    "water_phase_engine",
    "efc_background_solver",
    "jordskjelv_engine",
    "kleiber_engine",
    "klima_engine",
    "mu_kz_engine",
    "oekonomi_engine",
    "orbital_engine",
    "romvaer_engine",
    "samfunn_engine",
    "solar_flare_engine",
    "tidevann_engine",
    "transient_engine",
    "sparc_rar_pool",
    # — astronomical surveys and telescopes —
    "act_des_spt",
    "alerce_alert_stream",
    "boss_eboss_desi",
    "cmb_galaxy_survey",
    "cmb_galaxy_map",
    "chandra_xmm_hst",
    "des_bao_cmb",
    "des_sdss_erosita",
    "fermi_swift",
    "goes_xray",
    "hst_chandra",
    "hst_simulations",
    "jwst",
    "kids_des_hsc_euclid",
    "ligo_virgo",
    "mast_caom",
    "nanograv_epta",
    "planck",
    "planck_sh0es",
    "planck_act_spt",
    "sdss_kids_boss",
    "sparc",
    "galaxy_survey_lensing",
    "galaxy_surveys",
    "quasar_spectroscopy",
    "desi_spectrograph",
    "bao_chronometers",
    "rsd_elg_qso",
    "galaxy_spectra",
    "halo_counts",
    # — laboratory, sensor and SI references —
    "thermometer_barometer",
    "triple_point_cell",
    "high_pressure_pt_cell",
    "high_speed_camera",
    "spectrometer",
    "spectroscopy_chemical",
    "si_kilogram",
    "si_second",
    "retina_cones",
    "retina_ccd",
    "buoy_stations",
    "swpc_kp",
    "vi_sensors_charger",
    "vi_f_sensors",
    "vct_sensors",
    "victron_monitoring",
    # — catalogues, databases and coded sources —
    "gdelt_gkg",
    "imf_datamapper",
    "mgnify_microbiome",
    "world_bank_indicators",
    "national_statistics",
    "statistics_grid",
    "sentry_list",
    "status_list_alertlevel",
    "taxonomic_search",
    "ledger",
    "operator_announcements",
    "weak_lensing_piemd",
)


# ---------------------------------------------------------------------------
# The free-text instrument name -> procedure identity (or None). None = the
# text is a DESCRIPTION of the absence/shape of a measurement, not the name of
# a procedure; those are deliberately kept OUT of the enum.
# ---------------------------------------------------------------------------
INSTRUMENT_TEKST_TIL_ID: dict[str, str | None] = {
    # engines
    "WaterPhaseEngine (efc_inference/engine/water.py)": "water_phase_engine",
    "EFCBackgroundSolver (efc_inference/engine/efc_background.py)": "efc_background_solver",
    "JordskjelvEngine (efc_inference/engine/jordskjelv.py)": "jordskjelv_engine",
    "KleiberEngine (efc_inference/engine/kleiber.py)": "kleiber_engine",
    "KlimaEngine (efc_inference/engine/klima.py)": "klima_engine",
    "MuKZEngine (efc_inference/engine/mu_kz.py)": "mu_kz_engine",
    "OekonomiEngine (efc_inference/engine/oekonomi.py)": "oekonomi_engine",
    "OrbitalEngine (efc_inference/engine/orbital.py)": "orbital_engine",
    "RomvaerEngine (efc_inference/engine/romvaer.py)": "romvaer_engine",
    "SamfunnEngine (efc_inference/engine/samfunn.py)": "samfunn_engine",
    "SolarFlareEngine (efc_inference/engine/solar_flare.py)": "solar_flare_engine",
    "TidevannEngine (efc_inference/engine/tidevann.py)": "tidevann_engine",
    "TransientEngine (efc_inference/engine/transient.py)": "transient_engine",
    "reports/sparc-rar/pool_nfw.py (efc_v), with k and g_dagger fitted by reports/sparc-rar/pool_rar.py — NOT efc_inference/engine/rotation.py": "sparc_rar_pool",
    # surveys and telescopes
    "ACT, DES x SPT": "act_des_spt",
    "ALeRCE alert stream": "alerce_alert_stream",
    "BOSS, eBOSS, DESI": "boss_eboss_desi",
    "CMB map + galaxy survey": "cmb_galaxy_survey",
    "CMB x galaxy map": "cmb_galaxy_map",
    "Chandra, XMM, HST": "chandra_xmm_hst",
    "DES, BAO+CMB": "des_bao_cmb",
    "DES, SDSS, eROSITA": "des_sdss_erosita",
    "Fermi, Swift and ground-based telescopes": "fermi_swift",
    "GOES X-ray instrument": "goes_xray",
    "HST + Chandra": "hst_chandra",
    "HST, simulations": "hst_simulations",
    "JWST": "jwst",
    "KiDS, DES, HSC, Euclid": "kids_des_hsc_euclid",
    "LIGO/Virgo": "ligo_virgo",
    "MAST CAOM observation catalog": "mast_caom",
    "NANOGrav, EPTA": "nanograv_epta",
    "Planck": "planck",
    "Planck vs SH0ES": "planck_sh0es",
    "Planck, ACT, SPT": "planck_act_spt",
    "SDSS, KiDS+BOSS": "sdss_kids_boss",
    "SPARC": "sparc",
    "galaxy survey + weak lensing (KiDS, DES, Euclid)": "galaxy_survey_lensing",
    "galaxy surveys (DESI, eBOSS, BOSS)": "galaxy_surveys",
    "quasar spectroscopy": "quasar_spectroscopy",
    "the DESI spectrograph; the MAST/CAOM catalogue as a static source": "desi_spectrograph",
    "the observation side is BAO/chronometers; the engine computes the rate": "bao_chronometers",
    "the observation side is RSD/ELG/QSO; the engine computes the growth": "rsd_elg_qso",
    "the observation side is galaxy spectra; the engine computes the curve": "galaxy_spectra",
    "Halo counts. Conditional mass functions require a supplied spectrum.": "halo_counts",
    "Weak lensing. piemd_kappa evaluates a circular single-lens baseline.": "weak_lensing_piemd",
    # laboratory, sensor and SI references
    "calibrated thermometer + barometer": "thermometer_barometer",
    "calibrated thermometer + barometer (calibrated against the triple-point cell)": "thermometer_barometer",
    "calibrated thermometer + barometer (possibly a hygrometer for vapour)": "thermometer_barometer",
    "calibrated triple-point cell — the ITS-90 reference": "triple_point_cell",
    "high-pressure P-T cell": "high_pressure_pt_cell",
    "high-speed camera / refractometer": "high_speed_camera",
    "prism/grating spectrometer": "spectrometer",
    "spectrometer + prism": "spectrometer",
    "spectroscopy and chemical analysis": "spectroscopy_chemical",
    "the SI kilogram": "si_kilogram",
    "the SI second (the caesium clock)": "si_second",
    "retina (S, M and L cones)": "retina_cones",
    "retina or CCD sensor": "retina_ccd",
    "buoy stations (tides & currents)": "buoy_stations",
    "SWPC Kp measurement": "swpc_kp",
    "V/I sensors in the charger": "vi_sensors_charger",
    "V/I/f sensors at the output": "vi_f_sensors",
    "voltage, current and temperature sensors": "vct_sensors",
    "Battery Monitor (LiFePO4-BMS), VE.Bus (inverter/charger), Grid meter, PV inverter": "victron_monitoring",
    # catalogues, databases and coded sources
    "GDELT GKG coding of document, topic, actor and place": "gdelt_gkg",
    "GDELT GKG coding of documents, themes, actors and places": "gdelt_gkg",
    "the GKG pipeline; coded documents per topic": "gdelt_gkg",
    "IMF DataMapper projections and macroeconomic scenarios": "imf_datamapper",
    "MGnify microbiome profiles": "mgnify_microbiome",
    "World Bank reported and harmonized indicator datasets": "world_bank_indicators",
    "the World Bank indicators' reported and harmonised datasets": "world_bank_indicators",
    "national statistical agencies, harmonised": "national_statistics",
    "statistics agencies and grid operators": "statistics_grid",
    "The Sentry list itself; the reconciliation reads the whole list as the answer key": "sentry_list",
    "status list (alertLevel)": "status_list_alertlevel",
    "taxonomic search": "taxonomic_search",
    "the ledger itself; each entry carries both expected and outcome": "ledger",
    "the operators' own announcements, collected into one catalogue": "operator_announcements",
    # description-only: NOT a procedure, kept out of the enum
    "V/I time series — the engine never reads live data itself": None,
    "clinical measurement; here: description": None,
    "ecological monitoring; here description": None,
    "laboratory measurement; here description": None,
    "no direct one — microphysical derivation, model-dependent": None,
    "none direct — model-dependent": None,
    "none direct — predicted limit": None,
    "none direct — theoretical": None,
    "none direct — theoretical work": None,
    "none directly — S is a field, not a measurement": None,
    "none directly — the structure is derived from the field, not measured as structure": None,
    "none — analytic constraint; no engine evaluates it over profiles": None,
    "one place in one validity window; both expected and outcome in the same message": None,
    "palaeontological/genomic measurement; here: description": None,
    "physiological measurement; here description": None,
    "physiological sensors; here the node is a description, not a sensor": None,
    "sequencing; here: description of the regulatory logic": None,
    "the action (master-spec, eq. 1)": None,
    "the frame of the definition": None,
    "the frame of the reading": None,
    "the hf1–hf5 observation requirements (falsifiable claims in the framework)": None,
    "the space telescopes whose observations are archived; the subject carries the observation, not the instrument": None,
    "thermometer + pyrogen markers; here: description": None,
    "waits for a connector": None,
    "the DE441 ephemeris; no instrument read it off": None,
    "all channels": None,
}


def enum_verdier() -> list[str]:
    """The closed enum as the schema carries it (single source of truth)."""
    return list(OPERATOR_ID_ENUM)


def schema_enum() -> list[str]:
    """The enum written into the schema, read back for the drift guard."""
    s = json.loads(SKJEMA.read_text(encoding="utf-8"))
    return list(
        s["$defs"]["RegimeNode"]["properties"]["measure"]["properties"]
        ["operator_id"]["enum"]
    )


def strukturert_instrument(node: dict) -> dict | None:
    """Lift a node's free-text instrument to a structured procedure shell.

    The lift is mechanical: ``navn`` carries the free text, ``versjon`` and
    ``parameterregime`` stay None until the deferred migration sources them.
    This is what "every node CAN emit a structured instrument" means — the
    schema now has the structured form, and every existing free text maps into
    it. It does NOT assert that the text is a real procedure (that is the
    ``operator_id`` classification's job).
    """
    m = node.get("measure") or {}
    text = m.get("instrument")
    if text is None:
        return None
    if isinstance(text, dict):
        return text
    return {"navn": text, "versjon": None, "parameterregime": None}


def klassifisering(nodes: list[dict]) -> dict:
    """The S1 measurement over the bank.

    Returns counts for the two questions in the docstring, plus the split
    between procedure-tied and description-only free text.
    """
    can_emit = 0
    tied_to_procedure = 0
    description_only = 0
    unclassified_text: set[str] = set()
    chain_links_with_procedure = 0
    chain_links_total = 0
    for n in nodes:
        if strukturert_instrument(n) is not None:
            can_emit += 1
        text = (n.get("measure") or {}).get("instrument")
        if isinstance(text, str):
            if text not in INSTRUMENT_TEKST_TIL_ID:
                unclassified_text.add(text)
            if INSTRUMENT_TEKST_TIL_ID.get(text) is None:
                description_only += 1
            else:
                tied_to_procedure += 1
        for ledd in (n.get("measure") or {}).get("kjedeledd") or []:
            chain_links_total += 1
            if ledd.get("operator_id") or (
                isinstance(ledd.get("instrument"), dict)
            ):
                chain_links_with_procedure += 1
    return {
        "nodes": len(nodes),
        "can_emit_structured_instrument": can_emit,
        "tied_to_procedure": tied_to_procedure,
        "description_only": description_only,
        "unclassified_text": sorted(unclassified_text),
        "chain_links_total": chain_links_total,
        "chain_links_with_procedure": chain_links_with_procedure,
    }


def rapport() -> str:
    d = json.loads(ATLAS.read_text(encoding="utf-8"))
    k = klassifisering(d["nodes"])
    linjer = [
        f"nodes: {k['nodes']}",
        f"can emit structured instrument: {k['can_emit_structured_instrument']}/{k['nodes']}",
        f"  tied to a procedure in the enum: {k['tied_to_procedure']}",
        f"  description-only (no procedure): {k['description_only']}",
        f"measurement chain links total: {k['chain_links_total']}",
        f"measurement chain links with a procedure: {k['chain_links_with_procedure']}",
        f"enum values: {len(OPERATOR_ID_ENUM)}",
        f"unclassified free text: {len(k['unclassified_text'])}",
    ]
    for t in k["unclassified_text"]:
        linjer.append(f"  ! {t!r}")
    return "\n".join(linjer)


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rapport", action="store_true")
    ap.add_argument("--enum", action="store_true")
    a = ap.parse_args()
    if a.enum:
        print("\n".join(OPERATOR_ID_ENUM))
        return 0
    print(rapport())
    return 0


if __name__ == "__main__":
    sys.exit(main())
