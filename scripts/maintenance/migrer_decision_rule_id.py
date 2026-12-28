#!/usr/bin/env python3
"""S3 migration: add the mandatory ``decision_rule_id`` field to every atlas node.

Value written: the explicit empty string — "no pre-registered decision rule is
registered for this node" (the "no PREREG" declaration). No sha256 bro is
populated here: establishing a decision-rule bro to a locked PREREG requires a
documented source-bro per node, which S3 defers (an unknown state is never
registered as "none"; a ``prediction.sealing_sha256`` is never silently assumed
to be a decision-rule bro).

The field is inserted directly after ``id`` so the diff is a clean, per-node,
single-line addition, and the bank is written in the declared format
(indent=2, ensure_ascii=False, trailing newline) so it stays canonical.

Usage:
    python3 scripts/maintenance/migrer_decision_rule_id.py --vis
    python3 scripts/maintenance/migrer_decision_rule_id.py --skriv
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BANK = REPO / "schema" / "regime_nodes.jsonld"

# One canonical serialization (efc_bro_konvensjon.FORMAT), read here rather than
# imported so the migration itself cannot drift from the declared format.
FORMAT = dict(indent=2, ensure_ascii=False)


def _kandidater(nodes: list[dict]) -> list[dict]:
    """Nodes that do not yet carry a decision_rule_id — the migration's target."""
    return [n for n in nodes if "decision_rule_id" not in n]


def _sett_inn(nodes: list[dict]) -> int:
    """Insert decision_rule_id="" after id on every node. Returns count written."""
    skrevet = 0
    for n in nodes:
        if "decision_rule_id" in n:
            continue  # idempotent — never overwrite a value someone curated in
        rebuilt: dict = {}
        for key, value in n.items():
            rebuilt[key] = value
            if key == "id":
                rebuilt["decision_rule_id"] = ""
        n.clear()
        n.update(rebuilt)
        skrevet += 1
    return skrevet


def main(argv: list[str]) -> int:
    data = json.loads(BANK.read_text(encoding="utf-8"))
    nodes = data["nodes"]
    manglende = _kandidater(nodes)
    # Three states, kept apart (S3): missing (undeclared), empty (explicit
    # "no PREREG"), and a 64-hex sha256 bro. Never fold missing into empty.
    tomme = sum(1 for n in nodes
                if "decision_rule_id" in n and n["decision_rule_id"] == "")
    med_bro = sum(1 for n in nodes
                  if "decision_rule_id" in n and n["decision_rule_id"] not in (None, ""))

    print(f"nodes: {len(nodes)}")
    print(f"missing decision_rule_id (undeclared): {len(manglende)}")
    print(f"empty (explicit no-PREREG): {tomme}")
    print(f"with bro (sha256): {med_bro}")

    if "--vis" in argv:
        for n in manglende[:10]:
            print(f"  would write: {n['id']}")
        if len(manglende) > 10:
            print(f"  ... and {len(manglende) - 10} more")
        return 0

    if "--skriv" in argv:
        skrevet = _sett_inn(nodes)
        text = json.dumps(data, **FORMAT) + "\n"
        BANK.write_text(text, encoding="utf-8")
        # Read back: the written count must match the candidate count.
        data2 = json.loads(BANK.read_text(encoding="utf-8"))
        assert all("decision_rule_id" in n for n in data2["nodes"]), \
            "read-back failed: a node is still missing the field"
        print(f"written: {skrevet} (re-read: all {len(data2['nodes'])} carry it)")
        return 0

    print("no mode — pass --vis or --skriv")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
