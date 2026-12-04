# Reconciliation protocol — Graph-AQUAL DOI `10.6084/m9.figshare.31348411` vs KT6

**Status: FROZEN before the first run.** Written and committed in the card worktree
(`wt/t_d73cba46`) before any solver invocation of this card. No tolerance, window,
observable or configuration below may be changed after a result is seen. If a run
fails, the failure is recorded; the protocol is not relaxed.

Card: `t_d73cba46`. Parent: `t_bfded048` (done). Owner word 2026-12-02 in the card
comment thread is binding and is implemented here:
two questions (a) reproduction of KT2 first, (b) mathematical explanation of the
KT2↔KT6 difference second; 2×2 operator × measurement-mask matrix; four separately
frozen tolerances; provenance manifest per run; no tuning toward 2.32 or 1.16;
no DOI, ledger or public-status change.

---

## 0. Scope and hard boundaries

* This card produces **evidence for a later human decision**. It does not create,
  reserve, publish or edit any DOI or DOI metadata, does not touch
  `docs/papers/efc/**`, does not edit the validation ledger or any public page,
  and does not change any PASS/FAIL status anywhere.
* No parameter is tuned to recover `2.32` (published) or `1.16` (KT6). `a0`, `M`,
  `G_eff`, `r_source`, box, boundary margin, damping, tolerance, radial windows and
  masks are held at the values declared here. Divergence and non-convergence are
  preserved as results.
* Generic standard-AQUAL results (KT6) and the Λ-locked claim of the DOI are kept
  as separate claim layers at all times: (i) what the EFC equations give, (ii) what
  the implementation actually computes, (iii) what the physics may claim.

## 1. Provenance pins (measured, not remembered)

| Object | Pin |
|---|---|
| Workspace HEAD | `bbe78fc0a9b66538b0df1bc006ec0e21371c0ab6` (== `origin/main`) |
| PR #657 merge (KT6) | `25d29435` (ancestor of HEAD) |
| Legacy KT2 producer commit | `63ce0de8d1a1f7d7ad56162a901be3035bdccc8e` |
| Legacy solver `kernel/solver.py` @63ce0de8 | `82e15f4bcca6f6763ea72a825db587eccff0acacd315150290500548f829cb32` |
| Legacy runner `tests/kt2_C_convergence.py` @63ce0de8 | `84049f0691fe34f097f7125f62e784224a8ea5eb63424b6f3bcc8159145be4f3` |
| Legacy operator `kernel/operators.py` @63ce0de8 | `72c118ce7368d698b697f2b4158cc63da0e152294a73a057de416ff1f0b49da5` |
| Legacy fields `kernel/fields.py` @63ce0de8 | `1a015652571e870e9f8d16faf8b83c8ad82d938eea9fbe5268a5daa8863c909d` |
| Frozen KT2 output `outputs/runs/20260216_173103/kt2_C_convergence.json` | `25371681844bf12769012327d2fa1ded7c18f032d4aad916a6c766edebdc2a5e` |
| DOI package PDF (published artifact) | `558a6604ee85209feb0f2eae36aa63168b20614b959dcc5898605a3c55962a64` (205 203 B, = Figshare file 61939942) |
| HEAD `kernel/aqual.py` | `a68997ce25d76e008d91cd9552f8bccb271b4bab28d90f09e2fa311bb83c0444` |
| HEAD `kernel/operators.py` | `8af04ae0c9bb517431a92580146e85038663a05e6d8953115a2cbd65a70031a9` |
| HEAD `kernel/solver.py` | `d7cd5692198fd85605029e8b9e56627b29dcf9bb8ae6dd4608157713c90f86a8` |
| HEAD `kernel/fields.py` | `b24b3d81b9d4d17f34d09aa1f85f513dd5f1e9cc0ef8876b239338582273ac0c` |
| KT6 frozen run | `outputs/runs/kt6_fixed_box_20261116/` (N=21/31/41 raw JSON + manifest) |

