"""A checkout must match its reviewed revision before any engine runs."""
from collections import Counter
from copy import deepcopy
from itertools import product
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
import pytest

from scripts.maintenance import efc_atlas_routes as routes
from scripts.maintenance.atlas_homo_checks import CASES, check_homo
from scripts.maintenance.atlas_probe import ProbeMismatch

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "reports/atlas-779/check_revision.py"


def load_runner():
    spec = importlib.util.spec_from_file_location("check_revision", RUNNER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_refuses_unpinned_wrong_or_dirty_checkout(monkeypatch):
    module = load_runner()
    head = "a" * 40
    monkeypatch.setattr(module, "git", lambda *cmd: head if cmd[0] == "rev-parse" else "")
    assert module.verify_checkout(head) == head
    for requested in ("HEAD", head[:8], "b" * 40, ""):
        with pytest.raises(ValueError, match="reviewed"):
            module.verify_checkout(requested)
    monkeypatch.setattr(module, "git", lambda *cmd: head if cmd[0] == "rev-parse" else " M test")
    with pytest.raises(ValueError, match="clean"):
        module.verify_checkout(head)


def test_runner_stops_before_importing_engines_on_wrong_revision():
    proc = subprocess.run([sys.executable, "-S", "-B", str(RUNNER), "--expect", "0"*40],
                          capture_output=True, text=True, cwd=ROOT)
    assert proc.returncode == 1 and "reviewed full commit" in proc.stderr
    assert not proc.stdout


def test_references_still_contain_the_reviewed_contracts():
    # Read source only. The published research scripts are not runtime plugins.
    papers = ROOT / "docs/papers/efc"
    lens = (papers / "bullet_cluster_efc/src/asig_2d_piemd.py").read_text()
    assert "G_KPC_KMS = 4.3009e-6" in lens
    assert "return Sigma / sigma_crit_Msun_per_kpc2" in lens
    hmf = (papers / "jwst_hmf_prereg_v4/src/jwst_hmf_prereg_v4.py").read_text()
    assert "DELTA_C = 1.686" in hmf
    assert "RHO_M0 / M * f_val * abs(dlnsigma_inv_dlnM)" in hmf
    rotation = (ROOT / "theory/formal/efc-r-model/minimal_spec.tex").read_text()
    assert r"+ \alpha\,\Phi_N\,\frac{dS}{dr}" in rotation
    action = json.loads((papers / "EFC_Relativistic_Action_Field_Equations_Perturbation_"
                         "Theory_and_Extraction/index.json").read_text())
    assert "delta_phi = (a^2/k^2) Gamma'(rho_bar) delta_rho" in json.dumps(action)


BANK = routes.engines.convention.les_atlas(ROOT)


def test_every_module_has_one_disposition_and_no_evidence_is_transferred():
    data = routes.inventory(BANK)
    assert Counter(x["kind"] for x in data["routes"].values()) == {
        "engine": 21, "synthetic_only": 12, "calculation": 1,
        "association_only": 8, "no_calculation": 86,
    }
    assert len(data["routes"]) == len(BANK["nodes"])
    assert sum(len(x.get("methods", [])) for x in data["routes"].values()) == 6
    assert data["routes"]["efc.water_phase_engine"]["calculated_for"] == []
    assert data["routes"]["efc.rotation_engine"]["calculated_for"] == []
    assert data["routes"]["efc.lag_c0"]["kind"] == "association_only"
    assert data["routes"]["efc.lag_d"]["contract"]["unresolved"]["status"] == "unspecified"
    assert json.loads(json.dumps(data, allow_nan=False)) == data
    data["routes"]["efc.lag_d"]["contract"]["unresolved"]["parameters"].append("extra")
    pair = ("efc.lag_d", "efc.efc_background_engine")
    assert routes.engines.CALCULATIONS[pair]["unresolved"]["parameters"] == ["g", "T"]


def test_inventory_rejects_an_unreviewed_module_change():
    original = deepcopy(BANK)
    next(n for n in original["nodes"] if n["id"] == "h2o.gas")["stipulasjoner"]["motor"] = "hubble"
    with pytest.raises(ValueError, match="association"):
        routes.inventory(original)


@pytest.mark.parametrize("name,values,unit", [
    ("efc.lag_d", "10", "1"), ("efc.lag_d", [True], "1"),
    ("h2o.liquid", ["_3___0_0_"], "K"),
    ("efc.lag_d", ["0", "2.00000000000000001"], "1"),
    ("efc.lag_d", ["-1e-400"], "1"), ("efc.lag_d", ["1e-400"], "1"),
    ("efc.lag_d", ["1"], "K"), ("h2o.liquid", ["300"], "C"), ("h2o.liquid", ["300"], "K"),
    ("h2o.liquid", ["373.150000000000001"], "K"), ("h2o.liquid", ["NaN"], "K"),
    ("h2o.liquid", ["300"], None), ("h2o.liquid", None, "K"),
    ("h2o.solid", ["300"], "K"), ("h2o.gas", ["300"], "K"),
    ("efc.water_phase_engine", ["300"], "K"), ("efc.lag_c0", ["0"], "1"),
    ("efc.lag_s_rotation", ["0"], "1"), ("homo.fluxus", ["0"], "1"),
    ("entropy feedback", ["0"], "1"),
])
def test_no_implicit_route_unit_or_extrapolation(name, values, unit):
    with pytest.raises(ValueError):
        routes.inspect_node(BANK, name, values, unit)


def test_calculation_matches_scoped_observable():
    liquid = routes.inspect_node(BANK, "h2o.liquid", ["300", "273.16"], "K", preview_water=True)
    assert liquid["route"]["kind"] == liquid["calculation"]["kind"] == "candidate_preview"
    assert liquid["route"]["declared"] is False
    assert liquid["route"]["checks"]["max_log_pressure_ratio_error"] < 2e-6
    assert liquid["transfers_evidence"] is False
    assert liquid["calculation"]["output_unit"] == "Pa"
    assert liquid["calculation"]["values"] == pytest.approx([3536.9, 611.657], rel=.02)
    history = routes.inspect_node(BANK, "efc.lag_d", ["1", "0", "1"], "1")
    assert history["transfers_evidence"] is False
    assert history["calculation"]["output_unit"] == "km/s/Mpc"
    first, h0, again = history["calculation"]["values"]
    assert first == again and first > h0 == 70.
    assert history["calculation"]["kind"] == "reference_fixture"


def test_runner_against_clean_snapshot(tmp_path, monkeypatch):
    # Work across filesystems without cloning the entire publication archive.
    suite = ROOT / "reports/atlas-779"
    monkeypatch.syspath_prepend(str(suite))
    from house_snapshot import checkout

    work, inputs = tmp_path / "src", tmp_path / "inputs"
    paths = (suite / "paths.txt").read_text().splitlines()
    for name in paths:
        target = inputs / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    checkout(inputs, work, build=False)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=work, text=True).strip()

    # Replay groups S and D collect schema tests inside this snapshot.
    # A passing test in the full checkout can mask a missing dependency here.
    schema = subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "--collect-only", "-q",
         "-p", "no:cacheprovider",
         "tests/test_regime_node_schema.py::test_scoped_calculation_rejects_overclaims",
         "tests/test_regime_node_schema.py::test_h2o_transitions_meet_at_triple_point"],
        cwd=work, capture_output=True, text=True,
    )
    assert schema.returncode == 0, schema.stdout + schema.stderr

    for term in ("tilbakekobling", "entropitilbakekobling"):
        proc = subprocess.run([sys.executable, "-B", "reports/atlas-779/check_revision.py",
                               "--expect", head, "--emne", term], cwd=work, text=True,
                              capture_output=True, check=True)
        answer = json.loads(proc.stdout)
        assert answer["execution"] == "not_run" and answer["query"] == term
        assert answer["transfers_evidence"] is False
        assert {r["id"] for r in answer["search"]["treff"] if r["trefftype"] == "kant"} == {
            "efc.lag_d", "efc.efc_background_engine"}

    def run(name):
        return subprocess.run([sys.executable, "-B", "reports/atlas-779/check_revision.py",
                               "--expect", head, "--node", name, "--preview-water", "--values", "300",
                               "--input-unit", "K"], cwd=work, capture_output=True, text=True)
    ok = run("h2o.liquid")
    assert ok.returncode == 0, ok.stderr
    result = json.loads(ok.stdout)
    assert result["revision"] == head and result["calculation"]["output_unit"] == "Pa"
    refused = run("h2o.gas")
    assert refused.returncode and not refused.stdout and "requires the liquid node" in refused.stderr


