# Reproducibility status — EFC Background package

**Measured:** 2026-12-02 · **Status:** PARTIAL

This package holds **four** evidence objects with **different reproducibility status**.
They must not be described with one word.

## The four levels, kept apart

| Level | Means | Applies here |
|---|---|---|
| **Published** | the result exists in a published source | all four |
| **Documented** | the result is described in this repository | all four |
| **Computationally reproduced** | the computation can be repeated from the implementation available here | **partly, one object only** |
| **Independently validated** | checked with a separate implementation or method | **none** |

Published is not documented; documented is not reproduced; reproduced is not validated.

## What is reproducible from this repository

| Object | Artifact | What it actually reproduces |
|---|---|---|
| `EFC-SIGN-LEMMA` (DOI 31333414) | `src/background_nogo.py`, `examples/verify_nogo.py`, `data/sign_lemma_verification.json` | **The sign only.** ΔE²(z) ≤ 0 at all five redshifts, and the percentage *arithmetic* between two stored fσ₈ values. Nothing else. |

### What the sign-lemma object does **not** reproduce

1. **The CLASS magnitudes.** The stored table is CLASS v3.3.4 reference data. `delta_H_over_H(z)` in this repository's module reproduces **1 of 5 rows** at stored precision; the rest differ by 0.0008–0.0034 percentage points:

   | z | stored (CLASS) | computed here | Δ (pp) |
   |---|---|---|---|
   | 0.3 | −0.291 | −0.2909 | +0.0001 |
   | 0.5 | −0.569 | −0.5706 | −0.0016 |
   | 1.0 | −1.124 | −1.1274 | −0.0034 |
   | 2.0 | −0.739 | −0.7417 | −0.0027 |
   | 5.0 | −0.107 | −0.1078 | −0.0008 |

   Agreeing in sign and in order of magnitude is not reproducing the value.

2. **The growth dynamics.** `fsigma8_lcdm` and `fsigma8_efc` are **hardcoded** inside `full_diagnostic()` in `src/background_nogo.py` (lines 142–143). That method evaluates the ratio `efc/lcdm − 1`; it does not solve the growth equation and does not call CLASS. `change_pct` is reproducible arithmetic, not a numerical growth calculation.

   Note on naming: `compute_growth_enhancement()` does **not** compute this ratio — it returns ΔH/H at the BOSS DR12 redshifts. The fσ₈ ratio lives in `full_diagnostic()`. The method name is broader than its body; that is a naming defect, not a claim about growth.

## What is **not** reproducible from this repository

| Object | Claim | Missing artifact |
|---|---|---|
| `EFC-NOGO-BAOCMB` (31985163) | Δχ²_BAO ≈ −14.6, Δχ²_CMB > +100, Δχ²_total ≈ +98.3 across three parametrisations | `background_gate_test.py` |
| `EFC-FOUR-CHANNEL` (31304980) | β = 0.08, combined Δχ² = −3.89 across four channels | no executable in this repository |
| `EFC-ALPHA-COLLAPSE` (31368433) | α → 0 under all CMB+BAO combinations | no executable in this repository |

The preprint names the missing script explicitly:

> «The test script (background_gate_test.py) uses Planck 2018 distance priors, DESI DR1 BAO data (7 bins), and the Eisenstein–Hu 1998 fitting formula for r_d.»

**Measured absence (2026-12-02):**

- `git rev-list --all --objects | grep background_gate_test` over **4 938** commits/refs → no object.
- `git log --all -- '*background_gate_test*'` → no commit.
- Filesystem search under `/opt` and `/home/morten` (all clones: `EFC`, `EFC-main`, `EFC-prov`, `EFC-review`, the staged copy under `/opt/hermes-connect/stage/efc/`) → no file.

It has never been in the repository. It is not a deleted file that can be recovered from history.

## Named inputs (what a regenerated script would need)

| Input | Spec as stated in the preprint |
|---|---|
| CMB | Planck 2018 distance priors (`l_a`, `R`) |
| BAO | DESI DR1, 7 bins → `D_M/r_d` and `D_H/r_d` (14 points; matches `index.json` `key_results.datasets_used`) |
| Sound horizon | Eisenstein–Hu 1998 fitting formula for `r_d` |
| Parametrisations | linear `α·T(a)`, exponential `G_eff = G_0·exp(a_G·S(a))`, regime-aware piecewise `H(z)` |

## Claim boundary

Until an implementation is recovered or written **and** the published values are reproduced from it:

> The BAO–CMB, four-channel and α-collapse numbers are **published** and **documented**, but **not computationally reproduced** by this repository. They may be cited with their DOI; they may not be described as reproduced, recomputed or independently validated here.

The sign lemma may be described as **sign-reproduced** — never as "reproduced", because its magnitudes come from CLASS, not from this module.

## How this closes

1. Regenerate `background_gate_test.py` from the named inputs above, or recover it from the author's working material.
2. Run it and record the three Δχ² values next to the published ones.
3. Either implement the growth equation in `background_nogo.py`, or keep the fσ₈ table labelled as stored reference values — but do not call the ratio a growth calculation.
4. Update `index.json` → `reproducibility` and each object's `reproduction` block; change `reproducibility.status` only when the statements above become false.

`tests/test_background_nogo_provenance.py::test_reproducibility_flag_matches_disk` and `::test_class_table_is_marked_as_reference_data` fail if the statement and the disk disagree in either direction.