Figshare readback (2026-11-17, recorded in this card): DOI `31348411` v1, public
preprint, 2026-02-16, **one file only** (the PDF). Companions `31348414` and
`31348417` likewise PDF-only. No executable solver or raw-run artifact is attached
to any of the three DOI records.

## 2. Unit system and fixed physical configuration

Dimensionless code units throughout. No SI mapping is asserted anywhere.

| Quantity | Value | Note |
|---|---|---|
| `G_eff` | 1.0 | |
| `M` (target mass) | 50.0 | enters both source and `g_N` |
| `a0` | 2.0 | code units |
| `r_mond = sqrt(G M / a0)` | 5.0 | fixed by the above |
| `r_source` | 2.0 | strict `distance < r_source` node mask |
| fixed box side `L` | 20.0 | controlled matrix only |
| `N` | 21, 31, 41 | ⇒ `h` = 1.0, 0.666…, 0.5 |
| boundary margin | 1.5 h | Dirichlet shell `r > r_max − 1.5 h` |
| Picard damping | 0.3 | |
| Picard tol | 1e-4 (relative ∞-norm of ΔΦ) | |
| `max_iter` | 500 | |

**Source measure (controlled matrix).** Node-volume normalized:
`rho_i = M / (n_src h^3)` on `dist < r_source`, so `Σ rho_i h^3 = M` exactly. Any
configuration where a source node falls on the Dirichlet mask is rejected (mass
would silently drop out of the solved equation).

**Boundary / truncation (all rows).** `Φ = 0` pinned on the spherical margin shell
`r > r_max − 1.5h`; the six outer cube faces are graph-truncated (degree < 6) and
are **not** Dirichlet-pinned. This is the pre-existing kernel behaviour and is held
identical for every cell of the matrix.

**Iteration.** Initial guess = same-BC linear Poisson solve; Picard with damping
0.3; same `tol`/`max_iter` for every cell.

## 3. The two operators (rows of the matrix)

Let `μ(x) = x / sqrt(1 + x^2)`.

* **Row A — EDGE-μ (paper eq. 4/6, legacy kernel).**
  `w_ij = μ( |Φ_i − Φ_j| / (a0 · h) )`, flux uses the directional edge difference
  `(Φ_j − Φ_i)/h`.
* **Row B — FACE-μ (KT6, merged HEAD kernel).**
  `w_ij = μ( |½(∇Φ_i + ∇Φ_j)| / a0 )`, with `∇Φ` the centered physical node
  gradient (`(Φ_+ − Φ_−)/(2h)`, one-sided at mesh faces); flux still uses the
  directional edge difference.

Both rows use the *same* graph, source, boundary, iteration and observable
definitions. The only difference between rows is the constitutive argument.

## 4. Observable conventions (measured separately, never mixed)

* **O1 `g_legacy`** — the committed kernel's `discrete_gradient`
  (`Σ_j (Φ_i−Φ_j)(r_j−r_i)/|r_j−r_i|^2`). On a cubic lattice this equals
  `−2·∇Φ` to `O(h²)`; it is the convention under which the published `C` was
  produced. Reported as a **convention**, not as an acceleration.
* **O2 `g_center`** — the centered physical gradient, `g = −∇Φ`.

`C(r)` per radial bin is the kernel's volume-weighted (`∝ 1/r²`) bin mean of
`g / sqrt(a0 · G · M / r²)`, with `M` the declared target mass.

## 5. The four separately defined C quantities

| Symbol | Operational formula | Provenance |
|---|---|---|
| `C_GA,edge` | `mean_W[ g_legacy / sqrt(a0 G M / r²) ]`, edge-μ, legacy source (continuous-sphere density, no h²), legacy measurement mask | frozen run `20260216_173103` @63ce0de8 + paper table |
| `C_KT6,face` | `mean_W[ g_center / sqrt(a0 G M / r²) ]`, face-μ, node-volume-normalized source | `outputs/runs/kt6_fixed_box_20261116` (variant `D_normalized_source_corrected_observable`) |
| `C_screen` | `mean_W[ g_r / sqrt(a0 · G · M / r²) ]` with `g_r = −g_vec·r̂` (radial acceleration, O2 vectors), per matrix cell, normalized source | this card's controlled matrix |
| `C_closure` | `mean_W[ (F(r) / (4π r²)) / sqrt(a0 G M / r²) ]`, `F(r)` = Gauss AQUAL flux through the shell (kernel `gauss_flux_through_shell`) | this card's controlled matrix |

