# Decision — EFC Evidence & Claim Status Framework

## 1. Two dimensions, never one

**Dimension 1 — evidence class.** What kind of support exists for the claim *now*.

| Class | Admission criterion |
|---|---|
| `PROPOSED` | The claim is stated (hypothesis, prediction, or published assertion) and no current support in this repository establishes it. A derivation or number that exists only as an assertion in a publication belongs here until it is re-established. |
| `NUMERICALLY VERIFIED` | An executable implementation produces the stated value, and the record names the model, discretization, units, parameters, box/binning and boundary treatment. Scoped to that model; says nothing about physical validity. |
| `STRUCTURALLY DERIVED` | The result follows from explicitly stated axioms, operator and normalization, with the derivation written out and independently checkable, independent of any single run. |
| `PHYSICALLY VALIDATED` | The claim passed a **pre-registered** test against independent observational data, with a named falsifier, no post-hoc tuning, and owner sign-off. Requires at least `NUMERICALLY VERIFIED` or `STRUCTURALLY DERIVED` support, but is never implied by either. |

**Dimension 2 — resolution status.** Whether the claim *as posed* is settled.

| Status | Criterion |
|---|---|
| `RESOLVED` | The claim as posed has been settled by evidence of the stated class, within a stated validity domain, and the record names what settled it. |
| `UNRESOLVED` | Not settled: derivation or provenance missing, values conflict, model scope not reached, or the evidence does not address the claim. `UNRESOLVED` is **not** falsified. |

The two dimensions are orthogonal. `NUMERICALLY VERIFIED / UNRESOLVED` is a normal, meaningful state: a number is reproduced inside a model while the physical claim it is attached to remains open.

### Transition criteria

A class or resolution may only move when the stated evidence exists. Every move appends a `status_history` entry (date, from, to, reason, author); nothing is edited in place.

| Transition | Required evidence | Who may record it |
|---|---|---|
| `PROPOSED` → `NUMERICALLY VERIFIED` | Executable run reproducing the value, with manifest: model, discretization, units, parameters, box, binning, boundary, iterations | Any worker; reviewer confirms |
| `PROPOSED` → `STRUCTURALLY DERIVED` | The derivation written out and checked line by line against stated axioms, operator and normalization; independent of any single run | Author + independent reviewer |
| `NUMERICALLY VERIFIED` → `STRUCTURALLY DERIVED` | The same, plus an explicit statement of how the numerical result follows from the derivation (not merely agrees with it) | Author + independent reviewer |
| `NUMERICALLY VERIFIED` / `STRUCTURALLY DERIVED` → `PHYSICALLY VALIDATED` | Pre-registered observational test, independent data, named falsifier, no post-hoc tuning, and the model scope stated | **Owner only** |
| `UNRESOLVED` → `RESOLVED` | The claim *as posed* is settled within a stated validity domain by evidence of the stated class; the record names what settled it. A claim may become `RESOLVED` by being refuted — resolution is not confirmation | Author + reviewer |
| `RESOLVED` → `UNRESOLVED` | New conflicting evidence, a provenance gap, or a scope the evidence does not reach; reason and date recorded | Any worker; reviewer confirms |

Class and resolution move independently: a promotion in class does not resolve a claim, and resolving a claim does not promote its class.

## 2. Four mandatory axes per claim record

Every record carries all four, even when the answer is "none":

1. **Historical result** — what was asserted, when, where, under which label.
2. **Current evidence status** — evidence class + basis (what was run or derived, by which code/derivation).
3. **Current parameter value** — the number, its units, its precision, and whether it is rounded or computed.
4. **Validity domain** — model, operator, discretization, box, resolution, binning, boundary treatment, regime.

Plus provenance: source path(s), commit and/or DOI, and the date of the status entry. A record without provenance is not a record.

### Record schema (normative)

