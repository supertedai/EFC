# Side-by-side equations: DOI 31348411 vs KT6

Every equation below is quoted from a pinned artifact. "Paper" = DOI
`10.6084/m9.figshare.31348411`, PDF SHA-256
`558a6604ee85209feb0f2eae36aa63168b20614b959dcc5898605a3c55962a64`.
"Legacy code" = the EFC pipeline at commit `63ce0de8` (the producer of the frozen
KT2 output). "KT6" = the merged kernel after PR #657 (`25d29435`, ancestor of
`bbe78fc0`). Symbols: `h` = lattice spacing (the paper's `a`), `μ(x)=x/√(1+x²)`,
`a0` = MOND scale, `G` = `G_eff`, `Φ` = potential, `ρ` = source density.

---

## 1. Discrete equations, side by side

| | DOI 31348411 (paper eq. 3–6, legacy kernel) | KT6 (merged kernel) |
|---|---|---|
| constitutive argument | `w_ij = μ( \|Φ_i − Φ_j\| / (a0·h) )` (eq. 4) — **edge-directional** difference | `w_ij = μ( \|½(∇Φ_i + ∇Φ_j)\| / a0 )` — **full-vector** face gradient, `∇Φ` centered |
| flux through the face | `w_ij (Φ_j − Φ_i)/h · h²` = `w_ij (Φ_j − Φ_i) h` | identical |
| field equation | `Σ_{j~i} w_ij (Φ_j − Φ_i) = 4πG ρ_i` (eq. 6) | `Σ_{j~i} w_ij (Φ_j − Φ_i) = −4πG ρ_i h²` |
| source measure | `ρ_i = M / V_sph` on `dist < r_source`, `V_sph = (4/3)π r_source³`; **no `h³` and no `h²`** | `ρ_i = M / (n_src h³)` on `dist < r_source`, so `Σ ρ_i h³ = M` exactly |
| Dirichlet rows | `Φ = 0` on the spherical shell `r > r_max − 1.5h`; outer cube faces truncated, not pinned | identical |
| iteration | damped Picard (damping 0.3), `‖ΔΦ‖∞/‖Φ‖∞ < 1e-4`, init = same-BC linear Poisson | identical |
| observable | `g = \|Σ_j (Φ_i−Φ_j)(r_j−r_i)/\|r_j−r_i\|²\|` — the kernel's `discrete_gradient` | `g = \|∇Φ\|`, centered physical gradient |
| reported quantity | `C = g / √(a0 g_N)`, `g_N = GM/r²` (eq. 11) | same formula |

Two structural differences are visible before any run:

**(a) The paper's field equation has no cell measure.** With `[Φ] = L²T⁻²` and
`[w] = 1`, the LHS of eq. (6) is `O(L²T⁻²)` while `[4πGρ] = T⁻²`: eq. (6) is
dimensionally inconsistent by `L²`. The consistent graph statement is
`Σ_j w_ij(Φ_j−Φ_i) = −4πG ρ_i h²`, because the unscaled graph Laplacian
`L = D − A` satisfies `LΦ ≈ −h²∇²Φ`. The published run used `h = 1`, where the
missing `h²` is invisible — but the source is *also* not cell-normalized, so the
two omissions do not cancel: the discrete source strength under the equal-node
measure `h³` is `n_src h³ / V_sph` of the declared `M`. At `h = 1`,
`r_source = 2`, `n_src = 27`, `V_sph = 33.5103` ⇒ **`0.8057219 M`** is the mass
actually represented in the solved equation, while `g_N` in the `C` formula uses
the declared `M`.

**(b) The paper never defines its observable.** Eq. (11) is `C = g_AQUAL/√(a0 g_N)`
but `g_AQUAL` is not defined operationally anywhere in §2–5; the paper also states
no boundary condition, no source discretization and no convergence criterion.
The frozen legacy run supplies all of these, and its `discrete_gradient` is
`Σ_j (Φ_i−Φ_j)(r_j−r_i)/|r_j−r_i|²`, which on a cubic lattice equals
`−2 ∇Φ + O(h²)` (derivation in §3). The published `C` therefore carries a
factor-2 observable convention that the paper neither states nor claims.

## 2. Continuum limits (`h → 0`)

Expand `Φ_j = Φ_i + h ∂_aΦ + ½h² ∂_a²Φ + O(h³)` along the ±edge of axis `a`.
Both neighbours on axis `a` share the same `|ΔΦ|/h → |∂_aΦ|` at leading order,
so both weights tend to the same `μ(|∂_aΦ|/a0)`, and

```
Σ_{j~i} w_ij (Φ_j − Φ_i) = h² Σ_{a=x,y,z} μ(|∂_aΦ|/a0) ∂_a²Φ + O(h⁴)      (E)
```

```
Σ_{j~i} w_ij (Φ_j − Φ_i) = h² ∇·( μ(|∇Φ|/a0) ∇Φ ) + O(h⁴)                (F)
```

so the two discrete rows converge to **different continuum equations**:

* **EDGE (`DOI 31348411`):** `Σ_a μ(|∂_aΦ|/a0) ∂_a²Φ = 4πGρ`. The interpolating
  function is applied *per axis* to the corresponding second derivative. This
  operator is **anisotropic**: it is not invariant under rotations of the field
  relative to the lattice axes, and the cubic symmetry survives the continuum
  limit in the constitutive law itself.
* **FACE (`KT6`):** `∇·(μ(|∇Φ|/a0)∇Φ) = 4πGρ`, i.e. exactly AQUAL
  (Bekenstein–Milgrom), which is the law both source files' docstrings name.

### Equivalence conditions (question 2)

(E) ≡ (F) for all admissible `Φ` iff
`Σ_a μ(|∂_aΦ|) ∂_a²Φ = ∇·(μ(|∇Φ|)∇Φ)`. Expanding the right side,

```
∇·(μ(|∇Φ|)∇Φ) = μ(|∇Φ|) Σ_a ∂_a²Φ + Σ_a μ'(|∇Φ|) (∂_a|∇Φ|)(∂_aΦ)
```

so equality holds **iff** either

1. `μ` is constant (both reduce to Laplace with that constant) — the Newtonian
   limit; or
2. `|∂_xΦ| = |∂_yΦ| = |∂_zΦ|` everywhere in the region — e.g. linear/plane-wave
   fields along a body diagonal, or any strictly one-dimensional field
   `Φ = Φ(x)` (where both reduce to `∂_x(μ(|∂_xΦ|)∂_xΦ) = 4πGρ`).

For a spherically symmetric field `|∂_aΦ| = |Φ'(r)|·|x_a|/r`, which is equal
across axes only on the four body diagonals — a measure-zero set. **The two
formulations are therefore not equivalent in any physically relevant regime of
this problem**; they coincide only in the Newtonian limit and on 1-D/diagonal
subsets. In the deep-MOND limit `μ(x)=x`, (E) becomes

```
Σ_a |∂_aΦ| ∂_a²Φ = ½ Σ_a ∂_a[(∂_aΦ)²] = 4πG a0 ρ
```

against the Bekenstein–Milgrom deep-MOND law
`∇·(|∇Φ|∇Φ) = 4πG a0 ρ`. The first is an anisotropic `p`-Laplacian-type law; the
second is the isotropic one whose spherically symmetric solution gives
`|g| = √(a0 G M)/r`.

**Testable consequence measured in this card:** for the EDGE row the measured `C`
must depend on the lattice orientation of the measurement sector (a fingerprint of
the surviving cubic anisotropy); for the FACE row it must not, to `O(h)`. See
`C_sector_O2` in the raw records and the sector-spread table in `REPORT.md`.

## 3. The legacy observable is exactly twice the centered gradient

The committed `discrete_gradient` accumulates `(Φ_i−Φ_j)(r_j−r_i)/|r_j−r_i|²` over
all neighbours. For a pair at `r_j − r_i = ±h ê_a`,

```
(Φ_i − Φ_+)·(+h)/h² + (Φ_i − Φ_−)·(−h)/h² = (Φ_− − Φ_+)/h = −2·(Φ_+ − Φ_−)/(2h)
```

so on every interior node `g_legacy = −2∇Φ + O(h²)` componentwise, and
`|g_legacy| = 2|∇Φ|`. At mesh faces only one neighbour exists and the one-sided
form is used, so the identity holds on the interior and degrades in the two
outermost layers. The published `C ≈ 2.32` is measured with this convention,
while `g_N` in its denominator is the physical Newtonian acceleration: the
published prefactor therefore contains an exact factor 2 from the observable
alone, before any physics.

## 4. Claim chain

Neither implementation contains the Λ-locking of the DOI's title:

* the paper's Λ-lock is the functional form `F_bulk = ½ μ_Λ (S_i − S_V)²`,
  `μ_Λ ∝ Λ`, `L_Λ ∝ Λ^{-1/2}` (eqs. 7–10) — stated, never solved;
* the DOI package helper `lambda_screening.bulk_entropic_term` is defined but is
  called from nowhere in the package or the pipeline;
* the legacy KT2 runner (`tests/kt2_C_convergence.py` @63ce0de8) solves the pure
  AQUAL closure only;
* KT6 states explicitly `generic standard AQUAL; not Lambda-locked EFC validation`.

The chain `source → discrete field operator → entropic response → Λ-locking →
observable → C` is therefore broken at the *fifth* stage on **both** sides. The
quantities this card measures are the field-operator/observable stages only.