`C_GA,edge`, `C_screen`, `C_closure` are dimensionless ratios of an acceleration to
`sqrt(a0 g_N)`; `C_KT6,face` likewise. `C_closure` additionally carries the units of
`F/(4πr²)` = acceleration, the ratio being dimensionless.

Secondary diagnostics, always reported separately from the four C's:
`d log g / d log r` slope in the same window, `C(r)` bin-by-bin, per-bin node
counts, iteration count, `final_change`, and the residual
`max|L_wΦ − rhs|` over interior rows.

## 6. The 2×2 matrix and the common window

Columns = **measurement mask applied to the same solved field**:

* **Column A (cubic):** all non-boundary nodes, kernel `r_max_frac = 0.85`.
* **Column B (sphere):** additionally cut at `r < R_s = 0.8 · L/2 = 8.0`
  (the legacy "inscribed sphere" rule, `R_s = (N−1)·0.5·0.8` at `h=L/(N−1)`).

**Common window** `W = [5.0, 7.5]` (bins 5.5, 6.5, 7.5) for every cell. Chosen
a priori: `r ≥ r_mond = 5.0` and `r ≤ 0.94·R_s` so the window lies strictly inside
*both* masks at every `N` — geometry masking is therefore never conflated with a
different radial window. Mask-native wider windows are reported as secondary,
labelled, and never substituted into the four C's.

Cells: `C_AA` (edge, cubic), `C_AB` (edge, sphere), `C_BA` (face, cubic),
`C_BB` (face, sphere). Each cell is evaluated with **both** O1 and O2 on the same
solved field (O1 is the published convention; O2 is the corrected one), giving a
2×2×2 report. No cell is ever quoted as an unqualified `C`.

## 7. Frozen tolerances (four gates, each with its own budget)

**T1 — Numerical convergence (fixed operator, mask, observable, box; `N` varies).**
Budget: Picard `tol = 1e-4` relative on Φ bounds the propagated relative error on
`C` at `≤ 2e-4`; discretization is `O(h)` and `h/L = 0.5/20 = 2.5%` at `N = 41`.
*PASS*: `|C(41) − C(31)| / |C(41)| ≤ 0.025` **and**
`|C(41) − C(31)| < |C(31) − C(21)|` (successive differences shrink).
*FAIL* otherwise. *UNRESOLVED* if any solve did not reach `change < tol`, or the
window holds fewer than 3 occupied bins.

**T2 — Operator robustness (rows A vs B at fixed box, mask, observable, window).**
Derivation-based band, fixed before measuring: the edge argument is
`|g| · |cos θ|` at the face (`θ` = angle between face normal and the local
gradient), while the face argument is `|g|`; over cube faces crossing
`W` the shell-mean `|cos θ|` is bounded a priori in `[0.5, 0.65]`, so the
conductivity factor `μ(|g|κ/a0)/μ(|g|/a0)` with `κ∈[0.5,0.65]` lies in
`[0.50, 0.78]` at the measured `|g|/a0 ≈ 0.6–0.9`; a Poisson-type amplitude
response to a coefficient factor `f` lies between `f^½` and `f`, i.e. a `C`
reduction band of **`[0.13, 0.50]`**. `C_face ≤ C_edge` is required by
μ monotonicity plus `|g·n̂| ≤ |g|`.
*PASS*: at `N = 41`, same mask and observable: ordering `C_face < C_edge`
**and** `|C_edge − C_face| / C_edge ∈ [0.13, 0.50]`.
*FAIL* if the ordering is violated or the gap is outside the band (the band is
wide on purpose: the derivation genuinely permits any O(10–50%) effect; the
classification decision rests on the equation derivation in §8, not on this
tolerance).

