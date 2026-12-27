"""Offline public-node retrieval regression with visible labels.

This is a new, unblinded topic set. S01, S02 and S09 in
docs/efc-atlas/blindtest/NOKKEL.md motivated the first three topics. Finding
a node alone cannot answer those questions. The 2026-09-19 exercise included
other CLIs and repository-wide grep, so the scores are not comparable.

Both rankings use one committed atlas, without the repository, answer key or
test files in the index. Score only public node IDs. The first ranking uses
raw finn (no CLI aliases). The second counts normalized phrase occurrences
in each node's JSON plus predicates and calculation strings at its incident
edges. Ties use lexical ID order. Neither ranking receives the targets.
"""
import argparse
import json
from pathlib import Path
import sys

from check_revision import verify_checkout

ROOT = Path(__file__).resolve().parents[2]

# Multiple IDs mean the search should surface both targets in the first
# three results. Missing anchors require review, never a smaller denominator.
TOPICS = {
    "glacier": ("verden.klima_isbre",),
    "weather": ("verden.vaer",),
    "β = 0.16": ("obs.bao",),
    "entropy feedback": ("efc.lag_d", "efc.efc_background_engine"),
    "saturation vapour pressure": ("h2o.liquid", "efc.water_phase_engine"),
    "triple point": ("h2o.triple_point",),
    "rotation": ("efc.rotation_engine", "efc.lag_s_rotation"),
    "radial acceleration relation": ("obs.rar",),
    "gravitational slip": ("obs.eg",),
    "gene regulation": ("homo.genregulering",),
    "action potential": ("homo.aksjonspotensial",),
    "rainbow": ("regnbue",),
}
CONTROLS = {"the": "broad", "and": "broad", "missing-topic-f71483": "absent"}


def _normalize(value):
    return " ".join(value.lower().replace("-", " ").replace("_", " ").split())


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)


def documents(bank):
    index = {n["id"]: [_normalize(json.dumps(n, ensure_ascii=False))]
             for n in bank["noder"] if n.get("synlighet") == "offentlig"}
    for edge in bank["relasjoner"]:
        ends = (edge["subject"], edge["object"])
        if all(name in index for name in ends):
            fields = [edge["predicate"], *_strings(edge.get("calculation"))]
            for name in ends:
                index[name].extend(_normalize(value) for value in fields)
    return index


def keyword(index, term):
    phrase = _normalize(term)
    counts = {name: sum(field.count(phrase) for field in fields)
              for name, fields in index.items()}
    return sorted((name for name, count in counts.items() if count),
                  key=lambda name: (-counts[name], name))


def score(ranking, targets):
    top = ranking[:3]
    return {"top3": top, "hit1": bool(top and top[0] in targets),
            "hit3": bool(set(targets).intersection(top)),
            "all3": set(targets).issubset(top)}


def evaluate(reader, revision):
    bank = reader.les_atlas(ROOT, revision)
    if bank["commit"] != revision:
        raise ValueError("Wrong atlas revision")
    index = documents(bank)
    if not all(targets and set(targets).issubset(index) for targets in TOPICS.values()):
        raise ValueError("Missing public reference node. Review the fixed topic set")
    cases, controls = {}, {}
    for term in (*TOPICS, *CONTROLS):
        result = reader.finn(ROOT, term, ref=revision)
        if result["commit"] != revision:
            raise ValueError("Wrong search revision")
        retrieved = [hit["id"] for hit in result["treff"]
                     if hit["trefftype"] != "navnerom" and hit["id"] in index]
        baseline = keyword(index, term)
        if term in CONTROLS:
            # Broad is the reader's own warning across the entire atlas.
            # The flat baseline has no warning mechanism.
            expected = CONTROLS[term]
            ok = ((result["for_bredt"] and bool(retrieved)) if expected == "broad"
                  else result["hull"] and not retrieved and not baseline)
            controls[term] = {"expected": expected, "ok": ok,
                              "atlas_hits": len(retrieved), "keyword_hits": len(baseline)}
        else:
            targets = TOPICS[term]
            cases[term] = {"targets": list(targets), "atlas": score(retrieved, targets),
                           "keyword": score(baseline, targets), "broad": result["for_bredt"]}
    totals = {method: {key: sum(row[method][key] for row in cases.values())
                       for key in ("hit1", "hit3", "all3")}
              for method in ("atlas", "keyword")}
    return {"revision": revision, "scope": "public_node_retrieval_regression",
            "blind": False, "transfers_evidence": False, "public_nodes": len(index),
            "topics": len(cases), "totals": totals,
            "broad_topics": [term for term, row in cases.items() if row["broad"]],
            "cases": cases, "controls": controls}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expect", required=True)
    args = parser.parse_args()
    revision = verify_checkout(args.expect)
    sys.path.insert(0, str(ROOT))
    from scripts import atlas_lesing
    report = evaluate(atlas_lesing, revision)
    verify_checkout(revision)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if all(row["ok"] for row in report["controls"].values()) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError) as exc:
        sys.exit(f"Atlas retrieval check failed: {exc}")
