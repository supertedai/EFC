# Instrument outcome verdict contract — v1 (additive)

**Date:** 2026-12-28

**Status:** Additive, versioned verdict contract. It extends the closed outcome
vocabularies with one class; it does NOT modify any frozen file. Subject to the
repository's independent-review and merge gate.

**Decision:** S2 (`t_ce5319e4`), authorized with S1–S7 on 2026-12-28
(`t_f66aea38`). S1 (instrument/operator fields), S3 (`decision_rule_id`) and
S4 (the four-outcome EBE addendum, `docs/ebe-core-principles-addendum-2026-12-28.md`)
are separate implementations.

## What this contract does and does not do

This contract introduces ONE new closed-vocabulary class — **invalid or
insufficient measurement instrument** — and states its semantics and its
machine identifier. It is **additive** and **versioned**: it never rewrites the
frozen phase-1.2 verdict rule, and it never reclassifies any existing entry.

**Explicit non-modification claim.** The frozen phase-1.2 verdict list is
`DOMMER = ("KONSTANT", "NULL-FORENLIG", "UAVKLART", "MODELLBRUDD")` in
`reports/mcp01-tdl/fase12/styrke_mc.py` (SHA-256
`431312947a1a345d466c7b6ee08a010e055307126cd85470d871808b75b65f59`), with its
rule in `reports/mcp01-tdl/fase12/PREREG_fase12.md` §3.3 (SHA-256
`db21ee71f8342b39bcfaf78faf9ee53cd73e4bcde55e491a43b17d888f128578`). This
contract does not change that rule, does not rename any of its four values, and
does not alter its hash sidecar. The original rule keeps its authority for
phase 1.2. Anything new is a separate, additive layer.

## The four outcomes and the instrument gate

The owner's four-outcome requirement (I1 mandate, `t_4d3c3e13`; S4 addendum):
an instrument outcome must never be confused with evidence for or against a
claim. Four outcomes are kept apart:

1. **Evidence for the claim** — machine identifier `confirmed`.
2. **Evidence against the claim** — machine identifier `contradicted`.
3. **Insufficient evidence** — the measurement is adequate but non-discriminating;
   a null result is not evidence against. (Not a new vocabulary class in S2.)
4. **Invalid or insufficient measurement instrument** — machine identifier
   `invalid_instrument`. A required validity control failed, or the procedure
   is shown inadequate for the intended inference (including an operator mismatch
   between what the test requires and what was implemented). The numbers are
   preserved as measurements; they are never booked as evidence for or against.

The instrument gate that produces outcome 4 is the I1 diagnostic gate
(`t_4d3c3e13`, `reports/mcp01-tdl/instrumentdiagnose/INSTRUMENTDIAGNOSE-PREREG.md`,
SHA-256 `d3b70c4e3026e04d75714d8194197d890bf179ac7acf134b28e463ca2d7c0757`):

- `I` — at least one required diagnostic axis FAILS → the instrument is invalid;
  the affected inference is classified `invalid_instrument`.
- `GYLDIG` — all required axes PASS for their stated scope → apply the separate,
  preregistered claim decision rule (evidence for / against / insufficient).
- `U` — unresolved; no axis has failed but not all have passed → instrument
  validity is unresolved, so the hypothesis-evidence classification is suspended
  and the missing controls are named. This is not a fifth outcome and is not the
  same as a demonstrated invalid instrument.

**I takes precedence over U.** When failed and unresolved axes coexist, the
gate lands on `I`, not `U`: a demonstrated invalidity outranks an unresolved one.

These aggregation criteria are specific to I1's six preregistered axes. A
different test states its own required controls and rule before evaluation; it
does not inherit those six axes without justification.

## Machine surface

The class is added to the closed outcome enum `settlement_result.outcome` in
`schema/regime_node.schema.json`:

```json
"outcome": {
  "enum": ["confirmed", "contradicted", "invalid_instrument"]
}
```

The reader (`scripts/atlas_lesing.py::_oppgjoer_status`) recognizes
`invalid_instrument` as a valid landed outcome that carries no settlement
marker: it is never "settled" and never "pending", because an instrument
outcome is not evidence. The writer (`scripts/atlas_oppgjoer.py`) is unchanged
in this step; it continues to emit only `confirmed` / `contradicted`, and no
existing post is reclassified.

## Bridge to S1 and S3

- **S1** (instrument = measurement procedure: name, version, parameter regime;
  device in its own field; `operator_id` as a closed enum) supplies the fields
  that a future `invalid_instrument` verdict names as its cause. An instrument
  verdict should cite the failing procedure and, where applicable, the
  operator that mismatched the test requirement.
- **S3** (`decision_rule_id`, a 64-hex sha256 bridge to a locked PREREG or an
  explicit empty string) supplies the preregistered decision rule the gate
  applies when the instrument is `GYLDIG`. An instrument verdict is orthogonal
  to the decision rule: it says the rule cannot be applied to this measurement,
  not that the rule was met or missed.

## Frozen files and reclassification

No existing result is reclassified by this contract. The frozen phase-1.2 files
(`styrke_mc.py`, `PREREG_fase12.md`, `analyse_fase12.py`, and the
`PREREG_fase12.sha256` sidecar) remain byte-identical; their hashes above are
the anchor this contract is measured against. No new empirical test, model
weighting, schema default change, DOI deposit or claim of external validation
is made.
