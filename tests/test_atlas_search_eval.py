"""Retrieval tests evaluate ranked public IDs, separately from evidence."""
import json
from pathlib import Path
import subprocess
import sys

import pytest

from scripts import atlas_lesing

ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / "reports/atlas-779"


@pytest.fixture
def evaluator(monkeypatch):
    monkeypatch.syspath_prepend(str(SUITE))
    import search_eval
    return search_eval


def test_title_only_breaks_word_ties_after_visibility(monkeypatch):
    def node(name, title, public=True):
        return {"id": name, "synlighet": "offentlig" if public else "intern",
                "regime": {"name": title}, "mention": "zircon quartz"}

    bank = {"noder": [node("a", "quartz"), node("b", "zirconium"),
                      node("c", "zircon bearing"), node("d", "Zircon"),
                      node("e", "zircon", False), node("f.zircon", "quartz")],
            "relasjoner": [], "commit": "abc", "kilde": "fixture"}
    monkeypatch.setattr(atlas_lesing, "les_atlas", lambda *args, **kw: bank)
    monkeypatch.setattr(atlas_lesing, "_dekning", lambda *args: {})
    monkeypatch.setattr(atlas_lesing, "_navnerom", lambda *args: [])

    def query():
        return atlas_lesing.finn(ROOT, "zircon", ref="abc")

    result = query()
    assert [t["id"] for t in result["treff"]] == ["f.zircon", "d", "c", "a", "b", "e"]
    assert [t["trefftype"] for t in result["treff"]] == ["id"] + ["ord"] * 5
    bank["noder"] = [node(str(i), "zircon") for i in range(25)]
    assert query()["for_bredt"]


def test_keyword_counts_calculation_text_but_skips_keys_notes_and_private_nodes(evaluator):
    bank = {"noder": [{"id": name, "synlighet": "offentlig"} for name in "zbc"]
            + [{"id": "hidden", "synlighet": "intern", "body": "one two"}],
            "relasjoner": [{"subject": "b", "object": "c", "predicate": "COMPUTED_BY",
                            "calculation": {"ignored": ["one", "two", "ONE-TWO"]},
                            "note": "commentary"}]}
    index = evaluator.documents(bank)
    assert set(index) == {"z", "b", "c"}
    assert evaluator.keyword(index, "one two") == ["b", "c"]
    assert evaluator.keyword(index, "ignored") == evaluator.keyword(index, "commentary") == []
    assert evaluator.keyword(index, "two one") == []
    bank["noder"][0].update(body="one_two one two")
    assert evaluator.keyword(evaluator.documents(bank), "one two") == ["z", "b", "c"]


@pytest.mark.parametrize("query", ["triple point", "triple_point", "triple-point"])
def test_multiword_id_outweighs_a_reference_on_an_edge(query):
    first = atlas_lesing.finn(ROOT, query, ref="HEAD")["treff"][0]
    assert (first["id"], first["trefftype"]) == ("h2o.triple_point", "id")


def test_partial_and_missing_hits_remain_visible(evaluator):
    targets = ["b", "d"]
    assert evaluator.score(["a", "b", "c", "d"], targets) == {
        "top3": ["a", "b", "c"], "hit1": False, "hit3": True, "all3": False}
    assert evaluator.score([], targets) == {
        "top3": [], "hit1": False, "hit3": False, "all3": False}


def test_no_mixed_revisions_or_silent_removal_of_targets(monkeypatch, evaluator):
    bank = {"noder": [], "relasjoner": [], "commit": "a"}
    monkeypatch.setattr(atlas_lesing, "les_atlas", lambda *a: bank)
    with pytest.raises(ValueError, match="revision"):
        evaluator.evaluate(atlas_lesing, "b")
    with pytest.raises(ValueError, match="reference node"):
        evaluator.evaluate(atlas_lesing, "a")
    bank["noder"] = [{"id": name, "synlighet": "offentlig"}
                     for names in evaluator.TOPICS.values() for name in names]
    monkeypatch.setattr(atlas_lesing, "finn", lambda *a, **k: {"commit": "b"})
    with pytest.raises(ValueError, match="search revision"):
        evaluator.evaluate(atlas_lesing, "a")


def test_regression_report(evaluator):
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    report = evaluator.evaluate(atlas_lesing, revision)
    assert report["revision"] == revision
    assert report["blind"] is report["transfers_evidence"] is False
    assert report["topics"] == len(report["cases"]) == 12
    assert len(report["controls"]) == 3
    assert all(c["ok"] for c in report["controls"].values())
    cases = report["cases"]
    assert cases["entropy feedback"]["atlas"]["all3"]
    assert cases["entropy feedback"]["keyword"]["all3"]
    for term in ("glacier", "weather", "triple point", "rainbow", "radial acceleration relation"):
        assert cases[term]["atlas"]["hit1"]
    assert report["broad_topics"] == [term for term, row in cases.items() if row["broad"]]
    for method in ("atlas", "keyword"):
        assert report["totals"][method]["hit1"] == sum(
            bool(row[method]["top3"]) and row[method]["top3"][0] in row["targets"]
            for row in cases.values())
    for node in atlas_lesing.les_atlas(ROOT, revision)["noder"]:
        if node.get("synlighet") != "offentlig":
            assert json.dumps(node["id"]) not in json.dumps(report)


def test_unreviewed_revision_fails_before_search():
    result = subprocess.run([sys.executable, "-B", str(SUITE / "search_eval.py"),
                             "--expect", "0" * 40], capture_output=True, text=True)
    assert result.returncode == 1 and "reviewed full commit ID" in result.stderr
    assert not result.stdout