@pytest.mark.parametrize("name,temp,unit", [
    ("h2o.liquid", "_3___0_0_", "K"), ("h2o.liquid", "NaN", "K"),
    ("h2o.liquid", "373.150000000000001", "K"), ("h2o.liquid", "300", "C"),
    ("efc.lag_d", "1", "1"), ("h2o.solid", "300", "K"),
])
def test_preview_never_crosses_the_declared_scope(name, temp, unit):
    with pytest.raises(ValueError):
        routes.inspect_node(BANK, name, [temp], unit, preview_water=True)


def test_preview_does_not_publish_a_relation_or_mutate_the_contract():
    bank = deepcopy(BANK)
    result = routes.inspect_node(bank, "h2o.liquid", preview_water=True)
    assert result["route"]["declared"] is False
    assert bank == BANK
    assert routes.WATER not in routes.engines.CALCULATIONS
    assert routes.inspect_node(bank, "h2o.liquid")["route"]["kind"] == "association_only"


def test_synthetic_bindings_remain_separate_from_curated_claims():
    bank = deepcopy(BANK)
    result = check_homo(bank)
    assert bank == BANK and json.loads(json.dumps(result, allow_nan=False)) == result
    assert len(result) == 12
    for key, row in result.items():
        assert row["status"] == "synthetic_checked"
        assert row["module"] == key.split(".")[1]
        assert row["source"].startswith(f"efc_inference/engine/{row['module']}.py#")
        assert row["parameters_from"] in {"tests/test_biology_engines.py",
                                          "tests/test_biologi_motorer.py",
                                          "tests/test_biologi_engines.py"}
        assert row["observable"] and row["unit"]
        assert row["transfers_evidence"] is False
        names = {r["name"] for r in row["checks"]}
        assert {"module", "identity", "anchors", "outside_domain", "repeat"} <= names
        if key == "homo.homeostase_buffer":
            assert row["parameter_status"] == "none_required"
            assert row["text_status"] == "curated_difference"
            assert "validity" in row["different_regime_fields"]
        else:
            assert row["parameter_status"] == "no_canonical_source"
            assert "missing_parameters" in names


