"""Test of the generic regime-node schema and the H2O instance (step 2).

TDD: written BEFORE the schema exists — must fail on reading.

Anchoring (the schema's canonical source):
  regime/proxy/placement/episenter/compression are defined in
  "Regime-Bound Measurement in Complex Systems: Proxy, Placement, and
  Validity" (DOI 10.6084/m9.figshare.31564123, 2026-03-07) and in the
  meta reference docs/papers/meta/Proxy/. Morten's extensions (target,
  measurer, instrument, proxy chain, buffer/holding, phase, ontology,
  observer bandwidth, emergence loop, fractal, local-global coupling)
  are structural containers — the schema claims no physics.
"""
from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path

import pytest

_REPO = Path(__file__).resolve().parents[1]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

# Shared reader of the git tree — see scripts/maintenance/_repo_tre.py.
_MAINT = _REPO / "scripts" / "maintenance"
if str(_MAINT) not in sys.path:
    sys.path.insert(0, str(_MAINT))
from _repo_tre import filer as _tre_filer  # noqa: E402

# The settlement writer, so the schema test can validate the REAL block the
# writer produces — not a hand-written copy of it.
_SCRIPTS = _REPO / "scripts"
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))
import atlas_oppgjoer as O  # noqa: E402

SCHEMA_PATH = _REPO / "schema" / "regime_node.schema.json"
INSTANCE_PATH = _REPO / "schema" / "regime_nodes.jsonld"

# The private home address is never written out verbatim in this file. The
# file is itself tracked, and the regression guard below scans every tracked
# file — written out, the guard would have caught itself and would have
# needed an exception. Built from parts, no file is exempt, not even the
# guard itself.
HJEM = "Hassel" + "vegen"
POSTSTED = "4051 " + "Sola"

try:
    import jsonschema
except ImportError:  # pragma: no cover
    jsonschema = None

requires_jsonschema = pytest.mark.skipif(
    jsonschema is None, reason="jsonschema not installed")


def _schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def _instance() -> dict:
    return json.loads(INSTANCE_PATH.read_text(encoding="utf-8"))


# --------------------------------------------------------------------------
# The schema
# --------------------------------------------------------------------------

@requires_jsonschema
def test_schema_is_valid_and_closed():
    s = _schema()
    jsonschema.Draft202012Validator.check_schema(s)
    assert s.get("additionalProperties") is False


def test_schema_requires_mortens_node_fields():
    s = _schema()
    node_req = set(s["$defs"]["RegimeNode"]["required"])
    assert {"id", "regime", "phase", "measure", "episenter", "buffer",
            "ontology", "observer", "emergence", "fractal",
            "coupling"} <= node_req


def test_schema_uses_canonical_episenter_spelling():
    """Review round 1: the canonical term in the source README and the PR is
    "episenter" — the English "epicenter" must not be a field name."""
    s = _schema()
    props = s["$defs"]["RegimeNode"]["properties"]
    assert "episenter" in props
    assert "epicenter" not in props


def test_context_maps_ids_and_relation_targets_to_iris():
    """Review round 1: the instance must be a linked JSON-LD graph —
    node ids and relation endpoints are IRI references, not loose text."""
    inst = _instance()
    ctx = inst["@context"]
    assert ctx.get("id") == "@id"
    assert ctx.get("subject") == {"@type": "@id"}
    assert ctx.get("object") == {"@type": "@id"}


def test_schema_requires_measurement_chain():
    s = _schema()
    measure = s["$defs"]["RegimeNode"]["properties"]["measure"]
    req = set(measure["required"])
    assert {"target", "measurer", "instrument", "proxy_chain",
            "placement", "compression"} <= req
    pc = measure["properties"]["proxy_chain"]
    assert pc["type"] == "array"


def test_schema_observer_bandwidth_is_explicit():
    """The observer sees a window of the spectrum — bandwidth is a required
    field, and the awareness status is a declared class, not a claim."""
    s = _schema()
    obs = s["$defs"]["RegimeNode"]["properties"]["observer"]
    assert {"bandwidth", "awareness"} <= set(obs["required"])
    awareness_enum = obs["properties"]["awareness"]["enum"]
    assert "instrument_window" in awareness_enum
    assert "hypothesis_open" in awareness_enum
    assert "not_claimed" in awareness_enum


def test_schema_relation_predicates_include_transition_and_emergence():
    s = _schema()
    preds = s["$defs"]["RegimeRelation"]["properties"]["predicate"]["enum"]
    assert "TRANSITIONS_TO" in preds
    assert "EMERGES_FROM" in preds
    assert "COUPLED_TO" in preds


# --------------------------------------------------------------------------
# settlement_result — the runtime arbiter verdict (t_1e7895c2)
# --------------------------------------------------------------------------

# The writer's own block shape (scripts/atlas_oppgjoer.py), verbatim keys.
FULL_VERDICT = {
    "correlation": "efc-fs8.fsigma8.z0.7",
    "node": "efc.growth_engine",
    "outcome": "confirmed",
    "gap_sigma": 0.0,
    "measured_against": "DESI LRG+ELG",
    "z_eff": 0.7,
    "provenance": {"seq": 999, "Nats_Msg_Id": "efc-fs8.v1.DESI_DR2.LRG+ELG.0.7000.test",
                   "reference": "DESI 2025 VI"},
    "criterion": "must fall within ~1sigma of 0.430",
}


def _bank_with_verdict(verdict: dict) -> dict:
    """The real bank with `settlement_result` written onto efc.growth_engine —
    the exact state `atlas_oppgjoer.py --skriv` would leave behind."""
    inst = copy.deepcopy(_instance())
    node = next(n for n in inst["nodes"] if n["id"] == "efc.growth_engine")
    node["settlement_result"] = verdict
    return inst


def _assert_valid(inst: dict) -> None:
    """Validate against the schema. `requires_jsonschema` keeps pytest from
    running this without the package; the assert narrows the optional import
    for the type checker."""
    assert jsonschema is not None
    jsonschema.Draft202012Validator(_schema()).validate(inst)


def _assert_rejected(inst: dict) -> None:
    """The schema must reject this instance."""
    assert jsonschema is not None
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.Draft202012Validator(_schema()).validate(inst)


