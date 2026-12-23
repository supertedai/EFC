# EFC-S/H and EFC-R: sign, S domain and insensitive fits — DRAFT

**Card:** t_3ba9a04d
**Date:** 2026-12-22
**Base:** `55287542fbd694bb2aa8215fb665c74c5206631a` (= `origin/main` when written)
**Status:** DRAFT. NOT ADOPTED. The science is the owner's; nothing here is
decided until he has said so about the science itself. No sign is chosen
in this draft.

---

## 1. What is wrong (measured on the base commit)

| # | Claim from review V2 | Verdict | Where |
|---|---|---|---|
| 1 | `efc_core` fixes rho = 1e-24 and S = 0.5 | confirmed | `src/efc/core/efc_core.py:66-67` |
| 2 | `entropy_scale` bounds 1e-28..1e-20; `1 - 1e-20 == 1.0` in float64 | confirmed, and worse: the core never reads `entropy_scale` at all | `efc_inference/runs/run_sparc.py:43-45`; `efc_core.py:56-68,84-99` |
| 3 | fallback `V_s*sqrt(r/(r+L_s))` is parameter-insensitive | partly: it ignores `entropy_scale` and `flow_constant`, not `length_scale`/`velocity_scale`. The branch that actually runs (efc_core) ignores **all four** | `efc_inference/engine/rotation.py:59-79` |
| 4 | EFC-R integrates positively, `+alpha*dPhi*dS`, clips v^2 at 0 | confirmed as a description of the code; whether the positive integral is *wrong* is open (§4) | `efc_r_correct.py:69-75,123,127` |
| 5 | synthetic g_N = 1 gives +3 / +7 at R = 4 / 8; definition gives -3 / -7 | the code gives +3 / +7 (measured). "-3 / -7" holds only for one of the two definitions in the sources (§4.1) | `compute_phi_N` |
| 6 | EFC-H profile gives S = 1.05021 at S0 = 0.1, r/rs = 3 | confirmed; it is a formula string in a spec file, not code | `theory/formal/efc-h-model/index.json:6` (mirrored in `schema/modules/efc-h-model.json:46`, `schema/efc_master.json:255`) |

Measured on the base: `EFCRotation().compute(...)` returns
`[7.07e-13, 1.41e-12, 2.00e-12, 3.16e-12]` km/s at r = 1, 4, 8, 20 kpc for
both the lower and the upper bound of every fitted parameter — identical
arrays. A fit through `run_sparc.py` therefore samples its prior.

## 2. Definitions used

* **S domain (used for the fix).** `theory/formal/efc-header/index.tex`:
  "Entropy is defined over a normalized domain: 0 <= S(x,t) <= 1."
  Repeated in `theory/formal/notation/index.tex:19` and
  `theory/formal/parameters/index.tex:18`.
* **EFC-R (not used for a fix — see §4.1).**
  `theory/formal/efc-r-model/minimal_spec.tex`:
  v^2/r = dPhi_N/dr (1 + alpha S) + alpha Phi_N dS/dr, with S in [0,1].

## 3. What the draft changes

1. **S domain (EFC-S).** `compute_energy_flow` and `entropy_field` reject S
   outside [0,1] (and NaN) with `EntropyOutOfRange`. No clipping.
2. **Fit guard.** `run_sparc.guard_fit_sensitivity` runs before sampling and
   raises `InsensitiveFitError` if any free parameter moves the curve by
   less than 1e-6 (relative) across its whole bound, if the curve is not
   finite at a bound (separate message: "not measurable"), or if the engine
   used its fallback branch. 1e-6 on a ~100 km/s curve is 1e-4 km/s, far
   below any SPARC velocity error and far above float64 round-off.
   `EFCRotation` now records `last_branch` and warns on the fallback.
   Consequence: `run_sparc` refuses to fit today, on every galaxy.
3. **EFC-R, sign-independent parts only.** `velocity_efc_r` rejects v^2 < 0
   (`NegativeVSquared`) and S outside [0,1] instead of clipping;
   `chi_squared` returns +inf for such a point. **The integral in
   `compute_phi_N` is unchanged** (open, §4.1). The self-test result is
   unchanged (alpha = 2, S_c = 0.3, S_inf = 1, r_S = 0.37 kpc, chi2 = 24.59).

