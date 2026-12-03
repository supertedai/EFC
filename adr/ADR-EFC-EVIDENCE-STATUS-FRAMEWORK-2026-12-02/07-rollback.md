# Rollback

This ADR is documentation only.

- **To withdraw it:** close the PR unmerged, or `git revert` the merge commit. The change is one new directory; reverting removes exactly that directory.
- **Nothing to migrate back:** no ledger row, paper metadata field, DOI record, schema or public page was touched, so there is no state to restore.
- **No runtime effect:** no code path reads this directory. If a later step (S3/S4) applies the framework, that step carries its own rollback plan.
- **If the framework is rejected after adoption:** records written under it stay readable as dated status entries; the vocabulary can be superseded by a new ADR without rewriting them, because entries carry their own date and source.
