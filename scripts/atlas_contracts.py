"""Small, dependency-free contract shared by readers and the public generator.

A relation is a declaration. A numerical check is run separately, at the
revision being built. Never import or run a module named by an input row.
"""
from __future__ import annotations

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
        "efc.lag_c0": "UNCERTAIN: the climate model has no verified clarity-layer coupling.",
        "efc.cluster_engine": "Unavailable: cluster compute() is not implemented.",
        "efc.lensing_engine": "Unavailable: lensing compute() is not implemented.",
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
