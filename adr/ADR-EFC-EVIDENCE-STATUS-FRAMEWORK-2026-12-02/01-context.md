# Context — what the C-track audit measured

## Four quantities, not one

| Value | Where it lives | What it is |
|---|---|---|
| `C ≈ 2.32` | DOI `10.6084/m9.figshare.31348411`; DGS paper prediction P1 (`docs/papers/efc/Discrete_Entropic_Gravity…/README.md:25`, `index.json:91`); growth checks (`C_EFC = 2.32`) | A published, rounded claim about the Λ-locked cubic-graph operator, as asserted in that paper |
| `C = 2.2895` | `docs/validation-ledger/index.md:393` (KT2 row, label `✅ PASSED`) | A single legacy registry value with a PASS label |
| `2.443115 / 2.354499 / 2.319828` cubic, `2.443115 / 2.366418 / 2.320906` spherical | `pipelines/efc/native_v2_graph/outputs/runs/20260216_173103/kt2_C_convergence.json` (`M=50`, `G_eff=1`, `a0=2`, h=1) | An executable legacy KT2 run, committed as output |
| `1.161688 / 1.152630 / 1.158414` | `pipelines/efc/native_v2_graph/outputs/runs/kt6_fixed_box_20261116/manifest.json` | Generic standard-AQUAL calibration on a continuum-calibrated cubic mesh, N=21/31/41 |

The KT6 manifest labels itself: `"status": "numerical calibration only; no physical EFC C claim"`, model `"generic standard AQUAL … not Lambda-locked DGS"`. Its closeout adds: `"not a physical EFC C or a demonstrated continuum limit"`.

## Why the current labels collide

- The public validation ledger records KT2 as `PASS (structural)` with the text *"C ≈ 2.32 (structural constant; not a free parameter)"*.
- The λCDM working note records `KT2: PASS` with *"C = 2.32 (structural; not fitted)"* in `data/lcdm_special_case_data.json:92`.
- The DGS paper states P1 as a falsifiable prediction: *"the prefactor converges to C = 2.32 ± 0.02"*.
- Growth-sector work uses `C_EFC = 2.32` as a measured input.

From the word `PASS` alone a reader cannot tell whether a number was computed, derived, fitted or re-derived; nor whether the claim is settled. That is the defect this ADR addresses. It is a traceability defect, not a physics result.

## Two statements of different type (the owner's example)

- `KT2: PASS` is a **historical validation status**: a label attached at a point in time, with a scope; the working note does not identify the run behind it, so the label can be re-examined but not yet traced.
- `P1: C = 2.32 ± 0.02` is a **falsifiable prediction**: it names what would refute it (`a limit C ≠ 2.32`) and it has not been tested against independent evidence.

Collapsing these two into "2.32 is established" is the error the framework must make impossible. P1 keeps its falsifiable form; it is not rewritten as a validated quantity.

## Constraint

Additive. Historical text stays; new status is recorded as dated entries with source and commit. Nothing in this ADR changes a number, a label or a public page.
