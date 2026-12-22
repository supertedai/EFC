# V5 as a theorem — the discrete Gauss law in Lean 4 / Mathlib

`GaussLaw.lean` states and proves V5 of `../REPORT.md` ("V5 is an identity,
not a fit") for the discrete field equation `Σ_j w_ij (Φ_j − Φ_i) = rhs_i`.

| theorem | statement |
|---|---|
| `sum_opLHS_eq_cutFlux` | the summed operator over a node set `S` equals the flux through the cut (no equation assumed) |
| `gauss_law` | if the equation holds on `S` and `w` is symmetric, cut flux = summed source |
| `gauss_law_residual` | with residuals `≤ ε` instead, the Gauss defect is `≤ |S|·ε` |
| `wPublished_symm`, `wNormalized_symm` | symmetry of the weights is derived for eq. (4) and for the `normalized` chain |
| `gauss_law_published` | paper eq. (4)–(6): cut sum `= 4πG Σρ_i` |
| `gauss_law_published_flux` | paper rule with `M = h³Σρ`, `h ≠ 0`: `h · cut = 4πGM/h²` (`= 4πGM` only when `h² = 1`) |
| `gauss_law_normalized` | `normalized` chain: `h · cut = 4πGM` exactly |
| `open_boundary_no_solution` | no pinned node ("open" boundary as zero flux) and `G ≠ 0`, `Σρ ≠ 0` ⇒ eq. (6) has no solution |

## What it does not show

Lean checks the derivation under the stated hypotheses (finite node set,
symmetric adjacency, the equation holding on `S`). It says nothing about
whether a run satisfied them, about gravity, or about `C ≈ 2.32` and
`r_trans ∝ M^0.18`. The identity holds for **every** `μ`, `a₀`, spacing and
graph, so V5 cannot distinguish the two discretisations or the
interpolation function: the measured `1 ± 4e-11` in `validate.py` is the
solver residual (`gauss_law_residual`).

## Status of the check

Checked **locally** on a Mac with `lake build` (toolchain pinned in
`lean-toolchain`; Mathlib tag `v4.36.0` in `lakefile.toml`, commit pinned in
`lake-manifest.json`; `.olean` from Mathlib's official prebuilt cache). The
run is recorded in `build.log`. This is **not** an ADR-141 verdict: the pool's `lean` kind, the
`regnesandkasse:lean-1` image and the independent kernel re-check (§4.1) are
not built, so the word "verifisert" does not apply.

```bash
cd reports/mcp05-discrete-gravity-robustness/lean
lake exe cache get     # prebuilt Mathlib .olean, never built from source
lake build             # also prints the axioms each theorem rests on
```