@pytest.mark.parametrize("key", sorted(CASES))
@pytest.mark.parametrize("fault", ["module", "anchors", "outside_domain"])
def test_bad_binding_output_or_domain_is_detected(key, fault, monkeypatch):
    bank = deepcopy(BANK)
    if fault == "module":
        node = next(n for n in bank["nodes"] if n["id"] == key)
        node["stipulasjoner"]["motor"] = "water"
    else:
        engine = CASES[key].engine
        compute = engine.compute

        def changed(self, params, coordinates):
            out = compute(self, params, coordinates)
            if fault == "anchors":
                out[0] += 1
            else:
                out[-1] = 0
            return out

        monkeypatch.setattr(engine, "compute", changed)
    with pytest.raises(ProbeMismatch, match=f"{key}: {fault}"):
        check_homo(bank)


@pytest.mark.parametrize("fault", ["missing", "duplicate", "extra"])
def test_inventory_must_be_reviewed(fault):
    bank = deepcopy(BANK)
    node = next(n for n in bank["nodes"] if n["id"] == "homo.fluxus")
    if fault == "missing":
        bank["nodes"].remove(node)
    else:
        bank["nodes"].append(node if fault == "duplicate" else {"id": "homo.unknown"})
    with pytest.raises(ValueError, match="homo"):
        check_homo(bank)