@requires_jsonschema
def test_settlement_result_empty_container_is_valid():
    """The writer's unfilled container — the reader falls through to the
    static contract, so `{}` must be a valid persisted shape."""
    _assert_valid(_bank_with_verdict({}))


@requires_jsonschema
def test_settlement_result_full_verdict_is_valid():
    _assert_valid(_bank_with_verdict(FULL_VERDICT))


@requires_jsonschema
def test_settlement_result_null_provenance_is_valid():
    """The writer copies provenance members with .get(), so a candidate that
    carried only ONE provenance marker lands the other as null. Both shapes
    below are gate-passing (the gate requires `seq` OR `Nats_Msg_Id`), so the
    null is a real emitted value — not an unreachable all-null combination."""
    seq_only = {**FULL_VERDICT,
                "provenance": {"seq": 99001, "Nats_Msg_Id": None,
                               "reference": "DESI 2025 VI"}}
    _assert_valid(_bank_with_verdict(seq_only))
    id_only = {**FULL_VERDICT,
               "provenance": {"seq": None,
                              "Nats_Msg_Id": "efc-fs8.v1.DESI_DR2.LRG.0.7000.test",
                              "reference": "DESI 2025 VI"}}
    _assert_valid(_bank_with_verdict(id_only))


@requires_jsonschema
def test_settlement_result_string_seq_is_valid():
    """`seq` is provenance carried verbatim from the bus — an integer or its
    string form. The gate accepts both; the schema mirrors it (t_1e7895c2)."""
    _assert_valid(_bank_with_verdict(
        {**FULL_VERDICT,
         "provenance": {"seq": "99001", "Nats_Msg_Id": None,
                        "reference": "DESI 2025 VI"}}))


@requires_jsonschema
def test_settlement_result_rejects_dict_seq():
    """`seq` is an integer or its string form — never a nested structure. The
    gate refuses a dict before writing; the schema must agree (t_1e7895c2)."""
    _assert_rejected(_bank_with_verdict(
        {**FULL_VERDICT,
         "provenance": {"seq": {"nested": 1}, "Nats_Msg_Id": None,
                        "reference": "DESI 2025 VI"}}))


@requires_jsonschema
def test_settlement_result_minimal_verdict_is_valid():
    """The three core fields alone are a valid verdict — the evidence fields
    are optional, so a writer that fills none of them still produces a
    schema-valid bank. This is the guard against a future change making
    `gap_sigma` or `provenance` required."""
    _assert_valid(_bank_with_verdict(
        {"correlation": "efc-fs8.fsigma8.z0.7",
         "node": "efc.growth_engine",
         "outcome": "confirmed"}))


@requires_jsonschema
def test_settlement_block_from_writer_is_schema_valid():
    """The REAL writer output, not a hand-written copy, must validate.

    `settlement_block()` is the function `atlas_oppgjoer.py` actually uses to
    build the persisted `settlement_result`; the hand-written FULL_VERDICT
    above could drift from it silently. This test ties the schema to the
    writer's own block, so CI fails if the two ever disagree."""
    arb = O.read(_REPO / "schema" / "efc_fs8.arbiter.json")
    bro = O.read(_REPO / "schema" / "efc_fs8.bro.json")
    exp = O.expected(bro)
    cand = {"observable": "fsigma8", "survey": "DESI", "release": "DR2",
            "analysis": "full-shape", "fsigma8": 0.43, "fsigma8_sigma": 0.05,
            "z_eff": 0.7, "tracer": "LRG+ELG", "referanse": "DESI 2025 VI",
            "seq": 999, "Nats_Msg_Id": "efc-fs8.v1.DESI_DR2.LRG+ELG.0.7000.test"}
    assert O.gate(cand, arb) == [], "the candidate must pass the gate before the writer emits this block"
    v = O.verdict(cand, exp, arb)
    block = O.settlement_block(v, cand, arb, bro)
    _assert_valid(_bank_with_verdict(block))


@requires_jsonschema
def test_settlement_result_rejects_unknown_outcome():
    _assert_rejected(_bank_with_verdict({**FULL_VERDICT, "outcome": "pending"}))


@requires_jsonschema
def test_settlement_result_rejects_unexpected_property():
    _assert_rejected(_bank_with_verdict({**FULL_VERDICT, "invented_key": "x"}))


@requires_jsonschema
@pytest.mark.parametrize("missing", ["correlation", "node", "outcome"])
def test_settlement_result_rejects_a_verdict_missing_any_core_field(missing: str):
    """Each core field the reader validates is required BY THE SCHEMA.

    A single dict missing two fields at once hides the loss of one — measured
    by mutation M4, which stayed green when `node` left `required` because
    `correlation` was still absent and kept the rejection alive."""
    verdict = {k: FULL_VERDICT[k]
               for k in ("correlation", "node", "outcome") if k != missing}
    _assert_rejected(_bank_with_verdict(verdict))


# --------------------------------------------------------------------------
# decision_rule_id — the mandatory decision-rule bro (S3, t_c19e1060)
# --------------------------------------------------------------------------

# Three states, kept apart: missing (undeclared — flagged by the guard), empty
# (the explicit "no PREREG" declaration), and a 64-hex sha256 (a bro to a
# locked PREREG). The field is declared in the schema with a strict pattern,
# and is mandatory on every atlas node via the guard below — NOT via
# JSON-Schema `required`, because the same RegimeNode definition also validates
# engine `regime_node()` self-descriptions, which are partial nodes outside the
# register-only scope of S3. Missing must never be folded into empty, and a
# prediction.sealing_sha256 must never be silently read as a decision-rule bro.

SHA256_BRO = "fbb53d618f5e8843710739c192f8eb8e4bd2fd6458bf8ad8aedd2390f3e575dd"


def _decision_rule_vakt(inst: dict) -> list[tuple[str, str]]:
    """The decision_rule_id guard. Every node must carry the field, empty
    (explicit no-PREREG) or a 64-hex sha256 bro. Returns (node_id, problem)
    for each node that fails — 'missing' is a distinct problem from
    'malformed', so an undeclared node is never read as 'none'."""
    problems: list[tuple[str, str]] = []
    for n in inst["nodes"]:
        if "decision_rule_id" not in n:
            problems.append((n["id"], "missing"))
        elif not re.fullmatch(r"(|[0-9a-f]{64})", n["decision_rule_id"]):
            problems.append((n["id"], f"malformed: {n['decision_rule_id']!r}"))
    return problems


