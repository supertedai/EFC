# Plan — staged, and nothing beyond stage 2 is authorized here

**S0 — this ADR (done at PR time).** Vocabulary, admission criteria, four axes, C-track pilot mapping. Documentation only.

**S1 — independent review.** Reviewer answers the seven questions in `06-review.md` against the sources cited. Any claim that cannot be traced to a file, run or DOI is a blocking finding.

**S2 — owner decision.** Morten accepts, amends or rejects the framework. Recorded in `08-closeout.md` and on the task card. No merge before this.

**S3 — internal application (separate task, separate approval).** Add status records to internal working notes and ADR packages for the C track. Still no ledger, no paper metadata, no public page.

**S4 — public migration (separate approval).** Apply the vocabulary to `docs/validation-ledger/`, paper metadata and the public pages. This changes published status text and therefore needs its own decision; `docs/validation-ledger/data/ledger.json` is canonical for those pages (`scripts/maintenance/efc_ledger_speil.py:4–21`), so a change there is a public change by construction.

## Explicitly out of scope now

- No code, no schema, no migration script, no changelog entry.
- No relabelling of KT2, P1 or any PASS row.
- No change to `C≈1.16` results or their artifacts.

## Sequencing note

`t_d73cba46` (KT2 vs KT6 reconciliation) can run in parallel: it produces evidence, not labels. Its outputs are exactly what S3 will need.
