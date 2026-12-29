# ADR-EFC-EVIDENCE-STATUS-FRAMEWORK-2026-12-02 — Charter

**Status:** Proposed, pre-implementation. **Owner:** Morten. **Implementer:** default (Opus). **Task:** `t_43a71161`.

## Request

Write one internal framework ADR that separates what an EFC record *asserts* from what has actually been *established*. The trigger is the C-track audit of 2026-12-02: the repository carries a published `C≈2.32`, a legacy KT2 registry value `2.2895`, a KT2 run giving `2.44/2.35/2.32`, and a KT6 calibration giving `1.16`, all under labels that read like the same kind of statement (`PASS`, `structural constant`, `not fitted`).

The owner's direction (2026-12-02):

1. One common internal ADR — not one per paper, so parallel classification systems cannot diverge.
2. Two independent dimensions: **evidence class** and **resolution status**. `NUMERICALLY VERIFIED` and `PHYSICALLY VALIDATED` are not synonyms and do not imply one another.
3. Four mandatory axes per claim: historical result · current evidence status · current parameter value · validity domain.
4. Architecture general for all of EFC; first application (pilot) limited to the C track.
5. Include the λCDM working note's `KT2: PASS` and its prediction `P1: C = 2.32 ± 0.02` as worked examples, keeping historical validation status and falsifiable prediction distinct.
6. Additive only. No ledger, paper metadata, DOI record or public status surface changes.

## Scope

This ADR package and nothing else. No code path, no data migration, no label rewrite, no public surface. Applying the framework to records is a later, separately approved step; migrating public surfaces is a further separate approval.

## Exit criteria

1. Both dimensions are defined with **admission criteria**, not examples alone.
2. Every claim record has the four axes plus provenance (source path, commit and/or DOI, date).
3. The C-track pilot is mapped value by value against files that exist in this repository.
4. The extension path is stated: new domains add records, not a new status ontology.
5. `git diff origin/main` touches only this ADR directory.
6. Independent review on the exact PR head; owner decision recorded. No merge without the owner's word.