def _bank_with_decision_rule(node_id: str, value: str | None = None,
                             drop: bool = False) -> dict:
    inst = copy.deepcopy(_instance())
    node = next(n for n in inst["nodes"] if n["id"] == node_id)
    if drop:
        del node["decision_rule_id"]
    else:
        node["decision_rule_id"] = value
    return inst


def test_decision_rule_id_is_declared_in_the_schema():
    """The field is declared in the schema with the empty-or-64hex pattern.
    Mandatory-ness is enforced by the guard, not `required` — the same node
    definition validates partial engine self-descriptions."""
    s = _schema()
    props = s["$defs"]["RegimeNode"]["properties"]
    assert "decision_rule_id" in props
    assert props["decision_rule_id"]["pattern"] == "^(|[0-9a-f]{64})$"


def test_decision_rule_id_vakt_accepts_a_fully_declared_bank():
    """Every atlas node declares the field; the guard is silent."""
    assert _decision_rule_vakt(_instance()) == []


def test_decision_rule_id_vakt_flags_missing_distinct_from_empty():
    """A node WITHOUT the field is 'missing' — a distinct, flagged problem,
    never folded into the explicit empty (no-PREREG) declaration."""
    problems = _decision_rule_vakt(_bank_with_decision_rule("h2o.solid", drop=True))
    assert ("h2o.solid", "missing") in problems


@requires_jsonschema
def test_decision_rule_id_empty_is_explicit_none():
    """The empty string is valid and declares NO pre-registered decision rule."""
    _assert_valid(_bank_with_decision_rule("h2o.solid", ""))


@requires_jsonschema
def test_decision_rule_id_accepts_sha256_bro():
    """A 64-hex sha256 is the bro form to a locked PREREG."""
    _assert_valid(_bank_with_decision_rule("efc.growth_engine", SHA256_BRO))


@requires_jsonschema
@pytest.mark.parametrize("verdi", ["abc", "fbb53d6", "X" * 64, "not a hash"])
def test_decision_rule_id_rejects_malformed(verdi: str):
    """Only empty or a 64-hex sha256 is a valid decision_rule_id."""
    assert list(jsonschema.Draft202012Validator(_schema()).iter_errors(
        _bank_with_decision_rule("h2o.solid", verdi)))


def test_decision_rule_id_prediction_seal_is_not_silently_mapped():
    """A prediction.sealing_sha256 must never be silently read as a
    decision-rule bro: nodes that carry a sealed prediction keep an EMPTY
    decision_rule_id until a documented decision-rule bro is traced."""
    inst = _instance()
    sealed = [n for n in inst["nodes"]
              if n.get("prediction", {}).get("sealing_sha256")]
    assert sealed, "expected at least one sealed-prediction node"
    for n in sealed:
        assert n["decision_rule_id"] == "", (
            f"{n['id']}: prediction.sealing_sha256 must not be auto-mapped "
            "to decision_rule_id")
        assert n["decision_rule_id"] != n["prediction"]["sealing_sha256"]


# --------------------------------------------------------------------------
# The H2O instance
# --------------------------------------------------------------------------

@requires_jsonschema
def test_h2o_instance_validates_against_schema():
    jsonschema.Draft202012Validator(_schema()).validate(_instance())


def test_h2o_instance_has_four_phase_nodes():
    ids = {n["id"] for n in _instance()["nodes"]}
    assert {"h2o.solid", "h2o.liquid", "h2o.gas",
            "h2o.supercritical"} <= ids


def test_h2o_instance_has_triple_point_node():
    ids = {n["id"] for n in _instance()["nodes"]}
    assert "h2o.triple_point" in ids


def test_h2o_transitions_meet_at_triple_point():
    """All three phase transitions must be represented — that is what the
    triple point MEANS in this structure."""
    rels = _instance()["relations"]
    preds = {(r["subject"], r["predicate"], r["object"]) for r in rels}
    assert ("h2o.solid", "TRANSITIONS_TO", "h2o.liquid") in preds
    assert ("h2o.liquid", "TRANSITIONS_TO", "h2o.gas") in preds
    assert ("h2o.solid", "TRANSITIONS_TO", "h2o.gas") in preds


def test_every_node_declares_empathy_coupling():
    """Systemic empathy: every node must declare its local role AND its
    global reach — no node is only local."""
    inst = _instance()
    for n in inst["nodes"]:
        c = n["coupling"]
        assert c["local"], n["id"]
        assert c["global"], n["id"]


def test_every_node_has_ontology_source():
    """Ontological assumptions must have a source — not float loose."""
    inst = _instance()
    for n in inst["nodes"]:
        assert n["ontology"]["source"], n["id"]


def test_phase_nodes_declare_regime_validity():
    """Every phase node must say WHERE it applies (validity domain)."""
    inst = _instance()
    for n in inst["nodes"]:
        if n["id"].startswith("h2o.") and n["id"] != "h2o.triple_point":
            assert n["regime"]["validity"], n["id"]


# --------------------------------------------------------------------------
# Step 3: the rainbow — the genericity test (an emergence, not a phase)
# --------------------------------------------------------------------------

def test_rainbow_nodes_exist():
    """The rainbow as a second instance: light, droplet, dispersion, observer."""
    ids = {n["id"] for n in _instance()["nodes"]}
    assert {"lys.sol", "h2o.droplet", "optikk.dispersjon",
            "regnbue", "regnbue.observator"} <= ids


def test_rainbow_emerges_from_droplets_and_light():
    """The rainbow is an EMERGENCE of droplets + light — not a node beside them."""
    rels = _instance()["relations"]
    preds = {(r["subject"], r["predicate"], r["object"]) for r in rels}
    assert ("regnbue", "EMERGES_FROM", "h2o.droplet") in preds
    assert ("regnbue", "EMERGES_FROM", "lys.sol") in preds


