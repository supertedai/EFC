# No-Go for Observable EFC Background Modifications from BAO–CMB Joint Constraints

> **Package name note.** This directory is named `EFC_Background_NoGo_Theorem`
> for historical reasons and to keep public URLs stable. It holds **four**
> evidence objects, and only one of them is a no-go theorem — kept apart on
> purpose (2026-12-02):
>
> | Contents | DOI | Status |
> |---|---|---|
> | BAO–CMB no-go for observable background H(z) modifications — the paper this package publishes | [31985163](https://doi.org/10.6084/m9.figshare.31985163) | structural |
> | Conditional sign lemma for an additive background gate (EFCLASS Technical Note I) — what `src/background_nogo.py` implements | [31333414](https://doi.org/10.6084/m9.figshare.31333414) | conditional (additive gate, monotone g(a), A>0, closure E(0)=1) |
> | One-parameter four-channel consistency test of the background coupling — **not** part of the α-collapse | [31304980](https://doi.org/10.6084/m9.figshare.31304980) | observational |
> | α-collapse under CMB+BAO — a constraint on the linear background coupling, **not** the no-go | [31368433](https://doi.org/10.6084/m9.figshare.31368433) | observational |
>
> `src/background_nogo.py` implements the **conditional sign lemma**, not the
> BAO–CMB no-go. Do not cite this package's directory name as evidence that a
> structural no-go theorem is implemented in code.

## AI-Friendly Package

- **DOI:** [10.6084/m9.figshare.31985163](https://doi.org/10.6084/m9.figshare.31985163)
- **Version:** 1.0
- **Author:** Morten Magnusson (ORCID: [0009-0002-4860-5095](https://orcid.org/0009-0002-4860-5095))
- **Date:** 2026-04-10
- **License:** CC-BY-4.0

---

## Overview

Shows, via three independent parametrisations and a BAO–CMB joint analysis, that any EFC background H(z) modification large enough to improve BAO is decisively ruled out by CMB distance priors. The result is structural (due to DA(z*) integrating through z < 2) and closes Level 3: the EFC background is effectively ΛCDM at current precision, redirecting viable EFC dynamics to the perturbation sector.

## Key Result

Any low-z EFC background H(z) modification large enough to improve BAO (Δχ2_BAO ≈ −14.6) is decisively penalized by CMB distance priors (Δχ2_CMB > +100), yielding Δχ2_total ≈ +98 and closing Level 3 as observationally empty at current precision.

## Sealed Predictions

| ID | Prediction | Falsifiable by |
|---|---|---|
| P1 | With current precision, any background-only EFC modification localized at z < 1 that yields Δχ2_BAO ≤ −5 will necessarily incur Δχ2_CMB ≥ +5, so the joint Δχ2_total remains ≥ 0; tightening BAO/CMB errors (e.g., DESI DR3, Euclid) will strengthen this constraint unless perturbation modeling is altered. | A joint BAO + CMB distance-prior fit in which a background-only f(S) modification achieves Δχ2_total ≤ −5 without invoking perturbation-sector changes (μ, Σ). |
