# Pre-registration S8: the mass exponent `p` for both operators

**Card:** `t_a9a74d1e` (parent `t_927a118c`, ADR-142 D6 item 2, K3 MCP-05 as the bridge round).
**Morten's word:** «Ja, mål begge».
**Author:** claude-code (Opus). **Date:** 2026-12-11.
**Status:** this file and `s8_p_begge.py` are committed **before** the script
has been run. The commit that adds `results_s8_p_begge.json` must come after
this one. Any change to §2–§4 after the first run is an amendment. It is added
as a dated section at the end and does not overwrite what stands here.

## §1 Why

Every `p` measurement in `REPORT.md` (s6c, s6d, s3b, s4b) uses
`rule="normalized"`. The operator the paper writes down, eq. (4)–(6) of
DOI 10.6084/m9.figshare.31348411 (`rule="published"`), has never been run for
`p`. The published `0.18 ± 0.03` comes with no description of how it was
measured (step-1 comment on `t_927a118c`). This run measures `p` for both
operators under identical conditions, so the one remaining difference is the
operator. It does not try to reproduce `0.18` and does not try to confirm
`0.50`.

## §2 Locked design

| item | value | same for both arms |
|---|---|---|
| box | side `L = 6`, spherical Dirichlet `Φ = 0` at `R_bc = 3` | yes |
| units | `a₀ = 1`, `G = 1`, point source at the centre node | yes |
| resolutions | `h = 0.25, 0.125, 0.0625` (`N = 25, 49, 97`) | yes |
| masses | six, `r_M = geomspace(0.65, 1.8, 6)`, `M = r_M²`, identical at every `h` (fixes the s6c confound where the mass range changed with `h`) | yes |
| source | both arms solve `Σ_j w_ij(Φ_j−Φ_i) = 4πGρ_i h²` with `Σρ h³ = M`. The published arm is given `ρ h²` (lattice units); without that its Gauss flux is `4πGM/h²` (Lean `gauss_law_published_flux`), a constant factor on `M` at fixed `h` | yes |
| weight | **the only difference.** `published`: `μ(|Φ_i−Φ_j|/(a₀h))`; `normalized`: `μ(|ḡ_face|/a₀)` | no, by design |
| `μ` | `x/√(1+x²)`, floor 0 | yes |
| solver | `aqual3d.solve_field`, Anderson depth 8, `tol = 1e-9` on the relative residual, `maxiter = 200`, **start from the linear (Newtonian) solution** (`initial="linear"`, not the continuum profile) | yes |
| shells | 20 radii `geomspace(max(1.5h, 0.35 r_M), 0.92 R_bc)`, width `±0.1 r` (minimum `0.6h`) | yes |
| primary observable | centred gradient `|∇Φ|`, shell mean, `r_trans` where it equals `a₀` (log-log interpolation, `common.find_crossing`) | yes |
| secondary observable | six-neighbour sum (`g_six`, the paper's historical observable), crossing at `a₀` | yes |
| fit | OLS of `ln r_trans` on `ln M` over converged rows with a finite crossing. Reported: `p`, `SE(p)` (slope standard error), `scatter` (residual RMS, the quantity `REPORT.md` writes as ±) and `n` | yes |
| machine | local Mac (versions are recorded in the result file). Not a pool job | — |

## §3 Hypotheses and tolerances (locked)

Let `h* = 0.0625`, the finest resolution.

* **H1 (normalized):** `|p_norm(h*) − 0.5| ≤ 0.01`.
* **H2 (published):** `|p_pub(h*) − 0.5| ≤ 0.01`.
* **H3 (difference):** `|p_pub(h*) − p_norm(h*)| ≤ 0.01`.

Prediction (Opus, before the run): **H1, H2 and H3 all hold.** The reason is
dimensional. In the continuum, both operators depend on `M` only through
`r_M = √(GM/a₀)`, so `p = 1/2`. On the graph a deviation can only come from
`h/r_M` and `R_bc/r_M`, and it should fall as `h` is refined. This argument
has **not** been checked for the anisotropic edge weight, and that is
precisely what is being tested.

**Tolerance.** `0.01` is a fixed systematic tolerance and is not derived from
the data. It is the scale of the box and resolution effects in `REPORT.md`
(`0.50–0.53`). `SE(p)` and `scatter` are reported next to every `p`. The
verdict uses the tolerance alone. If `SE(p) > 0.01` at `h*`, the arm is
reported as **undecided**, not as a pass.

**Convergence over resolution** is reported, not judged: `p(h)` for all three
`h` in each arm. A monotone approach toward `0.5` is noted, and so is a drift
away from it.

## §4 What counts as a failure or an invalid run (locked)

* A row with `converged = false` or no crossing (`NaN`) is dropped from the fit
  and **reported** with its residual and iteration count. Nothing is re-run
  with other settings.
* If fewer than 4 of the 6 rows survive in an arm at `h*`, that arm is
  **invalid** at `h*` and its hypothesis is undecided.
* No parameter in §2 is changed to move `p` toward `0.18` or `0.50`. If the
  design turns out to be infeasible (time, memory), the run is stopped. That
  is reported, and a change is made only as a marked amendment.
* Both arms' results are kept and committed whatever the outcome.

## §5 Run

```bash
cd reports/mcp05-discrete-gravity-robustness
python3 -u s8_p_begge.py | tee s8_p_begge.log    # -> results_s8_p_begge.json
```

Interpretation is Morten's. Nothing is written to the `efc` bank.

## Amendment A1, 2026-12-11, written while S8 was running and before any of its output was read

Morten's word: «Ja, lås begge» (both operators locked to the same physical
source and flux). Three clarifications are added. §2–§4 stand unchanged for
the two arms already running.