def test_rainbow_is_observed_through_observer():
    """Without an observer in anti-solar geometry it is just scattered light
    — the rainbow is OBSERVED_THROUGH the observer."""
    rels = _instance()["relations"]
    preds = {(r["subject"], r["predicate"], r["object"]) for r in rels}
    assert ("regnbue", "OBSERVED_THROUGH", "regnbue.observator") in preds


def test_observer_bandwidth_states_visible_window():
    """"Everything is on an electromagnetic spectrum in total, the observer
    sees only a few nm" — the eye's window (400-700 nm) must stand in the
    observer's bandwidth."""
    inst = _instance()
    obs = next(n for n in inst["nodes"] if n["id"] == "regnbue.observator")
    bw = obs["observer"]["bandwidth"]
    assert "400" in bw and "700" in bw


def test_rainbow_is_emergent_pattern_not_phase():
    """The rainbow is not a thermodynamic phase — it is an emerged pattern.
    The schema must be able to carry emergences beyond phases."""
    inst = _instance()
    rb = next(n for n in inst["nodes"] if n["id"] == "regnbue")
    assert rb["phase"] == "emergent_pattern"


def test_rainbow_requires_liquid_droplets():
    """The rainbow requires FLUID (spherical) droplets — ice crystals give
    halos, not rainbows. The validity domain must say so."""
    inst = _instance()
    rb = next(n for n in inst["nodes"] if n["id"] == "regnbue")
    assert "requires liquid (spherical) droplets" in rb["regime"]["validity"].lower()


def test_existing_h2o_nodes_untouched():
    """The H2O nodes from step 2 must be untouched in the same atlas."""
    ids = {n["id"] for n in _instance()["nodes"]}
    assert {"h2o.solid", "h2o.liquid", "h2o.gas",
            "h2o.supercritical", "h2o.triple_point"} <= ids


# --------------------------------------------------------------------------
# Step 5: the L0–L3 cosmology — EFC's core into the same structure
# --------------------------------------------------------------------------

def test_l0_l3_nodes_exist():
    """EFC's four regimes must stand as nodes in the atlas."""
    ids = {n["id"] for n in _instance()["nodes"]}
    assert {"efc.l0", "efc.l1", "efc.l2", "efc.l3"} <= ids


def test_l0_l3_transition_chain():
    """The regimes form the chain L0→L1→L2→L3 via TRANSITIONS_TO."""
    rels = _instance()["relations"]
    preds = {(r["subject"], r["predicate"], r["object"]) for r in rels}
    assert ("efc.l0", "TRANSITIONS_TO", "efc.l1") in preds
    assert ("efc.l1", "TRANSITIONS_TO", "efc.l2") in preds
    assert ("efc.l2", "TRANSITIONS_TO", "efc.l3") in preds


def test_l1_l2_is_declared_regime_transition():
    """L1→L2 is EFC's regime transition — the triple-point analogy. It must
    be declared in the transition relation's note (not just an edge)."""
    rels = _instance()["relations"]
    transition = next(
        (r for r in rels
         if (r["subject"], r["predicate"]) == ("efc.l1", "TRANSITIONS_TO")
         and r["object"] == "efc.l2"),
        None)
    assert transition is not None
    assert "regime transition" in transition["note"].lower()


def test_regimes_declare_s_values():
    """Every regime must declare its S value in validity (S→0, S≈0,
    S>0, S→1) — S is the regime coordinate, not decoration."""
    inst = _instance()
    nodes = {n["id"]: n for n in inst["nodes"]}
    assert "S" in nodes["efc.l0"]["regime"]["validity"]
    assert "S" in nodes["efc.l1"]["regime"]["validity"]
    assert "S" in nodes["efc.l2"]["regime"]["validity"]
    assert "S" in nodes["efc.l3"]["regime"]["validity"]


def test_observer_is_inside_l2():
    """The observer is INSIDE the system: we observe FROM L2 and look back
    in time to L1 (CMB) — the observer's placement is part of the structure,
    not a neutral vantage point."""
    inst = _instance()
    obs = next(n for n in inst["nodes"] if n["id"] == "efc.l2")
    # L2-noden skal selv deklarere observatorens posisjon.
    assert "observer" in obs["observer"]["bandwidth"].lower() or \
        "observer" in obs["episenter"].lower()


# --------------------------------------------------------------------------
# Step 6: Victron/battery — the buffer's electrical form
# --------------------------------------------------------------------------

def test_battery_nodes_exist():
    """The battery domain must stand as nodes: cell, charging, buffer,
    inverter — chemical regime, transition, storage, conversion."""
    ids = {n["id"] for n in _instance()["nodes"]}
    assert {"batteri.celle", "batteri.lading",
            "batteri.buffer", "batteri.inverter"} <= ids


def test_cc_cv_transition_declared():
    """The CC -> CV knee is the charging regime's phase transition — the
    triple-point analogy in electrical form. The transition must be declared
    in the relation between cell and charging."""
    rels = _instance()["relations"]
    transition = next(
        (r for r in rels
         if (r["subject"], r["predicate"], r["object"])
         == ("batteri.celle", "TRANSITIONS_TO", "batteri.lading")),
        None)
    assert transition is not None
    note = transition["note"].upper()
    assert "CC" in note and "CV" in note


def test_soc_is_regime_coordinate():
    """SOC is the battery's regime coordinate — flat in the middle, steep at
    the ends. The cell node must declare this in validity."""
    inst = _instance()
    cell = next(n for n in inst["nodes"] if n["id"] == "batteri.celle")
    assert "SOC" in cell["regime"]["validity"]


def test_buffer_is_broad_electric():
    """The buffer is Morten's broad buffer in electrical form: homeostasis,
    storage, damping — not just a storage box."""
    inst = _instance()
    buffer_node = next(n for n in inst["nodes"] if n["id"] == "batteri.buffer")
    role = buffer_node["buffer"]["role"].lower()
    assert "homeost" in role or "lagr" in role or "energi" in role


def test_inverter_is_regime_converter():
    """The inverter is the regime converter: DC <-> AC — the transformation
    node where two regimes meet."""
    inst = _instance()
    inv = next(n for n in inst["nodes"] if n["id"] == "batteri.inverter")
    assert ("DC" in inv["emergence"]["loop"].upper()
            or "DC" in inv["regime"]["validity"].upper())


