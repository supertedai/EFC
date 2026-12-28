#!/usr/bin/env python3
"""MCP-06 t_0009520b — K1–K3: measured values for the conflict note.

Pinned module: docs/papers/efc/jwst_hmf_prereg_v4/src/jwst_hmf_prereg_v4.py
sha256 f4f30417e724a02d4db29d1c1931939dd0a835f4dd7dffa026fc344e997b3f53
Input table: N2 table_A_B_108.csv (sha256 e7a45c5b...e450), copied beside this script.
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import interp1d

HERE = Path(__file__).resolve().parent
REPO = Path("/opt/agent-work/EFC/.worktrees/t_0009520b")
MODPATH = REPO / "docs/papers/efc/jwst_hmf_prereg_v4/src/jwst_hmf_prereg_v4.py"
N2CSV = HERE / "table_A_B_108.csv"

sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha(MODPATH) == "f4f30417e724a02d4db29d1c1931939dd0a835f4dd7dffa026fc344e997b3f53"
sys.path.insert(0, str(MODPATH.parent))
import jwst_hmf_prereg_v4 as v4  # noqa: E402

out = {"hashes": {"module": sha(MODPATH), "n2_csv": sha(N2CSV)}}

# ---------- K1: shipped path (common norm, B) vs A, at z=7 ----------
aB, D_B = v4.compute_growth()            # shipped: norm = LCDM D(1)
aA, D_L = v4.compute_growth(B=0.0)
D_B_at1 = float(D_B[-1])
D_A = D_B / D_B[-1]                      # convention A: own D(1)=1
D_L = D_L / D_L[-1]
fB = interp1d(aB, D_B, kind="cubic")
fL = interp1d(aA, D_L, kind="cubic")
fA = interp1d(aB, D_A, kind="cubic")
Pk = v4.calibrate_Pk_norm()

z = 7.0
a = 1.0 / (1.0 + z)
DB, DL, DA = float(fB(a)), float(fL(a)), float(fA(a))
out["K1"] = {
    "D_EFC_B_at_1": D_B_at1,
    "z7_D_EFC_B": DB, "z7_D_LCDM": DL, "z7_D_EFC_A": DA,
    "z7_D_B_over_L": DB / DL, "z7_D_A_over_L": DA / DL,
    "dn_dlnM_ratios_at_logM_11": {},
    "dn_dlnM_ratios_at_demo_grid_10.9483": {},
}
for lm, key in ((11.0, "dn_dlnM_ratios_at_logM_11"), (10.948275862068966, "dn_dlnM_ratios_at_demo_grid_10.9483")):
    M = 10.0 ** lm
    for presc in ("PS", "ST", "Tinker"):
        vL = v4.dndlnM(M, z, DL, Pk, presc)
        vB = v4.dndlnM(M, z, DB, Pk, presc)
        vA = v4.dndlnM(M, z, DA, Pk, presc)
        out["K1"][key][presc] = {"B_over_L": vB / vL, "A_over_L": vA / vL}

# dense lnM grid (same construction as N2)
lnM = np.linspace(np.log(1e8), np.log(1e18), 4001)
sig0 = np.array([v4.sigma_M(np.exp(x), 1.0, Pk) for x in lnM])
dlns0 = np.gradient(np.log(sig0), lnM[1] - lnM[0])
thr = [np.log(10 ** lm) for lm in [8.5, 9.0, 9.3, 9.5, 10.0, 10.5, 11.0]]
ev = np.unique(np.concatenate([lnM, thr]))
s0 = np.interp(ev, lnM, sig0)
dl = np.interp(ev, lnM, dlns0)


def dn(D, presc, zz):
    s = D * s0
    if presc == "PS":
        fv = v4.f_PS(s)
    elif presc == "ST":
        fv = v4.f_ST(s)
    else:
        fv = np.array([v4.f_Tinker(float(v), zz) for v in s])
    return v4.RHO_M0 / np.exp(ev) * fv * (-dl)


def cum(vals, lmstar):
    x0 = np.log(10 ** lmstar)
    sel = (ev >= x0) & (ev <= np.log(1e16))
    return float(np.trapezoid(vals[sel], ev[sel]))


# cumulative at z=7, logM*=11 (checks the card's 0.076)
out["K1"]["n_gt_1e11_z7"] = {}
for presc in ("PS", "ST", "Tinker"):
    cL = cum(dn(DL, presc, z), 11.0)
    cB = cum(dn(DB, presc, z), 11.0)
    cA = cum(dn(DA, presc, z), 11.0)
    out["K1"]["n_gt_1e11_z7"][presc] = {"LCDM": cL, "B_over_L": cB / cL, "A_over_L": cA / cL}

# ---------- K2: threshold sensitivity at logM*=9.0, z=8 and 9 ----------
out["K2"] = {}
for zz in (8.0, 9.0):
    az = 1.0 / (1.0 + zz)
    DzB, DzL, DzA = float(fB(az)), float(fL(az)), float(fA(az))
    out["K2"][str(zz)] = {}
    for presc in ("PS", "ST", "Tinker"):
        vB = dn(DzB, presc, zz)
        vL = dn(DzL, presc, zz)
        vA = dn(DzA, presc, zz)
        baseL = cum(vL, 9.0)
        baseA = cum(vA, 9.0)
        item = {"ratio_A": baseA / baseL, "ratio_B": cum(vB, 9.0) / baseL, "shift": {}}
        for d in (0.17, 0.24, 0.30):
            item["shift"][str(d)] = {
                "LCDM_factor": cum(vL, 9.0 + d) / baseL,
                "EFC_A_factor": cum(vA, 9.0 + d) / baseA,
            }
        out["K2"][str(zz)][presc] = item

# ---------- K3: reproduce the card's quoted numbers from N2 CSV ----------
rows = list(csv.DictReader(open(N2CSV)))
rA = [float(r["ratio_A"]) for r in rows]
rB = [float(r["ratio_B"]) for r in rows]
out["K3"] = {
    "n_rows": len(rows),
    "ratio_A_min": min(rA), "ratio_A_max": max(rA),
    "ratio_B_min": min(rB), "ratio_B_max": max(rB),
    "deficit_B_max_factor": 1.0 / min(rB),
    "deficit_B_max_dex": -np.log10(min(rB)),
    "deficit_B_min_factor": 1.0 / max(rB),
    "z7_range_A": {},
    "z12_range_A": {},
    "logM9_z8_9_A": {},
    "logM9_z7_9_A": {},
    "z7_logM11": {},
}
for presc in ("PS", "ST", "Tinker"):
    sub = [r for r in rows if r["prescription"] == presc]
    z7 = [float(r["ratio_A"]) for r in sub if r["z"] == "7.0"]
    z12 = [float(r["ratio_A"]) for r in sub if r["z"] == "12.0"]
    out["K3"]["z7_range_A"][presc] = [min(z7), max(z7)]
    out["K3"]["z12_range_A"][presc] = [min(z12), max(z12)]
    m8 = [r for r in sub if r["z"] == "8.0" and r["log10_Mstar"] == "9.0"][0]
    m9 = [r for r in sub if r["z"] == "9.0" and r["log10_Mstar"] == "9.0"][0]
    out["K3"]["logM9_z8_9_A"][presc] = {"z8": float(m8["ratio_A"]), "z9": float(m9["ratio_A"])}
    m7 = [r for r in sub if r["z"] == "7.0" and r["log10_Mstar"] == "9.0"][0]
    out["K3"]["logM9_z7_9_A"][presc] = {"z7": float(m7["ratio_A"]), "z8": float(m8["ratio_A"]), "z9": float(m9["ratio_A"])}
    w = [r for r in sub if r["z"] == "7.0" and r["log10_Mstar"] == "11.0"][0]
    out["K3"]["z7_logM11"][presc] = {"ratio_A": float(w["ratio_A"]), "ratio_B": float(w["ratio_B"])}

out["K3"]["logM9_z8_9_A_all"] = [float(r["ratio_A"]) for r in rows
                                 if r["z"] in ("8.0", "9.0") and r["log10_Mstar"] == "9.0"]
out["K3"]["logM9_z7_9_A_all"] = [float(r["ratio_A"]) for r in rows
                                 if r["z"] in ("7.0", "8.0", "9.0") and r["log10_Mstar"] == "9.0"]

with open(HERE / "results.json", "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out, indent=1))
