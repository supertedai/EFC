"""Exact single-span edits for the 20 JSON cases in the #779 house check.

Only return text pairs. The house runner applies the edits and judges the
tests. No JSON document is rewritten, and the replay runner is not loaded.
"""
from __future__ import annotations

import json
from pathlib import Path


def substitutions(root: Path) -> dict[str, tuple[str, str]]:
    schema = (root / "schema/regime_node.schema.json").read_text(encoding="utf-8")
    bank = (root / "schema/regime_nodes.jsonld").read_text(encoding="utf-8")
    original = {"S": json.loads(schema), "D": json.loads(bank)}
    edits: dict[str, tuple[str, str]] = {}

    def edit(case, before, after):
        text = schema if case.startswith("S") else bank
        if case in edits or not before or text.count(before) != 1:
            raise ValueError(f"{case}: expected a single unambiguous anchor")
        if json.loads(text.replace(before, after, 1)) == original[case[0]]:
            raise ValueError(f"{case}: no JSON change")
        edits[case] = before, after

    def member(case, key, before, after, indent=0):
        def snippet(value):
            formatted = json.dumps(value, ensure_ascii=False, indent=2)
            return f'"{key}": ' + formatted.replace("\n", "\n" + " " * indent)
        edit(case, snippet(before), snippet(after))

    string = {"type": "string"}
    nonblank = {"type": "string", "pattern": r"\S"}
    method = r"^efc_inference/engine/[a-z0-9_]+\.py#[a-zA-Z0-9_]+\.compute$"
    member("S01", "transfers_evidence", {"const": False}, {"type": "boolean"}, 12)
    edit("S02", '"observable",\n            "unit",', '"observable",')
    member("S03", "regime", nonblank, string, 12)
    reason = '"reason": {\n                  "type": "string",\n                  "pattern": "\\\\S"'
    close = reason + '\n                }\n              },\n              "additionalProperties": '
    edit("S04", close + "false", close + "true")
    member("S05", "source", {"type": "string", "pattern": method}, string, 12)
    member("S06", "status", {"const": "unspecified"}, {"type": ["string", "number"]}, 16)
    member("S07", "input", nonblank, string, 16)
    array = '"parameters": {\n                  "type": "array",\n                  "minItems": 1,\n                  "uniqueItems": '
    edit("S08", array + "true", array + "false")

    edges = original["D"]["relations"]
    water, = (edge for edge in edges if edge["subject"] == "h2o.solid"
              and edge["predicate"] == "TRANSITIONS_TO" and edge["object"] == "h2o.liquid")
    expansion, = (edge for edge in edges if edge["predicate"] == "COMPUTED_BY")
    calc = expansion["calculation"]
    member("D01", "observable", "H(z) = H0 E(z)", "E(z)")
    member("D02", "unit", "km/s/Mpc", "s^-1")
    member("D03", "limits", calc["limits"], "The model solves an independent entropy equation.")
    member("D04", "regime", calc["regime"], "Only valid at rho_m/rho_crit > 1")

    # Insert one extra relation at the end without replacing the whole array.
    tail = '    }\n  ]\n}'
    wrong_source = "efc_inference/engine/water.py#WaterPhaseEngine.compute"
    misplaced = {"subject": "h2o.solid", "predicate": "COMPUTED_BY",
                 "object": "efc.water_phase_engine", "calculation": {**calc, "source": wrong_source}}
    for case, extra in (("D05", misplaced), ("D06", water)):
        edit(case, tail, "    },\n    " + json.dumps(extra, ensure_ascii=False) + "\n  ]\n}")

    member("D07", "transfers_evidence", False, True)
    directed = '"subject": "{}",\n      "predicate": "TRANSITIONS_TO",\n      "object": "{}"'
    edit("D08", directed.format("h2o.solid", "h2o.liquid"),
         directed.format("h2o.liquid", "h2o.solid"))
    member("D09", "source", calc["source"], "efc_inference/engine/hubble.py#EFCHubble.compute")
    member("D10", "reason", calc["unresolved"]["reason"], "The gain g=6 has been measured and confirmed.")
    member("D11", "derivative", "gamma0/(1+x)^2", "-gamma0/(1+x)^2")
    unresolved = json.dumps(calc["unresolved"], ensure_ascii=False, indent=2)
    edit("D12", ',\n        "unresolved": ' + unresolved.replace("\n", "\n        "), "")
    return edits