def test_proxy_chain_v_a_w_to_soc():
    """The Victron instruments measure V/A/W and derive SOC/SOH — the proxy
    chain must be declared in the cell node's measurement."""
    inst = _instance()
    cell = next(n for n in inst["nodes"] if n["id"] == "batteri.celle")
    chain = " ".join(cell["measure"]["proxy_chain"]).upper()
    assert "V" in chain and "SOC" in chain


def test_soc_proxy_is_qualified():
    """SOC is an ESTIMATE, not a direct measurement: the proxy chain must
    separate coulomb counting (estimated) from OCV (only after rest) —
    otherwise we confuse charging voltage with rest voltage."""
    inst = _instance()
    celle = next(n for n in inst["nodes"] if n["id"] == "batteri.celle")
    kjede = " ".join(celle["measure"]["proxy_chain"]).upper()
    assert "COULOMB" in kjede and "AFTER REST" in kjede
    assert "ESTIMAT" in kjede or "ESTIMATOR" in kjede


def test_pack_vs_cell_declared():
    """The measurements are PACK voltage; the cell level is a BMS-internal
    proxy. The distinction must be declared in the cell node's validity."""
    inst = _instance()
    celle = next(n for n in inst["nodes"] if n["id"] == "batteri.celle")
    validity = celle["regime"]["validity"].upper()
    assert "PACK" in validity and "BMS" in validity


def test_inverter_is_bidirectional():
    """The inverter is a TWO-WAY converter: DC->AC (inverter mode) and
    AC->DC (charging mode) — not just the one direction."""
    inst = _instance()
    inv = next(n for n in inst["nodes"] if n["id"] == "batteri.inverter")
    tekst = (inv["regime"]["law_form"] + " " + inv["emergence"]["loop"]).upper()
    assert "DC -> AC" in tekst.replace("DC->AC", "DC -> AC").replace(
        "AC->DC", "AC -> DC") or ("DC->AC" in tekst and "AC->DC" in tekst)
    assert ("CHARGE MODE" in tekst or "CHARGING" in tekst)


def test_no_private_site_info_in_public_instance():
    """The public instance must NOT carry private site info: address, site
    ID or internal file path. Full provenance lives in a private artifact —
    a regression guard against reintroducing it here."""
    raw = INSTANCE_PATH.read_text(encoding="utf-8")
    for forbidden in [HJEM, "380961", "/opt/hermes-opus", "idSite",
                      "maalt 2026-09-16T13:41:57Z", "intern MCP-bro",
                      "feltkoder"]:
        assert forbidden not in raw, f"private info leaks: {forbidden}"


# --------------------------------------------------------------------------
# Step 7: BAO + coupling of cosmological observations to the regime nodes
# --------------------------------------------------------------------------

# The cosmological OBSERVATIONS in docs/validation-ledger/data/atlas.json
# (instrument-borne measurements, not model parameterisations). The value is
# the LIST of regime nodes the observation is coupled to — bridge
# observations (bao, isw, h0_tension) carry two regimes. The atlas's L labels
# are a DIFFERENT axis (layer axis) than the phase chain efc.l0-l3; every
# node declares both.
KOSMOLOGISKE_OBSERVASJONER = {
    "obs.bao": ["efc.l1", "efc.l2"],   # r_d frozen in L1, measured in L2
    "obs.cmb_tt": ["efc.l1"],
    "obs.cmb_lensing": ["efc.l2"],     # lenses L2 structure
    "obs.bbn": ["efc.l1"],             # the phase chain's earliest reading
    "obs.fsigma8": ["efc.l2"],
    "obs.s8": ["efc.l2"],
    "obs.eg": ["efc.l2"],
    "obs.isw": ["efc.l1", "efc.l2"],   # cross-regime
    "obs.ksz": ["efc.l2"],
    "obs.cluster_mass": ["efc.l2"],
    "obs.cluster_hmf": ["efc.l2"],
    "obs.rar": ["efc.l2"],
    "obs.bullet": ["efc.l2"],
    "obs.satellites": ["efc.l2"],
    "obs.jwst_ems": ["efc.l2"],
    "obs.gw_ct": ["efc.l2"],
    "obs.pta_gwb": ["efc.l2"],
    "obs.h0_tension": ["efc.l1", "efc.l2"],  # the tension BETWEEN the regimes
    "obs.w0wa": ["efc.l3"],
    "obs.cc": ["efc.l3"],
}


def test_cosmological_observation_nodes_exist():
    """Every cosmological observation in the atlas must stand as a node."""
    ids = {n["id"] for n in _instance()["nodes"]}
    for obs_id in KOSMOLOGISKE_OBSERVASJONER:
        assert obs_id in ids, f"missing node: {obs_id}"


def test_observations_are_coupled_to_regimes():
    """Every observation must be coupled to its regime(s) with OBSERVED_IN —
    not just lie loose in the atlas."""
    rels = _instance()["relations"]
    coupled = {(r["subject"], r["object"])
               for r in rels if r["predicate"] == "OBSERVED_IN"}
    for obs_id, regimes in KOSMOLOGISKE_OBSERVASJONER.items():
        for regime in regimes:
            assert (obs_id, regime) in coupled, \
                f"missing OBSERVED_IN coupling: {obs_id} -> {regime}"


def test_bao_is_standard_ruler():
    """The BAO node must declare the sound horizon r_d as the standard ruler
    — the only known physical length in cosmology."""
    inst = _instance()
    bao = next(n for n in inst["nodes"] if n["id"] == "obs.bao")
    text = (bao["regime"]["validity"] + " " + bao["episenter"]).upper()
    assert "R_D" in text or "STANDARDLINJAL" in text or \
        "STANDARD RULER" in text or "LYDHORISONT" in text


def test_bao_declares_lag_axis_vs_phase_chain():
    """The BAO node must declare that the atlas's L axis is a DIFFERENT
    division than the regime nodes' phase chain — the axes are not mixed."""
    inst = _instance()
    bao = next(n for n in inst["nodes"] if n["id"] == "obs.bao")
    kilde = bao["ontology"]["source"].lower()
    assert "different axis" in kilde and "phase chain" in kilde


