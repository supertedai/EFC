"""A navigation hit can never supply computation or evidence."""
from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import atlas_contracts as contract
import atlas_inngang as entry
import atlas_lesing as reader

CLAIM, MOTOR = "efc.lag_d", "efc.efc_background_engine"
HUBBLE = "efc.hubble_engine"


@pytest.fixture(scope="module")
def atlas():
    return reader.les_atlas(ROOT, "HEAD")


def test_layers_choose_different_paths(atlas):
    mixed = reader.hop_stier(atlas, CLAIM, 4)
    declared = reader.hop_stier(atlas, CLAIM, 4, layer="declared")
    physics = reader.hop_stier(atlas, CLAIM, 4, layer="physics")
    assert mixed[HUBBLE] == ([CLAIM, HUBBLE], ["samme_domene"])
    assert declared[HUBBLE] == ([CLAIM, MOTOR, HUBBLE], ["COMPUTED_BY", "COUPLED_TO"])
    assert physics == {MOTOR: ([CLAIM, MOTOR], ["COMPUTED_BY"])}
    assert not reader.hop(atlas, MOTOR, 2, layer="physics")
    assert not reader.hop(atlas, "efc.lag_c0", 2, layer="physics")
    assert not reader.hop(atlas, "h2o.solid", 2, layer="physics")
    with pytest.raises(ValueError):
        reader.hop(atlas, CLAIM, 2, layer="evidence")
    with pytest.raises(KeyError):
        reader.hop_stier(atlas, "no.such.node")


def test_only_analogies_reverse_and_all_rendered_arrows_match(atlas):
    rows = atlas["relasjoner"]
    rendered = {line.strip() for line in reader._relasjonstekst(rows)}
    expected = set()
    for r in rows:
        a, p, b = r["subject"], r["predicate"], r["object"]
        expected.add((a, p, b))
        arrow = "->"
        if p == "ANALOGOUS_TO":
            expected.add((b, p, a))
            arrow = "<->"
        assert f"{a} [{p}] {arrow} {b}" in rendered
    actual = {(n["id"], pred, target) for n in atlas["noder"]
              for pred, targets in reader.naboer(atlas, n["id"], layer="declared").items()
              for target in targets}
    assert expected == actual


def test_local_negative_result_does_not_flow(atlas):
    sample = deepcopy(atlas)
    source = next(n for n in sample["noder"] if n["id"] == CLAIM)
    original = reader.evidens(sample, MOTOR)
    assert original["evidensstatus"] == "ingen" and not original["inherited"]
    source["settlement"] = {"correlation": "trial", "outcome": "waiting for arbiter"}
    assert reader.evidens(sample, CLAIM)["outcome"] is None
    source["settlement_result"] = {"correlation": "trial", "outcome": "contradicted",
                                   "node": CLAIM}
    local = reader.evidens(sample, CLAIM)
    assert local["outcome"] == "contradicted" and local["evidensstatus"] == "proxy"
    assert reader.evidens(sample, MOTOR) == original
    source["settlement_result"]["node"] = MOTOR
    assert reader.evidens(sample, CLAIM)["outcome"] is None


def test_cannot_bind_expansion_to_water_or_import_evidence(atlas):
    nodes, edges = atlas["noder"], atlas["relasjoner"]
    contract.validate_relations(nodes, edges)
    edge, = [r for r in edges if r["predicate"] == "COMPUTED_BY"]
    water = deepcopy(edge)
    water.update(subject="h2o.solid", object="efc.water_phase_engine")
    water["calculation"]["source"] = "efc_inference/engine/water.py#WaterPhaseEngine.compute"
    with pytest.raises(ValueError):
        contract.validate_relations(nodes, edges + [water])
    with pytest.raises(ValueError):
        reader.hop(dict(atlas, relasjoner=[water]), "h2o.solid", layer="physics")
    for key, value in (("regime", "All densities"), ("limits", "Measures entropy"),
                       ("transfers_evidence", True), ("transfers_evidence", 0),
                       ("unit", "Hz"), ("check", "always pass")):
        bad = deepcopy(edge)
        bad["calculation"][key] = value
        with pytest.raises(ValueError):
            contract.validate_relations(nodes, [bad])


