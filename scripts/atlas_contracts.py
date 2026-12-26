"""Small, dependency-free contract shared by readers and the public generator.

A relation is a declaration. A numerical check is run separately, at the
revision being built. Never import or run a module named by an input row.
"""
from __future__ import annotations

import hashlib
import json

PREDICATES = frozenset({
    "TRANSITIONS_TO", "COUPLED_TO", "INSTANCE_OF", "EMERGES_FROM",
    "OBSERVED_THROUGH", "OBSERVED_IN", "ADDRESSES", "CARRIES",
    "ANALOGOUS_TO", "COMPUTED_BY",
})

# Reviewed scope, independent of the input file. Pin the full description
# while the bank expresses validity and limitations in prose. In particular
# a nonempty string or a valid Python path alone cannot define an observable.
# Adding a contract also requires a numerical probe in efc_atlas_check_engines.
CALCULATIONS = {
    ("efc.lag_d", "efc.efc_background_engine"): {
        "observable": "H(z) = H0 E(z)",
        "unit": "km/s/Mpc",
        "regime": ("Flat FRW dust, constant potential, radiation neglected. "
                   "Use low redshift, 0 <= rho_m/rho_crit < 1, F > 0 and E > 0."),
        "source": "efc_inference/engine/efc_background.py#EFCBackgroundEngine.compute",
        "check": ("With flat closure and alpha, gamma0 and both initial field velocities zero, "
                  "E(z)^2 must equal Omega_m (1+z)^3 + 1 - Omega_m."),
        "limits": ("The solver returns the expansion history. It has no independent entropy "
                   "state S or current J_mu. This check only tests the implementation."),
        "transfers_evidence": False,
        "sensitivity": {
            "input": "x = rho_m/rho_crit",
            "output": "Gamma/H0^2",
            "derivative": "gamma0/(1+x)^2",
            "unit": "dimensionless",
            "assumptions": ("At fixed gamma0. The sign is that of gamma0. "
                            "This local derivative does not give the gain of the full loop."),
            "source": "efc_inference/engine/efc_background.py#gamma_prime_of_rho",
        },
        "unresolved": {
            "hypothesis": "H2 energy-flow and entropy feedback",
            "status": "unspecified",
            "parameters": ["g", "T"],
            "reason": ("The equations do not specify a separate entropy response. "
                       "The gain, time ratio, uncertainty and discriminating test remain open."),
        },
    },
}


def engine_caution(node_id: str) -> str:
    """Limit what can be inferred from a file association."""
    return {
        "efc.jordskjelv_engine": "A seismic moment requires independent slip in metres. Stress drop over rigidity is strain.",
        "efc.mu_kz_engine": ("Blocked for physical interpretation across units. The nominally "
                              "dimensionless response changes under a unit rescaling."),
        "efc.lag_c0": "UNCERTAIN: the climate model has no verified clarity-layer coupling.",
        "efc.cluster_engine": "Cluster compute() is not implemented for EFC.",
        "efc.lensing_engine": "Lensing compute() is not implemented for EFC.",
        "efc.rotation_engine": ("Restricted: the efc_core branch ignores the four tested "
                                "parameters. Do not use it for parameter fitting."),
    }.get(node_id, "")


