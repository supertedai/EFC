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

## Round 1

_(to be recorded)_