| Field | Required | Content |
|---|---|---|
| `id` | yes | Stable identifier (`C-1`, `C-2`, …). Never reused, never renumbered. |
| `statement` | yes | The claim verbatim, in the form it was made. |
| `historical_result` | yes | Label, date, and where it was recorded. |
| `evidence_class` | yes | One of the four classes. |
| `class_basis` | yes | What establishes the class: run, derivation, or explicit absence. |
| `resolution` | yes | `RESOLVED` or `UNRESOLVED`, with the reason. |
| `parameter_value` | yes | Value(s), units, precision, and whether rounded or computed. |
| `validity_domain` | yes | Model, operator, discretization, box, resolution, binning, boundary, regime. |
| `model_version` | yes | Code path + commit that defines the operator, or `none` when no implementation exists. |
| `run_manifest` | when applicable | Run id and output file(s) with hashes; `none` when the claim has no run. |
| `provenance` | yes | Paths, commit(s), DOI(s). |
| `status_history` | yes | Append-only: `{date, from, to, reason, author}` per change. |

An empty field is written as `none`; it is never omitted. The distinction between "not applicable" and "not established" must stay visible.

## 3. Rules

- **No label without scope.** A status may not be quoted without its validity domain.
- **Model-scoped numbers.** `NUMERICALLY VERIFIED` always names its discretization, units and parameters; it never travels as a bare `C`.
- **Assertion is not derivation.** A derivation claimed in a publication is `PROPOSED` for current purposes until re-established in the repository.
- **Two numbers, two records.** Different values of the same named quantity get separate records, never one averaged or "latest" value.
- **No silent rewrite.** Historical text stays; status changes are appended with date, source and reason. Demotion is allowed and must say why.
- **Promotion to `PHYSICALLY VALIDATED`** requires a pre-registered criterion and the owner's word. No agent may set it.
- **`UNRESOLVED` blocks quotation, not work.** An unresolved claim may be used inside its stated domain, with the status attached.

## 4. Worked examples from the λCDM working note (not applied to surfaces)

**E-1 — `KT2: PASS` (`data/lcdm_special_case_data.json:91–93`).** This is a *historical validation status*: a label attached to a legacy kill-test, not a measurement. The file records KT2, `ξ ∼ 1`, `PASS` and `C = 2.32`; it does **not** identify a run, a resolution or an `h`. Record: historical result `PASS, C = 2.32 (structural; not fitted)`; current evidence class `PROPOSED` — no run is identified for the label, so the numerical-verification criterion is not met; resolution `UNRESOLVED`; parameter `2.32` (rounded); validity domain: as stated in the working note, with the run behind the label unidentified. The separate legacy KT2 output C-1 may or may not be that run; **this ADR does not claim the join**. `status_history`: 2026-12-02 — `NUMERICALLY VERIFIED` → `PROPOSED` (round-1 review: the note identifies no run; the join to C-1 was withdrawn), Opus.

**E-2 — `P1: C = 2.32 ± 0.02` (`README.md:25`, `index.json:91`).** This is a *falsifiable prediction*, and it keeps that form. Record: current class `PROPOSED`; resolution `UNRESOLVED` (untested); parameter `2.32 ± 0.02`; domain: deep-MOND on refined cubic lattices. The paper's own falsifier is preserved verbatim: *"Resolution-refinement studies on larger lattices (N > 41) showing non-convergence or a limit C ≠ 2.32."* It must not be rewritten as a validated quantity. `status_history`: 2026-12-02 — assigned `PROPOSED / UNRESOLVED` (initial entry, Opus).

## 5. Pilot mapping — the C track

Applied to records only inside this ADR; **no existing surface is edited**.

