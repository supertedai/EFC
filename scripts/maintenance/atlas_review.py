"""Per-engine route decisions. A fixture run is never an observation."""
from __future__ import annotations

import numpy as np

from scripts.maintenance import efc_atlas_check_engines as checks


# Review every module, including superficially similar source observables.
# None of these explanations is used as a dispatch key.
_DECISIONS = {
    "efc_background": "EFC-D supplies H(z) only. No entropy response equation follows.",
    "water": "The liquid node names P_sat(T) in the proxy chain. Other phases need different operators.",
    "growth": "L2 calls for modified growth. The current reference uses mu=1. RSD is an observation.",
    "hubble": "Variant A uses a different expansion law from EFC-D. H(0) alone cannot compute H0 tension.",
    "grid_mikro": "The B+ source lacks the radial acceleration response of the microphysics claim.",
    "klima": "A radiative equilibrium temperature supplies neither clarity nor a measured ocean temperature.",
    "orbital": "Two-body energy cannot yield impact risk or an ephemeris.",
    "tidevann": "A tidal acceleration needs hydrodynamics for a local tide height.",
    "romvaer": "The solar-wind Kp proxy needs time alignment and an independent SWPC comparison.",
    "solar_flare": "Magnetic energy needs an emission model before comparison with GOES peak flux.",
    "transient": "Binding energy needs a radiated fraction and selection model for optical alerts.",
    "jordskjelv": "Moment conditional on slip does not predict an event or volcanic activity.",
    "enerflyt": "A storage balance has no mapping to the EFC entropy field.",
    "oekonomi": "A leverage label lacks an exposure model for the macroeconomic series.",
    "samfunn": "A homogeneous rate ratio lacks an observation model for the social streams.",
    "victron": "A synthetic charge classifier requires an independently labelled, authorised trace.",
    "rotation": "The SPARC claim uses a screening law, not this parameter-insensitive rotation branch.",
    "lensing": "One circular projected lens lacks the geometry and field model for CMB convergence.",
    "cluster": "A supplied spectrum and mass prescription cannot establish an EFC collapse law.",
    "mu_kz": "The active response changes under mass rescaling. No route to growth.",
    # Condensed from the node's own coupling.global and empathy_note in
    # schema/regime_nodes.jsonld#efc.kleiber_engine — not a new claim.
    "kleiber": "A supplied normalization and exponent for an established allometric law cannot establish an EFC flow regime.",
}

# Coordinates of the registered smoke cases, not a general input API.
_AXES = {
    "efc_background": ["z [1]"], "water": ["T [K]"], "growth": ["z [1]"], "hubble": ["z [1]"],
    "grid_mikro": ["density [same as rho_crit]"], "klima": ["albedo [1]"],
    "orbital": ["signed semimajor axis [m]", "eccentricity [1]"], "tidevann": ["separation [m]"],
    "romvaer": ["Bz [nT]", "speed [km/s]"], "solar_flare": ["B [T]"],
    "transient": ["core mass [kg]"], "jordskjelv": ["stress [Pa]"],
    "enerflyt": ["production [flow unit]", "consumption [flow unit]"],
    "oekonomi": ["leverage [1]"], "samfunn": ["beta [1/day]", "gamma [1/day]"],
    "victron": ["synthetic time [sample steps]"],
    "kleiber": ["body mass [kg]"],
}


def review(inventory):
    """Describe the actual routed sources and reproduce local check values."""
    bridges = inventory["bridges"]
    if {b["module"] for b in bridges.values()} != _DECISIONS.keys():
        raise ValueError("Review the engine inventory")
    rows = {}
    for node, bridge in bridges.items():
        module = bridge["module"]
        route = inventory["routes"][node]
        sources = sorted(s for s, target in checks.CALCULATIONS if target == node)
        if (bridge["transfers_evidence"] is not False or route["calculated_for"] != sources
                or route["status"] != bridge["status"]):
            raise ValueError(f"{node}: review route, evidence flag and default status")
        row = rows[node] = dict(sources=sources, reason=_DECISIONS[module],
                                default=bridge["status"], transfers_evidence=False)
        if module in checks.CONDITIONAL_METHODS:
            if sources or not bridge["status"].startswith("blocked_"):
                raise ValueError(f"{node}: restricted engine cannot serve a default route")
            row.update(decision="restricted_only", methods=bridge["checked_methods"])
            continue
        if bridge["status"] != "implementation_checked" or module not in _AXES:
            raise ValueError(f"{node}: unchecked engine")
        row["decision"] = "declared" if sources else "local_only"
        path, cls, fixture = checks.sync.BROER[node]
        origin, params = checks.convention.kanoniske_parametre(checks.ROOT, path, cls, fixture)
        if origin != bridge["parameters_from"]:
            raise ValueError(f"{node}: changed parameter source")
        x = (np.arange(len(params["v_series"]), dtype=float) if module == "victron"
             else np.array(checks._COORDS[module], dtype=float))
        y = np.asarray(checks.sync.motoren(path, cls).compute(params, x.copy()))
        if (y.shape != (len(x),) or not np.isfinite(y).all()
                or len(_AXES[module]) != (1 if x.ndim == 1 else x.shape[1])):
            raise ValueError(f"{node}: invalid fixture result")
        scope = (checks.CALCULATIONS[sources[0], node] if sources else bridge["scope"])
        row["fixture"] = dict(axes=_AXES[module].copy(), inputs=x.tolist(), values=y.tolist(),
                              observable=scope["observable"], unit=scope["unit"],
                              parameters_from=origin, source=scope["source"],
                              limits=scope["limits"], regime=scope["regime"])
    return rows
