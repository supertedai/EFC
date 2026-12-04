# MCP-05 deliverables (2026-12-04)

**Status: working material.** 32 of 34 files are `forelopig` (provisional) and must not be cited as a settled result. A file marked `settled` names the working-memory entry that records the settlement in `INGEST.json`.

No DOI, Figshare record, validation-ledger entry or public page is created or changed by this directory. Merge and publication are the owner's decision.

Source: `hermes:/home/morten/hermes-filer` · ingested `2026-12-04T20:43:05Z` · card `t_16b31076` · tool `scripts/ingest_deliverables.py` v1.0.0

Verify: `sha256sum -c SHA256SUMS` in this directory. The source manifests are kept verbatim under `manifests/`.

| File | Status | sha256 |
|---|---|---|
| `MCP05-BESLUTNINGSGRUNNLAG-SAMLET-20261204.md` | forelopig | `44e8b6ee3090` |
| `MCP05-E2-DELRESULTAT-1-20261204.md` | forelopig | `7c968845ed53` |
| `MCP05-E2-DELRESULTAT-2-20261204.md` | forelopig | `8cfd3c4d61c8` |
| `MCP05-E2-DELRESULTAT-3-20261204.md` | forelopig | `2d37ac4b7120` |
| `MCP05-E2-DELRESULTAT-4-20261204.md` | forelopig | `cb711be75804` |
| `MCP05-E2-DELRESULTAT-5-20261204.md` | forelopig | `b1f44f192948` |
| `MCP05-E2-DELRESULTAT-6-20261204.md` | forelopig | `893145a113f1` |
| `MCP05-E4-1-2-RAPPORT-20261204.md` | forelopig | `076f3f5a0524` |
| `MCP05-E4-IMPLKONTROLL-STATUS-20261204.md` | forelopig | `dd39d4635f52` |
| `MCP05-P0-20261204.md` | forelopig | `29dfab6cf113` |
| `MCP05-P0-FROZEN-20261204.md` | forelopig | `cd1d40699b8c` |
| `MCP05-P0-v2-20261204.md` | forelopig | `ec4d94201ec2` |
| `MCP05-P0-v3-20261204.md` | forelopig | `3546a6ec3e7c` |
| `MCP05-P0-v4-20261204.md` | forelopig | `edc056337420` |
| `MCP05-P0-v5-20261204.md` | forelopig | `542129ee6507` |
| `MCP05-P0-v6-20261204.md` | forelopig | `cd1d40699b8c` |
| `MCP05-P0b-ANBEFALING-20261204.md` | forelopig | `a5eb3e187583` |
| `MCP05-P0b-BESLUTNINGSGRUNNLAG-20261204.md` | forelopig | `c246d5e40b07` |
| `MCP05-P0b-FROZEN-20261204.md` | settled | `94e10fe20529` |
| `MCP05-P0b-RAPPORT-20261204.md` | forelopig | `d449d310107b` |
| `MCP05-P0b-SPESIFIKASJON-20261204.md` | forelopig | `f82c03d19445` |
| `MCP05-P0b-v2-20261204.md` | forelopig | `67c7811f5150` |
| `MCP05-P0b-v3-20261204.md` | forelopig | `89539d244860` |
| `MCP05-P0b-v4-20261204.md` | forelopig | `cc44c99cb1a2` |
| `MCP05-P0b-v5-20261204.md` | forelopig | `64448eb6240d` |
| `MCP05-P0b-v6-20261204.md` | forelopig | `71b09b1d795b` |
| `MCP05-P0c-FORFATTERAVKLARING-20261204.md` | forelopig | `dd80d1fa086b` |
| `MCP05-P0c-FROZEN-20261204.md` | settled | `123454403ec0` |
| `MCP05-P0c-KILDEHENVENDELSE-20261204.md` | forelopig | `240c2678469b` |
| `MCP05-P0c-RAPPORT-1-20261204.md` | forelopig | `70d33e7a6dd5` |
| `MCP05-P0c-RAPPORT-2-20261204.md` | forelopig | `5b9322ffe464` |
| `MCP05-P0c-RAPPORT-3-20261204.md` | forelopig | `d197b633c457` |
| `MCP05-P0c-SPESIFIKASJON-20261204.md` | forelopig | `22b8df5f0730` |
| `MCP05-spoersmaalsidentitet-FORSLAG-20261204.md` | forelopig | `94c65541a50a` |

## Left out (not verified against its manifest)

| File | Verdict | Reason |
|---|---|---|
| `MCP05-FORSKNINGSPLAN-20261204.md` | mismatch | file changed after the manifest was written |
| `MCP05-P0c-RAPPORT-4-20261204.md` | mismatch | file changed after the manifest was written |

## Notes recorded at ingest

- Snapshot of hermes:/home/morten/hermes-filer taken 2026-12-04T20:26Z. The research session kept writing after it; later files (e.g. MCP05-E2-FROZEN-20261204.md) are not in this batch.
- settled means only what the named working-memory entry records: P0b and P0c are closed and frozen as research steps. It is not a claim about EFC physics.
- MCP05-P0c-FROZEN pins its basis MCP05-P0c-RAPPORT-4 at a19b5d4d..., which is the file on disk at the snapshot. That file is left out only because SHA256SUMS-p0c.txt (19:38) predates its last edit (19:41); it needs a fresh manifest from the research session to come in.
- MCP05-P0b-FROZEN names its basis 'beslutningsgrunnlag (3050b1e7...)' in the header, a pre-correction version that is not in the source; its own hash table pins MCP05-P0b-BESLUTNINGSGRUNNLAG at c246d5e4..., which is in this batch.
- MCP05-E2-DELRESULTAT-5 was marked partly withdrawn in the working memory after the snapshot (replaced by delresultat 6). It is forelopig here, like every file not named settled.

## In the source, but in no manifest (not ingested)

`MCP05-E2-RAPPORT-20261204.md`, `MCP05-E2-e2_repro.out`, `MCP05-E2-e2_repro.py`, `MCP05-P0-ERRATA-20261204.md`, `MCP05-PREMISS-FROZEN-20261204.md`, `MCP05-RAPPORT-1-20261204.md`, `MCP05-RAPPORT-2-20261204.md`, `MCP05-RAPPORT-3-20261204.md`, `MCP05-RAPPORT-4-20261204.md`, `MCP05-RAPPORT-5-20261204.md`