def test_observation_nodes_sourced_from_atlas():
    """Every observation node must point to atlas.json as its source — the
    coupling is machine-anchored, not ad hoc."""
    inst = _instance()
    nodes = {n["id"]: n for n in inst["nodes"]}
    for obs_id in KOSMOLOGISKE_OBSERVASJONER:
        source = nodes[obs_id]["ontology"]["source"].lower()
        assert "atlas.json" in source or "validation-ledger" in source, \
            f"{obs_id}: source does not point to the atlas"


# Forbidden strings for the guard below, built from the same parts as above.
FORBUDTE_ADRESSER = (HJEM, POSTSTED, HJEM + " 5")


def test_ingen_privat_info_i_hele_repoet():
    """Regression guard (extended 2026-09-17): the home address must not exist
    in ANY tracked file — the guard covered only the schema folder, and
    efc-toolkit leaked address + phone in 13 files.

    Reads the git tree, not the disk (`_repo_tre`). An `rglob` over the work
    tree found `.worktrees/` in the main clone — gitignored, but on disk — and
    failed the test on files that are not in the repo.
    """
    for path in _tre_filer(_REPO):
        if path.suffix.lower() in (".csv", ".png", ".pdf", ".jpg", ".pyc"):
            continue  # scientific data / compiled cache
        try:
            raw = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for forbidden in FORBUDTE_ADRESSER:
            if forbidden in raw:
                raise AssertionError(
                    f"private address leaks: {path.relative_to(_REPO).as_posix()}")


def test_ingen_tomme_redaksjons_felt_i_toolkit():
    """Review requirement PR #455 r2: the edit must not leave
    "field": , behind — the field must be removed, not emptied."""
    for path in Path("docs/papers/efc").rglob("*"):
        if not path.is_file() or path.suffix not in (".json", ".jsonld"):
            continue
        raw = path.read_text(encoding="utf-8", errors="ignore")
        if re.search(r'"[^"]+"\s*:\s*,', raw):
            raise AssertionError(f"empty field after edit: {path}")


# --------------------------------------------------------------------------
# ADR-134 step 1: typed chain steps (measure.kjedeledd)
# --------------------------------------------------------------------------

# The step fields carry the schema's own (Norwegian) names. They are read from
# the schema instead of written out, so the language gate does not count a
# field name as prose; the order of `properties` is the schema's.
_LEDD_FELT = list(json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
                  ["$defs"]["RegimeNode"]["properties"]["measure"]
                  ["properties"]["kjedeledd"]["items"]["properties"])
_FRA, _TIL = _LEDD_FELT[0], _LEDD_FELT[1]
_MAALT = "m\u00e5lt"  # the fourth ADR status, written escaped for the same reason

KJEDELEDD = {_FRA: "P", _TIL: ["E_f", "S"], "operator": "differensiering",
             "struktur": ["metrikk"], "status": "antatt",
             "kilde": "efc.grid_mikrofysikk"}


def _bank_with_kjedeledd(ledd: list) -> dict:
    bank = copy.deepcopy(_instance())
    node = next(n for n in bank["nodes"] if "measure" in n)
    node["measure"]["kjedeledd"] = ledd
    return bank


@requires_jsonschema
def test_kjedeledd_typed_step_is_valid():
    jsonschema.Draft202012Validator(_schema()).validate(
        _bank_with_kjedeledd([KJEDELEDD]))


@requires_jsonschema
def test_kjedeledd_with_no_structure_chosen_is_valid():
    """An empty `struktur` is allowed: it says the step is a family."""
    jsonschema.Draft202012Validator(_schema()).validate(
        _bank_with_kjedeledd([{**KJEDELEDD, "struktur": []}]))


@requires_jsonschema
@pytest.mark.parametrize("status", ["antatt", "foreslått"])
def test_kjedeledd_accepts_the_two_statuses_that_need_no_binding(status: str):
    jsonschema.Draft202012Validator(_schema()).validate(
        _bank_with_kjedeledd([{**KJEDELEDD, "status": status}]))


@requires_jsonschema
def test_kjedeledd_rejects_unknown_status():
    assert list(jsonschema.Draft202012Validator(_schema()).iter_errors(
        _bank_with_kjedeledd([{**KJEDELEDD, "status": "bevist"}])))


@requires_jsonschema
def test_kjedeledd_rejects_free_text_step():
    """The point of the field: a step is typed, never a bare string."""
    assert list(jsonschema.Draft202012Validator(_schema()).iter_errors(
        _bank_with_kjedeledd(["P -> (E_f, S)"])))


@requires_jsonschema
def test_kjedeledd_rejects_unexpected_property():
    assert list(jsonschema.Draft202012Validator(_schema()).iter_errors(
        _bank_with_kjedeledd([{**KJEDELEDD, "invented_key": "x"}])))


@requires_jsonschema
@pytest.mark.parametrize("missing", [_FRA, _TIL, "operator", "struktur",
                                     "status", "kilde"])
def test_kjedeledd_rejects_a_step_missing_any_field(missing: str):
    ledd = {k: v for k, v in KJEDELEDD.items() if k != missing}
    assert list(jsonschema.Draft202012Validator(_schema()).iter_errors(
        _bank_with_kjedeledd([ledd])))


@requires_jsonschema
def test_kjedeledd_rejects_step_with_no_target():  # noqa: D103
    assert list(jsonschema.Draft202012Validator(_schema()).iter_errors(
        _bank_with_kjedeledd([{**KJEDELEDD, _TIL: []}])))


@requires_jsonschema
def test_kjedeledd_still_rejects_the_measured_status():
    """The measured status claims a comparison against data behind the step.

    `drevet` left this list on 2026-12-27: Morten chose to open it under a
    gate, so the atlas keeps ownership and `tests/test_kjedeledd_drevet.py`
    carries the binding -- it imports the engine, looks the method up, and cross-checks the
    engine against `efc_bro_synk.BROER`. The measured status has no such gate:
    nothing here reads data or compares a number to one, so it would be the same
    unchecked claim one level further out (ADR-134, deviation in step 1).
    """
    assert list(jsonschema.Draft202012Validator(_schema()).iter_errors(
        _bank_with_kjedeledd([{**KJEDELEDD, "status": _MAALT}])))