| ID | Claim as posed | Historical result | Current class | Resolution | Parameter value | Validity domain |
|---|---|---|---|---|---|---|
| C-1 | The legacy KT2 run yields this prefactor at N=21/31/41 | `kt2_C_convergence.json` (run `20260216_173103`), committed output; head `63ce0de8` | `NUMERICALLY VERIFIED` | `UNRESOLVED` — not yet independently re-run, and the averaging window differs per N (see §5.1) | cubic `2.443115 / 2.354499 / 2.319828`; spherical `2.443115 / 2.366418 / 2.320906`; `M=50`, `G_eff=1`, `a0=2` | legacy edge-`μ` graph operator, **fixed h=1 with box growing with N** (domain-size trend, not a fixed-box convergence), `R_sphere = 8/12/16` |
| C-2 | `C ≈ 2.32` is EFC's structural constant | DOI `10.6084/m9.figshare.31348411`; public ledger `PASS (structural)`; *"structural constant; not a free parameter"* | `PROPOSED` — derivation asserted in the publication, not re-established here | `UNRESOLVED` — **pending re-derivation** | `2.32` (rounded from the run above); published `a0,eff ≈ 5.4 a0` | Λ-locked cubic graph, edge-`μ`, deep-MOND, N=21/31/41 at h=1 |
| C-3 | The KT2 registry value is `2.2895` with a PASS label | `docs/validation-ledger/index.md:393` (`✅ PASSED`, `C = 2.2895`) | `PROPOSED` — a registry entry with no run, executable output or provenance attached, so the `NUMERICALLY VERIFIED` criterion is not met | `UNRESOLVED` — conflicts with C-1 and with C-2; provenance of `2.2895` not established | `2.2895` | legacy KT2 as labelled; binning and run not identified in the record |
| C-4 | The KT6 discretization yields this prefactor | `kt6_fixed_box_20261116/manifest.json` + three raw files | `NUMERICALLY VERIFIED` | `RESOLVED` **as that calibration** (artifact exists; its focused regression suite was re-run 2026-12-02, 23 passed) | `1.161688 / 1.152630 / 1.158414` (N=21/31/41) | generic standard AQUAL, full-vector face `μ`, `h³` node measure, fixed 20-unit box, `h=20/(N−1)`, window [5,9], code units; **not** Λ-locked DGS |
| C-5 | `C` is EFC's physical constant | implicit in C-2 | `PROPOSED` | `UNRESOLVED` — KT6 does not measure it and neither confirms nor falsifies `2.32` | none established | — |

### 5.1 Estimator, normalisation and effective volumes of C-1

Read from `pipelines/efc/native_v2_graph` at `63ce0de8` — the code that produced the committed run — not inferred from the JSON summary.

| Element | Measured definition |
|---|---|
| Grid | cubic lattice, positions `x·h − (N−1)h/2`; box side `(N−1)h`. With `h = 1` the box is 20 / 30 / 40 for N=21/31/41 |
| Source | `ρ = M / ((4/3)π r_s³)` on every node with `r < r_s = 2`, **without** renormalisation to `Σρh³ = M`. At h=1 the same 27 nodes lie inside r<2 at every N, so the represented mass is `27ρ = 40.2860949701` for a declared `M = 50` — constant across N, 19.4 % below the declared mass |
| Estimator | `C(r) = g_AQUAL(r) / sqrt(a0 · g_N(r))`, with `g_N = G M / r²` using the **declared** M. `C_mean` is the mean of `C(r)` over the window; `C_std` is the `np.std` of those binned `C` values |
| Binning | shells of width 1.0 starting at 2.5. Within a shell the mean is inverse-area weighted (`w ∝ 1/(4πr²)`, normalised to 1). `C_std` is the **bin-to-bin** spread of `C(r)` across the bins in the window (`np.std` of the binned `C` values) — not a node spread, and not an uncertainty on C |
| Cubic window | `(max(r_mond, 5), N//2 − 3)` with `r_mond = sqrt(GM/a0) = 5` → bins at 5.5…: **2, 7 and 12 bins** for N=21/31/41 |
| Spherical window | nodes with `r < R = 0.4(N−1)` kept (the rest are added to the Dirichlet mask); window `(5, 0.85R)` → **2, 5 and 9 bins** (N=41: 5.5 … 13.5, since 13.5 < 13.6) |
| Boundary | Dirichlet on `r > r_max − 1.5h`; the shell moves outward as N grows |