"Reject, do not clip" is introduced in `efc_r_correct.py` only. These still
clip v^2 at zero and are not touched by this draft:

* `docs/papers/efc/Comprehensive-analysis-of-175-SPARC-galaxies-.../scripts/sparc175_analysis.py:88`
* `docs/papers/efc/EFC-R-SPARC/src/efc_r_sparc.py:97` (also takes `np.abs` of dPhi/dr at :96)
* `docs/papers/efc/Empirical-Validation-of-Energy-Flow-Cosmology-Cluster-Lensing-and-Galaxy-Rotation-Curves/modules/forward.py:156`

Not changed: rho, S0, S = 0.5, bounds, priors, any physical value, any
stored fit result, any file under `theory/`.

## 4. Open questions for the owner

### 4.1 Sign of Delta Phi_N in EFC-R (open — two readings in the sources)

For **negative** (Delta Phi_N = Phi_N(r) - Phi_N(r_max) <= 0):
* `EFC_R_CORE_V1_STATUS.md:9`: "ΔΦ_N(r) = Φ_N(r) - Φ_N(r_max)";
* the `compute_phi_N` docstring (same definition);
* the spec's first term uses dPhi_N/dr = +g_N, which makes
  Phi_N(r) - Phi_N(r_max) = -integral_r^r_max g_N dr'.

