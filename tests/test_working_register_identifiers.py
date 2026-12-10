"""Tests for the working-register identifier register and its control.

The house rule this file follows (same as tests/test_namespace.py in the MCP-04
working directory): a test that only passes has not shown that it works. Every
negative test below mutates the committed register into a state we have actually
been in - a glyph used for two axes, an ordinal without a frozen list, a stale
count - and requires the control to fail on it.

Run: python3 -m pytest tests/test_working_register_identifiers.py
 or: python3 tests/test_working_register_identifiers.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROT / "scripts" / "maintenance"))

import validate_working_register as vwr  # noqa: E402

REGISTER = ROT / vwr.REGISTER


def load() -> dict:
    return json.loads(REGISTER.read_text(encoding="utf-8"))


def check(reg: dict):
    return vwr.check(reg)


# ------------------------------------------------------------------ positives
def test_register_validates_clean():
    errs, counts, _ = check(load())
    assert errs == [], f"register does not validate: {errs[:5]}"
    assert counts["rows"] > 0 and counts["families"] == 9


def test_all_nine_families_are_covered():
    reg = load()
    families = {f["id"] for f in reg["families"]}
    assert families == {"C1_C3", "T_SLOT", "R", "S", "P2", "A", "L", "C", "GAMMA"}


def test_every_row_is_namespaced():
    reg = load()
    for row in reg["rows"]:
        parts = row["id"].split(".")
        assert len(parts) in (3, 4), row["id"]
        assert parts[0] in reg["scopes"], row["id"]
        assert parts[1] in reg["areas"][parts[0]], row["id"]
        # a bare glyph is never an identity
        assert not (len(row["id"]) == 1), row["id"]


# ---------------------------------------------------------------- the falsifier
def test_falsifier_outcome_is_recorded_not_hidden():
    """The S pair is not 'distinct': the corpus asserts sameness and proves difference.

    MCP04-01 section 2 locks S in [0,1] as 'strukturmodenhet'; the paper that
    defines R(k,S) defines structural maturity as an unbounded log-ratio that
    takes values above 1. By codomain they cannot be the same object. If the
    register ever calls this pair 'distinct', it has quietly dropped the
    contradiction instead of recording it.
    """
    _, _, resolved = check(load())
    key = ("EFC.PHEN.S_ENTROPY_FIELD", "EFC.RESP.S_STRUCTURAL_MATURITY")
    assert key in resolved, "the S pair disappeared from the register"
    entry = resolved[key]
    assert entry["status"] == "contradicted", entry
    assert entry["gate"], "a contradiction must name who adjudicates it"


def test_gamma_is_not_declared_resolved():
    """The four Gamma objects are unidentified, and the register must say so."""
    _, _, resolved = check(load())
    gamma = {k: v for k, v in resolved.items() if k[0].startswith("EFC.GRID.GAMMA")
             or k[1].startswith("EFC.GRID.GAMMA") or k[0].startswith("MCP03.PERT.GAMMA")
             or k[1].startswith("MCP03.PERT.GAMMA")}
    assert gamma, "no Gamma pairs registered"
    assert all(v["status"] == "undetermined" for v in gamma.values()), gamma


def test_t8_separations_are_not_upgraded_to_identities():
    """T8 gave R_grid/R_resp/R_stiff different names; it did not show they differ."""
    _, _, resolved = check(load())
    for a, b in [("EFC.PHEN.R_GRID", "EFC.RESP.R_REGIME_RESPONSE"),
                 ("EFC.PHEN.R_GRID", "EFC.PERT.R_STIFFNESS"),
                 ("EFC.RESP.R_REGIME_RESPONSE", "EFC.PERT.R_STIFFNESS")]:
        key = tuple(sorted((a, b)))
        assert resolved[key]["status"] == "label_only", (key, resolved[key])


def test_the_same_object_case_is_one_row_with_two_locations():
    """R_8 and R=8 are the same scale; the register must not split them."""
    reg = load()
    rows = [r for r in reg["rows"] if r["id"] == "EFC.COSMO.R8_SMOOTHING"]
    assert len(rows) == 1
    assert len(rows[0]["locations"]) >= 2 or len(rows[0]["sources"]) >= 2


# ------------------------------------------------------------------- negatives
def _legacy_register() -> dict:
    """The state MCP-00 v0.1 was in: L1-L3 used for two axes at once."""
    reg = load()
    reg["rows"] = [r for r in reg["rows"] if r["id"].startswith(
        ("MCP04.REGIME.VALIDITY_LEVEL", "MCP05.EPISTEMIC.LEGACY_KNOWLEDGE_LEVEL"))]
    reg["families"] = [f for f in reg["families"] if f["id"] == "L"]
    reg["families"][0]["rule"]["status"] = "distinct"
    reg["families"][0]["overrides"] = []
    reg["families"][0]["glyphs"] = ["L1", "L2", "L3"]
    reg["counts"] = {}
    return reg


def test_legacy_state_is_rejected():
    """The state MCP-00 v0.1 was in must not validate clean.

    Two things are checked: the reduced legacy register fails (its counts no
    longer match, which is how a half-migrated register shows up in practice),
    and a token that bridges two families is an explicit error rather than a
    silent rule application.
    """
    errs, _, _ = check(_legacy_register())
    assert errs, "a reduced legacy register validated clean"

    reg2 = load()
    victim = next(r for r in reg2["rows"] if r["id"] == "MCP05.EPISTEMIC.LEGACY_KNOWLEDGE_LEVEL")
    victim["family"] = "C1_C3"
    errs2, _, _ = check(reg2)
    assert any("spans two families" in e for e in errs2), errs2


def test_step_without_frozen_list_is_rejected():
    reg = load()
    row = next(r for r in reg["rows"] if r["id"] == "MCP03.ADM.STEP.C2")
    row.pop("list_frozen")
    row.pop("list_version")
    errs, _, _ = check(reg)
    assert any("does not declare list_frozen" in e for e in errs), errs


def test_stale_count_is_rejected():
    reg = load()
    reg["counts"]["collision_pairs"] = 36
    errs, _, _ = check(reg)
    assert any("counts: collision_pairs" in e for e in errs), errs


def test_unknown_field_is_rejected():
    reg = load()
    reg["rows"][0]["kommentar"] = "a field the register does not define"
    errs, _, _ = check(reg)
    assert any("unknown key 'kommentar'" in e for e in errs), errs


def test_repo_source_must_exist():
    reg = load()
    reg["rows"][0]["sources"] = ["repo:theory/does-not-exist.tex:1"]
    errs, _, _ = check(reg)
    assert any("does not exist in this tree" in e for e in errs), errs


def test_unqualified_source_is_rejected():
    reg = load()
    reg["rows"][0]["sources"] = ["/home/morten/somewhere.md:1"]
    errs, _, _ = check(reg)
    assert any("neither 'repo:' nor 'ekstern:'" in e for e in errs), errs


def test_a_family_that_does_not_collide_is_rejected():
    reg = load()
    fam = next(f for f in reg["families"] if f["id"] == "P2")
    fam["glyphs"] = ["P2"]
    # keep only one P2 row so nothing collides
    first = reg["rows"][0]["id"]
    reg["rows"] = [r for r in reg["rows"] if not (r["family"] == "P2" and r["id"] != first)]
    errs, _, _ = check(reg)
    assert any("vacuous" in e or "only one row" in e or "does not collide" in e for e in errs), errs


if __name__ == "__main__":
    failures = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS {name}")
            except AssertionError as exc:
                failures += 1
                print(f"FAIL {name}: {exc}")
    print(f"{failures} failure(s)")
    sys.exit(1 if failures else 0)
