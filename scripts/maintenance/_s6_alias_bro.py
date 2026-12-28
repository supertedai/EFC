#!/usr/bin/env python3
"""S6 (t_f22d6367) — write the id-bro `alias` onto the observation nodes.

ONE-TIME register edit: for each observation node (obs.*) the phenomenon id it
observes is written as `alias: [<id>]`, right after `id`. The mapping is the
curated node↔phenomenon table from the phenomenon surface
(docs/validation-ledger/data/atlas.json → phenomena) — existing ids only, no
reclassification, no forced 1:1. Phenomena with no observation node stay
unmapped.

The file stands in the declared format (indent=2, ensure_ascii=False, trailing
newline) — see scripts/maintenance/efc_bro_konvensjon.FORMAT and the format
guard in efc_bro_synk.py. This script rewrites through that SAME form so the
guard stays green.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROT = Path(__file__).resolve().parents[2]
ATLAS = ROT / "schema" / "regime_nodes.jsonld"

#: node id -> phenomenon id (curated, existing ids from the phenomenon surface).
BRO = {
    "obs.bao": "BAO_scale",
    "obs.bbn": "BBN_abundances",
    "obs.cmb_tt": "CMB_acoustic_peaks",
    "obs.cmb_lensing": "CMB_lensing",
    "obs.eg": "EG_statistic",
    "obs.fsigma8": "sigma8_growth",
    "obs.s8": "S8_tension",
    "obs.isw": "ISW_cross_correlation",
    "obs.ksz": "kSZ_velocity",
    "obs.cluster_mass": "cluster_scaling",
    "obs.cluster_hmf": "halo_mass_function",
    "obs.rar": "RAR",
    "obs.bullet": "bullet_dkappa",
    "obs.satellites": "missing_satellites",
    "obs.jwst_ems": "early_structure_JWST",
    "obs.gw_ct": "gravitational_wave_speed",
    "obs.pta_gwb": "PTA_gwb",
    "obs.h0_tension": "H0_tension",
    "obs.w0wa": "w0wa_preference",
    "obs.cc": "vacuum_energy_problem",
}


def main() -> int:
    data = json.loads(ATLAS.read_text(encoding="utf-8"))
    noder = data["nodes"]
    by_id = {n["id"]: n for n in noder}
    endret = 0
    for nid, pid in sorted(BRO.items()):
        node = by_id.get(nid)
        if node is None:
            raise SystemExit(f"{nid}: node missing from the atlas — no write")
        if "alias" in node:
            raise SystemExit(f"{nid}: already carries alias — refusing to overwrite")
        # Insert right after `id`, preserving the rest of the key order.
        ny = {"id": node["id"], "alias": [pid]}
        for k, v in node.items():
            if k == "id":
                continue
            ny[k] = v
        by_id[nid] = ny
        endret += 1

    data["nodes"] = [by_id[n["id"]] for n in noder]
    out = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    ATLAS.write_text(out, encoding="utf-8")
    print(f"wrote {endret} alias entries to {ATLAS.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