def test_fluxus_cannot_be_promoted_by_a_successful_probe():
    bank = deepcopy(BANK)
    node = next(n for n in bank["nodes"] if n["id"] == "homo.fluxus")
    node["epistemikk"]["sannhetsstatus"] = "stottet"
    with pytest.raises(ProbeMismatch, match="hypothesis"):
        check_homo(bank)


@pytest.mark.parametrize("flags", product([True, False], repeat=3))
def test_first_failed_checkpoint_blocks_all_later_states(flags):
    case = CASES["homo.cellesyklus"]
    engine = case.engine()
    gates = ("g1_checkpoint_passed", "g2_checkpoint_passed", "spindle_checkpoint_passed")
    params = {**case.params, **dict(zip(gates, flags))}
    # Preserve the old interval boundaries. Only the first closed gate matters.
    stop = (0, 2, 3)[flags.index(False)] if False in flags else 4
    expected = list(range(stop)) + [4] * (4 - stop)
    result = engine.compute(params, np.array([-1., 1., 9., 16., 20., 21.]))
    assert np.isnan(result[[0, -1]]).all()
    assert result[1:-1].tolist() == expected
    assert engine.classify(params, 20.) == ("M" if all(flags) else "G0")


def test_review_accounts_for_all_engines_without_implied_execution():
    from scripts.maintenance import atlas_review
    data = routes.inventory(BANK)
    rows = atlas_review.review(data)
    assert rows.keys() == data["bridges"].keys()
    assert Counter(row["decision"] for row in rows.values()) == {
        # 2026-12-27: local_only 15 -> 16 with efc.kleiber_engine (t_ce27b5f4).
        "declared": 1, "local_only": 16, "restricted_only": 4}
    for target, row in rows.items():
        assert row["transfers_evidence"] is False and row["reason"]
        if row["decision"] == "restricted_only":
            assert "fixture" not in row and not row["sources"]
            assert row["methods"] == data["bridges"][target]["checked_methods"]
            continue
        fixture = row["fixture"]
        assert len(fixture["values"]) == len(fixture["inputs"]) > 0
        assert fixture["axes"] and fixture["unit"] and fixture["parameters_from"]
        assert fixture["source"].endswith(".compute")
        assert np.isfinite(fixture["values"]).all()
    assert rows["efc.water_phase_engine"]["sources"] == []
    assert rows["efc.efc_background_engine"]["sources"] == ["efc.lag_d"]
    # The tally above counts; it cannot say WHICH engine holds which decision,
    # and nothing in _AXES or _DECISIONS bound an axis label or a reason
    # sentence at all (measured 2026-12-27: ["body mass [g]"] and an inverted
    # reason both survived). One layer down the repo DOES pin prose:
    # atlas_contracts.REVIEWED_SCOPES hashes this engine's scope spec,
    # limitations included, and these three lines are that same custody
    # pattern applied to the review row.
    # Of the three, two measure: the axis label and the reason. The decision
    # assert kills nothing on its own — a flipped decision dies at the tally
    # above, and a genuine `declared` registration raises inside review()
    # first — it documents intent and guards a key rename.
    # What the reason assert proves is narrow and worth stating: it detects
    # an EDIT to a sentence that is the owner's scientific judgement,
    # condensed from the node's own coupling.global. It does NOT prove the
    # sentence true.
    kleiber = rows["efc.kleiber_engine"]
    assert kleiber["decision"] == "local_only" and kleiber["sources"] == []
    assert kleiber["fixture"]["axes"] == ["body mass [kg]"]
    assert kleiber["reason"] == ("A supplied normalization and exponent for an established "
                                 "allometric law cannot establish an EFC flow regime.")
    data["routes"]["efc.klima_engine"]["calculated_for"] = ["efc.lag_c0"]
    with pytest.raises(ValueError):
        atlas_review.review(data)


