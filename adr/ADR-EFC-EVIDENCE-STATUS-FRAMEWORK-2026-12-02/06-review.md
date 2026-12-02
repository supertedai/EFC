# Independent review

**Status:** pending. No approval exists yet; this section is filled in only from a reviewer's recorded verdict on the exact PR head.

## Questions the reviewer must answer

1. **Two dimensions, not one.** Does `03-decision.md` define evidence class and resolution independently, with admission criteria that a third party could apply without asking the author? Is there any sentence that still ranks `UNRESOLVED` as a rung on the evidence ladder?
2. **No synonymy.** Can `NUMERICALLY VERIFIED` be read as implying `PHYSICALLY VALIDATED` anywhere in the text? Check the promotion rule specifically.
3. **Four axes complete.** Does every pilot record in §5 carry historical result, current evidence status, current parameter value and validity domain, plus provenance?
4. **Traceability.** Does every number and quotation resolve to a file in the repository or a named DOI? Flag any value that cannot be read back.
5. **Types preserved.** Are `KT2: PASS` (historical validation status) and `P1: C = 2.32 ± 0.02` (falsifiable prediction) kept distinct, with P1's falsifier intact?
6. **Additive only.** Does `git diff origin/main` touch anything outside this ADR directory? Does any existing label, number or public page change?
7. **Extension.** Is the path for other domains stated without inventing new vocabulary, and is the "new class requires a new ADR" rule explicit?

## Round 1 — 2026-12-02, exact head `c5d81455`

**Verdict: BLOCK.** Separate read-only reviewer (delegation `deleg_fafd8cee`, gpt-6-luna); no files modified. Reviewer confirmed the dimensions are genuinely orthogonal, `UNRESOLVED` is not used as a ladder rung, all four axes are present, the diff touches only this directory, and the fixed-`h=1`/growing-box wording is supported by `kt2_C_convergence.py`.

Two blocking findings, both accepted:

1. **`03-decision.md` C-3 — unsupported class.** `2.2895` was labelled `NUMERICALLY VERIFIED "as a recorded value"`, but the admission criterion requires an executable implementation with model and run details. `docs/validation-ledger/index.md:393` supplies none. **Disposition:** C-3 is now `PROPOSED`, with the absence of run/provenance stated as the finding.
2. **`03-decision.md` E-1 — unverified join.** The λCDM note records `KT2: PASS` but does not identify run `20260216_173103`, its N values or `h=1`; "inherits the legacy KT2 run" and the attached domain were an unverified join. **Disposition:** E-1 is now `PROPOSED`, the run is stated as unidentified, and the text says explicitly that this ADR does not claim the join.

Non-blocking note, also addressed: provenance and the status-entry date are now stated per record rather than inferred from the ADR date.

Re-review of the amended head is pending.
