# K(h) ≈ 1/√f_h — RESULT (appended after the frozen prediction)

Frozen prediction: `03-KH-HYPOTHESIS-FROZEN.md`, written `2026-12-03T20:01:06Z`, committed `0f4acabf`,
with no N=41 legacy cell present (`ls` → none). The N=41 row below is therefore **prospective**.
The frozen file is not edited.

## Measured

| N | f_h | K_pred = 1/√f_h | K_measured | deviation |
|---|---|---|---|---|
| 21 | 0.805722 | 1.114057 | 1.136837 | +2.04 % (retrospective calibration) |
| 31 | 0.928404 | 1.037843 | 1.045420 | +0.73 % (retrospective calibration) |
| **41** | **0.936279** | **1.033469** | **1.040190** | **+0.65 % (prospective)** |

N=41 cells: `matrix_edge_legacy_continuum_N41.json` written `20:04:27Z`, `K = edge_normalized_O2 / edge_legacy_O2`
= `1.382457 / 1.329043`. Classification under the pre-registered 3 % band: **supported at this N**.

## What the series shows

The deviation is small at all three resolutions and **shrinks monotonically** (2.04 → 0.73 → 0.65 %).
No exponent, prefactor or tolerance was fitted. The source factor is therefore not an independent empirical
constant: to the precision measured here, it is fixed by the discretised source mass `M·f_h` through the
deep-AQUAL √-scaling.

## Bounds — what this does not establish

- It is a **secondary, exploratory** result, not a protocol gate and not a structural derivation.
- A 2 % residual remains; the ansatz is an approximation under the actual operator and boundary conditions,
  and the residual is not explained here.
- It says nothing about the operator gap, the geometry axis, or any physical EFC-C claim.

## Operator axis at N=41 (normalized cells, fixed domain 20, h = 0.5)

edge `1.382457`, face `1.175781` → **+17.58 %**. The legacy-source face cell for N=41 was still running when
this note was written; the legacy operator series is completed from that cell when it lands.
