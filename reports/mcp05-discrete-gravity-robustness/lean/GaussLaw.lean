/-
MCP-05 V5 — the discrete Gauss law as a theorem.

Target operator: *Discrete Entropic Gravity on a Cubic Graph*, DOI
10.6084/m9.figshare.31348411, eq. (4)–(6), and the `normalized` chain used by
`reports/mcp05-discrete-gravity-robustness/aqual3d.py`.

WHAT THIS PROVES, AND WHAT IT DOES NOT
* It proves an algebraic identity about the discrete field equation
  `Σ_j w_ij (Φ_j − Φ_i) = rhs_i`: summing it over any node set `S` cancels
  every edge inside `S` and leaves only the edges that cross the cut.
* It does NOT prove that the operator describes gravity, that any solver
  solved the equation, or anything about the published numbers `C ≈ 2.32`
  and `r_trans ∝ M^0.18`. Lean checks the derivation under the stated
  hypotheses; whether the hypotheses hold for a given run is an empirical
  question, measured elsewhere (V5 in `validate.py` measures the residual).
* The identity holds for EVERY interpolating function `μ`, every `a₀`,
  every lattice spacing and every graph. V5 can therefore not tell which
  `μ` or which discretisation was used: it is a property of the symmetric
  weights, not of AQUAL.

HYPOTHESES (all explicit below)
* H1  the node set `V` is finite;
* H2  the weights are symmetric, `w i j = w j i` (derived, not assumed, for
      both rules in §2: from `|Φ_i − Φ_j| = |Φ_j − Φ_i|` and from
      `g_i + g_j = g_j + g_i`);
* H2' the neighbour relation is symmetric, `adj i j ↔ adj j i` (an
      assumption about the graph, used to derive H2 in §2);
* H3  the field equation holds exactly at every node of `S` (pinned
      Dirichlet nodes are simply not in `S`; §1b gives the version with a
      residual);
* the sum runs over all nodes, with `w i j = 0` for non-neighbours (the
  `adj` predicate in §2 encodes the six-neighbour graph or any other).
-/
import Mathlib

open Finset

namespace MCP05

variable {V : Type*} [Fintype V] [DecidableEq V]

/-! ## §1 The identity on an arbitrary finite weighted graph -/

/-- Left-hand side of eq. (6) at node `i`: `Σ_j w_ij (Φ_j − Φ_i)`. -/
def opLHS (w : V → V → ℝ) (Φ : V → ℝ) (i : V) : ℝ :=
  ∑ j, w i j * (Φ j - Φ i)

/-- Flux through the cut around `S`: the edges from `S` to its complement. -/
def cutFlux (w : V → V → ℝ) (Φ : V → ℝ) (S : Finset V) : ℝ :=
  ∑ i ∈ S, ∑ j ∈ Sᶜ, w i j * (Φ j - Φ i)