Two properties must travel with C-1: the numerator is driven by 40.286 units of source while the denominator uses the declared 50, and the mean is taken over windows of different width. Neither makes the number wrong; both are reasons it cannot be compared with KT6's mass-normalised, fixed-window result without the 2×2 control.

This section is descriptive. Which of the effects dominates the value is precisely what `t_d73cba46` must measure; this ADR assigns no weights.

### 5.2 Domain-size trend is not continuum convergence

At fixed `h = 1`, growing N changes four things at once: box side, node count, distance to the Dirichlet shell, and averaging-window width. The lattice spacing — the only knob that probes a continuum limit — does not change. The series therefore measures **domain dependence at fixed resolution**.

The committed JSON's own verdict field says `converging_slowly`. That describes the trend inside the domain-size family; it is not evidence of a continuum limit, and C-1 cannot reach `RESOLVED` on this series alone. A continuum claim needs a fixed physical box with `h → 0` (the KT6 design) and/or an explicit `h`-extrapolation; neither exists here.

This is also why the legacy numbers cannot substitute for the 2×2 run.

### 5.3 Record instances (schema applied)

Each pilot record instantiates the schema in §2. `status_history` is append-only; the entries shown are the initial assignment plus any change a review forced. Date of all entries: 2026-12-02.

**C-1**
- `statement`: "The legacy KT2 run yields `C = 2.443115 / 2.354499 / 2.319828` (cubic) and `2.443115 / 2.366418 / 2.320906` (spherical) at N = 21/31/41."
- `historical_result`: KT2 executed 2026-02-16; output committed.
- `evidence_class` / `class_basis`: `NUMERICALLY VERIFIED` — committed run output with its parameters in-file.
- `resolution`: `UNRESOLVED` — not independently re-run in the current tree; averaging windows differ per N (§5.1).
- `parameter_value`: values above; dimensionless code units; computed, not rounded.
- `validity_domain`: legacy edge-`μ` operator; `h=1` fixed; box 20/30/40; `r_s=2`; Dirichlet `r > r_max − 1.5h`; windows 2/7/12 (cubic) and 2/5/9 (spherical) bins.
- `model_version`: `pipelines/efc/native_v2_graph` @ `63ce0de8`.
- `run_manifest`: `outputs/runs/20260216_173103/kt2_C_convergence.json`, sha256 `25371681844bf12769012327d2fa1ded7c18f032d4aad916a6c766edebdc2a5e`.
- `provenance`: path and commit above.
- `status_history`: 2026-12-02 — assigned `NUMERICALLY VERIFIED / UNRESOLVED` (initial entry, Opus).

**C-2**
- `statement`: "`C ≈ 2.32` is EFC's structural constant."
- `historical_result`: published, DOI `10.6084/m9.figshare.31348411`; the public ledger records KT2 as `PASS (structural)` with *"structural constant; not a free parameter"*.
- `evidence_class` / `class_basis`: `PROPOSED` — the derivation is asserted in the publication and not re-established in this repository.
- `resolution`: `UNRESOLVED` — pending re-derivation.
- `parameter_value`: `2.32` (rounded); published `a0,eff ≈ 5.4 a0`.
- `validity_domain`: Λ-locked cubic graph, edge-`μ`, deep-MOND, N=21/31/41 at h=1.
- `model_version`: `none` — the paper package `docs/papers/efc/Discrete_Entropic_Gravity…/src/aqual_operator.py` defines `mu_interpolation`, `aqual_weight`, `discrete_gradient` and prefactor helpers, but no field solver.
- `run_manifest`: `none`.
- `provenance`: DOI above; public ledger KT2 row; paper `README.md:25`, `index.json:91`.
- `status_history`: 2026-12-02 — assigned `PROPOSED / UNRESOLVED` (initial entry, Opus).