For **positive** (Delta Phi_N = +integral_r^r_max g_N dr', "well depth"):
* `EFC_R_CORE_V1_STATUS.md:22`: "ΔΦ_N(r) = ∫[r to r_max] (v_b²/r')dr'";
* `EFC_R_COMPLETE_ASSESSMENT.md:57` (step 1 of Attempt A);
* the code comment `efc_r_correct.py:88`, "Inner radii have Delta_Phi_N > 0";
* `EFC_R_CORE_V1_STATUS.md:27-32` (Regime B): "α·ΔΦ_N·dS/dr term vanishes →
  insufficient acceleration", i.e. the term is read as adding acceleration;
* the self-test, `V_obs = 150 ... # Needs boost` (`efc_r_correct.py:218`).

The code follows the positive reading. Two tests encode the negative
reading and stand as strict xfail (`test_delta_phi_matches_definition_for_unit_g`,
`test_delta_phi_is_consistent_with_the_first_term`). Whichever reading is
chosen, one set of sources has to be rewritten. Note also that
alpha*Phi_N*dS/dr is not invariant under Phi_N -> Phi_N + c, so the choice
of r_max as reference is itself physics, not a gauge.

### 4.2 Sign of dS/dr in EFC-S (open — the master equation and its interpretation disagree)

From `E_f = rho(1 - S)` and `grad E_f = 0` (EFC-S §3), `rho = E_0/(1 - S)`
(EFC-S §4). With constant E_0 > 0 and S < 1:

    rho' = E_0 S' / (1 - S)^2

so density falling outward (rho' < 0) requires **S' < 0**. The same file
says the opposite twice: `theory/formal/efc-s-model/index.tex:59-79` —
"As entropy increases outward, density decreases naturally" (§4) and
"dS/dr > 0" (§5). EFC-H agrees with the interpretation, not the equation:
§6 "S(x) slowly increases with radius", §7 "stable cores (low S, high rho)
... fading outskirts (higher S)". The EFC-R closure (`S_c` core, `S_inf`
background, `efc-r-model/minimal_spec.tex:44-51`), `efc_r_correct.py`
(S_c in [0, 0.3], S_inf in [0.7, 1]) and `efc_entropy.entropy_field`
all use S' > 0.

Consequence for EFC-R: the term alpha*Delta Phi_N*dS/dr carries two open
signs, Delta Phi_N (§4.1) and S' (this section). Its sign is therefore
doubly undecided.

Three hypotheses, each checked against the sources. No recommendation.

**H1 — keep the master equation, correct the interpretation.**
*Requires:* S' < 0 wherever density falls outward; EFC-S §4/§5 and EFC-H
§6/§7 rewritten; the EFC-R closure reversed (S_c > S_inf) or
re-identified; `entropy_field` and `efc_r_correct` bounds reversed.
*Supports:* the derivation rho = E_0/(1-S) is exact given two statements
that appear in every module (header, notation, S, D, H, R).
*Contradicts:* every verbal description of halos in EFC-S and EFC-H, and
every coded S profile. Local vs global S: the only source that splits S is
`docs/validation-ledger/index.md` row 27 (status "Planned"),
chi = |grad delta S| / S_global; it would allow a global S that rises with
scale while the local delta S falls, but nothing in `theory/` states that.

**H2 — the halo sits in a transition zone without strict equilibrium.**
EFC-H §6 exists and says "E_f(x) ≈ constant" in the extended halo, i.e.
approximate, not grad E_f = 0.
*Requires:* E_f varying with r, with rho = E_f(r)/(1-S) and
rho'/rho = E_f'/E_f + S'/(1-S) < 0, i.e. E_f falling outward faster than
S'/(1-S) with S' > 0; E_f(r) then becomes an extra profile, against EFC-S
§4 "without free parameters".
*Supports:* EFC-H §6 wording; dynamic stability in EFC-D §5,
dS/dt ∝ -rho + |grad E_f| (`efc-d-model/index.tex:82`): with strict
grad E_f = 0 and rho > 0 this gives dS/dt < 0, so strict equilibrium is not
a stationary state of the D dynamics, while a quasi-stationary halo needs
grad E_f ≠ 0. EFC-H §4, drho/dt ∝ E_f - R, adds E_f ≈ R as the second
stationarity condition. The H dynamics `v2 = r dEf/dr`
(`efc-h-model/index.json`) is non-zero only under H2.
*Contradicts:* EFC-S §1/§3 ("static equilibrium", grad E_f = 0 as "the
defining equation"); and with E_f' < 0 the H dynamics gives v2 < 0 — the
sign problem in the second xfail returns.

**H3 — the master equation or the identification of S must be revised.**
*Requires:* changing E_f = rho(1-S), or what S denotes (e.g. order instead
of entropy, or an explicit local/global split), in the header and notation
— which propagates to every module and to published papers.
*Supports:* the contradiction in §4.2 itself; the EFC-H profile string
leaving [0,1] (claim 6) suggests profile and normalization were never
worked out together; EFC-R uses S only through Phi_eff and does not need
rho = E_0/(1-S); the planned S_global/delta S split (ledger row 27).
*Contradicts:* E_f = rho(1-S) is the most repeated element in `theory/`
(header §2, notation, S, D, H, R minimal spec) and in the papers.

Local vs global S and dynamic stability are only addressed by the sources
named above; nothing else in `theory/` defines a local/global split or a
stability criterion beyond `parameters/index.tex` ("Gradient threshold for
stability", epsilon > 0, unspecified).

### 4.2a H2 in its strong form, and R without a functional form

Added 2026-12-22 on the owner's word («Ja, skriv det inn i EFC#775»).
**Nothing in this subsection was measured by us.** It records an external
exploratory analysis (GPT, December 2026, against base `55287542`; package
`H2-dynamikk-v1` stayed in the analyst's sandbox and was not received or
rerun here) and what we checked of it against the files.

*Reported, not measured by us:*

* The EFC-R profile `S_c + (S_inf - S_c)(1 - exp(-r/r_S))` was not a
  stationary fixed point of the minimal EFC-D law with fixed positive
  coefficients in any of 36 profile combinations on three resolutions.
* An analytic argument for the same class: with circular flow and no radial
  advection, the density law requires E_f = R everywhere; with rho' < 0,
  S' > 0 and R increasing in S / decreasing in rho, E_f' < 0 while R' > 0,
  so equality holds at most at one point. If v is read as source-free mass
  transport with an impermeable boundary, stationarity forces E_f constant.
* The length scale needed to hold S stationary grew from 0.450 to 24.679
  scale radii on [0.1, 5] (factor ~55) for p = 2, S_c = 0.1, S_inf = 0.9,
  r_S = 1.
* An extended model (saturation, volume-averaged exchange, a centring term,
  diffusion, a new S source) reached stable fronts; the same parameters gave
  a centred or an off-centre structure depending on the initial state, and a
  constant-S control also formed a core.

*Reading, if the above holds:* H2 in its strong form (the halo is EFC-D
dynamics with the minimal closed law and the EFC-R profile is its
attractor) is negative **for the tested class**. H2 in an extended form
needs one or more new functions (centring, exchange, S source, a varying
length), none of which follows from `theory/`. Core formation alone carries
no evidence for EFC, since constant S also produced it.

*Checked by us against `55287542`:*

* **R has no functional form in the theory.** Only R = R(S, rho)
  (`efc-h-model/index.tex:135`, `efc-flow-diagram/index.tex:67`), R(r) =
  R(S(r)) with "outer regions have higher propagation resistance"
  (`efc-s-model/index.tex:87-90`), and c_eff = (1+R)^-1. The linear R used
  in the analysis is the analyst's choice and turns negative at rho = 100.
  R itself is therefore not decidable from the sources — but the factor-55
  question does not need it (corrected 2026-12-22 on the owner's point).
  For the candidate L_dyn = c_ref / [(1+R) sqrt(Gamma(rho))], the outer/inner
  ratio is [(1+R_in)/(1+R_out)] * sqrt(Gamma_in/Gamma_out). The sources say
  R is higher outward (`efc-s-model/index.tex:87-90`), so with 1+R > 0 the
  first factor is <= 1: resistance can only damp the growth. Hence
  L_out/L_in <= sqrt(Gamma_in/Gamma_out) for **every** R consistent with
  the sources. Both engine forms (`grid_mikro.py:73-85`) are increasing with
  Gamma/rho non-increasing, so Gamma_in/Gamma_out <= rho_in/rho_out, i.e.
  A: L_out/L_in <= (rho_in/rho_out)^(1/2), B+: <= (rho_in/rho_out)^(1/4),
  for any rho_crit.
  *Measured by us* on the reference case (u = (1+x)^-2, S_c = 0.1,
  S_inf = 0.9, r_S = 1, x in [0.1, 5]): the required length ell_req = u/|e'|
  goes 0.4501 -> 24.679, factor 54.83 (reproduces the reported number); the
  density span is 29.75, so the bound is 5.45 (A) and 2.34 (B+), and
  rho_crit = 1 gives 4.09 and 1.83. Reaching 55 would need a density span of
  at least 3025 (A) or 9.15e6 (B+). Within this candidate, L_dyn cannot
  supply the required length growth for this profile, whatever R is; the
  missing factor (>= 10 for A, >= 23 for B+) must come from a new function.
  Not tested: other density profiles, other readings of Gamma than a squared
  local frequency (itself a new assumption), or an R that falls outward,
  which would contradict `efc-s-model/index.tex:87-90`.
* **`efc_inference/engine/enerflyt.py:7-9`** writes dS/dt = P - C - L where
  S is a *buffer* in the society model, not the entropy field. If that
  balance form is reused for S, the object must be declared first.
* **`efc_inference/engine/grid_mikro.py:78-85`** gives Gamma(rho) as a static
  function of density alone, saturating at Gamma0 (forms A and B+). A
  production term +Gamma(rho) is largest in the centre, so with a free decay
  term the comparison "with vs without micro-physics" does not measure what
  the engine contributes; it should be reported with decay fixed from theory.
* H2.6 (comparison with rotation curves) stays out of reach until one of
  the three rotation laws in §4.3 is chosen.

### 4.2b The front model is in the phase-field class (null model and identifiability)

Added 2026-12-23 on the owner's word («Ja, legg det inn i EFC#775»).
**Nothing here was measured by us except where marked.** It records a
second external analysis (GPT, December 2026, package `H2-front-v2`, kept
in the analyst's sandbox and not received or rerun here) of the extended
model in §4.2a, and our check of its arithmetic.

*Reported, not measured by us:* the extended model reached stationary fronts
in all 18 main runs (three outer radii 0.5/1/2, two resolutions, three
length laws). The front sat at 77.0 %, 79.6 % and 79.5 % of the outer radius
(R = 0.5 / 1 / 2 respectively); the analyst gives the inner and outer
density levels as about 1.5 and 0.5. When the system grew fourfold, the
front radius grew 4.13x, local L_dyn about 1 % and the half-maximum-gradient
width about 4 % (0.147 -> 0.153). The 10-90 % width of the S transition grew
from 0.168 to 0.236. With mean density 0.9 / 1.0 / 1.1 the front sat at
74.04 / 79.56 / 84.34 %. Pairs (gamma0, D) with the same D/gamma0 gave
identical widths (0.21309 for D/gamma0 = 0.012, 0.10915 for 0.003). With
gamma0 = 1 (fixed, dimensionless) mapped through H0 = 70 km/s/Mpc and c_ref
= c, L_dyn is 3.60-4.07 Gpc (form A) and 3.61-3.81 Gpc (B+); a galactic 10
kpc needs gamma0 ~ 1.8e11.

*Checked by us (arithmetic only):*

* **Front position is mass conservation, not EFC.** Take the two phase
  levels rho_hi = 1.5 and rho_lo = 0.5 (reported by the analyst, not
  derived) and mean rho_bar. With a sharp interface in a 3D sphere, the
  inner volume fraction is f = (rho_bar - rho_lo)/(rho_hi - rho_lo) and
  r/R = f^(1/3) (in 2D it would be f^(1/2)): 73.68 / 79.37 / 84.34 %
  against the reported 74.04 / 79.56 / 84.34 %, within 0.4 percentage
  points. Any two-phase system with conserved mass and these levels gives
  approximately the same numbers in the thin-interface limit. The 77.0 % at
  R = 0.5 departs from it by 2.4 points, most likely because the interface
  is not thin relative to that radius (our reading, not tested).
* **Front width is interface scaling.** w ~ 2 sqrt(D/gamma0) gives 0.2191
  and 0.1095 against the reported 0.2131 and 0.1092 (2.7 % and 0.4 %). Only
  the scaling with sqrt(D/gamma0) is supported; the prefactor 2 is an
  empirical fit here, not derived.
* **[Gamma] = T^-2, and the code says otherwise.** In
  `docs/papers/efc/EFC_Relativistic_Action_Field_Equations_Perturbation_Theory_and_Extraction/src/efc_relativistic.py`
  the constraint `box phi - Gamma(rho)` (line 61) makes Gamma carry the
  dimension of box phi, i.e. T^-2 (c = 1), given that phi is dimensionless
  (as `F = 1 + alpha*phi`, line 71, implies), while `gamma0` is annotated
  `[1/time]` (line 41).
  The analyst reports a correction draft for this annotation; it was not
  received. Not changed here: the correction is the owner's.

*Consequences for H2:*

1. **The strongest null model is the phase-field model itself**
   (a conserved scalar with a local double-well and a gradient penalty,
   Cahn-Hilliard type), not constant S. Two equilibrium levels, a front at
   f^(1/3) and a width proportional to sqrt(D/gamma0) are generic
   properties of that class. A result counts as evidence for EFC only if
   it differs from this null model, or if EFC fixes what the null model
   leaves free.
2. **gamma0 is not identifiable from the front width.** Only D/gamma0
   enters, so any fit to observations must use a second observable that
   separates them. This is a requirement on future fits, not a property of
   the data.
3. **The width claim depends on the definition.** The half-maximum width
   stays nearly constant with system size; the 10-90 % width grows 40 %. A
   pure interface profile would scale both alike, so the 10-90 % window is
   most likely sampling the outer tail where the boundary and the global
   redistribution act (our reading, not tested). "Width follows the local
   dynamics" holds only for the half-maximum width.
4. **No galactic length scale is derived.** In physical units L_dyn is the
   Hubble scale; the bound in §4.2a already shows R cannot close the gap
   for the reference profile.
5. What would make the model EFC rather than a phase-field model with EFC
   names: deriving the two levels rho_hi and rho_lo, the diffusion D and
   the rate in the width coefficient from the EFC action. A search of
   `theory/` for a double-well, phase-field or Cahn-Hilliard form finds
   none today. The package is one execution, by the analyst alone, with
   the analyst's own parameters and no independent replication.

### 4.2c Levels and width derived within H2; a dynamic discriminator

Added 2026-12-23 on the owner's word («legg v3 inn i EFC#775 også»).
**Nothing here was measured by us except where marked.** It records a third
external analysis (GPT, December 2026, report `H2-front-v3`, package kept in
the analyst's sandbox and not received or rerun here) and what we checked
against the files and by hand.

*Reported, not measured by us:*

* **Levels and width follow from the chosen H2 equations without fitting the
  front.** With s eliminated at stationarity and a planar, isolated
  interface without the centring term, zero flux at both ends fixes the two
  levels and the half-maximum width w = C sqrt(D/gamma0). Form A gives
  levels 0.47845 / 1.53648 and C = 1.99330 (B+: 0.47331 / 1.53138, 1.97514;
  constant: 0.47495 / 1.53304, 2.38393). At D = 0.006, gamma0 = 1 the planar
  width is 0.15440, against 0.15380 in the sphere with outer radius R = 1.
  The width coefficient depends only weakly on the levels: b = 3 and b = 5
  move the levels to 0.40009 / 1.62072 and 0.53241 / 1.47923 while C goes
  only from 1.99611 to 1.99241. The coefficients rest on the analyst's model
  choices (the reaction slope 9/8 among them); none is derived from an EFC
  action.
* **No closed derivation from EFC was found.** Varying rho in the
  relativistic action gives -K'(rho)(grad phi)^2/2 + lambda Gamma'(rho) and
  no diffusion law for rho. The v1.2 transport law gives a diffusion
  coefficient for E_f (below), but mapping it to the density field leaves an
  extra time derivative and a cross-gradient term. The simple v1.2 source a0
  rho + a1 rho^gamma at fixed S cannot give two locally stable levels with
  positive mobility. The v2.1 continuity law conserves the integrated energy
  but does not fix H2's global redistribution F - <F>.
* **Identifiability is stricter than §4.2b.** In forms A and B+ the u and s
  equations are unchanged under (D, gamma0) -> (aD, a gamma0) for all a > 0,
  so the whole time evolution is invariant, not only the stationary width.
  More time measurements alone cannot separate D and gamma0; only Q =
  D/gamma0 can be reported until an independent determination of one of
  them, or a justified coupling, breaks the symmetry.
* **Two models with identical final structure respond differently.** Setting
  s = s*(u) directly gives a one-field model with exactly the same
  stationary u-profiles as H2. Under a small perturbation eps cos(10 r)
  around u = 1 (planar box, no centring), after two time units the density
  amplitude grows by a factor 3.99882 (one-field) against 3.62928
  (two-field), 9.2 % below the one-field value; numerically 3.99900 and
  3.62943. This is a growing mode at the homogeneous state, not the
  stability of the formed front, not a unique EFC prediction, and it does
  not break the D/gamma0 symmetry.
* **Background-engine domain.** The core level u ~ 1.5 conflicts with the
  background engine if identified directly with rho/rho_crit; with x = eta u
  the 15 checked profiles need eta < 0.6138 (largest u 1.62928).
* **Replication (internal).** A separate AI agent given only the equations
  (semi-implicit Euler, 256/512 shells, own seeds) reproduced the v2 front
  measures over 15 combinations within 0.009 percentage points in position
  and 0.22 % in half-maximum width. External replication is requested on
  card `t_83a780f0` (in triage); it has not happened.
* **The 10-90 % width growth is partly the centring term.** At R = 2,
  setting h = 0 lowers the 10-90 % width by 16.3 %, most of the difference
  lying outside the gradient peak; some radius dependence remains with h =
  0.

*Checked by us:*

* **The stationary S law.** ds/dt = [sqrt(u)/(1+sqrt(u))](1-s) - u s = 0
  gives s* = 1/(1 + sqrt(u) + u) exactly.
* **The linear numbers at u = 1 (form A).** s* = 1/3, R = 2/3, k =
  (1+u^-1)/(1+R)^2 = 18/25. With the reported matrix M = [[11/12 - (18/25) Q
  k_m^2, -5/4], [-1/4, -3/2]] at Q = 0.006, k_m = 10, the eigenvalues are
  0.63129 and -1.64662 and the one-field rate is 0.693. Propagating the
  initial state (1, -1/6) (s on s*) for two time units gives 3.62928 against
  exp(2 x 0.693) = 3.99882. The 9.2 % difference (relative to the one-field
  value) reproduces. We did not derive M itself.
* **The tanh estimate of C.** 2 arcosh(sqrt 2) sqrt(2 (18/25)/(9/8)) =
  1.99432, as reported. The full quadrature (1.99330) was not rerun.
* **The background-engine limit.**
  `efc_inference/engine/efc_background.py:137-152` (at `55287542`) returns
  infinite stiffness for rho/rho_crit >= 1, and writes Gamma as Gamma/H0^2
  (dimensionless), consistent with [Gamma] = T^-2 in §4.2b. 1/1.62928 =
  0.6138 reproduces the eta bound.
* **The v1.2 transport law.**
  `docs/papers/efc/EFC-v1.2-Foundational-Framework/index.json` (at
  `55287542`) has tau d_t E_f - div[K(S) grad E_f] = lambda sigma - J with
  K(S) = K0 (1 + beta S)^p and a Rayleigh term (1/2) tau (d_t E_f)^2, so
  D_E(S) = K0 (1 + beta S)^p / tau for constant positive tau follows. The
  entry calls this "Maxwell-Cattaneo" relaxation, but the stated law is
  first order in time; a Maxwell-Cattaneo (telegraph) law would carry a
  second time derivative (our reading).

*What this adds to H2:* the final geometry of H2 cannot reveal which
dynamics produced it, and in forms A and B+ neither final geometry nor time
response can fix gamma0 apart from D. What would make the model EFC rather
than a phase-field model with EFC names is still the same as in §4.2b item
5, now with a time-scale: a physical clock (tau, or a reaction rate) derived
from EFC that sets the relaxation and gives a measurable response different
from generic phase-field dynamics. None of this is derived yet, and the
report sets no pre-registered decision threshold.

### 4.3 Also left open (strict xfail)

* **The EFC-H S profile.** `S0 + 1 - exp(-r/rs)` leaves [0,1] for
  r > rs*ln(1/S0). The intended form is not written anywhere.
  `test_h_model_profile_stays_in_domain`.
* **The EFC-S/H rotation law.** `efc_core.rotation_velocity` uses
  v^2 = |E_f| r; `efc-h-model/index.json` defines v2 = r dE_f/dr, zero for
  the constant baseline and negative for falling E_f. `np.abs` hides the
  sign. `test_core_rotation_matches_h_model_dynamics`.
* What the rotation engine *should* compute so that the parameters act.

## 5. Results that may be affected (listed, not rerun)

* Anything produced by `efc_inference/runs/run_sparc.py`, including reports
  and `--publish` writes to Neo4j (`publication_support` chi2): the curve
  did not depend on the fitted parameters.
* SPARC-175 paper directory, EFC-R "Core v1" material built on
  `efc_r_correct.py`: `EFC_R_CORE_V1_STATUS.md`, `EFC_R_COMPLETE_ASSESSMENT.md`
  (Attempt A), `EFC_R_DOMAIN_OF_VALIDITY.md`, `EFC_R_REGIME_MAP.md`
  (chi2/dof per galaxy and regime) — affected by whichever way §4.1/§4.2 are
  decided, not by this draft (the integral is unchanged). Fit points with
  v^2 < 0 are now rejected instead of scored as v = 0.
  `COMPLETE_EVIDENCE_PACKAGE.md` already marks this implementation as
  failed; the published SPARC-175 fits use the phenomenological
  `EFCRotationCurve` and do not import the changed code.
* `scripts/validate_efc.py --dataset sparc` now raises `EntropyOutOfRange`
  (its mock S = 0.5 + 0.1 z reaches 3.5 at z = 30). `--dataset jwst` and
  `--dataset desi` (z <= 5, S <= 1.0) are unchanged.
* `src/efc/validation/efc_validation.py`, `scripts/run_efc_baseline.py`:
  use `EFCModel` (S = 0.5, in range); behaviour unchanged.