omit [Fintype V] [DecidableEq V] in
/-- With symmetric weights the edges inside `S` cancel pairwise. -/
theorem interior_cancels (w : V → V → ℝ) (hw : ∀ i j, w i j = w j i)
    (Φ : V → ℝ) (S : Finset V) :
    ∑ i ∈ S, ∑ j ∈ S, w i j * (Φ j - Φ i) = 0 := by
  have h : ∑ i ∈ S, ∑ j ∈ S, w i j * (Φ j - Φ i)
      = -∑ i ∈ S, ∑ j ∈ S, w i j * (Φ j - Φ i) := by
    conv_lhs => rw [Finset.sum_comm]
    rw [← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl (fun i _ => ?_)
    rw [← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl (fun j _ => ?_)
    rw [hw j i]
    ring
  linarith

/-- §1a, no equation assumed: the summed operator equals the cut flux. -/
theorem sum_opLHS_eq_cutFlux (w : V → V → ℝ) (hw : ∀ i j, w i j = w j i)
    (Φ : V → ℝ) (S : Finset V) :
    ∑ i ∈ S, opLHS w Φ i = cutFlux w Φ S := by
  have split : ∀ i, opLHS w Φ i
      = ∑ j ∈ S, w i j * (Φ j - Φ i) + ∑ j ∈ Sᶜ, w i j * (Φ j - Φ i) :=
    fun i => (Finset.sum_add_sum_compl S _).symm
  rw [Finset.sum_congr rfl (fun i _ => split i), Finset.sum_add_distrib,
    interior_cancels w hw Φ S, zero_add]
  rfl

/-- **V5, discrete Gauss law.** If the field equation holds at every node of
`S` (H3) and the weights are symmetric (H2), the flux through the cut equals
the summed source inside `S`. -/
theorem gauss_law (w : V → V → ℝ) (hw : ∀ i j, w i j = w j i)
    (Φ rhs : V → ℝ) (S : Finset V)
    (heq : ∀ i ∈ S, opLHS w Φ i = rhs i) :
    cutFlux w Φ S = ∑ i ∈ S, rhs i := by
  rw [← sum_opLHS_eq_cutFlux w hw Φ S]
  exact Finset.sum_congr rfl heq

/-- §1b, with a residual instead of H3: the defect in the Gauss law is the
summed residual, so it is at most `|S| · ε` when every residual is at most
`ε`. A measured `|flux|/(4πGM) = 1 ± 4e-11` is therefore a statement about
how well the equation was solved, not about the operator. -/
theorem gauss_law_residual (w : V → V → ℝ) (hw : ∀ i j, w i j = w j i)
    (Φ rhs : V → ℝ) (S : Finset V) (ε : ℝ)
    (hres : ∀ i ∈ S, |opLHS w Φ i - rhs i| ≤ ε) :
    |cutFlux w Φ S - ∑ i ∈ S, rhs i| ≤ S.card * ε := by
  rw [← sum_opLHS_eq_cutFlux w hw Φ S, ← Finset.sum_sub_distrib]
  calc |∑ i ∈ S, (opLHS w Φ i - rhs i)|
      ≤ ∑ i ∈ S, |opLHS w Φ i - rhs i| := Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ _i ∈ S, ε := Finset.sum_le_sum hres
    _ = S.card * ε := by rw [Finset.sum_const, nsmul_eq_mul]

/-- With no boundary (`S` = every node, the paper's declared `"open"`
boundary read as zero flux), the summed source must vanish. -/
theorem no_boundary_total_source_zero (w : V → V → ℝ)
    (hw : ∀ i j, w i j = w j i) (Φ rhs : V → ℝ)
    (heq : ∀ i, opLHS w Φ i = rhs i) :
    ∑ i, rhs i = 0 := by
  have h := gauss_law w hw Φ rhs Finset.univ (fun i _ => heq i)
  rw [← h]
  simp [cutFlux]

/-! ## §2 The two discretisations, with symmetry derived

`adj` is the neighbour relation (six nearest neighbours on the cubic lattice,
fewer at the boundary); only its symmetry is used. `μ` is any function. -/

/-- Eq. (4) of the paper (`rule="published"`): the weight on an edge is `μ`
of the single edge difference, `μ(|Φ_i − Φ_j| / (a₀ a))`. -/
noncomputable def wPublished (adj : V → V → Prop) [DecidableRel adj]
    (μ : ℝ → ℝ) (a₀ a : ℝ) (Φ : V → ℝ) (i j : V) : ℝ :=
  if adj i j then μ (|Φ i - Φ j| / (a₀ * a)) else 0

omit [Fintype V] [DecidableEq V] in
theorem wPublished_symm (adj : V → V → Prop) [DecidableRel adj]
    (hadj : ∀ i j, adj i j ↔ adj j i) (μ : ℝ → ℝ) (a₀ a : ℝ) (Φ : V → ℝ) :
    ∀ i j, wPublished adj μ a₀ a Φ i j = wPublished adj μ a₀ a Φ j i := by
  intro i j
  unfold wPublished
  rw [abs_sub_comm (Φ i) (Φ j)]
  by_cases h : adj i j
  · simp [h, (hadj i j).mp h]
  · have h' : ¬ adj j i := fun h' => h ((hadj i j).mpr h')
    simp [h, h']

/-- The `normalized` chain: the weight is `μ` of a magnitude of the face
average of the node gradients, `μ(‖(g_i + g_j)/2‖ / a₀)`. `nrm` is any
function (the Euclidean norm in `aqual3d.py`); only `g_i + g_j = g_j + g_i`
is used. -/
noncomputable def wNormalized {E : Type*} [AddCommGroup E] [Module ℝ E]
    (adj : V → V → Prop) [DecidableRel adj] (μ : ℝ → ℝ) (nrm : E → ℝ)
    (a₀ : ℝ) (g : V → E) (i j : V) : ℝ :=
  if adj i j then μ (nrm ((1 / 2 : ℝ) • (g i + g j)) / a₀) else 0

omit [Fintype V] [DecidableEq V] in
theorem wNormalized_symm {E : Type*} [AddCommGroup E] [Module ℝ E]
    (adj : V → V → Prop) [DecidableRel adj] (hadj : ∀ i j, adj i j ↔ adj j i)
    (μ : ℝ → ℝ) (nrm : E → ℝ) (a₀ : ℝ) (g : V → E) :
    ∀ i j, wNormalized adj μ nrm a₀ g i j = wNormalized adj μ nrm a₀ g j i := by
  intro i j
  unfold wNormalized
  rw [add_comm (g i) (g j)]
  by_cases h : adj i j
  · simp [h, (hadj i j).mp h]
  · have h' : ¬ adj j i := fun h' => h ((hadj i j).mpr h')
    simp [h, h']

/-! ## §3 V5 for each rule, with its own source normalisation -/

/-- Paper, eq. (4)–(6): `Σ_j w_ij (Φ_j − Φ_i) = 4πGρ_i`, no `h²`. The cut sum
equals `4πG Σ_{i∈S} ρ_i`. The physical flux with `M = h³ Σρ` is in
`gauss_law_published_flux`. -/
theorem gauss_law_published (adj : V → V → Prop) [DecidableRel adj]
    (hadj : ∀ i j, adj i j ↔ adj j i) (μ : ℝ → ℝ) (a₀ a G : ℝ)
    (Φ ρ : V → ℝ) (S : Finset V)
    (heq : ∀ i ∈ S, opLHS (wPublished adj μ a₀ a Φ) Φ i = 4 * Real.pi * G * ρ i) :
    cutFlux (wPublished adj μ a₀ a Φ) Φ S = 4 * Real.pi * G * ∑ i ∈ S, ρ i := by
  rw [gauss_law _ (wPublished_symm adj hadj μ a₀ a Φ) Φ _ S heq, Finset.mul_sum]

/-- Paper rule with the node measure made explicit: if the mass inside `S` is
`M = h³ Σ_{i∈S} ρ_i` and `h ≠ 0`, the physical flux is `h · cut = 4πGM/h²`.
It equals `4πGM` only when `h² = 1`. -/
theorem gauss_law_published_flux (adj : V → V → Prop) [DecidableRel adj]
    (hadj : ∀ i j, adj i j ↔ adj j i) (μ : ℝ → ℝ) (a₀ a G h M : ℝ)
    (Φ ρ : V → ℝ) (S : Finset V) (hh : h ≠ 0)
    (heq : ∀ i ∈ S, opLHS (wPublished adj μ a₀ a Φ) Φ i = 4 * Real.pi * G * ρ i)
    (hM : h ^ 3 * ∑ i ∈ S, ρ i = M) :
    h * cutFlux (wPublished adj μ a₀ a Φ) Φ S = 4 * Real.pi * G * M / h ^ 2 := by
  rw [gauss_law_published adj hadj μ a₀ a G Φ ρ S heq, ← hM]
  field_simp

/-- `normalized` chain: source `4πGρ_i h²`, node measure `h³`. If the mass
inside `S` is `M = h³ Σ_{i∈S} ρ_i`, the physical flux `h · cut` is exactly
`4πGM` — the statement V5 measures in `validate.py`. -/
theorem gauss_law_normalized {E : Type*} [AddCommGroup E] [Module ℝ E]
    (adj : V → V → Prop) [DecidableRel adj] (hadj : ∀ i j, adj i j ↔ adj j i)
    (μ : ℝ → ℝ) (nrm : E → ℝ) (a₀ G h M : ℝ) (g : V → E)
    (Φ ρ : V → ℝ) (S : Finset V)
    (heq : ∀ i ∈ S,
      opLHS (wNormalized adj μ nrm a₀ g) Φ i = 4 * Real.pi * G * ρ i * h ^ 2)
    (hM : h ^ 3 * ∑ i ∈ S, ρ i = M) :
    h * cutFlux (wNormalized adj μ nrm a₀ g) Φ S = 4 * Real.pi * G * M := by
  rw [gauss_law _ (wNormalized_symm adj hadj μ nrm a₀ g) Φ _ S heq, ← hM,
    Finset.mul_sum, Finset.mul_sum, Finset.mul_sum]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  ring

/-- The `"open"` boundary of `data/parameters.json` read as zero flux:
eq. (6) holding at every node forces `4πG Σ ρ = 0`, so a nonzero mass has
no solution. -/
theorem open_boundary_no_solution (adj : V → V → Prop) [DecidableRel adj]
    (hadj : ∀ i j, adj i j ↔ adj j i) (μ : ℝ → ℝ) (a₀ a G : ℝ)
    (Φ ρ : V → ℝ) (hG : G ≠ 0) (hmass : ∑ i, ρ i ≠ 0) :
    ¬ ∀ i, opLHS (wPublished adj μ a₀ a Φ) Φ i = 4 * Real.pi * G * ρ i := by
  intro heq
  have h := no_boundary_total_source_zero _ (wPublished_symm adj hadj μ a₀ a Φ)
    Φ _ heq
  rw [← Finset.mul_sum] at h
  rcases mul_eq_zero.mp h with h1 | h1
  · have : (4 * Real.pi : ℝ) ≠ 0 := by positivity
    rcases mul_eq_zero.mp h1 with h2 | h2
    · exact this h2
    · exact hG h2
  · exact hmass h1

end MCP05

-- Axioms used: should be only propext, Classical.choice, Quot.sound.
#print axioms MCP05.gauss_law
#print axioms MCP05.gauss_law_residual
#print axioms MCP05.gauss_law_published
#print axioms MCP05.gauss_law_published_flux
#print axioms MCP05.gauss_law_normalized
#print axioms MCP05.open_boundary_no_solution
