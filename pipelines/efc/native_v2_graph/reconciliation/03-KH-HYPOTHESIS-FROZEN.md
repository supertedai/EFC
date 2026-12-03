# K(h) ≈ 1/√f_h — PREDICTION FROZEN 2026-12-03T20:01Z

**Frozen before any N=41 legacy cell existed.** Verified at `2026-12-03T20:01:06Z`:
`ls matrix_*legacy_continuum_N41.json` → *none*. The N=41 comparison below is therefore
**prospective**, not retrospective.

## Hypothesis

The legacy source samples a continuum density on nodes with `r < r_s = 2`, so the field
carries `M_field = M·f_h` where

```
f_h = n_src · h³ / (4/3 π r_s³)
```

In the deep-AQUAL regime `g ∝ √M`, so the normalised/legacy ratio should follow

```
K(h) ≈ 1/√f_h
```

This is a **secondary, exploratory hypothesis**. It does not replace the frozen source factor,
does not change any protocol tolerance, and is not a closing gate.

## Geometric input (computed, independent of any solver run)

| N | h = 20/(N−1) | n_src (r<2) | f_h | K_pred = 1/√f_h |
|---|---|---|---|---|
| 21 | 1.000000 | 27 | 0.805721859 | 1.114056694 |
| 31 | 0.666667 | 105 | 0.928404262 | 1.037843397 |
| **41** | **0.500000** | **251** | **0.936278689** | **1.033468945** |

## Pre-registered prediction for N=41

```
K_41 = 1.033469   (measured source factor should be edge_normalized_O2 / edge_legacy_O2)
```

## Calibration against the two already-measured points

| N | K_pred | K_measured | deviation |
|---|---|---|---|
| 21 | 1.114057 | 1.136837 | +2.04 % |
| 31 | 1.037843 | 1.045420 | +0.73 % |

The measured values were already known when this file was written — those two rows are **retrospective**
calibration, stated as such. Only the N=41 row is prospective.

## Classification rule, fixed now

Report the measured N=41 factor and its deviation from `K_41` before any commentary, then classify:

- **supported at this N** if `|dev| ≤ 3 %` — consistent with the two calibration points (0.7–2.0 %);
- **not supported** if `|dev| > 3 %`.

The 3 % band is a descriptive criterion for this secondary analysis, chosen at freeze time; it is not a
protocol tolerance and must not be retro-fitted.

## What would count against the hypothesis

A failure would not merely be numerical: if the deviation grows systematically rather than staying at the
2 % level, the √-scaling ansatz is an incomplete description of the source effect under the actual
operator and boundary conditions. That must then be recorded as an open question, not repaired by
adjusting the exponent or prefactor.
