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

## 2. Four mandatory axes per claim record

Every record carries all four, even when the answer is "none":

1. **Historical result** — what was asserted, when, where, under which label.
2. **Current evidence status** — evidence class + basis (what was run or derived, by which code/derivation).
3. **Current parameter value** — the number, its units, its precision, and whether it is rounded or computed.
4. **Validity domain** — model, operator, discretization, box, resolution, binning, boundary treatment, regime.

Plus provenance: source path(s), commit and/or DOI, and the date of the status entry. A record without provenance is not a record.

## 3. Rules

- **No label without scope.** A status may not be quoted without its validity domain.
- **Model-scoped numbers.** `NUMERICALLY VERIFIED` always names its discretization, units and parameters; it never travels as a bare `C`.
- **Assertion is not derivation.** A derivation claimed in a publication is `PROPOSED` for current purposes until re-established in the repository.
- **Two numbers, two records.** Different values of the same named quantity get separate records, never one averaged or "latest" value.
- **No silent rewrite.** Historical text stays; status changes are appended with date, source and reason. Demotion is allowed and must say why.
- **Promotion to `PHYSICALLY VALIDATED`** requires a pre-registered criterion and the owner's word. No agent may set it.
- **`UNRESOLVED` blocks quotation, not work.** An unresolved claim may be used inside its stated domain, with the status attached.

## 4. Worked examples from the λCDM working note (not applied to surfaces)

**E-1 — `KT2: PASS` (`data/lcdm_special_case_data.json:91–93`).** This is a *historical validation status*: a label attached to a legacy kill-test, not a measurement. The file records KT2, `ξ ∼ 1`, `PASS` and `C = 2.32`; it does **not** identify a run, a resolution or an `h`. Record: historical result `PASS, C = 2.32 (structural; not fitted)`; current evidence class `PROPOSED` — no run is identified for the label, so the numerical-verification criterion is not met; resolution `UNRESOLVED`; parameter `2.32` (rounded); validity domain: as stated in the working note, with the run behind the label unidentified. The separate legacy KT2 output C-1 may or may not be that run; **this ADR does not claim the join**.

**E-2 — `P1: C = 2.32 ± 0.02` (`README.md:25`, `index.json:91`).** This is a *falsifiable prediction*, and it keeps that form. Record: current class `PROPOSED`; resolution `UNRESOLVED` (untested); parameter `2.32 ± 0.02`; domain: deep-MOND on refined cubic lattices. The paper's own falsifier is preserved verbatim: *"Resolution-refinement studies on larger lattices (N > 41) showing non-convergence or a limit C ≠ 2.32."* It must not be rewritten as a validated quantity.

## 5. Pilot mapping — the C track

Applied to records only inside this ADR; **no existing surface is edited**.

| ID | Claim as posed | Historical result | Current class | Resolution | Parameter value | Validity domain |
|---|---|---|---|---|---|---|
| C-1 | The legacy KT2 run yields this prefactor at N=21/31/41 | `kt2_C_convergence.json` (run `20260216_173103`), committed output | `NUMERICALLY VERIFIED` | `UNRESOLVED` — not yet independently re-run | cubic `2.443115 / 2.354499 / 2.319828`; spherical `2.443115 / 2.366418 / 2.320906`; `M=50`, `G_eff=1`, `a0=2` | legacy edge-`μ` graph operator, **fixed h=1 with box growing with N** (domain-size trend, not a fixed-box convergence), `R_sphere = 8/12/16` |
| C-2 | `C ≈ 2.32` is EFC's structural constant | DOI `10.6084/m9.figshare.31348411`; public ledger `PASS (structural)`; *"structural constant; not a free parameter"* | `PROPOSED` — derivation asserted in the publication, not re-established here | `UNRESOLVED` — **pending re-derivation** | `2.32` (rounded from the run above); published `a0,eff ≈ 5.4 a0` | Λ-locked cubic graph, edge-`μ`, deep-MOND, N=21/31/41 at h=1 |
| C-3 | The KT2 registry value is `2.2895` with a PASS label | `docs/validation-ledger/index.md:393` (`✅ PASSED`, `C = 2.2895`) | `PROPOSED` — a registry entry with no run, executable output or provenance attached, so the `NUMERICALLY VERIFIED` criterion is not met | `UNRESOLVED` — conflicts with C-1 and with C-2; provenance of `2.2895` not established | `2.2895` | legacy KT2 as labelled; binning and run not identified in the record |
| C-4 | The KT6 discretization yields this prefactor | `kt6_fixed_box_20261116/manifest.json` + three raw files | `NUMERICALLY VERIFIED` | `RESOLVED` **as that calibration** (artifact exists; its focused regression suite was re-run 2026-12-02, 23 passed) | `1.161688 / 1.152630 / 1.158414` (N=21/31/41) | generic standard AQUAL, full-vector face `μ`, `h³` node measure, fixed 20-unit box, `h=20/(N−1)`, window [5,9], code units; **not** Λ-locked DGS |
| C-5 | `C` is EFC's physical constant | implicit in C-2 | `PROPOSED` | `UNRESOLVED` — KT6 does not measure it and neither confirms nor falsifies `2.32` | none established | — |

**Provenance per record** (all status entries in this pilot are dated 2026-12-02, the date of this proposal):

- **C-1** — `pipelines/efc/native_v2_graph/outputs/runs/20260216_173103/kt2_C_convergence.json` (committed output; `M`, `G_eff`, `a0`, per-N values and `R_sphere` read from the file).
- **C-2** — DOI `10.6084/m9.figshare.31348411`; `docs/public/EFC_Validation_Ledger.html` (KT2 row); `docs/papers/efc/Discrete_Entropic_Gravity_on_a_Cubic_Graph…/README.md:25` and `index.json:91`.
- **C-3** — `docs/validation-ledger/index.md:393`. The record names no run, no binning and no output file; that absence is the finding.
- **C-4** — `pipelines/efc/native_v2_graph/outputs/runs/kt6_fixed_box_20261116/manifest.json` plus `kt6_N21_raw.json`, `kt6_N31_raw.json`, `kt6_N41_raw.json`; self-description quoted from the manifest; scope clarification from `adr/ADR-EFC-GRAPHAQUAL-NORMALIZATION-2026-11-16/08-closeout.md:14`.
- **C-5** — no source establishes it; recorded as the implicit claim behind C-2.

The point of the table is visible at C-2 and C-4: `2.32` and `1.16` are not two readings of one quantity, and neither is a step on a curve toward the other.

## 6. Extension without a new ontology

- New domains (cosmology, SPARC, further gravity claims) add **claim records** using the same two dimensions and four axes. No new vocabulary.
- A domain that genuinely needs a new evidence class requires its own ADR — that is the anti-drift rule.
- Machine-readable schema, if adopted later, encodes this vocabulary; it does not extend it.

## 7. What this ADR does not decide

- It does not change any number, label, ledger row, paper metadata, DOI record or public page.
- It does not classify any claim outside the C track.
- It does not settle whether `2.32` is correct; that is `t_d73cba46`'s job.
