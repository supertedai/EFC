"""The named test literals are auditable examples, never a calibration."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pytest

from scripts.maintenance import atlas_homo_checks as homo
from scripts.maintenance.atlas_probe import ProbeMismatch


ROOT = Path(__file__).resolve().parents[1]
BANK = json.loads((ROOT / "schema/regime_nodes.jsonld").read_text(encoding="utf-8"))


def test_each_input_and_missing_calibration_is_explicit():
    report = homo.check_homo(BANK)
    assert len(report) == 12
    assert sum(len(r["inputs"]["required_parameters"]) for r in report.values()) == 57
    for key, row in report.items():
        inputs = row["inputs"]
        source = inputs["fixture"]
        data = (ROOT / source["path"]).read_bytes()
        assert source["kind"] == "test_literal"
        assert source["sha256"] == sha256(data).hexdigest()
        assert b"p = {" in data.splitlines()[source["line"] - 1]
        assert source["path"] == row["parameters_from"]
        assert inputs["canonical_parameter_source"] is None
        names = homo.CASES[key].engine.REQUIRED_PARAMS
        assert inputs["uncalibrated_parameters"] == sorted(names)
        assert set(inputs["required_parameters"]) == set(names)
        checks = {r["name"] for r in row["checks"]}
        assert {"fixture_source", "input_shape", "input_units"} <= checks
        assert {f"missing_{p}" for p in names} <= checks
        assert row["transfers_evidence"] is False


def test_inputs_are_scoped_to_compute_and_do_not_inherit_generic_atlas_axes():
    rows = {k: r["inputs"] for k, r in homo.check_homo(BANK).items()}
    assert rows["homo.homeostase_buffer"]["coordinates"] == [
        {"name": "temperature", "type": "number", "unit": "degC"},
        {"name": "glucose", "type": "number", "unit": "mmol/L"},
        {"name": "ph", "type": "number", "unit": "pH"},
    ]
    assert rows["homo.fluxus"]["coordinates"][0]["unit"] is None
    assert rows["homo.aksjonspotensial"]["coordinates"][0]["unit"] == "ms"
    assert rows["homo.hjerte_syklus"]["coordinates"][0]["unit"] == "s"
    assert rows["homo.cellesyklus"]["required_parameters"]["g1_checkpoint_passed"]["type"] == "boolean"
    params = rows["homo.immunologi"]["required_parameters"]
    assert params["exposure"]["type"] == "string"
    assert params["decay_rate"] == {"type": "number", "unit": "1/day^2"}


@pytest.fixture
def sources(tmp_path, monkeypatch):
    (tmp_path / "tests").mkdir()
    for filename in {case.source for case in homo.CASES.values()}:
        (tmp_path / filename).write_bytes((ROOT / filename).read_bytes())
    monkeypatch.setattr(homo, "_ROOT", tmp_path)
    return tmp_path / homo.CASES["homo.cellesyklus"].source


def test_no_import_and_no_stale_cache(sources):
    old = sources.read_bytes()
    sources.write_bytes(old + b'\nraise RuntimeError("never execute test sources")\n')
    report = homo.check_homo(BANK)
    digest = report["homo.cellesyklus"]["inputs"]["fixture"]["sha256"]
    assert digest == sha256(sources.read_bytes()).hexdigest()
    sources.unlink()
    with pytest.raises(ProbeMismatch, match="fixture source"):
        homo.check_homo(BANK)


@pytest.mark.parametrize("replacement", [
    "False", "1.0", 'True, "g1_checkpoint_passed": True', "bool(1)",
])
def test_refuse_drift_duplicate_keys_coercions_and_nonliteral_fixtures(sources, replacement):
    token = '"g1_checkpoint_passed": True'
    assert token in sources.read_text(encoding="utf-8")
    sources.write_text(sources.read_text(encoding="utf-8").replace(
        token, '"g1_checkpoint_passed": ' + replacement), encoding="utf-8")
    with pytest.raises(ProbeMismatch, match="homo.cellesyklus: .*fixture"):
        homo.check_homo(BANK)


@pytest.mark.parametrize("item, replacement, label", [
    ("test", "unknown_test", "fixture source"),
    ("axes", {"a": "h", "b": "s"}, "input_shape"),
    ("units", {}, "input_units"),
])
def test_failure_on_unreviewed_input_contract(monkeypatch, item, replacement, label):
    key = "homo.feber_regime"
    changed = homo.CASES[key]._replace(**{item: replacement})
    monkeypatch.setitem(homo.CASES, key, changed)
    with pytest.raises(ProbeMismatch, match=label):
        homo.check_homo(BANK)


def test_a_single_silent_default_is_detected(monkeypatch):
    engine = homo.CASES["homo.evolusjon"].engine
    original = engine.compute

    def changed(self, params, coordinates):
        if params and "population_size" not in params:
            return np.zeros_like(coordinates)
        return original(self, params, coordinates)

    monkeypatch.setattr(engine, "compute", changed)
    with pytest.raises(ProbeMismatch, match="missing_population_size"):
        homo.check_homo(BANK)
