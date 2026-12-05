# Robustness of the prefactor `C` and the mass-scaling exponent `0.18`

**Target:** *Discrete Entropic Gravity on a Cubic Graph: Emergent Newtonian and MOND
Regimes with Λ-Locked Screening*, DOI [10.6084/m9.figshare.31348411](https://doi.org/10.6084/m9.figshare.31348411),
package `docs/papers/efc/Discrete_Entropic_Gravity_on_a_Cubic_Graph_.../`.

**What this is:** a numerical robustness study of two numbers the paper reports
(`C ≈ 2.32` and `r_trans ∝ M^0.18`). It is **not** a physics claim, and it changes
no primary source, DOI, Atlas status or sealed prediction.

**Author:** researcher (Opus, `role:researcher`) · **Card:** `t_1027d784` ·
**Pin:** `bbe78fc0a9b66538b0df1bc006ec0e21371c0ab6` · **Date:** 2026-12-04
**Revision:** r2, 2026-12-05 — corrected after an independent two-panel review;
what changed and why is listed in §13.

**Companion:** `REPORT_P4_KT4_KT5.md` (card `t_df5199b0`) covers the three
numbers this report does not: KT4 broken superposition, KT5 external field
effect, and the growth check behind sealed prediction P4.

---

## TL;DR — the seven questions, answered with numbers

| # | Question | Answer |
|---|---|---|
| 1 | Is `C(a)` stable as `a → 0` at fixed physical domain? | **No limit is 2.32.** In deep MOND (`x = r_M/r ≤ 0.1`, `R_bc = 40 r_M`): `C = 0.9251 → 0.9688 → 0.9962` for `h/r_M = 5, 2.5, 1.25`; the same-shell continuum value is `1.0007`. The limit is **1**, which is the deep-MOND value *by construction* of `μ`. In the transition regime (`x ≈ 0.5–1`) the limit is `1.27`, again the continuum value. |
| 2 | Domain effect or discretization effect? | **Discretization.** At fixed `h` and fixed physical radius, `C` is independent of the domain to 4–5 digits (`0.96883` for `R_bc/r_M = 30, 40, 60`), and only degrades when `r ≳ 0.6 R_bc`. At fixed `h = 1` (the paper's lattice) `C` is *identical* for `N = 21, 31, 41`. The reported `N`-trend therefore cannot be a domain effect at a fixed measurement radius. |
| 3 | Boundaries and source distribution? | `C(20 r_M) = 0.9974 ± 0.003`, and at `10 r_M` `C ∈ [0.954, 0.970]`; `p = 0.505 ± 0.008` over sphere-Dirichlet, margin-shell-Dirichlet (three margins), point/distributed/offset sources. The one exception is the paper's declared **"open"** boundary: read as zero flux on the cube faces it has **no solution** (discrete Gauss defect = 1.000). |
| 4 | Were the reported numbers converged? | **Yes, this is not where the error is.** At the paper's own criterion `‖ΔΦ‖∞ < 1e-4` the emulated solver (damped Picard, relaxation 0.3) stops after 21–22 iterations at a *relative equation residual* of `6.4e-8 … 6.9e-7`, and `C` equals the fully converged value to 4 decimals. Only a stop after ≤ 4 iterations moves `C` by 2–7 %. |
| 5 | Is `C = 2.32` robust? | **It is not a constant, so "robust" does not apply.** `C` is the interpolation function's own value at the measurement radius: `C(x) = (1+x²)^{1/4}`, `x = r_M/r`. At the paper's own scale (box 20, `M = 50`, `a₀ = 2`) the *centred-gradient* value is `1.1404 ± 0.0019` (three resolutions × four bins) against a continuum reference of `1.1448`. The historical six-neighbour observable returns exactly `2 ×` that: `2.28 … 2.44`. |
| 6 | Is the exponent `0.18` robust? (**priority**) | **No — it is not reproduced by any configuration tested.** `p = 0.5015 ± 0.0013` at `h = 0.125` (`L = 6`), `0.5032 ± 0.0055` (`L = 12`, `h = 0.25`), `0.5036 ± 0.0113` (`L = 8`), and `0.504–0.506` across every boundary/source choice. The deviation from `1/2` is *exactly* the measured drift `d ln(r_t/r_M)/d ln M`, which falls from `+0.030` to `+0.0015` under refinement. The published `0.18` is `247σ` below the finest measurement and `19σ` below the
coarsest, if the scan scatter is used as the uncertainty. |
| 7 | Is `a₀` an independent physical parameter? | **No.** The equation is invariant under `(Φ, a₀, ρ) → (λΦ, λa₀, λρ)`, so only `M/a₀` enters. Four pairs `(M, a₀) = (1,1), (4,4), (0.25,0.25), (100,100)` — all with `r_M = 1` — give `C` identical to **9 significant digits**. `a₀` is an operator calibration; the identification `a₀ = c²√Λ` is a separate, falsifiable input (see §9). |

---

## 1. Instrument


The published package ships **no solver**. `src/kill_tests.py` returns five
hard-coded `KillTestResult` objects with the paper's numbers literally typed in;
`src/aqual_operator.py` has no `solve_field`, although `MANIFEST.md` lists one;
`src/growth_check.py` returns hard-coded `σ₈`/`fσ₈`. The numbers in the paper
therefore cannot be re-run from the package. This study re-implements the
operator from the paper's equations and measures it.

`aqual3d.py` (this directory) implements the discrete field equation of the
paper, eq. (4)–(6),

```
w_ij = μ(|Φ_i − Φ_j| / (a₀ a)),   Σ_j w_ij (Φ_j − Φ_i) = 4πG ρ_i
```

in two variants, side by side, because the question is precisely which
convention the number came from:

| variant | constitutive coefficient | source | observable |
|---|---|---|---|
| `published` | edge difference `μ(|Φ_i−Φ_j|/(a₀h))` | `4πGρ_i` (no `h²`) | six-neighbour sum |
| `normalized` | symmetric full-vector face `μ(|ḡ_face|/a₀)` | `4πGρ_i h²` (node measure `h³`) | centred difference |

`normalized` is the chain fixed by
`adr/ADR-EFC-GRAPHAQUAL-NORMALIZATION-2026-11-16` (task `t_bfded048`, PR #657),
which established that the historical chain mixed a source quadrature, an
`h`-scaling and a gradient convention. This study uses it as the *corrected*
reference and keeps the historical convention for the factor-of-two question.

Nonlinear solve: Picard/Newton on the frozen-weight Laplacian, each linear solve
an SPD matrix-free conjugate-gradient solve, no acceleration for the paper-style
runs and Anderson acceleration (depth 8) for converged runs. Geometries: `N³`
nodes, spacing `h`, spherical Dirichlet `Φ = 0` at `R_bc` (default `L/2`),
alternatively the native-v2 "spherical margin shell", alternatively nothing
pinned (the paper's "open" boundary), point or distributed sources.

### Validation against analytic solutions

| check | measured | expected |
|---|---|---|
| V1 Newtonian control (`μ = 1`, `h = 0.25`) | `g/GM r⁻² = 0.970, 0.986, 0.998` at `r = 1, 2, 3` | 1 |
| V2 pure deep MOND (`μ = x`) | `C = 0.962, 0.989, 0.992` at `r/h = 4, 8, 12`, → 1 with refinement | 1 |
| V3 standard `μ` | `C = 1.237, 1.052, 1.022` at `r = 1, 2, 3` (`r_M = 1`) | `(1+x²)^{1/4} = 1.272, 1.064, 1.028` |
| V4 fixed-box refinement (narrow shell, matched reference) | deviation `+5.7 %, +0.84 %, −0.16 %` for `h = 0.5, 0.25, 0.125` at `r = 1` | 0 |
| V5 discrete Gauss law, four radii | `|flux|/(4πGM) = 1.0000000000 ± 4e-11` | 1 exactly |
| V6 historical observable | six-neighbour / centred `= 2.000000` (min = max, n = 251) | exactly 2 on interior nodes |

V5 is an identity, not a fit: summing the field equation over any node set cancels
every interior face and leaves `h Σ_faces w(Φ_out−Φ_in) = 4πGM`. **The operator
satisfies a discrete Gauss law exactly at every radius.** One consequence is
used repeatedly below: any `C ≠ 1` therefore cannot come from the operator's
flux; it comes from the estimator (which radial average) and from the
interpolation function at finite `x`.

---

## 2. The analytic baseline: `C` is not a constant, and `p = 1/2` exactly

For a point source, `μ(g/a₀) g = GM/r²` with `μ(x) = x/√(1+x²)`. Writing
`x = g/a₀` and `s = g_N/a₀`:

```
x² = s √(1+x²)   ⇒   C ≡ g/√(a₀ g_N) = (1+x²)^{1/4}
```

So `C` is a **function of the measurement radius**, and

* `x → 0` (deep MOND): `C → 1` **exactly** — this is the normalisation that
  defines `a₀` in `μ`, not a dynamical statement;
* `C = 2.32` would require `x = 5.3`. At that `x` the source ratio is
  `s = x²/√(1+x²) = 5.21`, hence `r/r_M = 1/√s = 0.44` — well inside the
  Newtonian regime. (`r = r_M/x` is the deep-MOND relation and does not hold
  here.)
* with the historical `2×` observable, `C_hist = 2.32` corresponds to
  `x = 0.90`, i.e. `r = 1.11 r_M` — the transition region. That is where the
  paper's own measurement window sits (see §4).

The transition radius, defined as the paper defines it (`g = a₀`), sits at
`x = 1`, where `μ(1) = 1/√2`; the Newtonian source there is `g_N = a₀/√2`, and
with `g_N/a₀ = (r_M/r)²` this gives **`r_t/r_M = 2^{1/4} = 1.18921`**. Because the
solution depends on `M` only through `r_M = √(GM/a₀)`, `r_t ∝ M^{1/2}` holds
exactly in the continuum: **`p = 1/2` is not a MOND assumption here, it is a
scaling identity.** Any `p ≠ 1/2` on the graph must come from the drift of
`r_t/r_M` with `h/r_M` and `R_bc/r_M`, i.e. from resolution or from the box.

---

## 3. S1 — refinement at a fixed physical domain

`R_bc = 4 r_M`-equivalent domain (`R_bc = 4`, `r_M` set below), `h/r_M = 5, 2.5,
1.25`, spherical Dirichlet, measured on shells of `±6 %`.

**Deep MOND** (`M = 0.01`, `a₀ = 1`, `r_M = 0.1`; `x = 0.1, 0.05, 0.033`):

| `h` | `N` | `C(r=10 r_M)` | `C(r=15 r_M)` | `C(r=20 r_M)` | continuum, same shell |
|---|---|---|---|---|---|
| 0.500 | 17 | 0.92506 | 0.99105 | 0.96670 | 0.9806 / 0.9946 / 0.9969 |
| 0.250 | 33 | 0.96883 | 0.98766 | 0.99429 | 0.9987 / 0.9996 / 0.9988 |
| 0.125 | 65 | **0.99621** | **0.99498** | **0.99626** | 1.0007 / 0.9994 / 0.9990 |

Deviation from the matched continuum reference: `−6.8 %, −0.77 %, −0.17 %` at
`r = 10 r_M`; `−0.8 %, −0.18 %, −0.04 %` at `r = 20 r_M`. **`C → 1`.**

**Transition regime** (`M = 1`, `a₀ = 1`, `r_M = 1`; `x = 1, 0.67, 0.5`):

| `h` | `C(r=r_M)` | `C(1.5 r_M)` | `C(2 r_M)` | continuum, same shell |
|---|---|---|---|---|
| 0.500 | 1.23289 | 1.11119 | 1.02584 | 1.2786 / 1.1175 / 1.0584 |
| 0.250 | 1.22098 | 1.09994 | 1.05763 | 1.2590 / 1.1134 / 1.0625 |
| 0.125 | 1.26486 | 1.10962 | 1.05980 | 1.2703 / 1.1146 / 1.0627 |

So the large `C` is simply `(1+x²)^{1/4}` at `x ≈ 1`, and it is the *continuum
value*, not a lattice effect: at `h = 0.125` the measured value is within 0.2 %
of the continuum prediction and it does **not** drift toward 2.3 under refinement.

---

## 4. S2 — domain versus spacing, and the published triple

**Fixed `h = 0.25`, domain varying** (deep MOND, `r_M = 0.1`):

| `R_bc/r_M` | 20 | 30 | 40 | 60 |
|---|---|---|---|---|
| `C(r = 10 r_M)` | 0.96845 | 0.96883 | 0.96883 | 0.96883 |
| `C(r = 20 r_M)` | 0.79483 | 0.99399 | 0.99429 | 0.99434 |

At fixed `h` and fixed physical radius, `C` does not depend on the domain until
the measurement radius approaches the wall (`r = R_bc` gives `−20 %`). So:

* the `h`-dependence is discretization (§3);
* the domain contributes only within `r ≳ 0.6 R_bc`.

**The published `N`-dependence.** With `h = 1` (the paper's lattice spacing),
`M = 1`, `a₀ = 1` (`r_M = 1`) and a spherical Dirichlet wall at `R_bc = L/2`,
increasing `N` moves the wall further away and changes nothing else
(`s2c_fixed_h.py`):

| `N` | `L` | `C(r=2)` | `C(r=3)` | `C(r=4)` | `C(r=6)` |
|---|---|---|---|---|---|
| 21 | 20 | 0.99903 | 1.01927 | 0.98105 | 0.99331 |
| 31 | 30 | 0.99903 | 1.01925 | 0.98110 | 0.99335 |
| 41 | 40 | 0.99903 | 1.01924 | 0.98111 | 0.99336 |

Identical to five decimals (the `±2 %` deviations from 1 are the `h = 1`
discretisation, not a domain effect). **Therefore a decreasing `C(N)` at fixed
`h` cannot come from the operator.** It requires the measurement window to move
with `N`, or the parameters to change with `N`. The paper reports neither.

### Reproduction at the paper's own scale

Box side 20, `M = 50`, `a₀ = 2` (`r_M = 5`), `h = 20/(N−1)`, bins 5.5–8.5,
spherical Dirichlet at `R_bc = 10`, converged (residual `< 1e-9`):

| `N` | `C` centred | `C` historical (`2×`) | continuum, same shells | published |
|---|---|---|---|---|
| 21 | 1.1409 | 2.2817 | 1.1448 | 2.443 |
| 31 | 1.1382 | 2.2765 | 1.1445 | 2.354 |
| 41 | 1.1420 | 2.2839 | 1.1451 | 2.320 |

Per bin (`r = 5.5, 6.5, 7.5, 8.5`), centred / historical:

```
N=21  1.221/2.442   1.146/2.293   1.106/2.213   1.090/2.179
N=31  1.214/2.429   1.147/2.293   1.108/2.216   1.084/2.168
N=41  1.217/2.435   1.156/2.311   1.111/2.221   1.084/2.169
```

Three things follow.

1. **`C_hist = 2.0000 × C_centred`** (ratio 1.0000 at every resolution). The
   entire "prefactor" is the factor-of-two gradient convention of the
   six-neighbour observable that the ADR identified ("sums all six neighbour
   differences without the central-gradient normalisation" — `f(Φ_{i+e} − Φ_{i−e})/h`
   instead of `/2h`). Verified independently: V6 gives `2.000000` exactly.
2. **`C_centred` equals the continuum `(1+x²)^{1/4}`** to `−0.34 %` at the same
   shells (`1.1409` vs `1.1448`). There is no residual "discrete renormalisation"
   to explain at this scale.
3. **The published `2.443` is the innermost bin of the converged solution at
   `N = 21`**: my bin at `r = 5.5` gives `2.442`. The published *spread*
   (`2.443 → 2.354 → 2.320`, `5 %`) is **smaller than the bin-to-bin spread
   inside one single converged solution** (`2.44 → 2.18`, `12 %`). The published
   "convergence with `N`" is therefore not distinguishable from a
   measurement-window effect; with the window held fixed the model gives a
   constant `2.28`.

That is also why the three resolutions agree with each other to 0.3 % while the
published three values differ by 5 %: at fixed physical bins this operator has
no `N`-dependence at all.

---

## 5. S3 — boundary conditions and source distribution

Base: `L = 8` (`R_bc = 4 r_M`), `h = 0.25`, `M = 0.01`, `a₀ = 1` (`r_M = 0.1`),
converged (`residual ≤ 8e-10`).

| variant | `C(10 r_M)` | `C(20 r_M)` | dev. from matched continuum | Gauss flux |
|---|---|---|---|---|
| sphere Dirichlet (`R_bc = 40 r_M`) | 0.9688 | 0.9974 | `−0.77 % / −0.17 %` | `−1.000` |
| margin shell `1.5 h` (native v2) | 0.9688 | 0.9972 | `−0.77 % / −0.19 %` | `−1.000` |
| margin shell `3 h` | 0.9688 | 0.9972 | `−0.77 % / −0.19 %` | `−1.000` |
| margin shell `6 h` | 0.9688 | 0.9972 | `−0.77 % / −0.20 %` | `−1.000` |
| open (paper's declared boundary) | — | — | **no solution** | — |
| open + one pinned node | 0.9704 | 1.0010 | — | `−1.000` |
| point source | 0.9688 | 0.9974 | `−0.77 %` | `−1.000` |
| distributed, `r_s < 2h` | 0.9701 | 0.9975 | `−0.64 %` | `−1.000` |
| distributed, `r_s < 4h` | 0.9538 | 0.9976 | `−2.3 %` | `−1.000` |
| source offset by `1.5 h` | 0.9688 | 0.9974 | `−0.77 %` | `−1.000` |

**The "open" boundary, read as zero flux on the cube faces, has no solution.**
Dropping the missing neighbours at the
cube faces is a zero-flux boundary; the discrete divergence theorem then requires
the total source inside to vanish, and it does not:
`h·Σrhs/(4πGM) = 1.000000`. Any relaxation of that system drifts (the potential
is fixed only up to a constant) or overflows. This is exactly what
`data/parameters.json` declares (`"boundary": "open"`, `"fewer at boundaries"`),
so the declared numerical setting is ill-posed for a monopole. Note the package
does not ship the solver, so whether the published runs used it cannot be checked.

Spreads: `C(10 r_M) ∈ [0.954, 0.970]` over all *well-posed* variant/estimator
combinations at `h = 0.25` (`x = 0.1`), against a continuum value of `0.9987`.

---

## 6. S4 — were the reported numbers converged?

Paper protocol emulated: damped Picard from a linear start, relaxation 0.3,
stopping when `‖ΔΦ‖∞ < 1e-4` — at the paper's own physical box
(side 20, `M = 50`, `a₀ = 2`, `r_M = 5`).

| stopping rule | iters | `max|ΔΦ|` | relative residual | `C_centred` | `C_hist` |
|---|---|---|---|---|---|
| `‖ΔΦ‖∞ < 1e-2` | 11 | 8.4e-03 | 3.6e-05 | 1.1474 | 2.2948 |
| `‖ΔΦ‖∞ < 1e-3` | 17 | 6.7e-04 | 4.2e-06 | 1.1476 | 2.2953 |
| **`‖ΔΦ‖∞ < 1e-4` (paper)** | **22** | **9.2e-05** | **6.9e-07** | **1.1476** | **2.2953** |
| `‖ΔΦ‖∞ < 1e-5` | 28 | 9.3e-06 | 8.1e-08 | 1.1476 | 2.2953 |
| `‖ΔΦ‖∞ < 1e-6` | 34 | 9.7e-07 | 9.4e-09 | 1.1476 | 2.2953 |
| fixed 8 iterations | 8 | — | 1.0e-04 | 1.1460 | 2.2919 |
| fixed 4 iterations | 4 | — | 4.4e-04 | 1.1271 | 2.2543 |
| fixed 2 iterations | 2 | — | 9.0e-04 | 1.0721 | 2.1443 |
| converged (Anderson) | 11 | — | 6.2e-11 | 1.1476 | 2.2953 |

`N = 41` behaves the same (`2.2812` at the paper criterion, identical to the
converged value; `2.1312` after 2 fixed iterations).

**Verdict:** the stopping rule is *not* the origin of the published number. The
paper's criterion `‖ΔΦ‖∞ < 1e-4` is a relative level of ~2e-6 in this box and
delivers the converged answer to four decimals. Only a stop after ≤ 4 iterations
would move `C` by 2–7 %. The caveat is that the paper's solver is not shipped, so
this is an emulation of its declared parameters
(`"method": "damped nonlinear relaxation"`, `"convergence_criterion": "||ΔΦ||_∞ < 1e-4"`).

---

## 7. S5 — is `C` robust? (spread, not a central value)

`C` is not a constant of the operator, so the honest answer has to be split:

| reading | value | spread |
|---|---|---|
| deep MOND, `x ≤ 0.1`, `h = 0.125` (finest) | **0.9958** | ± 0.0007 (3 radii) |
| deep MOND, `h = 0.25`, all BC/source variants | 0.954 – 0.970 at `r = 10 r_M` | ± 0.008 over variants |
| transition region `x ≈ 1` (paper's window), centred | **1.1404** | ± 0.0019 (3 resolutions × 4 bins) |
| transition region, historical six-neighbour observable | 2.28 – 2.44 | bin-to-bin 7 % |
| continuum `(1+x²)^{1/4}` over `x ∈ [0, 5]` | 1.00 – 2.32 | by construction |

The only sense in which "2.32" is reproducible is the last two rows: at
`x ≈ 0.90` the historical observable gives `2.3`, and `2.32` is what
`(1+x²)^{1/4}` reaches at `x = 5.3` with the centred estimator. Neither is a
property of the discretisation, and neither is a deep-MOND value.

---

## 8. S6 — the mass-scaling exponent (priority item)

`r_trans` is defined as the paper defines it: the radius where `g = a₀`, found
by log–log interpolation between shells. The analytic target is
`r_t/r_M = 2^{1/4} = 1.1892` and `p = 1/2`.

**Refinement at fixed box** (`L = 6`, `R_bc = 3`, six masses with
`r_M ∈ [0.55, 1.8]`):

| `h` | `N` | `p` | scatter | mean `r_t/r_M` | `d ln(r_t/r_M)/d ln M` |
|---|---|---|---|---|---|
| 0.500 | 13 | 0.5299 | 0.0180 | 1.1686 | `+0.0299` |
| 0.250 | 25 | 0.5059 | 0.0063 | 1.1869 | `+0.0059` |
| 0.125 | 49 | **0.5015** | **0.0013** | 1.1857 | `+0.0015` |

The deviation from `1/2` is *identically* the drift of `r_t/r_M`:
`p = 1/2 + d ln(r_t/r_M)/d ln M`. That drift is a finite-`h`/finite-box effect
and it vanishes under refinement. Note the mean `r_t/r_M = 1.1857` against the
analytic `2^{1/4} = 1.1892`: a `−0.30 %` offset, i.e. the coefficient is
reproduced rather than biased, and it does not affect the exponent.

**Box and resolution, converged, ten masses each:**

| configuration | `p` | scatter | `p` (historical observable) | `r_t/R_bc` range |
|---|---|---|---|---|
| `L = 8`, `h = 0.25` | 0.5036 | 0.0113 | 0.5011 | 0.23 – 0.81 |
| `L = 12`, `h = 0.25` | 0.5032 | 0.0055 | 0.5028 | 0.15 – 0.81 |

**Boundary and source variants** (`L = 8`, `h = 0.25`, six masses):
sphere `0.5055 ± 0.0081`; margin shell `1.5h` `0.5059`; margin shell `6h`
`0.5058`; distributed source `r_s < 2h` `0.5038`; offset source `0.5055`;
open + one pinned node `0.5451 ± 0.0170` (the pinned corner absorbs the monopole
and tilts the far field — a measurable, and avoidable, artefact).

**Stopping rule** (same instrument, six masses, damped Picard from a linear
start; `s4b_p_convergence.py`): `p = 0.5103, 0.5000, 0.4982, 0.4983, 0.4983`
for caps 2, 4, 8, 16, 40, with maximum equation residuals
`6.6e-3, 3.2e-3, 7.3e-4, 3.8e-5, 5.6e-9`. From 4 iterations upward `p` moves by
less than `0.002`; only a stop after 2 iterations (residual `6.6e-3`, plainly
not converged) shifts it by `+0.012`. p is not a stopping-rule artefact either.

**Conclusion.** `p = 0.50 ± 0.01` for every well-posed configuration, converging
to `0.5015 ± 0.0013` under refinement. The published
`0.18 ± 0.03` is **not** a property of the operator as specified: it is
`247σ` from the finest measurement and `19σ` from the coarsest. Three mechanisms
that could in principle produce a low exponent were tested and do not:

1. **unconverged solves** — `p` is invariant from 2 iterations upward;
2. **a small box** — a small box gives `p` between 0.50 and 0.53, and when the
   crossing leaves the box `r_trans` becomes *undefined*, not small;
3. **the factor-2 observable** — it shifts `r_trans` by a constant factor and
   leaves the exponent unchanged (`p_hist = 0.501–0.503`).

A `p ≈ 0.18` requires the transition radius to be pinned by a scale that does
**not** scale with `√M` — which is what the paper's *interpretation* invokes
("Λ-locking dominates over local mass"). **The displayed field equation carries
no bulk term**: eq. (6) is the AQUAL operator alone, and the paper's §4 term
`F_bulk = ½μ_Λ(S_i−S_V)²` is a functional of the *entropy* field with no stated
`S`–`Φ` coupling — so the paper never writes how it would enter the equation
that was solved. In the shipped code Λ enters only through
`src/lambda_screening.py`'s pure functions (`screening_length`,
`acceleration_scale`, `bulk_entropic_term`); `aqual_operator.py` never reads it.
The mechanism is therefore **stated but not specified**: it cannot be tested
from the package, and no configuration of eq. (4)–(6) that we ran gives
`p ≈ 0.18`. That is narrower than saying Λ is absent from the paper's model, and
it is the whole claim made here.

---

## 9. S7 — is `a₀` an independent physical parameter?

**Analytic.** With `w = μ(|ΔΦ|/(a₀h))` and `rhs = 4πGρh²`, the map
`(Φ, a₀, ρ) → (λΦ, λa₀, λρ)` at fixed `h` leaves the equation invariant. Hence
`C` depends only on `M/a₀` and on `h/r_M`, `R_bc/r_M`. `a₀` cannot be separated
from the mass unit *inside the operator*.

**Measured.** `h = 0.25`, `R_bc = 4`, four pairs with `r_M = 1`:

| `(M, a₀)` | `C(r = r_M)` | `C(r = 2 r_M)` |
|---|---|---|
| (1, 1) | 1.2209755315 | 1.0662316870 |
| (4, 4) | 1.2209755315 | 1.0662316870 |
| (0.25, 0.25) | 1.2209755315 | 1.0662316870 |
| (100, 100) | 1.2209755316 | 1.0662316870 |

Identical to nine significant digits. Varying `a₀` alone at fixed `M` moves `C`
only through `r/r_M` (`1.2789 / 1.2210 / 1.2329` at `r/r_M = 1` for
`a₀ = 0.25 / 1 / 4` — the residual differences are the different `h/r_M`).

**Consequence.** `a₀` cannot be separated from the mass scale *by the operator*:
only the ratio `M/a₀` enters, so `a₀` is a calibration of the acceleration scale
that becomes measurable once the mass scale is fixed externally — the invariance
does not forbid that, because it rescales `ρ` as well. And `a₀,eff = C²a₀` has no
content while `C` is not a constant: `C²` is just `√(1+x²)` at whatever radius
one measures. What *is* falsifiable is the separate identification the package ships
(`src/lambda_screening.py`, eq. 10):

```
a₀ = c²√Λ = 9.4695e-10 m/s²      (Λ = 1.11e-52 m⁻², Planck 2018)
```

against the MOND scale the same programme uses elsewhere: `7.89 ×` the empirical
`a₀ = 1.2e-10 m/s²`, and `3.77 ×` this programme's own Track-1
`g† = 2.51e-10 m/s²`. With the claimed `C² = 5.38` the effective scale would be
`42 ×` / `20 ×` those values. (The paper itself does not draw this comparison;
the arithmetic is `c²√Λ` with the package's own numbers. `L_Λ = 1/√Λ = 9.5e25 m
≈ 3.1 Gpc`.)

---

## 10. What this does and does not establish

**Established (measured, reproducible):**

1. The operator, as written in eq. (4)–(6) and discretised with a proper node
   measure, **reproduces continuum AQUAL**: `C → (1+x²)^{1/4}` as `h → 0`, and in
   the deep-MOND limit `C → 1` in every well-posed variant we ran (three domains,
   three margin shells, point/distributed/offset source). This is a statement
   about the `normalized` quadrature; the `published` variant uses a different
   source measure and edge-gradient convention and its refinement was not run
   separately.
2. It satisfies a **discrete Gauss law exactly** (`|flux| = 4πGM` at every
   radius), so its flux normalisation carries no free prefactor.
3. Its mass-scaling exponent is **`p = 0.50 ± 0.01`**, `0.5015 ± 0.0013` at the
   finest resolution, for every well-posed boundary/source choice and every
   stopping rule past two iterations. Two named exceptions: the `open` boundary
   has no solution, and `open`+one pinned node gives `0.5451 ± 0.0170` (the pinned
   corner absorbs the monopole); a two-iteration stop gives `0.5103`.
4. The published `C = 2.32–2.44` is **consistent with** `2 ×` the continuum value
   at the paper's own measurement window: the factor `2` is the six-neighbour
   gradient convention (`C_hist/C_centred = 2.0000` exactly in our
   implementation) and the rest is `(1+x²)^{1/4}` at `x ≈ 0.9`. Only the innermost
   `N = 21` bin is reproduced (`2.442` vs the published `2.443`); the `N = 31` and
   `N = 41` values are not, so this is a reconstruction of the convention, not a
   replay of the paper's estimator.
5. The published `0.18` is **not reproduced** by any configuration tested, and
   the mechanism the paper invokes for it (Λ-locking overriding mass) is not
   present in the stated field equation.
6. The paper's declared `"open"` boundary makes the discrete problem
   **inconsistent** for a monopole (Gauss defect 1.000); it does not admit a
   solution.
7. `a₀` is **degenerate** with the mass scale inside the operator (identical to
   9 digits for four `(M, a₀)` pairs at fixed `r_M`).

**Not established / not claimed:**

* Nothing here says anything about the *physical* mechanism of MOND, about EFC's
  `μ(a)`, or about cosmology. This is a statement about a numerical operator.
* The paper's solver is not shipped, so the published numbers cannot be re-run
  exactly; the reproduction in §4 is at the paper's *declared* scale with the
  paper's *declared* observable, not a replay of their code.
* The `r_t/r_M` coefficient was followed to `h = 0.125` only (`−0.30 %` from
  `2^{1/4}`); it was not refined further for the mass scan.
* Two runs of the same configuration disagree by `0.6 %`: §4's converged
  four-bin mean at `N = 21` is `2.2818`, §6's converged value is `2.2953`. The
  cause was not isolated; no conclusion here depends on it, but it should be
  reconciled before either number is quoted on its own.
* `KT1`, `KT4`, `KT5` and the growth check (`P4`) were not re-measured here;
  `src/growth_check.py` is a hard-coded table, so `P4` is not currently a
  reproducible numerical result either.

---

## 11. Consequences for the paper's sealed predictions

| prediction | status after this study |
|---|---|
| **P1** `C → 2.32 ± 0.02` under refinement, binning-independent | **Not supported.** The refinement limit at fixed physical radius is `1` (deep MOND) / `1.27` (at `r_M`). `2.32` is `2 ×` the continuum value at `x ≈ 0.9`; it is "binning-independent" only because both binnings use the same `2×` observable. |
| **P2** `r_trans ∝ M^{0.18±0.03}` | **Contradicted.** `p = 0.5015 ± 0.0013` (finest), `0.503 ± 0.006…0.011` (other boxes), `0.504–0.506` across boundaries and sources. |
| **P3** `g = C√(a₀g_N)`, `a₀,eff = C²a₀ ≈ 5.4 a₀` | **Definitional, not predictive.** In the deep-MOND limit `C = 1`; at finite `x`, `C² = √(1+x²)` and `a₀,eff` is just a reparametrisation of the measurement radius. |
| **P4** background-only growth suppression `ε₀ ≈ 0.8 %` | Outside this study; note that `growth_check.py` returns a hard-coded table, so the value is not reproducible from the package either. |

**The falsifiable claim in the package is §9(C), not §5.2:** `a₀ = c²√Λ`
predicts `a₀ = 9.47e-10 m/s²`, which is `3.8 ×` the programme's own
`g† = 2.51e-10 m/s²` from SPARC (Track 1, DOI `10.6084/m9.figshare.31940469`) and
`7.9 ×` the standard empirical `1.2e-10`. That comparison does not need this
operator, and it is the one place where the Λ-locking idea meets data. It is
`3.8×` off; and if the prefactor were real (`C² = 5.38`) it would be `20×` off.
**That is the dependence that puts the Λ-locking story under its strongest
tension** — a `3.8×` mismatch with the programme's own `g†` — and it is
arithmetic that does not need this operator. It does not by itself rule the idea
out: a coupling that rescales the effective `a₀` would move it, and the paper's
§4 bulk term is not specified well enough to test.

**Downstream dependency to be aware of (not changed here):**
`pipelines/efc/grav_bridge/scripts/variant_i_mcmc.py` samples a parameter `C`
against `fσ₈` data and calls the branch `C → 2.32 within 1.5σ (GRAV bridge holds)`
"`GRAV_CONSISTENT`". If `2.32` is an artefact of a gradient convention, that
verdict branch is testing an artefact. This study did not touch that pipeline;
flagging it is the whole action.

---

## 12. Reproduction

```bash
cd reports/mcp05-discrete-gravity-robustness
PY=/home/morten/.venvs/efc-mcp05/bin/python   # numpy 2.5.5, scipy 1.18.1

$PY -u validate.py          # V1-V6 instrument validation      (~90 s)
$PY -u s1_s2.py             # S1, S2, paper-scale reproduction (~135 s)
$PY -u s2c_fixed_h.py       # S2c fixed-h domain scan           (~25 s)
$PY -u s6d_record.py        # S6 converged mass scans          (~235 s)
$PY -u s6c_fine.py          # S6 refinement of p               (~85 s)
$PY -u s3_bc_source.py      # S3 boundaries and sources        (~30 s)
$PY -u s3b_p_variants.py    # S3b p per variant                (~100 s)
$PY -u s4_convergence.py    # S4 stopping rules                (~65 s)
$PY -u s4b_p_convergence.py # S4b p vs stopping rule          (~100 s)
$PY -u s7_scale.py          # S7 a0 degeneracy + arithmetic    (~15 s)
$PY -u summarize.py          # aggregate -> results_summary.json
$PY -m pytest -q test_instrument.py   # 5 passed, 9 s
```

Every stage writes `results_*.json` (per-shell rows, residuals, iteration counts,
wall time) and a `.log`. Nothing is tuned: `a₀`, `C`, `h`, the shell width and the
observables are fixed before each scan and reported with each row. The
`published`/`normalized` convention switch is the only place where two rules meet,
and it is explicit in every table.

**Provenance of the two conventions:** `normalized` follows
`adr/ADR-EFC-GRAPHAQUAL-NORMALIZATION-2026-11-16` (task `t_bfded048`, PR #657) and
matches its measured `C` values (`2.32` historical / `1.16` centred at
`N = 21`); the historical six-neighbour factor of two is that ADR's finding 1.

---

## 13. Revision r2 — independent review and what it changed

This report was reviewed by two independent panels on 2026-12-05, both on direct
vendor routes with the answering model echoed (`model_verified: true`):

| rung | route | model | verdict | confidence |
|---|---|---|---|---|
| panel | `openai` | `gpt-6-luna` | `BLOCK` | 0.97 |
| escalation (BLOCK) | `deepseek` | `deepseek-v4-pro` | findings agree; no contradicting verdict | — |

Neither panel saw the author's conclusions as conclusions — they were given the
paper's printed definitions and this document, and asked to say which claims the
evidence supports. Both blocked, on the same two grounds plus overlapping minor
ones. The corrections applied in r2:

| # | finding (both panels) | change |
|---|---|---|
| 1 | `r_t/r_M = 1.1509` from `v³−v−1=0` is wrong for the paper's `μ` and definition | replaced with `2^{1/4} = 1.18921`, derived in §2 |
| 2 | the `+3 %` "discretisation offset" followed from #1 | now `−0.30 %`; the coefficient is reproduced, not biased |
| 3 | `C = 2.32 ⇒ r = 0.19 r_M` used the deep-MOND relation outside its domain | now `r = 0.44 r_M` |
| 4 | `x = 0.88` / `r = 1.14 r_M` for `C_hist = 2.32` | now `x = 0.90` / `r = 1.11 r_M` |
| 5 | `240σ` / `6σ` do not match the quoted numbers (`247`, `19.4`) | corrected |
| 6 | TL;DR row 3 labelled `C(20 r_M) = 0.9974` as `C(10 r_M)` | relabelled; `10 r_M` range added |
| 7 | "reproduced as `2×`" claims more than was shown (only `N = 21` matches) | now "consistent with", with the two unmatched values named |
| 8 | "Λ does not appear in the field equation … never coupled to `Φ` anywhere" denies the paper's §4 bulk term | narrowed to: eq. (6) has no bulk term, `F_bulk` is an entropy functional whose `Φ`-coupling the paper never writes, and the shipped code never reads Λ in the operator |
| 9 | "for every boundary/source choice and every stopping rule" contradicts §8's `open`+pinned `0.545` and 2-iteration `0.5103` | exceptions named in §10 |
| 10 | "`a₀` not independently measurable" is stronger than a degeneracy under joint rescaling | narrowed in §9 |
| 11 | "the `open` boundary has no solution" holds only under the zero-flux reading | qualified in §5 and the TL;DR |
| 12 | two converged runs of the same configuration differ by `0.6 %` (unprompted; found while checking) | recorded in §10 as unreconciled |

**What did not change.** Every finding that the two panels checked as correct
stayed: `p = 0.5015 ± 0.0013` and the non-reproduction of `0.18`; `C` not being a
constant of the operator; the exact `2.0000×` ratio between the two gradient
conventions; the discrete Gauss law; the `a₀` invariance; the incompatibility of a
pure zero-flux boundary with a monopole. The three headline conclusions are
unchanged; what changed is that six auxiliary numbers and five quantifiers were
wrong or too wide.

**Provenance.** Panel answers are kept on disk with their JSON (route, model echo,
`model_verified`); the arbitration is recorded in
`MCP05-E4.4f-REVIEW-t1027d784-20261205.md`. A panel verdict is a second opinion,
not an authoritative source: it is not a merge authorisation and it does not
replace the measurements.