**C-3**
- `statement`: "The KT2 registry value is `C = 2.2895` with a PASS label."
- `historical_result`: `docs/validation-ledger/index.md:393`, label `✅ PASSED`.
- `evidence_class` / `class_basis`: `PROPOSED` — the entry carries no run, output or manifest.
- `resolution`: `UNRESOLVED` — conflicts with C-1 (`2.44/2.35/2.32`) and with C-2 (`2.32`); provenance of `2.2895` unestablished.
- `parameter_value`: `2.2895`; precision as printed.
- `validity_domain`: legacy KT2 as labelled; binning and run unidentified.
- `model_version`: `none` established. `run_manifest`: `none`.
- `provenance`: `docs/validation-ledger/index.md:393`.
- `status_history`: 2026-12-02 — `NUMERICALLY VERIFIED` → `PROPOSED` (round-1 review: a ledger entry is not a numerical verification), Opus.

**C-4**
- `statement`: "The KT6 discretization yields `1.161688 / 1.152630 / 1.158414` at N=21/31/41."
- `historical_result`: run `kt6_fixed_box_20261116`, merged in PR #657 (`25d29435e`); manifest self-describes as `numerical calibration only; no physical EFC C claim`.
- `evidence_class` / `class_basis`: `NUMERICALLY VERIFIED` — manifest, three raw profiles, focused suite.
- `resolution`: `RESOLVED` **as that calibration** — the claim as posed (this discretization yields these numbers) is settled; it does not claim a physical `C`.
- `parameter_value`: values above; code units; common window [5,9].
- `validity_domain`: generic standard AQUAL, full-vector face `μ`, `h³` node measure, fixed 20-unit box, `h=20/(N−1)`; not Λ-locked DGS.
- `model_version`: `pipelines/efc/native_v2_graph` @ `25d29435e`.
- `run_manifest`: `manifest.json` sha256 `d31047d2334e1f1cb22d0da456f3dbad96eedf7562dc6c7992f425b6b672362f`; `kt6_N21_raw.json` `2bc9852190e3285890f9a74a685ac8ca08f00dccc1cef8c02d71b4a6e6f75a96`; `kt6_N31_raw.json` `354dd1acee27fe1803b4fc9fa9a2fbf47b7f3c472d80af20406f818efc0551f0`; `kt6_N41_raw.json` `da66230cc71cc024c6ced6e194e83ea3beaeb968ce39070d3a83afd25a79895b`.
- `provenance`: paths above; `adr/ADR-EFC-GRAPHAQUAL-NORMALIZATION-2026-11-16/08-closeout.md:14`.
- `status_history`: 2026-12-02 — assigned `NUMERICALLY VERIFIED / RESOLVED` (initial entry, Opus).

**C-5**
- `statement`: "`C` is EFC's physical constant."
- `historical_result`: implicit in C-2; no separate record exists.
- `evidence_class` / `class_basis`: `PROPOSED` — no support establishes it.
- `resolution`: `UNRESOLVED` — KT6 does not measure it and neither confirms nor falsifies `2.32`.
- `parameter_value`: `none`. `validity_domain`: `none`.
- `model_version`: `none`. `run_manifest`: `none`. `provenance`: `none`.
- `status_history`: 2026-12-02 — assigned `PROPOSED / UNRESOLVED` (initial entry, Opus).

The point of the table is visible at C-2 and C-4: `2.32` and `1.16` are not two readings of one quantity, and neither is a step on a curve toward the other.

## 6. Extension without a new ontology

- New domains (cosmology, SPARC, further gravity claims) add **claim records** using the same two dimensions and four axes. No new vocabulary.
- A domain that genuinely needs a new evidence class requires its own ADR — that is the anti-drift rule.
- Machine-readable schema, if adopted later, encodes this vocabulary; it does not extend it.

## 7. What this ADR does not decide

- It does not change any number, label, ledger row, paper metadata, DOI record or public page.
- It does not classify any claim outside the C track.
- It does not settle whether `2.32` is correct; that is `t_d73cba46`'s job.