@pytest.mark.parametrize("fault", [
    "missing_id", "duplicate_id", "missing_source", "missing_target", "bad_type",
    "duplicate_edge", "reverse_directed", "self_loop", "reverse_analogy", "no_scope", "false_support", "missing_module",
])
def test_reader_and_entry_refuse_unsafe_rows(atlas, monkeypatch, fault):
    nodes = deepcopy(atlas["noder"])
    edge = deepcopy(next(r for r in atlas["relasjoner"] if r["predicate"] == "COMPUTED_BY"))
    rows = [edge]
    if fault == "missing_id":
        nodes[0].pop("id")
    elif fault == "duplicate_id":
        nodes.append(nodes[0])
    elif fault in ("missing_source", "missing_target", "bad_type"):
        key = {"missing_source": "subject", "missing_target": "object", "bad_type": "predicate"}[fault]
        # A plain edge exercises endpoint validation independently of the physical allowlist.
        rows = [dict(subject=CLAIM, predicate="COUPLED_TO", object=MOTOR)]
        rows[0][key] = "absent"
    elif fault == "duplicate_edge":
        rows.append(edge)
    elif fault == "self_loop":
        rows = [dict(subject=CLAIM, predicate="COUPLED_TO", object=CLAIM)]
    elif fault in ("reverse_analogy", "reverse_directed"):
        predicate = "ANALOGOUS_TO" if fault == "reverse_analogy" else "COUPLED_TO"
        rows = [dict(subject=a, predicate=predicate, object=b)
                for a, b in ((CLAIM, MOTOR), (MOTOR, CLAIM))]
    elif fault == "no_scope":
        del edge["calculation"]
    elif fault == "false_support":
        edge["calculation"]["transfers_evidence"] = True
    elif fault == "missing_module":
        next(n for n in nodes if n["id"] == CLAIM)["stipulasjoner"]["motor"] = "water"
    payload = json.dumps({"nodes": nodes, "relations": rows})

    def fake(repo, *args):
        return atlas["commit"] if args[0] == "rev-parse" else payload

    monkeypatch.setattr(reader, "_git", fake)
    monkeypatch.setattr(entry, "git", fake)
    with pytest.raises(reader.AtlasLesingFeil):
        reader.les_atlas(ROOT, "HEAD")
    with pytest.raises(entry.EntryError):
        entry.read(ROOT, CLAIM, "HEAD")


def test_schema_closes_the_scope(atlas):
    schema = json.loads((ROOT / "schema/regime_node.schema.json").read_text())
    regular = schema["$defs"]["RegimeRelation"]["properties"]["predicate"]["enum"]
    assert contract.PREDICATES == set(regular) | {"COMPUTED_BY"}
    validator = jsonschema.Draft202012Validator(schema).evolve(
        schema=schema["properties"]["relations"]["items"])
    edge = next(r for r in atlas["relasjoner"] if r["predicate"] == "COMPUTED_BY")
    assert validator.is_valid(edge)
    for field, bad in (("source", "efc_inference/engine/invalid.txt"),
                       ("unresolved.status", 1), ("sensitivity.input", "  "),
                       ("unresolved.parameters", ["g", "g"])):
        mutant = deepcopy(edge)
        target = mutant["calculation"]
        parts = field.split(".")
        for key in parts[:-1]:
            target = target[key]
        target[parts[-1]] = bad
        assert not validator.is_valid(mutant), field


def test_entry_and_detail_preserve_the_contract(atlas, monkeypatch):
    detail = reader.helhet_tekst(atlas, CLAIM)
    brief = entry.read(ROOT, CLAIM, "HEAD")
    assert "no evidence transfer" in detail
    for text in (brief, detail):
        for key in ("limits", "unit", "regime"):
            assert contract.CALCULATIONS[CLAIM, MOTOR][key] in text
    nodes = {n["id"]: n for n in atlas["noder"]}
    for k in ("efc.lag_s", "efc.lag_s_rotation", "efc.lag_s_equilibrium"):
        assert nodes[k]["stipulasjoner"]["motor_status"] in entry.read(ROOT, k, "HEAD")
    assert "UNCERTAIN" in entry.read(ROOT, "efc.lag_c0", "HEAD")
    monkeypatch.setattr(entry, "engine_files", lambda *args: [])
    missing = entry.read(ROOT, CLAIM, "HEAD")
    assert "not found" in missing and "BLOCKED" in missing


def test_layer_exports_and_search(atlas):
    def query(*args):
        return subprocess.run([sys.executable, "scripts/atlas_lesing.py", "--ref", "HEAD", *args],
                              cwd=ROOT, text=True, capture_output=True)
    result = json.loads(query("--layer", "physics", "--node", CLAIM).stdout)
    assert set(result["paths"]) == {MOTOR}
    assert result["commit"] == atlas["commit"]
    assert result["execution"] == "not_run" and result["transfers_evidence"] is False
    zero = json.loads(query("--layer", "physics", "--hop", CLAIM + ":0").stdout)
    assert not zero["paths"] and not zero["calculations"]
    result = json.loads(query("--layer", "evidence", "--node", MOTOR).stdout)
    assert result["evidence"]["commit"] == result["commit"] == atlas["commit"]
    assert result["evidence"]["node"] == result["node"] == MOTOR
    assert result["evidence"]["source"] == result["source"] == atlas["sti"]
    assert result["evidence"]["evidensstatus"] == "ingen"
    assert "paths" not in result and "calculations" not in result
    assert query("--layer", "evidence", "--hop", CLAIM).returncode != 0
    assert query("--hop", "no.such.node:2").returncode != 0
    for needle in ("COMPUTED_BY", "H2 energy-flow and entropy feedback"):
        hits = reader.finn(ROOT, needle, "HEAD")["treff"]
        assert {t["id"] for t in hits if t["trefftype"] == "relasjon"} == {CLAIM, MOTOR}