@requires_jsonschema
def test_kjedeledd_accepts_drevet_with_a_binding():
    """The positive half, so the enum change is pinned and not just unblocked."""
    assert not list(jsonschema.Draft202012Validator(_schema()).iter_errors(
        _bank_with_kjedeledd([{
            **KJEDELEDD, "status": "drevet",
            "motor": "efc_inference/engine/rotation.py:EFCRotation",
            "metode": "efc_r_velocity"}])))


@requires_jsonschema
@pytest.mark.parametrize("uten", ["motor", "metode"])
def test_kjedeledd_rejects_half_a_binding(uten: str):
    """`motor` and `metode` come as a pair; one alone is an address with no
    callable or a callable with no address. That `drevet` is required alongside
    them, and that a `drevet` step carries them at all, is the gate's half --
    a closed `if` here would have had to repeat every field of the step, and a
    field added tomorrow and forgotten there would stop the condition matching
    in silence."""
    ledd = {**KJEDELEDD, "status": "drevet",
            "motor": "efc_inference/engine/rotation.py:EFCRotation",
            "metode": "efc_r_velocity"}
    del ledd[uten]
    assert list(jsonschema.Draft202012Validator(_schema()).iter_errors(
        _bank_with_kjedeledd([ledd])))


@requires_jsonschema
@pytest.mark.parametrize("felt", [_FRA, "operator", "kilde"])
def test_kjedeledd_rejects_empty_string(felt: str):
    assert list(jsonschema.Draft202012Validator(_schema()).iter_errors(
        _bank_with_kjedeledd([{**KJEDELEDD, felt: ""}])))


@requires_jsonschema
@pytest.mark.parametrize("felt", [_TIL, "struktur"])
def test_kjedeledd_rejects_empty_string_in_lists(felt: str):
    assert list(jsonschema.Draft202012Validator(_schema()).iter_errors(
        _bank_with_kjedeledd([{**KJEDELEDD, felt: [""]}])))


@requires_jsonschema
def test_kjedeledd_relation_is_refused():
    """Deferred: a KJEDELEDD relation would be an untyped edge (no status, no
    struktur), since RegimeRelation is closed to the step fields. Until it is
    typed, the predicate is refused, so a chain step can only be stated in
    measure.kjedeledd, where it is typed."""
    bank = copy.deepcopy(_instance())
    a, b = bank["nodes"][0]["id"], bank["nodes"][1]["id"]
    bank["relations"].append({"subject": a, "predicate": "KJEDELEDD",
                              "object": b})
    assert list(jsonschema.Draft202012Validator(_schema()).iter_errors(bank))


def test_kjedeledd_is_owned_by_the_atlas():
    import efc_bro_konvensjon as K
    assert "/measure/kjedeledd" in K.ATLAS_EIDE
    assert "/measure/kjedeledd" not in K.MOTOR_EIDE


def _expansion_edge():
    edge, = (r for r in _instance()["relations"]
             if r["subject"] == "efc.lag_d" and r["predicate"] == "COMPUTED_BY")
    return edge


@requires_jsonschema
@pytest.mark.parametrize("mutation", [
    "missing_scope", "blank_regime", "support", "wrong_type", "invent_gain",
    "invent_rate", "unlabelled_derivative", "drop_unit",
])
def test_scoped_calculation_rejects_overclaims(mutation):
    edge = _expansion_edge()
    c = edge["calculation"]
    if mutation == "missing_scope":
        del edge["calculation"]
    elif mutation == "blank_regime":
        c["regime"] = "  "
    elif mutation == "support":
        c["transfers_evidence"] = True
    elif mutation == "wrong_type":
        edge["predicate"] = "COUPLED_TO"
    elif mutation == "invent_gain":
        c["unresolved"]["g"] = 6
    elif mutation == "invent_rate":
        c["unresolved"]["T"] = 1
    elif mutation == "unlabelled_derivative":
        del c["sensitivity"]["input"]
    elif mutation == "drop_unit":
        del c["unit"]
    schema = _schema()
    validator = jsonschema.Draft202012Validator(schema)
    check = validator.evolve(schema=schema["properties"]["relations"]["items"])
    assert check.is_valid(_expansion_edge())
    assert not check.is_valid(edge)


def test_calculations_resolve_to_the_registered_bridge():
    import efc_bro_konvensjon as convention
    import efc_bro_synk as sync
    atlas = _instance()
    nodes = {n["id"]: n for n in atlas["nodes"]}
    for r in atlas["relations"]:
        if r["predicate"] != "COMPUTED_BY":
            continue
        subject, engine = r["subject"], r["object"]
        assert engine == convention.MOTOR_DELT[subject][0]
        module, cls, _ = sync.BROER[engine]
        assert r["calculation"]["source"] == f"{module}#{cls}.compute"
        for endpoint in (subject, engine):
            assert nodes[endpoint]["stipulasjoner"]["motor"] == Path(module).stem


def test_expansion_scope_and_local_response_against_engine():
    import numpy as np
    from efc_inference.engine import efc_background as bg

    edge = _expansion_edge()
    assert edge["object"] == "efc.efc_background_engine"
    c = edge["calculation"]
    assert c["observable"] == "H(z) = H0 E(z)" and c["unit"] == "km/s/Mpc"
    assert c["transfers_evidence"] is False
    assert c["unresolved"]["status"] == "unspecified"
    assert c["unresolved"]["parameters"] == ["g", "T"]
    s = c["sensitivity"]
    assert s["source"] == "efc_inference/engine/efc_background.py#gamma_prime_of_rho"
    assert (s["input"], s["output"], s["derivative"]) == (
        "x = rho_m/rho_crit", "Gamma/H0^2", "gamma0/(1+x)^2")
    for g0 in (-0.05, 0.0, 0.05):
        x, h = 0.25, 1e-5
        diff = (bg.gamma_of_rho(g0, x+h) - bg.gamma_of_rho(g0, x-h)) / (2*h)
        assert diff == pytest.approx(bg.gamma_prime_of_rho(g0, x))
        assert diff == pytest.approx(g0 / (1+x)**2)
    # Check a separate observable in a known limit. No observational data.
    params = dict(H0=70., alpha=0., k0=1., omega_crit=1000., gamma0=0., Omega_m=0.3)
    z = np.array([0., 0.5, 1., 2.])
    hz = bg.EFCBackgroundEngine().compute(params, z)
    np.testing.assert_allclose(hz, 70*np.sqrt(0.3*(1+z)**3 + 0.7), rtol=1e-7)


