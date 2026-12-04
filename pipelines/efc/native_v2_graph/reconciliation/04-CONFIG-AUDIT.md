# Read-only configuration audit — pinned KT2 (`63ce0de8`) vs the reconciliation arm

**Written 2026-12-03. Read-only: no solver was run for this audit, and no parameter,
tolerance or raw record was changed.** It exists because the arm's strict two-bin reading
reproduces the historical KT2 value exactly at N=21 (`2.443115`) but gives `2.648995` at
N=31 against the historical `2.354499`. This audit identifies why.

## Verdict

The arm and the pinned KT2 run are **the same experiment only at N=21**. For N>21 they are
different experiments: the pinned run grows the physical domain at fixed spacing `h = 1`,
the arm keeps the physical domain fixed at `20` and refines `h = 20/(N−1)`. The radial
window and the represented source mass follow from that choice. The N=31 difference is
therefore **not a reproduction failure of the arm**; the arm is **`NOT COMPARABLE BY DESIGN`**
to the published convergence series for N>21.

Gate A is unaffected: it re-runs the pinned script itself (see `REPORT.md` §5).

## Differences, with file and line

Paths are relative to `.recon/legacy_run/` (the pinned tree at `63ce0de8`) and
`../harness/controlled_matrix.py` (the arm).

| Property | Pinned KT2 `63ce0de8` | Reconciliation arm | Evidence |
|---|---|---|---|
| lattice spacing | `1.0`, fixed | `h = box_side/(N−1)` | pinned: `tests/kt2_C_convergence.py:47` calls `solve_aqual(N, [([0,0,0],M)], G_eff, a0)` with no `spacing`; `kernel/solver.py:45-46` default `spacing=1.0`; `kernel/solver.py:57` `build_cubic_lattice(N, spacing)`; `kernel/graph.py:10`. Arm: `controlled_matrix.py:468` (`box_side=20.0`), `:473` (`h = box_side/(N-1)`) |
| physical domain | `(N−1)·h` = **20 / 30 / 40** | **20 / 20 / 20** | consequence of the two lines above |
| radial bins | `np.arange(2.5, 0.85·max(r), 1.0)` | same rule | pinned: `kernel/observables.py:22`; arm: `controlled_matrix.profile()` |
| C window | `(max(r_mond,5), N//2−3)` = **(5,7) / (5,12) / (5,17)** | **(5,8)**, strict reading **(5,7.5)** | pinned: `tests/kt2_C_convergence.py:55-56`; arm: `controlled_matrix.py:471` |
| sphere mask | `R_s = (N−1)·0.5·0.8` = **8 / 12 / 16** | **8.0**, fixed | pinned: `tests/kt2_C_convergence.py:63-64`; arm: `controlled_matrix.py:502` |
| source RHS | `rhs = 4πG M/V_sph` on `r<2` nodes, **no `h³`** | `rhs = −4πGρh²` with `ρ = M·f_h/(n_src h³)` | pinned: `kernel/solver.py:69` → `kernel/fields.py:31-45` (`multi_source_density`; the sibling `point_source_density` at `fields.py:9-28` uses the same convention and is not on this path); arm: `controlled_matrix.py:222`, `:484-489` |
| represented source mass | `n_src·1³/V_sph` = **0.805722 M** at every N | `f_h = n_src·h³/V_sph` = **0.805722 / 0.928404 / 0.936279** | pinned: `fields.py:39-45`; arm: `controlled_matrix.py:484`; measured fields `unsampled_node_mass_fraction_f_h` in every raw JSON |
| Dirichlet boundary | `r > r_max − 1.5h`; cube faces truncated, not pinned | identical | pinned: `kernel/solver.py:60`; arm: `controlled_matrix.py:476` |
| Picard | damping `0.3`, tol `1e-4`, `max_iter 500` | identical | pinned: `kernel/solver.py:45-48`; arm: `controlled_matrix.py:208-210` |
| estimator | `measure_prefactor_C` (bin mean of `g/√(a0 g_N)`) | same function; equality asserted by test | pinned: `kernel/observables.py`; arm `method_C`; `tests/test_controlled_matrix.py:130` |
| observable | `discrete_gradient` = `−2∇Φ` on interior nodes | O1 = legacy convention, O2 = centered `∇Φ` | pinned: `kernel/operators.py`; arm: `controlled_matrix.py:134-155`; `tests/test_controlled_matrix.py:55` |

## Why N=21 matches exactly

At `N=21`, `h = 20/20 = 1.0` in the arm, so spacing and domain coincide; `R_s = 8` in both;
`f_h = 27·1³/33.5103 = 0.805722` in both; and the pinned window `(5,7)` selects the same two
bins (`5.5, 6.5`) as the arm's strict reading of `(5, 7.5)`. The represented source density is
then identical (`M/V_sph`). The arm's edge/legacy cell over the strict window gives
**2.443115**, the pinned and frozen value, to the printed precision.

## Why N>21 cannot be compared

At `N=31`, the pinned run has `h=1`, domain 30, window `(5,12)` (7 bins) and represents
`0.8057 M`; the arm has `h=2/3`, domain 20, window `(5,7.5)` (2 bins) and represents
`0.9284 M`. Spacing, domain, window and source mass all differ at once. The arm's
`legacy_continuum` label names the *density convention* (continuum `M/V_sph` sampled on
nodes), not the pinned experiment's discretisation parameters.

**Consequence for the report:** the arm's N-axis is a refinement study at fixed physical
domain (`h = 20/(N−1)`), and all matrix results — including the operator gap — hold under
refinement at fixed domain, not under domain growth. This is also why the frozen source
factor cannot generalise over N in the arm: its own source convention makes the represented
mass a function of `h` (`f_h`), a fact used (and tested prospectively) as the separate
`K(h) ≈ 1/√f_h` hypothesis in `03-KH-HYPOTHESIS-FROZEN.md`.

## What this audit does not do

It does not adjudicate which configuration is physically right, does not re-run either
configuration, and does not change the classification of Gate A (pinned reproduction) or of
the arm (fixed-domain refinement matrix).
