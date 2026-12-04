# Deliverable ingest: from a research session's working directory to a pull request

**Status**: procedure, 2026-12-04 · **Tool**: `scripts/ingest_deliverables.py` ·
**Tests**: `tests/test_ingest_deliverables.py`

## Why this exists

Research sessions on the Hermes server write their deliverables to a working
directory (`/home/morten/hermes-filer/`) together with `sha256sum` manifests.
Measured 2026-12-04: 45 `MCP05-*` files there (46 by the time the first
batch was taken), none of them in this repository. What is not in git is not indexed by the `efc-repo` knowledge
bank, so those results were invisible everywhere except the working
directory. The working memory (`/opt/opus-ledger/arbeidsminne.jsonl`) stays
out of git: it is working state, revised dozens of times a day. Its results
come here; the memory entry then points back at the exact file and commit.

## What the tool guarantees

1. **Every file is hashed against its manifest.** A file is not copied if it
   changed after its manifest was written, is missing or is a symlink, is
   listed under two different hashes, is not a plain file name in the source
   directory, or carries a name the tool generates itself (`README.md`,
   `INGEST.json`, `SHA256SUMS`, `manifests`).
2. **Fail-closed by default.** One bad file refuses the whole set. With
   `--allow-partial` only the verified files are copied, and every file left
   out is recorded in `INGEST.json` and `README.md` with the reason.
3. **Status per file, provisional by default.** Every file is `forelopig`
   unless it is named with `--settled FILE=MEMORY_ID`. The memory id is the
   working-memory entry that records the settlement; a settled mark without
   one is refused.
4. **The copies are re-hashed**, and an existing file with different content
   is never overwritten. A copy that fails its re-hash is removed.
5. **The target directory holds only this run's set.** A file left there by an
   earlier run with a different set refuses the run, so nothing without a
   status rides along in the commit. Re-running the same set is idempotent.
6. **The commit holds exactly the target directory**, and every pointer is
   checked against the commit tree before it is printed. Anything else staged
   refuses the commit.
7. **Caveats travel with the set.** `--note` records a caveat in
   `INGEST.json` and the README, for example that a settled document's basis
   file was left out because its manifest is stale.
8. **Destinations are limited** to subdirectories of `docs/notes/` or
   `pipelines/`, and may not pass through a symlink. The tool never writes `docs/public/`, the validation ledger,
   a paper package, a DOI or Figshare.

## Where a set goes

Follow the convention already in use. A set produced by a pipeline run goes
next to that pipeline (the MCP-02 package lives in
`pipelines/efc/native_v2_graph/reconciliation/`, with `raw/SHA256SUMS`). A set
of working notes goes under `docs/notes/<series>/<date>/`, for example
`docs/notes/MCP-05/2026-12-04/`. Add the new directory to the tree in
`docs/notes/README.md`.

## Procedure

Run it on a host that has both the source directory and an EFC clone. On
Hermes that is Morten's door: Joakim has read access to EFC and does not
ingest.

```bash
# 0. own worktree from origin/main
git fetch origin && git worktree add -b wt/<card-or-topic> ../efc-ingest origin/main
cd ../efc-ingest

# 1. verify only: what would come in, what would be refused
python3 scripts/ingest_deliverables.py --source /home/morten/hermes-filer \
  --manifest SHA256SUMS-p0.txt --manifest SHA256SUMS-e2.txt --verify-only

# 2. stage and commit (add --allow-partial only if step 1 refused something,
#    and say so in the PR)
python3 scripts/ingest_deliverables.py --source /home/morten/hermes-filer \
  --manifest SHA256SUMS-p0.txt --manifest SHA256SUMS-e2.txt \
  --dest docs/notes/MCP-05/2026-12-04 --series MCP-05 --prefix MCP05- \
  --card t_16b31076 --settled MCP05-P0b-FROZEN-20261204.md=mcp05-p0b-v6-20261204 \
  --source-host hermes --commit \
  --trailer "Co-Authored-By: <agent> <address>"
```

Step 2 prints JSON with the commit and one pointer per file,
`EFC:<path>@<commit>`. Then, per the change canon:

3. **Independent review** of the task and the diff only, until `VERDICT: PASS`.
4. **Merge check, last before push**:
   `git fetch origin && git merge-tree --write-tree origin/main HEAD` must exit 0.
5. **Push and open a draft PR**:
   `git push -u origin HEAD && gh pr create --draft --repo supertedai/EFC`.
   The PR text states which files are `forelopig`, which are `settled` (and by
   which memory entry), what was left out and why, and the card, or that no
   card was reached. **EFC is a public repository: a pushed branch is visible
   before it is merged.**
6. **Point the memory back** (Hetzner repository,
   `hermes-opus/efc_kilder.py`): it reads `INGEST.json` at the commit and
   adds `EFC:<path>@<commit>` to the `kilder` of each memory entry whose text
   names that file's sha256. Dry run by default; `--skriv` writes through
   `arbeidsminne.oppdater()`.

Merge and publication are the owner's decision. Merge with a merge commit: the
pointer commit then stays reachable from `main`. After a squash merge the
pointers still resolve through the PR ref, but no longer from `main`.

## What it does not do

It does not judge the science, promote a claim, create a ledger row, or
decide that anything is settled. Promotion goes through
`docs/validation-ledger/review-protocol.md`; publication goes through the
owner.
