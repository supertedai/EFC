"""Each engine's own output is separate from any theoretical COMPUTED_BY link."""
import json
from pathlib import Path
import sys

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts/maintenance"), str(ROOT / "scripts")]
import efc_atlas_check_engines as checks  # noqa: E402
import atlas_inngang as entry  # noqa: E402
from atlas_contracts import engine_view  # noqa: E402
from atlas_probe import Probe  # noqa: E402

BANK = checks.convention.les_atlas(ROOT)
NODES = {n["id"]: n for n in BANK["nodes"]}
SCOPES = checks.load_scopes()
BY_MODULE = {v["module"]: key for key, v in SCOPES.items()}


def inputs(module):
    target = BY_MODULE[module]
    path, cls, fixture = checks.sync.BROER[target]
    _, params = checks.convention.kanoniske_parametre(ROOT, path, cls, fixture)
    return NODES[target], SCOPES[target], checks.sync.motoren(path, cls), params


@pytest.mark.parametrize("module", sorted(BY_MODULE))
def test_public_result_matches_scope(module):
    node, spec, engine, params = inputs(module)
    result = checks.check_local(node, spec, engine, params)
    assert [r["name"] for r in result["checks"]] == spec["cases"]
    assert len(spec["cases"]) >= 4
    assert any(r["kind"] == "numeric" for r in result["checks"])
    assert result["scope"]["source"] == spec["source"]
    assert result["scope"]["blocked"] is (module == "mu_kz")
    assert result["status"] == {
        "cluster": "blocked_stub", "lensing": "blocked_stub",
        "rotation": "blocked_parameter_blind", "mu_kz": "blocked_units",
    }.get(module, "implementation_checked")
    json.dumps(result, allow_nan=False)


def test_units_are_a_separate_gate():
    quake = checks.check_local(*inputs("jordskjelv"))
    assert quake["unit_audit"] == {"declared": "N m", "derived": "Pa m^2 m",
                                   "required_input": "slip_m", "consistent": True}
    assert quake["scope"]["unit"] == "N m"
    mu = checks.check_local(*inputs("mu_kz"))["unit_audit"]
    assert not mu["invariant"]
    assert mu["original"] == pytest.approx(19/33)
    assert mu["converted"] == pytest.approx(0.5095168374816984)


def test_scope_is_local_and_entry_is_versioned():
    assert len(BY_MODULE) == len(SCOPES) == 20
    assert sum(NODES[n]["synlighet"] == "offentlig" for n in SCOPES) == 19
    assert not {edge["object"] for edge in BANK["relations"]
                if edge["predicate"] == "COMPUTED_BY"} & SCOPES.keys()
    for target, spec in SCOPES.items():
        text = entry.read(ROOT, target, "HEAD")
        assert "Local check (not run)" in text
        assert all(spec[k] in text for k in ("observable", "unit", "source", "regime", "limits", "check"))
        assert spec["transfers_evidence"] is False


@pytest.mark.parametrize("field,value", [
    ("unit", "kPa"), ("module", "hubble"), ("observable", "H(z)"),
    ("regime", "Unrestricted extrapolation"), ("limits", "No limitations"),
    ("check", "Confirms theory"), ("transfers_evidence", 0),
    ("source", "efc_inference/engine/water.py#Other.compute"),
    ("atlas_target", "modified"), ("cases", ["one", "two", "three"]),
])
def test_unreviewed_scope_cannot_pass(field, value):
    target = BY_MODULE["water"]
    with pytest.raises(ValueError):
        engine_view(NODES[target], {**SCOPES[target], field: value})


def test_release_requires_all_probes(monkeypatch):
    monkeypatch.delitem(checks.PROBES, "water")
    with pytest.raises(ValueError, match="numerical probes differ"):
        checks.check_engines(BANK)


def test_swapped_and_empty_probes_are_rejected(monkeypatch):
    node, spec, engine, params = inputs("water")
    with pytest.raises(ValueError, match="implementation"):
        checks.check_local(node, spec, inputs("hubble")[2], params)
    monkeypatch.setitem(checks.PROBES, "water", lambda *args: [])
    with pytest.raises(ValueError, match="incomplete numerical"):
        checks.check_local(node, spec, engine, params)


@pytest.mark.parametrize("bad", [np.nan, np.inf, 1., [True], [], [[1.]], [1., 1.]])
def test_comparison_rejects_nonfinite_and_broadcast_results(bad):
    with pytest.raises(ValueError):
        Probe("example").close("comparison", bad, [1.])


def test_no_false_pass_from_repeated_case_or_vacuous_truth():
    p = Probe("example")
    p.close("first", 1., 1.)
    with pytest.raises(ValueError):
        p.require("first", True)
    with pytest.raises(ValueError):
        p.require("literal", "false")
    with pytest.raises(ValueError):
        p.close("inf_tolerance", 2., 1., atol=float("inf"))
