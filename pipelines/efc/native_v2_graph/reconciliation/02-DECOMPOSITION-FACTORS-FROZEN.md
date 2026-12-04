# Decomposition factors — FROZEN 2026-12-03

**Frozen before the missing `legacy_continuum` runs at N=31 and N=41 exist.**
These factors may be used for an *exploratory* prediction check; they are not a protocol gate,
not a new tolerance, and not a structural derivation. No factor may be re-fitted after the
missing runs are seen.

## What is frozen

At **N=21**, cubic mask, inclusive window (bins 5.5, 6.5, 7.5), all read from the stored artifacts:

| Step | Quantity | Value | Definition |
|---|---|---|---|
| Base | `C` edge-μ, legacy-continuum source, O1 (legacy observable) | **2.4286610670** | `matrix_edge_legacy_continuum_N21.json`, O1 |
| ×1 | Observable convention O2/O1 | **0.5000000000** | same cell, O2 ÷ O1 (measured ratio exactly 2.0) |
| ×2 | Source normalisation | **1.1368372360** | edge, normalized O2 ÷ edge, legacy-continuum O2 |
| ×3 | Operator (face/edge) | **0.8535397565** | face, normalized O2 ÷ edge, normalized O2 |
| Result | Product | **1.1783083625** | = measured face/normalized/O2 at N=21 |

**Residual against the KT6 reference (`C_KT6,face` = 1.161688, variant D, N=21): +1.431 %.**

## What this is, and what it is not

- It is a **bookkeeping identity in the design's own axes**: each factor is measured from a stored
  cell, so the product reproduces the measured face cell exactly (difference 0.0e+00). That is
  arithmetic, not an independent prediction.
- It is **not** a decomposition of the historical 2.32. The base is `2.4286610670`, the legacy
  estimator at N=21. The published `2.319828` is the same estimator at N=41 under different
  experimental conditions; the difference between the two bases is ≈ 4.7 % and is **not** covered
  here.
- It is **not** a structural derivation of the ~17 % operator gap, and no causality is assigned
  beyond the design.
- Observability: the O1/O2 factor is a **definition** difference; the source factor is a **numerical
  normalisation** difference; the operator factor is a **model/discretisation** difference. They must
  be reported separately, never summed into "physical corrections".

## Prediction check (exploratory, after the missing runs)

For each N ∈ {31, 41} with a legacy-continuum run, compute

```
C_pred(face, normalized, O2, N) = C(edge, legacy_continuum, O1, N) × 0.5 × 1.1368372360 × 0.8535397565
```

and report the deviation from the measured face cell **before** any commentary. No refitting, no
tolerance change, no substitution of the factor values.

**Blindness status, stated honestly:**
- The **source** factor is blind for N=31/41: no legacy-continuum cell exists there yet.
- The **operator** factor is **not blind** for N=31/41: normalized cells at those N already existed
  when this file was frozen, and their edge/face ratios (17.48 %, 17.58 %) were already visible.
  A match there therefore confirms stability, not prediction out of sample.

## Provenance

| File | sha256 |
|---|---|
| `matrix/matrix_edge_legacy_continuum_N21.json` | `411f6eb09a9a12bc18d136b0a4323e1f2737a01009838fa12568c82fd3712545` |
| `matrix/matrix_edge_N21.json` | `75261659f626488418f282f986096a9b1888cd2257a2aeca3a7ed92840152cca` |
| `matrix/matrix_face_N21.json` | `fbe982c59e42fc9124bf573296c6a1ffe94cf46c2f4f52ebe32926e33bf91787` |

Frozen at 2026-12-03 by Opus, before any `legacy_continuum` run at N=31 or N=41.
