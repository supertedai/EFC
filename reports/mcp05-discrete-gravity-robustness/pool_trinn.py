#!/usr/bin/env python3
"""Run one MCP-05 robustness stage as a compute-pool job (Hetzner ADR-132).

The stage scripts take no arguments and write their result JSON into the
current directory. The pool node keeps only stdout, so this wrapper:

1. runs the chosen stage in a fresh temporary directory (nothing is written
   into the fetched code tree),
2. reads the JSON file the stage wrote, and
3. prints it as one ``RESULTAT_JSON {...}`` line, which the pool delivers
   back to whoever ordered the job, followed by the tail of the stage's own
   log (the pool keeps only the end of stdout).

Usage (the pool builds this argv from ``regnepool/manifest.json``):

    pool_trinn.py --trinn s4_convergence

The stages, their physics and their numbers are unchanged. This file only
moves the output from a file to stdout.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import runpy
import sys
import tempfile
import time
from pathlib import Path

HER = Path(__file__).resolve().parent
LOGGHALE = 4000      # chars of the stage's own log printed after RESULTAT_JSON

# stage name -> (script, the JSON file that script writes)
TRINN = {
    "validate":          ("validate.py",          "results_validation.json"),
    "s1_s2":             ("s1_s2.py",             "results_s1_s2.json"),
    "s2c_fixed_h":       ("s2c_fixed_h.py",       "results_s2c_fixed_h.json"),
    "s3_bc_source":      ("s3_bc_source.py",      "results_s3_bc_source.json"),
    "s3b_p_variants":    ("s3b_p_variants.py",    "results_s3b_p_variants.json"),
    "s4_convergence":    ("s4_convergence.py",    "results_s4_convergence.json"),
    "s4b_p_convergence": ("s4b_p_convergence.py", "results_s4b_p_convergence.json"),
    "s6c_fine":          ("s6c_fine.py",          "results_s6c_fine.json"),
    "s6d_record":        ("s6d_record.py",        "results_s6_mass.json"),
    "s7_scale":          ("s7_scale.py",          "results_s7_scale.json"),
}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--trinn", required=True, choices=sorted(TRINN))
    a = ap.parse_args(argv)
    skript, utfil = TRINN[a.trinn]
    sti = HER / skript
    # The fetched code tree is a shared, hash-verified cache on the node:
    # write nothing into it, not even __pycache__ (review round 1).
    sys.dont_write_bytecode = True

    # The stages put their own directory on sys.path (aqual3d, common); this
    # makes the wrapper independent of that.
    if str(HER) not in sys.path:
        sys.path.insert(0, str(HER))

    t0 = time.time()
    fra = os.getcwd()
    with tempfile.TemporaryDirectory(prefix=f"mcp05-{a.trinn}-") as tmp:
        os.chdir(tmp)
        try:
            logg = io.StringIO()
            try:
                with contextlib.redirect_stdout(logg):
                    runpy.run_path(str(sti), run_name="__main__")
            except SystemExit as e:
                if e.code not in (None, 0):
                    sys.stdout.write(logg.getvalue())
                    print(f"!! {skript} exited with {e.code}", file=sys.stderr)
                    return e.code if isinstance(e.code, int) else 1
            except BaseException:
                sys.stdout.write(logg.getvalue())
                raise
            fil = Path(tmp) / utfil
            if not fil.is_file():
                sys.stdout.write(logg.getvalue())
                print(f"!! {skript} wrote no {utfil}", file=sys.stderr)
                return 3
            resultat = json.loads(fil.read_text(encoding="utf-8"))
        finally:
            os.chdir(fra)

    print("RESULTAT_JSON " + json.dumps({
        "trinn": a.trinn,
        "skript": f"reports/mcp05-discrete-gravity-robustness/{skript}",
        "fil": utfil,
        "sekunder": round(time.time() - t0, 1),
        "resultat": resultat,
    }, separators=(",", ":")))
    # The pool keeps the last 6000 chars of stdout. The JSON line can be far
    # longer, so the stage's own log goes AFTER it, where that tail sees it.
    # NaN in the stages' JSON is passed through as Python's json writes it
    # (the pool reads it; a strict JSON reader does not) — see README.
    hale = logg.getvalue()[-LOGGHALE:]
    print("--- stage log (tail) ---")
    sys.stdout.write(hale if hale.endswith("\n") or not hale else hale + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
