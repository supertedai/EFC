# Reproducibility status — EFC Background package

**Measured:** 2026-12-02 · **Status:** PARTIAL

This package holds **three** evidence objects with **different reproducibility status**.
They must not be described with one word.

## What is reproducible from this repository

| Object | Artifact | How |
|---|---|---|
| `EFC-SIGN-LEMMA` (DOI 31333414) | `src/background_nogo.py`, `examples/verify_nogo.py`, `data/sign_lemma_verification.json` | Pure stdlib. `python examples/verify_nogo.py` reproduces ΔE² ≤ 0 at all five redshifts and fσ₈ enhancement at z = 0.38 / 0.51 / 0.61. Verified 2026-12-02: the run prints **+0.51 / +0.66 / +0.77 %**, while `index.json` → `evidence_objects` → `EFC-SIGN-LEMMA` → `numerical_verification` stores `change_pct` **0.50 / 0.65 / 0.76** — same quantity, the stored field is rounded down by one hundredth. |

## What is **not** reproducible from this repository

| Object | Claim | Missing artifact |
|---|---|---|
| `EFC-NOGO-BAOCMB` (DOI 31985163) | Δχ²_BAO ≈ −14.6, Δχ²_CMB > +100, Δχ²_total ≈ +98.3 across three parametrisations | `background_gate_test.py` |

The preprint names the script explicitly:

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

Until the script is recovered or regenerated **and** the three Δχ² values are reproduced, this applies:

> The BAO–CMB no-go numbers are **published** and **documented**, but **not reproducible from the repository**. They may be cited with their DOI; they may not be described as reproduced or as independently verified here.

The three evidence levels — published, documented, reproducible — are separate. Collapsing them is the same class of error this package was corrected for on 2026-12-02.

## How this closes

1. Regenerate `background_gate_test.py` from the named inputs above, or recover it from the author's working material.
2. Run it and record the three Δχ² values next to the published ones.
3. Change `index.json` → `reproducibility.status` to `full` and remove `background_gate_test.py` from `missing_artifacts`.

`tests/test_background_nogo_provenance.py::test_reproducibility_flag_matches_disk` fails if the flag and the disk disagree in either direction.
