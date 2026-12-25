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
    args = parser.parse_args()
    revision = verify_checkout(args.expect)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(ROOT / "scripts/maintenance"))
    import efc_atlas_check_engines as engines

    bank = engines.convention.les_atlas(ROOT)
    sync = engines.sync.avvik(engines.sync.ATLAS.read_text(encoding="utf-8"))
    if sync:
        raise ValueError(f"Atlas and runtime differ at {sorted(sync)}")
    report = engines.check_engines(bank)
    if any(r["transfers_evidence"] is not False
           for r in (*report["bridges"].values(), *report["calculations"])):
        raise ValueError("Engine checks must never transfer evidence")
    verify_checkout(revision)
    print(json.dumps({"revision": revision, "nodes": len(bank["nodes"]),
                      "relations": len(bank["relations"]), **report},
                     ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Atlas revision check failed: {exc}")