def validate_relations(nodes: list, relations: list) -> None:
    """Check one snapshot, including extracts that lack the full schema.

    Older snapshots can have no computation edges. The current release must
    additionally account for every contract in the numerical checker.
    """
    if not isinstance(nodes, list) or not isinstance(relations, list):
        raise ValueError("nodes and relations must be arrays")
    ids = {}
    for i, n in enumerate(nodes):
        nid = n.get("id") if isinstance(n, dict) else None
        if not isinstance(nid, str) or not nid.strip() or nid in ids:
            raise ValueError(f"missing, invalid or duplicate node id at index {i}")
        ids[nid] = n

    seen = set()
    for i, r in enumerate(relations):
        where = f"invalid relation at index {i}"
        if not isinstance(r, dict) or not all(
                isinstance(r.get(k), str) and r[k].strip()
                for k in ("subject", "predicate", "object")):
            raise ValueError(where)
        a, p, b = r["subject"], r["predicate"], r["object"]
        if a not in ids or b not in ids or p not in PREDICATES:
            raise ValueError(f"{where} (unknown endpoint or predicate)")
        if a == b or (a, p, b) in seen or (b, p, a) in seen:
            raise ValueError(f"{where} (duplicate, reverse or self-link {a} {p} {b})")
        seen.add((a, p, b))
        if p != "COMPUTED_BY":
            if r.keys() - {"subject", "predicate", "object", "note"} or not isinstance(
                    r.get("note", ""), str):
                raise ValueError(f"{where} (unexpected fields on {p})")
            continue

        expected = CALCULATIONS.get((a, b))
        if expected is None or r.keys() != {"subject", "predicate", "object", "calculation"}:
            raise ValueError(f"{where} (no matching calculation for {a} and {b})")
        c = r["calculation"]
        if not isinstance(c, dict) or c.get("transfers_evidence") is not False:
            raise ValueError(f"{where} (a calculation cannot transfer evidence)")
        if c != expected:
            drift = sorted(k for k in c.keys() | expected.keys()
                           if k not in c or k not in expected or c[k] != expected[k])
            raise ValueError(f"{where} (unreviewed scope for {a}: {', '.join(drift)})")
        module = expected["source"].split(".py#")[0].rsplit("/", 1)[-1]
        for endpoint in (a, b):
            st = ids[endpoint].get("stipulasjoner")
            if not isinstance(st, dict) or st.get("motor") != module:
                raise ValueError(f"{where} (module mismatch for {endpoint})")


# The public compute() output can be narrower than the engine's atlas target.
# Check units independently of display text. These scopes are local to engine
# nodes and cannot define new paths from a theory to an engine.
ENGINE_OUTPUTS = {
    "enerflyt": ("Storage drift P - C - L", "energy per unit time"),
    "grid_mikro": ("Gamma(rho) in scenario B+", "same as Gamma0"),
    "growth": ("f(z) sigma8(z)", "dimensionless"),
    "hubble": ("H(z)", "km/s/Mpc"),
    "cluster": ("Conditional halo abundance per logarithmic mass interval", "h^3/Mpc^3"),
    "lensing": ("Circular PIEMD convergence at projected radius", "dimensionless"),
    "rotation": ("Conditional EFC-R circular velocity", "km/s"),
    "jordskjelv": ("Released seismic moment", "N m"),
    "kleiber": ("Basal metabolic rate B(M)", "W"),
    "klima": ("Warm radiative equilibrium temperature", "K"),
    "mu_kz": ("mu(k,z) from (a,k)", "fixed code units"),
    "oekonomi": ("Leverage regime code", "dimensionless (0/1/2)"),
    "orbital": ("Specific orbital energy", "J/kg"),
    "romvaer": ("Expected Kp from solar wind", "dimensionless Kp index"),
    "samfunn": ("Rate ratio R0", "dimensionless"),
    "solar_flare": ("Released magnetic energy at the supplied field strength", "J"),
    "tidevann": ("Tidal acceleration", "m/s^2"),
    "transient": ("Released binding energy at the supplied core mass", "J"),
    "victron": ("CC to CV transition labels", "dimensionless (0/1)"),
    "water": ("Saturation vapour pressure", "Pa"),
}

SCOPE_FILE = "scripts/atlas_engine_scopes.json"
UNIT_BLOCKS = frozenset({"mu_kz"})

# The primary engine interface stays blocked where the theory is incomplete.
# A restricted operator can only be called by its explicitly reviewed name.
CONDITIONAL_METHODS = {
    "lensing": ("piemd_kappa",),
    "cluster": ("dn_dln_mass", "dn_dmass"),
    "rotation": ("efc_r_velocity",),
    "mu_kz": ("delta_phi", "mu_zero_source"),
}


def scope_method(module):
    if module == "mu_kz":
        return "compute"  # also exercise the original fixed-unit diagnostic
    return CONDITIONAL_METHODS.get(module, ("compute",))[0]