def _finn_med(monkeypatch, atlas, endre, needle):
    changed = deepcopy(atlas)
    endre(changed)
    monkeypatch.setattr(reader, "les_atlas", lambda *a, **k: changed)
    return reader.finn(ROOT, needle, "HEAD")


def test_topic_search_reaches_endpoints_through_the_calculation(atlas):
    result = reader.finn(ROOT, "entropy feedback", "HEAD")
    assert not result["hull"] and not result["for_bredt"]
    via = f"{CLAIM} COMPUTED_BY {MOTOR}"
    edge_hits = {t["id"]: t for t in result["treff"] if t["trefftype"] == "kant"}
    assert set(edge_hits) == {CLAIM, MOTOR}
    assert all(t["via"] == via for t in edge_hits.values())
    broad = reader.finn(ROOT, "entropy", "HEAD")["treff"]
    others = [t for t in broad if t["trefftype"] != "kant"]
    assert others and all("via" not in t for t in others)
    # A word that also stands in loose prose elsewhere: the edge ranks first.
    # Visibility sorts before id within a rank; both endpoints are public.
    hits = reader.finn(ROOT, "entropy", "HEAD")["treff"]
    assert {t["synlighet"] for t in hits[:2]} == {"offentlig"}
    assert [t["id"] for t in hits[:2]] == sorted([CLAIM, MOTOR])


def test_topic_search_in_calculation_is_whole_word_only(monkeypatch, atlas):
    def plant(a):
        edge = next(r for r in a["relasjoner"] if r["predicate"] == "COMPUTED_BY")
        edge["calculation"]["limits"] += " Zzqxsolver applies."
    hits = _finn_med(monkeypatch, atlas, plant, "zzqx")["treff"]
    assert not [t for t in hits if t["trefftype"] == "kant"]
    hits = _finn_med(monkeypatch, atlas, plant, "zzqxsolver")["treff"]
    assert {t["id"] for t in hits if t["trefftype"] == "kant"} == {CLAIM, MOTOR}


def test_topic_search_does_not_match_across_fields(monkeypatch, atlas):
    def plant(a):
        edge = next(r for r in a["relasjoner"] if r["predicate"] == "COMPUTED_BY")
        # `check` precedes `limits` in the stored order, so a joined text
        # would read «... zzqxleft zzqxright ...».
        keys = list(edge["calculation"])
        assert keys.index("check") + 1 == keys.index("limits")
        edge["calculation"]["check"] += " zzqxleft"
        edge["calculation"]["limits"] = "zzqxright " + edge["calculation"]["limits"]
    hits = _finn_med(monkeypatch, atlas, plant, "zzqxleft zzqxright")["treff"]
    assert not [t for t in hits if t["trefftype"] == "kant"]


def test_topic_search_reads_nested_calculation_fields(monkeypatch, atlas):
    def plant(a):
        edge = next(r for r in a["relasjoner"] if r["predicate"] == "COMPUTED_BY")
        edge["calculation"]["unresolved"]["parameters"].append("zzqxparam")
    hits = _finn_med(monkeypatch, atlas, plant, "zzqxparam")["treff"]
    assert {t["id"] for t in hits if t["trefftype"] == "kant"} == {CLAIM, MOTOR}


def test_topic_search_never_reads_edge_notes(monkeypatch, atlas):
    def plant(a):
        edge = next(r for r in a["relasjoner"] if r.get("note"))
        edge["note"] += " zzqxnote"
        edge["calculation_note"] = "zzqxnote"
    result = _finn_med(monkeypatch, atlas, plant, "zzqxnote")
    assert result["hull"] and not result["treff"]


def test_topic_search_cli_prints_the_edge(atlas):
    out = subprocess.run([sys.executable, "scripts/atlas_lesing.py", "--ref", "HEAD",
                          "--emne", "entropy feedback"],
                         cwd=ROOT, text=True, capture_output=True)
    assert out.returncode == 0, out.stderr
    assert f"via: {CLAIM} COMPUTED_BY {MOTOR}" in out.stdout
    assert "(kant)" in out.stdout


def test_edge_hits_do_not_silence_the_too_broad_warning(atlas):
    # The calculation block contains function words; one shared word must
    # not make a broad search look precise.
    for word in ("the", "and", "with"):
        result = reader.finn(ROOT, word, "HEAD")
        assert any(t["trefftype"] == "kant" for t in result["treff"]), word
        assert result["for_bredt"] and result["raad"], word
    assert not reader.finn(ROOT, "entropy feedback", "HEAD")["for_bredt"]
