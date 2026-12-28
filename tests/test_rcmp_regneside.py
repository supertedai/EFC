"""S7 (MCP-00): RCMP for the computation side — motors and runs.

The RCMP block (schema/regime_node.schema.json) lives today only on obs.*
nodes (20 of 128) and carries no proxy chain. S7 extends it so a motor node
can declare instrument + observable + proxy chain per run (`kjoringer`), while
the observation-side form (instrument/observabel/teori/overlap/deklarasjon)
stays exactly as it is — the 20 obs.* nodes validate without being touched.

TDD: written BEFORE the schema extension — must fail on reading.
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

import pytest

_REPO = Path(__file__).resolve().parents[1]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

SCHEMA_PATH = _REPO / "schema" / "regime_node.schema.json"
INSTANCE_PATH = _REPO / "schema" / "regime_nodes.jsonld"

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


def _bank_with_rcmp(rcmp: dict, node_id: str = "efc.growth_engine") -> dict:
    bank = copy.deepcopy(_instance())
    node = next(n for n in bank["nodes"] if n["id"] == node_id)
    node["rcmp"] = rcmp
    return bank


def _errors(inst: dict):
    assert jsonschema is not None
    return list(jsonschema.Draft202012Validator(_schema()).iter_errors(inst))


# --------------------------------------------------------------------------
# The schema shape
# --------------------------------------------------------------------------

def test_rcmp_block_gains_proxy_chain_and_runs():
    rcmp = _schema()["$defs"]["RegimeNode"]["properties"]["rcmp"]
    props = rcmp["properties"]
    assert "proxykjede" in props
    assert "kjoringer" in props
    # The block stays closed: a new field that is not declared is an error.
    assert rcmp["additionalProperties"] is False


def test_rcmp_block_still_requires_the_observation_form():
    """The obs.* form is unchanged: instrument/observabel/teori/overlap stay
    required, so the 20 existing obs nodes keep validating untouched."""
    rcmp = _schema()["$defs"]["RegimeNode"]["properties"]["rcmp"]
    req = set(rcmp["required"])
    assert {"instrument", "observabel", "teori", "overlap"} <= req


def test_kjoringer_item_is_typed_and_closed():
    """A run is an object, not free text — and it is closed like the rest of
    the block, so an invented key is rejected rather than ignored."""
    item = (_schema()["$defs"]["RegimeNode"]["properties"]["rcmp"]
            ["properties"]["kjoringer"]["items"])
    assert item["type"] == "object"
    assert item["additionalProperties"] is False
    req = set(item["required"])
    assert {"instrument", "observabel", "proxykjede"} <= req


# --------------------------------------------------------------------------
# The per-run (kjoringer) form — valid and invalid shapes
# --------------------------------------------------------------------------

RUN = {
    "instrument": "RSD/ELG/QSO surveys",
    "observabel": "fsigma8(z) — growth rate times amplitude",
    "proxykjede": [
        "RSD measurements -> fsigma8 (observation)",
        "fsigma8 -> EFC parameters (inference)",
    ],
}


@requires_jsonschema
def test_motor_rcmp_with_runs_is_valid():
    inst = _bank_with_rcmp({
        "instrument": "the observation side is RSD/ELG/QSO",
        "observabel": "fsigma8(z) — growth rate times amplitude",
        "teori": "EFCGrowth growth ODE with EFC-H",
        "overlap": True,
        "kjoringer": [RUN],
    })
    assert not _errors(inst), _errors(inst)


@requires_jsonschema
def test_motor_rcmp_with_proxy_chain_alone_is_valid():
    """A single-run motor may carry the proxy chain at the top level instead
    of the kjoringer list — both are valid computation-side forms."""
    inst = _bank_with_rcmp({
        "instrument": "the observation side is RSD/ELG/QSO",
        "observabel": "fsigma8(z) — growth rate times amplitude",
        "teori": "EFCGrowth growth ODE with EFC-H",
        "overlap": True,
        "proxykjede": ["RSD measurements -> fsigma8 (observation)"],
    })
    assert not _errors(inst), _errors(inst)


@requires_jsonschema
def test_run_rejects_missing_proxy_chain():
    run = {k: v for k, v in RUN.items() if k != "proxykjede"}
    inst = _bank_with_rcmp({"instrument": "x", "observabel": "y",
                            "teori": "z", "overlap": True,
                            "kjoringer": [run]})
    assert _errors(inst)


@requires_jsonschema
def test_run_rejects_empty_proxy_chain():
    inst = _bank_with_rcmp({"instrument": "x", "observabel": "y",
                            "teori": "z", "overlap": True,
                            "kjoringer": [{**RUN, "proxykjede": []}]})
    assert _errors(inst)


@requires_jsonschema
def test_run_rejects_unknown_field():
    inst = _bank_with_rcmp({"instrument": "x", "observabel": "y",
                            "teori": "z", "overlap": True,
                            "kjoringer": [{**RUN, "invented": 1}]})
    assert _errors(inst)


@requires_jsonschema
def test_run_rejects_non_string_instrument():
    inst = _bank_with_rcmp({"instrument": "x", "observabel": "y",
                            "teori": "z", "overlap": True,
                            "kjoringer": [{**RUN, "instrument": 42}]})
    assert _errors(inst)


@requires_jsonschema
def test_proxykjede_rejects_empty_list():
    inst = _bank_with_rcmp({"instrument": "x", "observabel": "y",
                            "teori": "z", "overlap": True,
                            "proxykjede": []})
    assert _errors(inst)


@requires_jsonschema
def test_observation_rcmp_form_unchanged():
    """The existing obs.* form (no proxy chain, no runs) still validates."""
    bao = _bank_with_rcmp({
        "instrument": "galaxy surveys (DESI, eBOSS, BOSS)",
        "observabel": "the BAO scale (r_d ~ 147 Mpc comoving)",
        "teori": "BAO — the standard ruler",
        "overlap": True,
        "deklarasjon": ("RCMP: instrument, observable and theory have "
                        "overlapping domains of validity."),
    }, node_id="obs.bao")
    assert not _errors(bao), _errors(bao)


@requires_jsonschema
def test_full_instance_still_validates():
    """The whole bank — observation rcmp blocks AND the demonstration motors —
    validates against the extended schema."""
    jsonschema.Draft202012Validator(_schema()).validate(_instance())


# --------------------------------------------------------------------------
# Coverage — the measurement that drives S7 (before vs after)
# --------------------------------------------------------------------------

def _rcmp_holders() -> list[str]:
    return [n["id"] for n in _instance()["nodes"] if "rcmp" in n]


def test_rcmp_reaches_the_computation_side():
    """S7's measured target.

    Before the change rcmp sat on 20 nodes, every one of them obs.* — never a
    motor. After it, a motor carries rcmp too: the block is no longer
    observation-only, and no holder is a surprise (obs.* or an engine).
    """
    holders = _rcmp_holders()
    assert holders, "rcmp block vanished from the bank"
    assert all(i.startswith("obs.") or "_engine" in i for i in holders), holders
    assert any("_engine" in i for i in holders), (
        "no motor carries rcmp — S7's extension is not demonstrated in the bank")