def test_historical_replay_keeps_reductions_and_observables_separate():
    import hashlib
    from scripts.maintenance import atlas_compare
    results = atlas_compare.compare(BANK, "b"*40)
    for record in results:
        digest = record.pop("sha256")
        raw = json.dumps(record, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()
        assert digest == hashlib.sha256(raw).hexdigest()
        assert record["revision"] == "b"*40
        assert record["selection"] == "retrospective" and record["verdict"] is None
        assert record["transfers_evidence"] is record["eligible_for_training"] is False
    expansion, liquid = results
    assert liquid["declared"] is False and expansion["declared"] is True
    assert liquid["calculation"]["kind"] == "candidate_preview"
    assert liquid["subject"] == "h2o.liquid" and liquid["kind"] == "IAPWS95_reference_table"
    assert liquid["tabulated_Pa"] == pytest.approx([2339.3, 7384.9, 19946., 47414., 101420.])
    assert liquid["calculation"]["inputs"] == [293.15, 313.15, 333.15, 353.15, 373.15]
    assert liquid["relative_error"][-1] == pytest.approx(-.01803682, abs=1e-7)
    assert expansion["subject"] == "efc.lag_d"
    assert expansion["kind"] == "published_chronometer_estimates"
    assert expansion["calculation"]["inputs"] == [.1791, .1993, .3519, .5929, .6797, .7812, .8754, 1.037]
    assert expansion["max_relative_difference"] == pytest.approx(8.12114e-7, rel=.005)
    assert 0 < expansion["constraint_residual_max"] < 1e-5
    assert expansion["reductions"].keys() == {"BC03", "MaStro"}
    for key, target, baseline in (("BC03", 4.61442958, 4.61442035), ("MaStro", 6.69279059, 6.69281122)):
        row = expansion["reductions"][key]
        assert len(row["reference"]["standardised_residuals"]) == 8
        assert row["reference"]["sum_squares"] == pytest.approx(target, abs=2e-7)
        assert row["flat_lcdm"]["sum_squares"] == pytest.approx(baseline, abs=2e-7)


@pytest.mark.parametrize("key,value", [
    ("inputs", [1., 0.]), ("output_unit", "MPa"), ("input_unit", "degC"),
    ("values", [611.657]), ("values", [611.657, np.nan]), ("kind", "measurement")])
def test_reject_wrong_comparison_axis_or_provenance(monkeypatch, key, value):
    from scripts.maintenance import atlas_compare
    item = routes.inspect_node(BANK, "h2o.liquid", ["273.16", "300"], "K", preview_water=True)
    item["calculation"][key] = value
    monkeypatch.setattr(routes, "inspect_node", lambda *a, **kw: item)
    with pytest.raises(ValueError, match="Wrong source"):
        atlas_compare._read(BANK, *routes.WATER, [273.16, 300.], "K", "Pa")


def test_comparison_cannot_relabel_a_different_source_or_scope(monkeypatch):
    from scripts.maintenance import atlas_compare
    original = routes.inspect_node(BANK, "h2o.liquid", ["300"], "K", preview_water=True)
    for field in ("node", "contract", "flag", "coordinate", "bounds", "promote"):
        item = deepcopy(original)
        if field == "node":
            item["node"] = "h2o.gas"
        elif field == "promote":
            item["route"]["declared"] = True
        elif field == "flag":
            item["route"]["contract"]["transfers_evidence"] = 0
        elif field == "bounds":
            item["route"]["input"]["max"] = "400"
        elif field == "coordinate":
            item["calculation"]["coordinate"] = "z"
        else:
            item["route"]["contract"]["limits"] = "Also sublimation"
        monkeypatch.setattr(routes, "inspect_node", lambda *a, **k: item)
        with pytest.raises(ValueError, match="Wrong source"):
            atlas_compare._read(BANK, *routes.WATER, [300.], "K", "Pa")
