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

## Round 2 — 2026-12-02, exact head `83b7efb7`

**Verdict: APPROVE.** Separate read-only reviewer (`deleg_63d2d2b7`). Both round-1 findings confirmed resolved; the provenance block, the round-1 record and P1's falsifier verified; diff still confined to this directory.

Non-blocking carry-forward: C-4 claimed the focused suite was "re-run 2026-12-02", but no repository source dated that run. **Disposition:** the command and date are now recorded in `05-verification.md`, so the claim is reproducible rather than asserted.

## Round 3 — 2026-12-02, exact head `e6ba6882`

**Verdict: BLOCK.** Separate read-only reviewer (`deleg_b9fed7d2`), strict on arithmetic; no files modified. Four findings, all accepted:

1. **Spherical bin count wrong.** `03-decision.md` said 2/5/8; with `r_max = 0.85·0.4(N−1) = 13.6` at N=41 the bin centre 13.5 is included, so the code yields **2/5/9**. **Disposition:** corrected, with the arithmetic shown.
2. **`C_std` misdescribed.** It is the `np.std` of the *binned* `C(r)` values across the window, not a node spread; the node spread is a separate `g_std` and is unused here. **Disposition:** both the Estimator and Binning rows corrected.
3. **Owner condition 4 not instantiated.** A normative schema does not supply per-record history. **Disposition:** new §5.3 instantiates every field for C-1…C-5, including sha256 digests for the run manifests and append-only `status_history`; E-1/E-2 carry their own history entries.
4. **Residual unsupported sentence.** `01-context.md:25` still said the KT2 label had "a run behind it", contradicting E-1. **Disposition:** corrected — the note identifies no run.

The reviewer independently confirmed the grid spans, the `40.2860949701` source arithmetic (19.4278 % below 50), the declared-M denominator, inverse-area weighting, cubic 2/7/12 and the Dirichlet threshold.

Final re-review of the corrected head is pending.
