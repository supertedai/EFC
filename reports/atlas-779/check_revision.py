"""Read and run the atlas in an already reviewed, isolated, clean Git checkout.

No fetch, dependency installation, data download, production service or evidence
write. Output is JSON. A successful run may contain blocked engine interfaces.
"""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()


def verify_checkout(expected):
    if not re.fullmatch("[0-9a-f]{40}", expected) or git("rev-parse", "HEAD") != expected:
        raise ValueError("Expected the reviewed full commit ID at HEAD")
    if git("status", "--porcelain", "--untracked-files=normal"):
        raise ValueError("Use a clean isolated checkout")
    return expected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expect", required=True, help="Reviewed full commit ID")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--emne", help="Find a topic without calculating anything")
    mode.add_argument("--node", help="Inspect one node and its checked capability")
    mode.add_argument("--compare", action="store_true", help="Compare with published historical reference values")
    mode.add_argument("--review", action="store_true", help="Run and explain the routing decision for every engine")
    parser.add_argument("--values", nargs="+", help="Coordinates for a declared calculation")
    parser.add_argument("--input-unit", help="K for temperature or 1 for redshift")
    parser.add_argument("--preview-water", action="store_true",
                        help="Exercise the undeclared water candidate in isolation")
    args = parser.parse_args()
    if (args.preview_water or args.values is not None or args.input_unit is not None) and not args.node:
        parser.error("a calculation requires --node")
    revision = verify_checkout(args.expect)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(ROOT / "scripts/maintenance"))
    sys.path.insert(0, str(ROOT))
    if args.emne is not None:
        from scripts import atlas_lesing
        aliases = {"tilbakekobling": "feedback", "entropitilbakekobling": "entropy feedback"}
        term = aliases.get(args.emne.strip().casefold(), args.emne)
        lookup = atlas_lesing.finn(ROOT, term, ref=revision)
        verify_checkout(revision)
        print(json.dumps(dict(query=args.emne, search=lookup, execution="not_run",
                              transfers_evidence=False, revision=revision), ensure_ascii=False))
        return

    from scripts.maintenance import efc_atlas_check_engines as engines, efc_atlas_routes as routes

    bank = engines.convention.les_atlas(ROOT)
    sync = engines.sync.avvik(engines.sync.ATLAS.read_text(encoding="utf-8"))
    if sync:
        raise ValueError(f"Atlas and runtime differ at {sorted(sync)}")
    if args.compare:
        from scripts.maintenance.atlas_compare import compare
        report = {"comparisons": compare(bank, revision)}
    elif args.review:
        from scripts.maintenance.atlas_review import review
        report = {"decisions": review(routes.inventory(bank))}
    else:
        report = (routes.inspect_node(bank, args.node, args.values, args.input_unit, preview_water=args.preview_water)
                  if args.node is not None else routes.inventory(bank))
    verify_checkout(revision)
    print(json.dumps({"revision": revision, "nodes": len(bank["nodes"]),
                      "relations": len(bank["relations"]), **report},
                     ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Atlas revision check failed: {exc}")