1. **`h²` is applied once.** In the code `normalized` already multiplies the
   source by `h²` (`rhs = 4πGρh²`). S8 does not multiply it again: only the
   published arm is given `ρh²`, so both solve the same `rhs`. Both arms have
   the same physical mass `M = h³Σρ`, the same initial condition (linear
   start) and the same `r_trans` measurement.
2. **The claim "a constant factor on `M` at fixed `h` leaves `p` unchanged"**
   in §2 and in the docstring of `s8_p_begge.py` is withdrawn as an
   assumption. On a finite lattice in a finite box it does not hold a priori,
   because the effective `r_M` moves relative to `h` and `R_bc`. It is now
   a hypothesis to be measured:
   * **H4:** at every `h` where both arms are valid (§4),
     `|p_raw(h) − p_pub(h)| ≤ 0.01`.
3. **A third arm, `published_raw`,** runs the paper's operator exactly as
   eq. (6) is written: `rhs = 4πGρ_i` with `Σρh³ = M`, with no `h²` and the
   same masses, box, shells, solver, start and fit (`s8b_p_raw.py`). It is the
   reference for the unnormalised operator. Its Gauss flux is `4πGM/h²`, so
   its effective `r_M` is `r_M/h`. At small `h` the crossing is therefore
   expected to leave the box, and those rows give `NaN`. That outcome is
   reported as it is, under the §4 rules, and nothing is changed to keep the
   crossing inside.

**Wording for the report (locked):** the normalised comparison (arms
`normalized` and `published`) is a controlled study of the operator, isolating
the edge weight against the face weight. It is **not** an exact reproduction of
the paper. The paper's solver is not shipped, and its numerical setting for
KT3 is not stated. `published_raw` is the closest reading of the written
equation, and it is not a reproduction either.

## Amendment A2, 2026-12-11, written while S8 was running and before any of its output was read

Morten's word: «Mål p for artikkelens egen operator i K3». He asks for the same
refinement series as the robustness study, `p` with an uncertainty for each
step, `C(10 r_M)` reported next to `normalized`, and a known-answer check
first. Script: `s8c_kjent_svar.py`.

**K, known answer (gate).** `s6c` and `S1a` are replayed with
`rule="normalized"` exactly as the study ran them (`C.solve_case`, analytic
warm start). Gate: `|p − p_s6c| ≤ 0.001` at each `h` (`0.5299 / 0.5059 /
0.5015`), and `|C(10 r_M) − C_S1a| ≤ 0.0005` (`0.92506 / 0.96883 / 0.99621`).
If the gate fails, P and C are still reported, marked **not trusted**, and
nothing is tuned to make the gate pass.

**P.** The s6c grid (`L = 6`, `R_bc = 3`, `h = 0.5, 0.25, 0.125`, the s6c masses
for each `h`, i.e. **including** the s6c confound that the mass range changes
with `h`, because Morten asked for the same series). Three arms:
`published` (`ρh²`, «lås begge»), `published_raw` (eq. 6 as written) and a
`normalized` control. All three start linear. For each `h` the report gives
`p`, `SE(p)`, `scatter`, `n`, and the number of NaN and unconverged rows.

**C.** S1a (`R_bc = 4`, `M = 0.01`, `a₀ = 1`, `r_M = 0.1`): `C` at `r = 1.0 =
10 r_M`, for the same three arms at all three `h`.

**Choices the paper does not fix** (written down because the operator is
"as specified"):

* Boundary: spherical Dirichlet. The paper's `"open"` has no solution, which
  is a Lean theorem in PR #744.
* Source: a point mass on one node, `Σρh³ = M`.
* `g`: centred gradient, with the six-neighbour value reported next to it.
* `r_trans`: log-log interpolation where the shell mean equals `a₀`.
* Shell width: `±0.1 r`, minimum `0.6h`.
* Solver: Anderson, `tol 1e-9` relative, `maxiter 200`.
* Units: `a = h` in eq. (4).

H1–H4 are unchanged. Part P is **not** given a new hypothesis. It is
reported, and interpretation is Morten's.

## Amendment A3, 2026-12-11, written after the first S8c run: a script error, corrected

In the first S8c run (A2) the control arm `normalized_linear` was given
`ρ·h¹`. `ARMS` in `s8c_kjent_svar.py` set the extra power on the source to
`1`, where `0` was intended, because `normalized` already carries `h²` inside
`solve_field`. The arm therefore solved for the mass `M·h` and not `M`. The
measured Gauss flux shows it: `flux/(4πGM) = −0.125 = −h` at `h = 0.125`,
where the other arms give `−1.000`. That is the same check as the Lean
theorem `gauss_law_normalized`. This is exactly the error Morten's
clarification warned against («h² brukes én gang»).

The run is kept as it was:
`results_s8c_A2_feil_normalized_hpow1.json` and `.log`. Its numbers for
`normalized_linear` (P and C) are **invalid** and must not be quoted. Part K
(known answer, which does not go through `ARMS`) and the arms `published` and
`published_raw` were not affected: their fluxes are `−1.000` and `4πGM/h²`.
The correction is the single digit in `ARMS`. Nothing else is changed, and the
whole of S8c is re-run. From now on every result table also reports
`flux/(4πGM)`, so an error like this is visible.
