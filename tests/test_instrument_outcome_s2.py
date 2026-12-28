"""Tests for S2 (t_ce5319e4): the closed-vocabulary outcome class
``invalid_instrument`` — invalid or insufficient measurement instrument.

The owner's four-outcome requirement (I1, t_4d3c3e13; S4 addendum): an
instrument outcome must never be confused with evidence for or against a
claim. These tests pin three things, and they are not the same:

  1. The class is IN the closed outcome enum (schema), and only there — the
     enum is confirmed / contradicted / invalid_instrument, nothing else.

  2. The reader recognizes ``invalid_instrument`` as a valid landed outcome
     that carries NO settlement marker (never "settled", never "pending"),
     while ``confirmed`` / ``contradicted`` still read "settled".

  3. The frozen phase-1.2 verdict files are untouched: the DOMMER rule and
     the file hashes are byte-identical to the anchors this contract is
     measured against. The additive contract exists and declares itself
     additive, versioned, and non-modifying.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

import atlas_lesing  # noqa: E402

SCHEMA_PATH = REPO / "schema" / "regime_node.schema.json"
INSTANCE_PATH = REPO / "schema" / "regime_nodes.jsonld"
CONTRACT_PATH = REPO / "reports" / "mcp01-tdl" / "fase12" / "instrument-outcome-contract-v1.md"
FROZEN_DOMMER = REPO / "reports" / "mcp01-tdl" / "fase12" / "styrke_mc.py"
FROZEN_PREREG = REPO / "reports" / "mcp01-tdl" / "fase12" / "PREREG_fase12.md"

# The frozen phase-1.2 anchors, from reports/mcp01-tdl/fase12/PREREG_fase12.sha256
# and measured on this tree. A change to either file is an owner decision; the
# test then fails until the anchor is updated WITH that decision, never silently.
FROZEN_ANCHORS = {
    FROZEN_DOMMER: "431312947a1a345d466c7b6ee08a010e055307126cd85470d871808b75b65f59",
    FROZEN_PREREG: "db21ee71f8342b39bcfaf78faf9ee53cd73e4bcde55e491a43b17d888f128578",
}

# The frozen verdict rule, verbatim from styrke_mc.py line 39.
FROZEN_DOMMER_LINE = 'DOMMER = ("KONSTANT", "NULL-FORENLIG", "UAVKLART", "MODELLBRUDD")'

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


def _outcome_enum() -> list[str]:
    return _schema()["$defs"]["RegimeNode"]["properties"][
        "settlement_result"]["oneOf"][1]["properties"]["outcome"]["enum"]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# --------------------------------------------------------------------------
# 1. the class is in the closed enum, and only there
# --------------------------------------------------------------------------

def test_outcome_enum_is_exactly_the_three_classes():
    """The closed outcome vocabulary is confirmed / contradicted /
    invalid_instrument — the instrument class added without opening the enum."""
    assert _outcome_enum() == ["confirmed", "contradicted", "invalid_instrument"]


@requires_jsonschema
def test_invalid_instrument_verdict_is_schema_valid():
    """A landed verdict with outcome=invalid_instrument validates — the class
    is representable, not a string the schema happens to tolerate."""
    inst = _instance()
    node = next(n for n in inst["nodes"] if n["id"] == "efc.growth_engine")
    node["settlement_result"] = {
        "correlation": "efc-fs8.fsigma8.z0.7",
        "node": "efc.growth_engine",
        "outcome": "invalid_instrument",
    }
    jsonschema.Draft202012Validator(_schema()).validate(inst)


@requires_jsonschema
def test_instrument_outcome_is_still_rejected_where_unknown():
    """The enum is not open: an unknown token (e.g. 'inconclusive') is still
    rejected — adding one class did not open the door."""
    inst = _instance()
    node = next(n for n in inst["nodes"] if n["id"] == "efc.growth_engine")
    node["settlement_result"] = {
        "correlation": "efc-fs8.fsigma8.z0.7",
        "node": "efc.growth_engine",
        "outcome": "inconclusive",
    }
    assert list(jsonschema.Draft202012Validator(_schema()).iter_errors(inst))


# --------------------------------------------------------------------------
# 2. the reader: invalid_instrument is a valid outcome, never a settlement
# --------------------------------------------------------------------------

def _verdict_node(outcome: str) -> dict:
    return {
        "id": "efc.test",
        "settlement": {"correlation": "corr-1"},
        "settlement_result": {"node": "efc.test", "correlation": "corr-1",
                              "outcome": outcome},
    }


def test_reader_maps_invalid_instrument_to_no_marker():
    """An invalid instrument is not evidence: it must NOT read 'settled' (and
    must not read 'pending') — no settlement marker."""
    assert atlas_lesing._oppgjoer_status(
        _verdict_node("invalid_instrument")) is None


def test_reader_still_settles_evidence_outcomes():
    """confirmed / contradicted still read 'settled' — the instrument class
    did not disturb the two evidence outcomes."""
    assert atlas_lesing._oppgjoer_status(_verdict_node("confirmed")) == "settled"
    assert atlas_lesing._oppgjoer_status(_verdict_node("contradicted")) == "settled"


def test_reader_recognizes_invalid_instrument_case_insensitively():
    """The outcome token is a semantic label, folded like the evidence tokens."""
    assert atlas_lesing._oppgjoer_status(
        _verdict_node("INVALID_INSTRUMENT")) is None


# --------------------------------------------------------------------------
# 3. frozen files untouched + the additive contract exists
# --------------------------------------------------------------------------

def test_frozen_dommier_rule_is_unchanged():
    """The frozen phase-1.2 verdict rule stands verbatim: the additive contract
    does not rename or extend the original DOMMER tuple."""
    raw = FROZEN_DOMMER.read_text(encoding="utf-8")
    assert FROZEN_DOMMER_LINE in raw


def test_frozen_files_are_byte_identical_to_their_anchors():
    """No frozen file was touched by this change. The anchors are the values
    recorded in PREREG_fase12.sha256; a mismatch means a frozen file was edited,
    which is an owner decision, never a silent reclassification."""
    for path, anchor in FROZEN_ANCHORS.items():
        assert _sha256(path) == anchor, (
            f"{path.name}: sha256 changed from its frozen anchor — a frozen "
            "file was edited")


def test_contract_exists_and_declares_itself_additive_and_nonmodifying():
    """The additive versioned contract is present and states explicitly that it
    does not change the original rule."""
    text = CONTRACT_PATH.read_text(encoding="utf-8")
    assert "additive" in text.lower() or "Additive" in text
    assert "does NOT modify any frozen file" in text
    assert "I takes precedence over U" in text
    assert "invalid_instrument" in text


def test_contract_named_the_same_machine_identifier_as_the_schema():
    """The machine identifier in the contract and the enum must agree — one
    class, one identifier, not two spellings that drift."""
    text = CONTRACT_PATH.read_text(encoding="utf-8")
    assert '"invalid_instrument"' in text
    assert "invalid_instrument" in _outcome_enum()
