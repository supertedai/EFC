# EBE Core Principles: addendum on measurement validity and evidence outcomes

**Date:** 2026-12-28

**Status:** Repository addendum; not a new DOI version or a modification of the deposited text. Subject to independent review and the repository's merge gate.

**Applies to:** *EBE Core Principles v1.0*, DOI [10.6084/m9.figshare.31222903](https://doi.org/10.6084/m9.figshare.31222903).

**Decision:** S4, authorized with S1–S7 on 2026-12-28 (`t_f66aea38`); S2 implementation is separate (`t_ce5319e4`).

## Why this addendum exists

The deposited paper's §9, p. 5, states `Valid Interpretation ⇔ RCMP(S) ≤ L ≤ L3`. Its §§4–7 describe the epistemic layers, regime-consistent anchoring and proxy-chain assumptions. The paper does not specify the four-way operational outcome and instrument-validity gate below. The layer inequality alone must therefore not be treated as establishing that a particular operator, measurement procedure or test is adequate. This addendum supplies an additional operational rule; it does not claim the rule was present in the original equation or derive a new quantitative EBE formula from it.

The deposited paper remains unchanged. This document neither revises the deposit nor assigns it a new DOI. Publication of a new DOI version requires a separate authorization and process.

## Scope and four outcomes

Classify a **specified claim**, observable, model, regime, measurement procedure and decision rule for a particular test. These are test-relative outcomes, not declarations of the truth or falsity of an entire framework:

1. **Evidence for the claim:** the instrument and applicable controls are adequate for this test, and the observations satisfy the stated decision rule for support. Report uncertainty, alternatives and scope; agreement alone need not discriminate between competing claims.
2. **Evidence against the claim:** the instrument and applicable controls are adequate, and observations satisfy the stated decision rule for conflict with the specified claim. State which representation and regime are tested; a failure there is not automatically a failure of the larger framework.
3. **Insufficient evidence:** the measurement is adequate for the intended test, but its results do not meet the stated rule for either support or opposition, for example because the test is non-discriminating or uncertainty is too large. A null result is not automatically evidence against the claim.
4. **Invalid or insufficient measurement instrument:** a required validity control fails, or the measurement procedure is shown inadequate for the intended inference, including a mismatch between the implemented operator and the operator required by the test. Preserve the observed numbers as measurements, but do not book them as evidence for or against the claim. Diagnose the procedure and its assumptions; the hypothesis remains unresolved by this test.

If the instrument's adequacy itself is **unresolved**, do not assume it is valid and do not assign a hypothesis-evidence verdict. Record the unresolved instrument state and the missing control separately. This is not a fifth hypothesis-evidence outcome and is not the same as a demonstrated invalid instrument.

## Bridge to S2 and the I1 diagnostic states

S2 authorizes a distinct closed-vocabulary class for invalid or insufficient measurement instruments. The implementation and exact machine identifier belong to `t_ce5319e4`; this addendum does not create, rename or populate any schema field, and does not assert that the class is already deployed.

The I1 instrument-diagnosis protocol (`t_4d3c3e13`) supplies the model for its validity gate: `I` if at least one required diagnostic axis fails; `GYLDIG` if all six pass; `U` otherwise. **I takes precedence over U** when failed and unresolved axes coexist. These aggregation criteria are specific to I1's six preregistered axes; a different test must state its own required controls and rule before evaluation, rather than inheriting those six axes without justification.

| Instrument gate | Consequence for the four outcomes |
|---|---|
| `I` | Classify the affected inference as invalid/insufficient instrument, not evidence for or against the hypothesis. |
| `U` without `I` | Instrument validity unresolved; suspend hypothesis-evidence classification and identify the missing controls. |
| `GYLDIG` | Instrument controls pass for their stated scope. Apply the separate, preregistered claim decision rule: evidence for, evidence against, or insufficient evidence. Passing instrument controls alone is not evidence for the claim. |

A decision rule should identify the locked preregistration and its hash when one exists. If none exists, record that fact explicitly; do not imply that a later rule was preregistered. Existing sealed rules and results are not silently rewritten or reclassified by this document.

## Five-layer check

The mapping in `t_ff2095c6` (2026-12-19, evidence report SHA-256 `87c6fd0babbc481497629423192e21266cddd0cd78023a6de0fd3ddbdc6cc84b`) separates: **phenomenon** (what is studied), **model** (its representation), **operator** (the computation applied), **instrument** (the measurement procedure) and **decision rule** (how measurements become evidence). These are distinct from EBE's epistemic L0–L3 layers; matching names do not make them identical. Record the links and assumptions between the five layers, including the operator and procedure versions and their validity domains.

The mapping's I3 example distinguishes an operator-premise mismatch from a claim about a phenomenon: the edge operator's continuum limit was reported as anisotropic rather than the isotropic operator required by the tested premise. Its instrument and operator findings concern that test setup, not a weighting of EFC or H_mek. The mapping is a dated analysis, not proof that any engine, schema or evidence graph has adopted this addendum.

## Sources and limits

- Deposited EBE v1.0, §§4–7 and §9, pp. 2–5; repository copy `docs/papers/efc/EBE-Core-Principles/EBE_Core_Principles_v1_0-1.pdf`, SHA-256 `de6f273b8d249b99705165787bb7ad44914f197dec483a690cd561c9a31faac0`.
- Five-layer mapping: task `t_ff2095c6`, `/opt/agent-work/BEVIS-t_ff2095c6-analyse.md`, hash above. Its counts describe its 2026-12-19 snapshot, not current deployment.
- I1 protocol: task `t_4d3c3e13`, `reports/mcp01-tdl/instrumentdiagnose/INSTRUMENTDIAGNOSE-PREREG.md` on branch `wt/t_4d3c3e13`, SHA-256 `d3b70c4e3026e04d75714d8194197d890bf179ac7acf134b28e463ca2d7c0757` as recorded on that task.
- Decision and implementation: `t_f66aea38` (S1–S7), `t_ce5319e4` (S2), `t_a9850e39` (this addendum).

No existing result is reclassified here. No new empirical test, model weighting, schema change, DOI deposit or claim of external validation is made.
