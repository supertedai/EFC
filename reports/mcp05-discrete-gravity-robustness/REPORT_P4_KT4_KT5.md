# P4, KT4 and KT5 — the three remaining numbers, re-derived

**Target:** *Discrete Entropic Gravity on a Cubic Graph: Emergent Newtonian and MOND
Regimes with Λ-Locked Screening*, DOI [10.6084/m9.figshare.31348411](https://doi.org/10.6084/m9.figshare.31348411),
package `docs/papers/efc/Discrete_Entropic_Gravity_on_a_Cubic_Graph_.../`.

**What this is:** the follow-up to the robustness study of `C` (KT2/P1) and the
mass-scaling exponent (KT3/P2) in `REPORT.md`. That study covered two of the five
hard-coded numbers in the package. This one covers the other three: the
superposition violation `13.7 %` (KT4), the external field effect (KT5) and the
growth check behind the sealed prediction P4 (`σ₈ = 0.805`,
`fσ₈(z=0.51) = 0.463`, `ε₀ = 0.8 %`). It is **not** a physics claim, and it
changes no primary source, DOI, Atlas status or sealed prediction.

**Author:** researcher (Opus, `role:researcher`) · **Card:** `t_df5199b0` ·
**Parent:** `t_1027d784` (PR #713) · **Branch base:** `wt/t_1027d784`,
`7408202b` · **Date:** 2026-12-05 · **Revision:** r1.

---

## TL;DR

| # | Question | Answer |
|---|---|---|
| 1 | Is `δΦ/Φ_max = 13.7 %` (KT4) a property of the operator? | **No — and the quantity as defined is not well posed.** Eq. (4)–(6) depend on `Φ` only through differences, so `Φ → Φ + c` is an exact symmetry and `δΦ` shifts by `−c`. Measured: `14.08 % / 25.52 % / 62.14 %` for `c = 0 / +1 / −2.5` at one fixed configuration, with the predicted shift law confirmed to `10⁻⁴`. With the natural `Φ = 0`-at-the-boundary gauge, box/rule/boundary/source choices move it over `12.39 % … 25.83 %` and `a₀` over `0.07 % … 15.64 %`; at the paper's own three `a₀` values it is `0.07 % / 12.62 % / 14.92 %`, and `13.7 %` needs `a₀ ≈ 0.87` (`N = 41`). The gauge-invariant replacement, `max|δ**g**|/max|**g**|`, is `3.5 %` (`a₀ = 1`) and `4.3 %` (`a₀ = 10`). |
| 2 | Does enhancement decrease monotonically with external field (KT5)? | **Yes, and it is now a number.** With a uniform field imposed on the Dirichlet surface, the MOND boost at `r = 4h` falls `3.847 → 2.762 → 1.211 → 1.0008` for `g_ext/a₀ = 0 → 0.3 → 1 → 10`; the boost halves at `g_ext = 0.48 a₀`; the log-slope is `−0.49` (`r = 4h`) over `0.03 < g_ext/a₀ < 3`. Monotone for `r ≥ 3h`; at `r = 2h` there is a `+0.05 %` non-monotone step. Cross-checked with a neighbour-mass construction (2 % agreement, 6 % at the largest field). **But the test does not discriminate the operator**: a pure-`μ(x) = x` control shows the same effect, larger (`4.357 → 0.839`, i.e. below Newtonian). |
| 3 | Is P4 (`ε₀ = 0.8 %` from `β = 0.08`) reproduced? | **The prediction cannot be evaluated as stated, and the number does not follow from the stated inputs.** Eq. (16) with the declared "no Poisson modification" and no `H(a)` modification *is* ΛCDM: `ε₀ ≡ 0` exactly (integrator validated against the paper's own ΛCDM row, `fσ₈(0.51) = 0.47419` vs `0.473`, `+0.25 %`). Neither `β = 0.08`'s multiplier nor the `H(a)` modification is defined anywhere in the paper or package. Under five explicit candidate readings, `β = 0.08` gives `ε₀` between `0.14 %` and `23.53 %` — a factor `173` — none of them a prediction. Under the only reading of the right magnitude (extra vacuum energy, amplitude `β`) `β = 0.08` gives `ε₀ = 0.561 %`, and `ε₀ = 0.8 %` requires `β = 0.115`. |

---

## 1. What exactly is hard-coded

`src/kill_tests.py` returns literals for both remaining kill tests:

```python
def run_kt4() -> KillTestResult:            # measured_value=0.137
    ...                                      # no superposition is computed
def run_kt5() -> KillTestResult:            # result="PASS", no measured_value
    ...                                      # notes="monotonic decrease ..."
```

`src/growth_check.py` does the same for the whole of section 6:

```python
def lcdm_baseline():       return GrowthResult("LCDM", 0.811, 0.473, None)
def background_modified(beta=0.08):
    return GrowthResult(f"Background modified (beta={beta})", 0.805, 0.463, 0.008)
```

No ODE is integrated anywhere in the package (`src/growth_check.py` imports
`math` and `dataclasses`; there is no integrator in `src/`). This report
re-derives all three quantities from the paper's own equations with the
instrument validated in `REPORT.md` (`aqual3d.py`; discrete Gauss law exact to
`3e-9`, `C` reproducing analytic AQUAL), and, for P4, with a growth integrator
validated against the paper's own ΛCDM row.

---

## 2. KT4 — broken superposition

### 2.1 What the paper fixes, and what it does not

| quantity | specified? |
|---|---|
| number of masses | yes — two, equal |
| separation | yes — `d = 8a` |
| definition of `δΦ` | yes — `Φ_joint − (Φ₁ + Φ₂)` |
| definition of `Φ_max` | **no** |
| `a₀` (the interpolation scale) | **no** — the paper reports KT1/KT2 at `a₀ = 0.001, 0.5, 2.0` but not which one KT4 used |
| box size / `N` | **no** |
| boundary rule | **no** — `data/parameters.json` declares `"open"`, which has no solution for a net monopole (see `REPORT.md` §5) |
| source smearing | **no** — "point mass" on a graph means a number of nodes that is not stated |
| gauge of `Φ` | **no**, and the paper does not indicate that one is needed |

Five of those eight turn out to move the quoted ratio by more than the number
itself. That is the content of this section.

### 2.2 The definition is gauge-dependent

Eq. (4)–(6) depend on `Φ` only through `Φ_i − Φ_j`, so adding a constant to `Φ`
leaves the weights and the equation unchanged: with a uniform Dirichlet value
`c`, every solution shifts by `c`, and therefore

```
δΦ(c) = δΦ(0) − c          Φ_max(c) = Φ_max(0) + c
```

Both numerator and denominator move, in opposite directions. Measured at
`N = 41, h = 1, a₀ = 1, M = 1`, masses at `x = ±4`:

| `φ_bc` | `δΦ_peak` | `Φ_max` | `δΦ/Φ_max` | shift measured / predicted |
|---|---|---|---|---|
| `0` | 0.9173 | 6.5138 | **14.08 %** | — |
| `+1.0` | 1.9173 | 7.5138 | **25.52 %** | `−1.0000 / −1.0` |
| `−2.5` | 2.4943 | 4.0138 | **62.14 %** | `+2.5000 / +2.5` |

The shift law holds to four decimals, so this is not a numerical artefact: it is
the symmetry of the operator. **A potential-difference ratio is not an observable
of this theory unless a gauge is declared**, and the paper declares none. The
gauge-invariant object is the gradient-level violation; it is reported in §2.6.

This also explains the box dependence in §2.4: the natural gauge `Φ → 0` at the
outer boundary is not the same physical gauge at two different boundary radii,
so the "same" measurement at two box sizes is not the same measurement.

### 2.3 The missing parameter: `a₀`

`d = 8h`, single-node sources, sphere boundary at `r = 20h`, `N = 41`, `M = 1`.
`x_mid` is the Newtonian field of one mass at the midpoint in units of `a₀`
(`x_mid = (GM/(d/2)²)/a₀ = 0.0625/a₀`), i.e. the regime of the interaction region:

| `a₀` | `x_mid` | `δΦ/Φ_max` (peak) | at the midpoint | rms | 
|---|---|---|---|---|
| 0.03 | 2.08 (Newtonian at midpoint) | 3.67 % | 20.7 % | 28.3 % |
| 0.1 | 0.63 | 7.28 % | 30.0 % | 33.7 % |
| 0.3 | 0.21 | 11.11 % | 34.6 % | 35.6 % |
| 1.0 | 0.063 | 14.08 % | 36.8 % | 36.3 % |
| 3.0 | 0.021 | 15.22 % | 37.7 % | 36.5 % |
| 10.0 | 0.0063 (deep MOND) | 15.64 % | 38.1 % | 36.6 % |

The ratio is **not** constant: it is a function of the field strength in units of
`a₀`, rising from `3.7 %` in the Newtonian regime and saturating at `15.6 %` in
deep MOND (`a₀ ≥ 3`), where the operator is scale-free and `a₀` drops out
identically. `13.7 %` corresponds to `a₀ = 0.87` in this configuration.

Measured at the three `a₀` values the paper *does* report (for KT1/KT2, same
`N = 41`, `d = 8h`): `a₀ = 0.001 → 0.07 %`, `a₀ = 0.5 → 12.62 %`,
`a₀ = 2.0 → 14.92 %`. None of them is `13.7 %`; the quoted value falls between
the last two. So the number is *reproducible* at an unreported `a₀`; it is *not*
reproducible as a constant of the operator.

The saturation value is itself not a constant: see §2.4.

### 2.4 Everything else that moves it

All at `a₀ = 1` unless stated; `d = 8h` throughout, as the paper specifies:

| configuration | `δΦ/Φ_max` | note |
|---|---|---|
| `N = 31`, `R_bc = 15h` | 12.39 % | box |
| `N = 41`, `R_bc = 20h` | 14.08 % | baseline |
| `N = 61`, `R_bc = 30h` | 16.22 % | box |
| `N = 81`, `h = 0.5` (same box, `d = 4`) | 13.58 % | resolution + separation together |
| `rule = published` (source `4πGρ`, no `h²`) | 21.61 % | discretization convention |
| `bc = dirichlet` (margin shell) | 22.27 % | boundary rule |
| source smeared over `r_s = 2h` | 25.83 % | source model |
| `a₀ = 10`, `N = 31 / 41 / 81` | 13.85 % / 15.64 % / 19.21 % | box, deep-MOND regime |

And the retained knob, the separation, measured in the deep-MOND regime
(`a₀ = 10`, `N = 61`): `d = 4h → 23.24 %`, `8h → 17.85 %`, `12h → 14.59 %`,
`16h → 12.18 %`. The paper pins `d = 8a`, so this one is fixed; it is listed to
show the shape — the ratio falls roughly as `d^(-0.46)`.

Range over choices the paper does not state, at the paper's own separation:
**3.7 % to 25.8 %, plus any value at all by gauge choice.**

### 2.5 The controls: how much of this is numerics?

| control | result |
|---|---|
| `μ = 1` (Newtonian) | `δΦ_peak = 6.6e-12`, `δΦ/Φ_max = 2.0e-12` — the violation is entirely nonlinear, as it must be for a linear operator |
| solver tolerance `1e-8` vs `1e-10` | `0.140819954` vs `0.140819955` — identical to 8 decimals |
| equation residual | `≤ 9.6e-10` relative, all runs converged |

So the spread in §2.3–2.4 is a property of the configuration, not of the solve.

### 2.6 The gauge-invariant replacement

`δ**g** = ∇Φ_joint − ∇Φ₁ − ∇Φ₂` is invariant under `Φ → Φ + c`. Measured
(centred differences, all interior nodes):

| `a₀` | `max|δg|/max|g|` | `mean|δg|/mean|g|` | `max|g|` |
|---|---|---|---|
| 1.0 | **3.54 %** | 35.4 % | 1.95 |
| 10.0 | **4.32 %** | 35.8 % | 5.30 |

The peak normalisation and the mean normalisation differ by an order of
magnitude, which is itself a statement about the field: the violation is
concentrated where the field is weak (between and outside the masses), while
`|g|` peaks at the sources. The mean-field figure (~35 %) is the closer analogue
of what a "13.7 % violation" is trying to say, and it is stable across the two
regimes tested. Anyone who needs a single number from KT4 should use this pair,
not the potential ratio.

### 2.7 The one claim of the paper that survives

"Smooth spatial structure (not noise)" — confirmed and quantified. The `δΦ`
field has coherence length `rms(δΦ)/rms(|∇δΦ|) = 7.4 h`, i.e. `≈ 0.93 d`: it
varies on the separation scale, not on the grid scale, and
`peak/rms = 2.75`. The violation is structural.

### 2.8 Verdict for KT4

`13.7 %` is not an operator constant and, as defined, is not an operator
observable. It is the value of a gauge-dependent ratio at an unreported `a₀`, in
an unreported box, with an unreported boundary rule and source model; the same
operator produces `3.7 %` to `25.8 %` over those choices and any value at all
under a change of gauge. What can be stated without further specification is the
gauge-invariant field-level violation: `3.5 %` of the peak field, `35 %` of the
mean field, at both `a₀ = 1` and `a₀ = 10`.

---

## 3. KT5 — external field effect

### 3.1 The construction the paper does not give

The paper says the EFE is "qualitative" and that a quantitative measurement
"requires galaxy-pair boundary conditions". Two explicit constructions were used:

**A. Uniform field on the Dirichlet surface (primary).** `Φ_bc = Φ_self(r) − g_ext·x`,
where `Φ_self` is the analytic AQUAL potential of the test mass vanishing at the
shell. This imposes a field of exactly `g_ext` at every pinned node, for any box.
The interpolation function used for `Φ_self` is the one of the run — otherwise a
boundary/interior mismatch is read as an external-field response (§3.5).

**B. Neighbour mass (cross-check).** A second point mass at distance `D`; its own
solved field at the test mass is `g_ext`. This is the galaxy-pair construction.

### 3.2 The estimator, and why the axis matters

The internal response is read on the axis **perpendicular** to the external
field, at `(0, ±r, 0)` with `g_ext ∥ x`. There the external field has no radial
component at all, so the radial difference isolates the internal field without
subtracting anything. On the parallel axis the external field cancels in the same
`½(g₊ − g₋)` combination; the difference between the two axes is the quadrupole
distortion the external field induces, and it is reported as an anisotropy rather
than averaged away.

`E(r) = g_int(r)/(GM/r²)` is the enhancement; `B(r) = E(r)/E_newton(r)` divides
out the discretization bias by using the Newtonian solve at the same node, and is
the quantity the EFE is about.

### 3.3 The curve

`N = 41, h = 1, M = 1, a₀ = 1`, test radius `r = 4h` (`g_N = 0.0625`, `x = 0.0625`,
deep MOND internally), sphere boundary at `R_bc = 20h`:

| `g_ext/a₀` | `E` (perp) | `E` (parallel) | anisotropy | `B = E/E_newton` | `C = g/√(a₀g_N)` |
|---|---|---|---|---|---|
| 0 | 4.4261 | 4.4261 | 1.0000 | **3.847** | 1.1065 |
| 0.01 | 4.4255 | 4.4214 | 1.0009 | 3.847 | 1.1064 |
| 0.03 | 4.4193 | 4.3886 | 1.0070 | 3.841 | 1.1048 |
| 0.1 | 4.3199 | 4.2088 | 1.0264 | 3.755 | 1.0800 |
| 0.3 | 3.1773 | 2.9244 | 1.0864 | 2.762 | 0.7943 |
| 1 | 1.3936 | 1.5846 | 0.8795 | **1.211** | 0.3484 |
| 3 | 1.1640 | 1.2242 | 0.9508 | 1.012 | 0.2910 |
| 10 | 1.1514 | 1.1573 | 0.9949 | **1.0008** | 0.2878 |

(`E_newton = 1.150480` at this node — the +15 % over 1 is the discretization bias
of a centred difference at `r = 4h`, which is exactly why `B` is quoted.)

- **Monotone** for `r = 3h, 4h, 5h, 6h`. At `r = 2h` there is a non-monotone step
  of `+0.05 %` between `g_ext/a₀ = 0.01` and `0.03` — one order of magnitude above
  the Newtonian-control noise (§3.5) but three orders below the effect at
  `g_ext = a₀`, so it is reported as a low-`r` discretization feature, not as
  physics.
- **Half-suppression** (`B = 2`): `g_ext = 0.48 a₀`.
- **Log-slope** `d ln E/d ln g_ext` over `0.03 < g_ext/a₀ < 3`: `−0.337` at `r = 3h`,
  `−0.494` at `r = 4h`, `−0.601` at `r = 5h`.

### 3.4 The "radial projection" ambiguity

The paper says "after radial projection". The two projections are not the same
measurement: at `g_ext = a₀` they differ by a factor **1.137** (`1.3936`
perpendicular vs `1.5846` parallel), and the anisotropy changes sign across the transition
(`1.086` at `0.3 a₀`, `0.880` at `1.0 a₀`, `0.995` at `10 a₀`). The monotonicity
claim holds for both, but the number does not.

### 3.5 Controls

| control | result |
|---|---|
| `μ = 1` (linear operator) | `E = 1.1504801 / 1.1504825 / 1.1504825 / 1.1504825` for `g_ext/a₀ = 0 / 0.1 / 1 / 10` — the measured "EFE" is `2e-6` relative, i.e. absent |
| boundary radius `R_bc = 15h / 20h / 30h` | `E(r=4) = 4.3044 / 4.3199 / 4.3317` at `g_ext = 0.1 a₀` (`0.6 %` spread), `1.3911 / 1.3936 / 1.3951` at `g_ext = a₀` (`0.3 %`) |
| neighbour mass, `M_ext = 10, D = 12` (`g_ext = 0.231 a₀`) | `E(r=3) = 3.102` vs `≈3.2` from construction A — 2 % |
| neighbour mass, `M_ext = 40, D = 12` (`g_ext = 0.493 a₀`) | `E(r=3) = 2.323` vs `≈2.37` — 2 % |
| neighbour mass, `M_ext = 40, D = 6` (`g_ext = 1.389 a₀`) | `E(r=3) = 1.440` vs `≈1.53` — 6 % (the largest gap; the neighbour's field is not uniform across the test region) |
| pure-MOND `μ(x) = x` | `E(r=4) = 4.357 → 0.839` for `g_ext/a₀ = 0 → 1` |

The last row is the important one. **A different nonlinear interpolation function
shows the same effect, and a stronger one** (the internal field is driven *below*
Newtonian). Whatever KT5 tests, it is a property of nonlinear `μ` in general; it
does not discriminate this operator from any other AQUAL-type operator — exactly
the caveat the paper itself attaches to KT4.

### 3.6 Verdict for KT5

The qualitative claim is correct and is now quantified: the enhancement falls
from a factor `3.85` to `1.00` as the external field rises through `a₀`, with
half-suppression at `0.48 a₀` and a log-slope near `−0.5`. It is also generic —
the pure-MOND control shows it more strongly — so it is a consistency check, not
evidence for the operator. The reported `PASS` carries no number and no
construction; the two projections differ by `13.7 %`, so "after radial
projection" needs to be replaced by a defined estimator (the perpendicular-axis
one above) before any paper quotes a KT5 value.

---

## 4. P4 — the growth check

### 4.1 What is specified

Section 6 gives eq. (16),

```
δ̈ + 2H(a) δ̇ − (3/2) Ω_m H₀² (1+z)³ δ = 0
```

"solved with the modified `H(a)`", for "the background modification derived from
the same Λ-locked coupling (with `β = 0.08`, background channel only, no Poisson
modification)", and a table (`σ₈ = 0.805`, `fσ₈ = 0.463`, `ε₀ = 0.8 %` against
`0.811 / 0.473`). Sealed prediction P4 (`index.json`) states
`ε₀ ≈ 0.8 % at z ≈ 0.5`, falsifiable by "reproducing the growth-ODE with the
specified background channel and finding `ε₀` inconsistent with ~0.5–1.0 %".

What is **not** specified anywhere in the paper, in `data/parameters.json`
(`{"beta": 0.08, "channel": "background only (no Poisson modification)"}`) or in
the package's code:

1. **what `β` multiplies.** No term in eq. (7)–(10) carries `β`; the coupling
   there is `μ_Λ ∝ Λ`, which is a static bulk term, not an expansion rate.
2. **what the modification of `H(a)` is.** Section 4 ends at a static screening
   length `L_Λ ∼ Λ^{-1/2}`; no `H(a)` is derived from it.
3. **at which redshift `ε₀` is defined.** The table gives one number for both
   "total growth suppression" (z = 0) and P4's "at z ≈ 0.5"; those differ by
   about a factor two for any background modification (§4.6).

The sibling package with a DOI (`Cosmological_Growth_Constraints_on_Λ-Locked_…`,
`10.6084/m9.figshare.31348414`) does not supply it either: its
`src/scenario_runner.py` returns `PAPER_RESULTS` as literals and its
`growth_equation.py` contains no integrator.

### 4.2 The integrator, validated on the paper's own baseline

`p4_growth.py` integrates eq. (16) in `ln a` (fourth-order DOP853, `rtol 1e-10`),
from `a = 1e-3` with the matter-era initial condition `δ = δ' = a`, Planck 2018
parameters (`Ω_m = 0.315`, `H₀ = 67.4`), `σ₈` normalised at z = 0.

| quantity | integrated | paper | deviation |
|---|---|---|---|
| `σ₈(z=0)`, ΛCDM | 0.8110 | 0.811 | by normalisation |
| `fσ₈(z=0.51)`, ΛCDM | **0.47419** | 0.473 | `+0.25 %` |
| `f(z=0.51)`, ΛCDM | 0.76427 | — | |

Stable under `rtol 1e-8…1e-12` and `a_start 1e-2…1e-4` (spread `5.6e-10`). The
paper's baseline row is therefore reproduced by the code; the discrepancy to
explain is in the modified row, not in the machinery.

### 4.3 Eq. (16) as written is ΛCDM

With `μ_growth = 1` (the declared "no Poisson modification") and the only `H(a)`
available — the unmodified one — eq. (16) *is* the ΛCDM growth equation. The
integration returns `ε₀(z=0) = 0.0` and `ε₀(z=0.51) = 0.0` to machine precision.
`0.8 %` cannot come from the equation as specified; it requires a background
modification that is nowhere stated. That is the finding the card asked for, and
it is not a reason to guess one.

### 4.4 The spread over candidate readings of `β`

To show what "not specified" costs, five explicit readings of
`H² → H²[1 + β X(a)]` were integrated. They are **ansätze**, labelled as such;
none is claimed to be the paper's.

| reading of `β` | `H²(a)` | `ε₀(β=0.08)` | `fσ₈(0.51)` |
|---|---|---|---|
| extra vacuum energy | `Ω_m a⁻³ + Ω_Λ(1+β)` | **0.561 %** | 0.4692 |
| multiplicative, late universe only | `H²_ΛCDM · (1 + β Ω_Λ(a))` | 0.561 % | 0.4692 |
| multiplicative on the `Ω_Λ(a)` term | `Ω_m a⁻³ + Ω_Λ(1 + β Ω_Λ(a))` | 0.136 % | 0.4731 |
| uniform rescale | `H²_ΛCDM · (1 + β)` | 23.53 % | 0.3520 |
| multiplicative on the matter term | `H²_ΛCDM · (1 + β Ω_m(a))` | 23.16 % | 0.3553 |

(`Ω_Λ(a) = Ω_Λ/(Ω_m a⁻³+Ω_Λ)`, `Ω_m(a)` its complement. Each row is a full,
self-consistent integration with that `H(a)`; none is fitted to the target.)

`ε₀` at the stated `β = 0.08` therefore lies anywhere in `0.14 % … 23.5 %`, a
factor `173`. Two of the five readings put it outside P4's own falsification band
by a factor of 20 or more; one puts it inside the band but not at `0.8 %`. **The
pair (`β = 0.08`, `ε₀ = 0.8 %`) is not a prediction until the multiplier is
defined** — the same `β` "predicts" a `0.56 %` suppression and a `23 %` one.

Sensitivity to what *is* specified is small: `Ω_m` from 0.30 to 0.33 moves `ε₀`
by `±0.015` percentage points. The source term of eq. (16) is not a further
ambiguity — `(3/2)Ω_m0 a⁻³H₀² = 4πGρ_m` is independent of the modified `H`, and
the paper writes it that way; the integrations above use that form. Writing the
source instead with the model's own `Ω_m(a) = Ω_m0 a⁻³/(H/H₀)²` would be
inconsistent with the declared "no Poisson modification" and would give
`1.262 %` instead of `0.561 %`; it is noted only because it is a plausible way a
hand calculation could have landed near `0.8 %`. The spread in the table above
is not a cosmology problem.

### 4.5 What amplitude is required for the sealed band

Inverted by bisection on the same integrator:

| `ε₀` target | `β` required (extra-vacuum reading) | `β` required (uniform rescale) |
|---|---|---|
| 0.5 % | 0.0711 | 0.00135 |
| 0.8 % | **0.1153** | 0.00217 |
| 1.0 % | 0.1454 | 0.00272 |

Under the reading that has the right magnitude, the stated `β = 0.08` gives
`0.561 %` — inside the band, but `30 %` below the quoted `0.8 %`; reaching
`0.8 %` needs `β = 0.115`, i.e. 44 % larger than stated. Under the other
readings the required amplitude is a factor 50 smaller. Note also what the
required amplitude means: `ε₀ ≈ 0.8 %` corresponds to a `7.9 %` increase in
`H²` at `z = 0` (`9.96 %` for `ε₀ = 1.0 %`), which is a large modification of the expansion history for
a "minimal consistency check".

### 4.6 The table's two numbers are not simultaneously reproducible

A background-only modification suppresses growth more at late times, so
`ε(z=0.51) < ε(z=0)` always: measured `ε₀(0.51)/ε₀(0) = 0.53 … 0.98` across all
readings. The paper's table instead has `0.74 %` suppression in `σ₈(z=0)` and
`2.11 %` in `fσ₈(z=0.51)` — a ratio of `2.86`. Integrated, no reading produces
more than `1.90`; the extra-vacuum family gives `1.89–1.90` and the strong
families `1.05–1.10`. Matching the two rows separately:

| matched to | `β` | other row |
|---|---|---|
| `σ₈ = 0.805` | 0.1063 | `fσ₈ = 0.4676` (paper 0.463) |
| `fσ₈ = 0.463` | 0.1833 | `σ₈ = 0.8009` (paper 0.805) |

So the pair `(0.805, 0.463)` does not lie on any one-parameter background curve:
the numbers are individually close to reachable, but not together (residual
`1.0 %` in `fσ₈` when `σ₈` is matched). This is a smaller effect than §4.4 but it
is independent of how `β` is read, and it is the kind of thing a table computed
by hand produces.

For completeness, the *disabled* channel, measured by enabling it: a Poisson
modification `μ_growth = 1 + δ` with `δ = 10⁻⁴ … 10⁻²` gives `ε₀ = −0.04 % …
−3.8 %` — i.e. it *enhances* growth, as `δ > 0` must. A `0.8 %` suppression
therefore requires the *other* sign, `μ_growth − 1 = −2.1 × 10⁻³`
(`−1.3 × 10⁻³` for `0.5 %`), which is precisely the "perturbation-level
`μ(a) < 1` channel" the paper declares disabled. So the paper's numbers are
internally coherent about *which* channel acts: a background-only modification
cannot produce growth suppression with `μ ≥ 1`, and the table's suppression is
of the right sign for the disabled channel. The size it would need there
(`2 × 10⁻³`) is small; the point of quoting it is that "0.8 % in `σ₈`" is the
kind of number a `μ < 1` channel produces at the `10⁻³` level, so the claim that
this channel is off cannot be checked from the number alone.

### 4.7 Verdict for P4

P4 is not currently a computable prediction. Its falsification criterion
("reproducing the growth-ODE with the specified background channel") cannot be
executed, because the channel — both `β`'s multiplier and the `H(a)`
modification — is not specified; and the reported `ε₀ = 0.8 %` does not follow
from the one input that is given (`β = 0.08`, which yields `0.56 %` under the
natural reading). What *is* established here: the equation as written gives
`ε₀ = 0`; the value depends on an undefined choice over a factor `173`; the
required `β` for the quoted `0.8 %` is `0.115`; and the table's `(σ₈, fσ₈)` pair
is not on one background-only curve. Whether P4 should stay "sealed" is a status
question outside this card's scope.

---

## 5. Incidental findings (affecting the parent study and the neighbouring package)

1. **`Mesh.density_point(M, center=…)` silently ignores `center` when `r_s` is
   `None`** — the mass is placed at the central node. `common.py:57` passes
   `center` through, and two scripts in `REPORT.md` ("offset 1.5h" in
   `s3_bc_source.py` and `s3b_p_variants.py`) rely on it. Those two runs therefore
   measured the *centred* source, not an offset one, and the claim "`p = 0.504–0.506`
   across every boundary/source choice" does not include a source-placement test.
   This study does not patch the shared function (to keep the parent numbers
   reproducible) and uses `kt4_superposition.point_source()` instead. The effect
   on `p` was not re-measured here and is not claimed.
2. **The sibling package `10.6084/m9.figshare.31348414` is also a table**
   (`scenario_runner.PAPER_RESULTS`, `run_all_scenarios()` returns literals). Its
   Λ-locked row claims `σ₈` `0.4 %` *above* ΛCDM, while this paper's P4 claims
   `0.7 %` *below*; the two are different channels (effective `G` vs background
   `H`) but both are attributed to "the same Λ-locked coupling", and neither ships
   the integration that would show which sign the coupling gives. Flagged, not
   adjudicated — outside this card.
3. **KT1's slopes are also literals** (`run_kt1()` returns text, no
   `measured_value`); they were not re-measured here.

---

## 6. What this does not establish

- Nothing about whether the operator is a good description of gravity. All three
  sections measure a numerical operator on a graph; none of them is a physics result.
- No claim that `13.7 %`, `PASS` or `0.8 %` were *invented*. Each is within the
  range the operator can produce; the finding is that the *configuration* which
  produces it is not stated, and that one of the three (KT4) is not gauge
  invariant as defined.
- No statement about `β`'s intended meaning. The five readings in §4.4 are
  explicit ansätze; the paper's is missing, and that is the finding.
- The KT5 neighbour cross-check agrees to `2–6 %`, not better; the residual is
  attributable to the neighbour's own nonlinearity and field gradient, which were
  not modelled.
- `p` for the source-offset variant of the parent study (finding 1) is not
  re-measured here.

---

## 7. Reproduction

```
python3 p4_growth.py                                  -> results_p4.json          (~20 s)
python3 kt4_superposition.py --stage a0                \
        --stage variants --stage smearing --stage controls \
        --stage gauge --stage separation --stage boxsat -> results_kt4.json        (~75 min)
python3 kt5_efe.py                                    -> results_kt5.json         (~25 min)
python3 summarize_p4_kt4_kt5.py                       -> results_summary_p4_kt4_kt5.json
pytest -q test_p4_kt4_kt5.py                          (6 checks, ~25 s)
```

`run_all.sh` runs all of it in order. `kt4_superposition.py` merges into an
existing `results_kt4.json`, so the stage order matters and is the one above.
Times are on one core with `openblas` free to use several; the `N = 81` box and
the `N = 61` scans dominate.

Environment: `/home/morten/.venvs/efc-mcp05/bin/python` (numpy 2.5.5,
scipy 1.18.1). Branch base `7408202b` (`wt/t_1027d784`), which carries PR #713.
Every number quoted above is a field in one of the three `results_*.json` files;
`results_summary_p4_kt4_kt5.json` holds the condensed table and the two
interpolations (`a₀` reproducing `13.7 %`, external field at which the boost
halves).

Changes to shared files in this revision, both additive: `aqual3d.solve_field`
accepts an array `phi_bc` (needed for the uniform external field; the scalar path
is unchanged, and the parent's numbers are unaffected), and `run_all.sh` gains the
new stages.

---

## 8. Revision log

- **r1 (2026-12-05)** — first version. KT4: gauge test, `a₀` scan, box / rule /
  boundary / smearing / separation variants, Newtonian control, noise floor,
  gradient-level replacement. KT5: two external-field constructions, quantified
  curve and slopes, Newtonian and pure-MOND controls, boundary sensitivity.
  P4: validated integrator, `ε₀ ≡ 0` for eq. (16) as written, five explicit
  readings of `β`, required amplitudes, internal consistency of the table.