**T3 — Geometry robustness (columns A vs B at fixed operator and `N = 41`).**
Budget: with the common window and shared field, the only difference is node
selection; per-bin node counts are `O(10³)` at `h=0.5`, so sampling noise is ≪1%;
the remaining bias is cube-corner contamination of the cubic column.
*PASS*: `|C_A − C_B| / C_A ≤ 0.05`. *FAIL* otherwise.

**T4 — Physical consistency with the published Λ-locked chain.** The chain is
source → discrete field operator → entropic response → Λ-locking → observable → C.
*PASS* requires an executable implementation of the DOI's Λ-locked operator
(bulk entropic term coupled into the field equation) run with its own frozen
inputs. Absence of such an implementation, or absence of its inputs/artifacts, is
**UNRESOLVED** — never FAIL, never substituted by generic AQUAL.

**Gate A — KT2 reproduction from its original method and frozen inputs.**
*Reproduction tolerance*: `|C_rerun − C_published| ≤ 0.005` absolute.
Budget: solver `tol 1e-4` relative (≤2.3e-4 at `C≈2.3`), ×10 headroom for
conditioning = 2.3e-3, plus the paper's 3-decimal rounding (±5e-4) ⇒ 0.005
(≈0.2%) absorbs both. *Byte-level check*: `|C_rerun − C_frozen_json| ≤ 1e-6`
(same deterministic code, same inputs, no randomness).
*PASS* requires both, per row. Rows are reported separately for cubic and sphere
and per `N`; a column that fails is a finding about the artifact, and is reported
as such — not averaged away.

**Gate B — KT6 reproduction from the merged tree.** `|C_rerun − C_kt6_raw| ≤ 1e-6`
(same deterministic code path). Reported per `N` and per variant (A/B/C/D).

## 8. Pre-declared decision rules

**Equations (E1/E2, derivation, no runs).** Write the discrete equations side by
side with signs, units, source measure and every `h`; then take `h → 0` and state
the continuum limit of each row.

**Classification (exactly one label, from E1/E2 + measured decomposition).**

1. *Same physical model with corrected numerics* — requires: identical
   constitutive law in the continuum limit **and** the same model chain
   (including Λ-lock) on both sides **and** the residual difference after removing
   the observable/measure conventions within T2.
2. *Alternate discretization of the same continuum law* — requires: identical
   continuum law, but a different discrete realization (or a missing model-chain
   element) so the numbers are not interchangeable.
3. *Separate generic-AQUAL control* — the constitutive laws do not share a
   continuum limit (or the equations differ), so the two numbers measure different
   models.
4. *Unresolved* — evidence does not decide.

**Decomposition of the `2.32 ↔ 1.16` difference** is reported as a product of
separately measured factors, never as one adjusted number:
observable convention (`O1/O2` ratio), source measure (`Σ rho h³ / M`), operator
(rows A/B at matched everything else), mask geometry (columns), and box/window
(legacy growing box vs fixed box). Each factor is measured on this card's runs and
multiplied; the residual (measured legacy-convention C ÷ product prediction) is
reported as-is.

**Asymptotic-regime classification.** Deep-MOND may be claimed for a window only if
`g/a0 ≤ 0.1` over the whole window. If `g/a0` is `O(0.5–1)`, the window is a
*transition-regime* window and any MOND-slope statement is labelled as such;
otherwise the asymptotic claim is *unresolved*.

**Stop rule.** If a measured value contradicts the pre-declared expectation, or a
solve fails to converge, the evidence and its consequence are reported before any
further configuration is touched. No re-calibration follows inside this card.

## 9. Deliverables of this card

`REPORT.md` (side-by-side equations, continuum limits, 2×2×2 table, C(r), slopes,
flux closure, iteration/convergence data, decomposition, gates, claim layers,
limitations), `manifest.json` (per-run provenance), `raw/` (every raw solver output
and the reproduction logs), the harness under `harness/`, behaviour-level tests
under `tests/`, and a comment on the card. Nothing else is touched.

*Frozen 2026-12-02, before the first solver call of this card.*