# --------------------------------------------------------------------------
# S1 (t_b65a0409): instrument as a procedure, device, operator_id enum
# --------------------------------------------------------------------------

# The single source of the proposed enum and the free-text classification.
import operator_id_prosedyre as P  # noqa: E402  (scripts/maintenance on path)


def _maal_props() -> dict:
    return _schema()["$defs"]["RegimeNode"]["properties"]["measure"]["properties"]


def _bank_with_measure(node_id: str, instrument, *, device=None,
                       operator_id=None, drop_instrument=False) -> dict:
    inst = copy.deepcopy(_instance())
    node = next(n for n in inst["nodes"] if n["id"] == node_id)
    if drop_instrument:
        del node["measure"]["instrument"]
    else:
        node["measure"]["instrument"] = instrument
    if device is not None:
        node["measure"]["device"] = device
    if operator_id is not None:
        node["measure"]["operator_id"] = operator_id
    return inst


def test_s1_instrument_is_procedure_or_legacy_string():
    """instrument is the measurement procedure (navn/versjon/parameterregime)
    OR the legacy free text — the compatibility form is explicit, not 128
    already-filled procedures. The procedure object is INLINED (not a $ref):
    the same RegimeNode def also validates engine regime_node()
    self-descriptions standalone, and a $ref to #/$defs/... would not resolve
    there."""
    ins = _maal_props()["instrument"]
    assert "oneOf" in ins
    grener = ins["oneOf"]
    assert grener[0]["type"] == "string"
    assert grener[1]["type"] == "object"
    assert set(grener[1]["required"]) == {"navn", "versjon", "parameterregime"}


def test_s1_device_is_a_separate_field():
    dev = _maal_props()["device"]
    assert dev["type"] == "string"
    assert dev["minLength"] == 1


def test_s1_operator_id_is_a_closed_enum():
    op = _maal_props()["operator_id"]
    assert op["type"] == "string"
    assert "enum" in op
    assert len(op["enum"]) == len(set(op["enum"]))


def test_s1_instrument_prosedyre_requires_navn_versjon_parameterregime():
    # The procedure object is INLINED in the oneOf (not a $ref): the same
    # RegimeNode def also validates engine regime_node() self-descriptions
    # standalone, and a $ref to #/$defs/... would not resolve there.
    ip = _maal_props()["instrument"]["oneOf"][1]
    assert ip["type"] == "object"
    assert set(ip["required"]) == {"navn", "versjon", "parameterregime"}
    assert ip["additionalProperties"] is False


@requires_jsonschema
def test_s1_structured_instrument_with_device_and_operator_id_is_valid():
    _assert_valid(_bank_with_measure(
        "h2o.solid",
        {"navn": "ITS-90 calibration", "versjon": None, "parameterregime": None},
        device="triple-point cell", operator_id="triple_point_cell"))


@requires_jsonschema
def test_s1_legacy_free_text_instrument_still_validates():
    """The free text is NOT migrated — the old string must still validate."""
    _assert_valid(_bank_with_measure("h2o.solid", "calibrated thermometer"))


@requires_jsonschema
def test_s1_operator_id_rejects_unknown_value():
    assert list(jsonschema.Draft202012Validator(_schema()).iter_errors(
        _bank_with_measure("h2o.solid", "x", operator_id="invented_procedure")))


@requires_jsonschema
def test_s1_device_rejects_empty_string():
    assert list(jsonschema.Draft202012Validator(_schema()).iter_errors(
        _bank_with_measure("h2o.solid", "x", device="")))


@requires_jsonschema
def test_s1_instrument_prosedyre_rejects_invented_key():
    """The procedure object is closed — an invented field must be rejected."""
    assert list(jsonschema.Draft202012Validator(_schema()).iter_errors(
        _bank_with_measure(
            "h2o.solid",
            {"navn": "x", "versjon": None, "parameterregime": None,
             "invented": "field"})))


def test_s1_schema_enum_matches_the_script_enum():
    """Drift guard: the enum in the schema is the list the script carries."""
    assert P.schema_enum() == P.enum_verdier()


def test_s1_every_bank_instrument_text_is_classified():
    """All 104 distinct free-text names are classified — none is unlabelled."""
    inst = _instance()
    tekster = {n["measure"]["instrument"] for n in inst["nodes"]
               if isinstance(n.get("measure", {}).get("instrument"), str)}
    for tekst in tekster:
        assert tekst in P.INSTRUMENT_TEKST_TIL_ID, f"unclassified: {tekst!r}"
        v = P.INSTRUMENT_TEKST_TIL_ID[tekst]
        assert v is None or v in P.OPERATOR_ID_ENUM, f"{tekst!r} -> {v!r}"


def test_s1_every_node_can_emit_a_structured_instrument():
    """'125/125 nodes can emit a structured instrument': the lift is
    mechanical for every node — the free text enters navn, versjon and
    parameterregime stay empty."""
    inst = _instance()
    k = P.klassifisering(inst["nodes"])
    assert k["can_emit_structured_instrument"] == len(inst["nodes"])


def test_s1_chain_links_with_a_procedure_are_counted_as_zero():
    """'count the chain links where a procedure exists': no migration in S1,
    so the 14 links carry only free-text `operator` — 0 with a procedure. The
    count must grow when the free text is migrated in a separate PR."""
    inst = _instance()
    k = P.klassifisering(inst["nodes"])
    assert k["chain_links_total"] == 14
    assert k["chain_links_with_procedure"] == 0


def test_s1_chain_link_operator_remains_free_text():
    """`operator` in the chain link is still free text (not replaced in S1);
    the `operator_id` enum is a separate, closed list."""
    s = _schema()
    ledd = s["$defs"]["RegimeNode"]["properties"]["measure"]["properties"] \
        ["kjedeledd"]["items"]["properties"]
    assert "operator" in ledd
    assert ledd["operator"]["type"] == "string"


def test_s1_device_and_operator_id_are_atlas_owned():
    import efc_bro_konvensjon as K
    assert K.eier("/measure/device") == "atlas"
    assert K.eier("/measure/operator_id") == "atlas"
