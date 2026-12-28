#!/usr/bin/env python3
"""Independent re-measure of the reference-implementation convention-B path.

Reads the v4 module at bbe78fc0 (sha256 f4f30417...) from the N2 archive.
Computes for z=7:
  - dn/dlnM ratio EFC(B)/LCDM at logM=11.0 and at the demo's nearest grid point
  - cumulative n(>M*) ratio EFC(B)/LCDM and EFC(A)/LCDM at logM*=11.0
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import interp1d

MOD = Path("/workspace/tmp/mcp06/BEVIS-t_403b712c-analyse/mcp06_n2_t_403b712c/jwst_hmf_prereg_v4_bbe78fc0.py")
print("module sha256:", hashlib.sha256(MOD.read_bytes()).hexdigest())
sys.path.insert(0, str(MOD.parent))
import jwst_hmf_prereg_v4_bbe78fc0 as v4  # noqa: E402

aB, D_B = v4.compute_growth()             # shipped path: common norm (B)
aA, D_raw = v4.compute_growth(B=0.0)      # LCDM path (same common norm)
aA2, _ = v4.compute_growth()              # to get raw EFC
# Recover raw EFC and A-normalised EFC:
# D_B = D_EFC_raw / D_LCDM(1); D_A = D_EFC_raw / D_EFC_raw(1) = D_B / D_B[-1]
D_A = D_B / D_B[-1]
fB = interp1d(aB, D_B, kind="cubic")
fL = interp1d(aA, D_raw, kind="cubic")
fA = interp1d(aB, D_A, kind="cubic")
Pk = v4.calibrate_Pk_norm()

z = 7.0
a = 1.0 / (1.0 + z)
DB, DL, DA = float(fB(a)), float(fL(a)), float(fA(a))
print(f"z=7 D_B={DB:.6f} D_L={DL:.6f} D_A={DA:.6f}  D_B/D_L={DB/DL:.6f}")

for lm in (10.948275862068966, 11.0):
    M = 10.0 ** lm
    for presc in ("PS", "ST", "Tinker"):
        vL = v4.dndlnM(M, z, DL, Pk, presc)
        vB = v4.dndlnM(M, z, DB, Pk, presc)
        vA = v4.dndlnM(M, z, DA, Pk, presc)
        print(f"  dn/dlnM logM={lm:.4f} {presc}: B/L ratio={vB/vL:.4f}  A/L={vA/vL:.4f}")

# cumulative on dense grid (same construction as N2)
lnM = np.linspace(np.log(1e8), np.log(1e18), 4001)
sig0 = np.array([v4.sigma_M(np.exp(x), 1.0, Pk) for x in lnM])
dlns0 = np.gradient(np.log(sig0), lnM[1] - lnM[0])
thr = [np.log(10 ** lm) for lm in [8.5, 9.0, 9.5, 10.0, 10.5, 11.0]]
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


for lm in (8.5, 9.0, 11.0):
    for presc in ("PS", "ST", "Tinker"):
        cL = cum(dn(DL, presc, z), lm)
        cB = cum(dn(DB, presc, z), lm)
        cA = cum(dn(DA, presc, z), lm)
        print(f"  n(>10^{lm}) {presc}: LCDM={cL:.5e}  B/L={cB/cL:.4f}  A/L={cA/cL:.4f}")