# Protect the full reviewed interpretation, including prose limitations, against
# one-sided changes in the JSON catalogue. Change these only in a scope review.
REVIEWED_SCOPES = {
    "cluster": "92759ab536cc0b68ec79c54b49ed3f1819b0e5c846673e8af043260f54d1c56b",
    "enerflyt": "7af4e857ce6ae235c618a78170df18ab6620d4b79f69cef9588fed7771caf34b",
    "grid_mikro": "7a5b045b1ac8dcb130243385cb0ef2a64a3a5ffb7c0e355dd6343cb0912c1a6e",
    "growth": "b73ba04577f4c7c8163e7dc956a9435ffce2d2c6cd25bee451b5af27dfb5915c",
    "hubble": "214114ed1c012f16cdb89678a60acebe09df42e2dea8fc65eb5a5e15058cc2d8",
    "jordskjelv": "c647cbcc51dadf0da5f5c5114f1fabf22e6ecd834ff20c54e44ea5bf5e060667",
    "kleiber": "08176edb91d4578f23c80e93416cce97768916b1c11cade2b35e25d3b7390cba",
    "klima": "b47a7f9050fef959a837b20a1ff1610e123f213fa973027ef282170fce1589d1",
    "lensing": "955b5247710332594b9c23e31f8c53884e61d344fe41585f6113ba23d95470b2",
    "mu_kz": "25786ed4ee6350b0f3418363872fdc3843c5fac159502b4bc9175c074d29717f",
    "oekonomi": "c6da0ee3bb7e84f13dc2bd5e3c56693b178803ffebdc92c2c0dda8eacc7f424d",
    "orbital": "c6f0339501d8344468587b45cd8603067fd88de249e483d43209a1d59397cba3",
    "romvaer": "6682979283e7a5dacaf4eb6e53bec783e6b5266cf44d44f2494b606f97144fd0",
    "rotation": "417e9b16360d890cba10f57751ffef0bb70cbfcd6ab85498f299ac1d2719ca24",
    "samfunn": "115532ee57f4799bf3ed484e7b3ee3a692c27090b55141de60a421abf2e858d0",
    "solar_flare": "36637021f280f1590415fc24896f3fee77736ddd2a2fd29525031b958e31a571",
    "tidevann": "bcadeef82e62900a70b4177f892032035a57958ad46fd3f35639a1765b490bf0",
    "transient": "fea15b520ef5564158e5c984901a04ca4905593eda2628698540c350dbea1bc9",
    "victron": "8ee2167048bc4fbbd62177709ee2b20ed7d271ab8c239f83b9d09555856b73d9",
    "water": "d318cfe99904f2b1167490f01ef21d0787d9e38c1d2a0dfeb121fc6346155bda"
}


def scope_digest(spec):
    data = json.dumps(spec, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(data).hexdigest()


def engine_view(node, spec):
    """Validate display data without importing engines or assigning a run status."""
    module = (node.get("stipulasjoner") or {}).get("motor")
    text = {"module", "source", "observable", "unit", "regime", "limits",
            "atlas_target", "check"}
    if (not isinstance(spec, dict) or set(spec) != text | {"cases", "transfers_evidence"}
            or not all(isinstance(spec[k], str) and spec[k].strip() for k in text)
            or spec["transfers_evidence"] is not False
            or module != spec["module"]
            or ENGINE_OUTPUTS.get(module) != (spec["observable"], spec["unit"])
            or spec["atlas_target"] != (node.get("measure") or {}).get("target")
            or not spec["source"].startswith(f"efc_inference/engine/{module}.py#")
            or not spec["source"].endswith("." + scope_method(module))):
        raise ValueError(f"{node.get('id')}: invalid engine scope, target or unit")
    cases = spec["cases"]
    if (not isinstance(cases, list) or len(cases) < 3
            or any(not isinstance(k, str) or not k.strip() for k in cases)
            or len(cases) != len(set(cases))):
        raise ValueError(f"{node.get('id')}: missing or repeated probe cases")
    if scope_digest(spec) != REVIEWED_SCOPES[module]:
        raise ValueError(f"{node.get('id')}: changed scope requires review")
    return {**{k: spec[k] for k in ("observable", "unit", "regime", "check", "limits", "source")},
            "blocked": module in UNIT_BLOCKS}
