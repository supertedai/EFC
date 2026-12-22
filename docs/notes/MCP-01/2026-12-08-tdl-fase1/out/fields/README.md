# MCP-01 deliverables (fields)

**Status: working material.** 4 of 4 files are `forelopig` (provisional) and must not be cited as a settled result. A file marked `settled` names the working-memory entry that records the settlement in `INGEST.json`.

No DOI, Figshare record, validation-ledger entry or public page is created or changed by this directory. Merge and publication are the owner's decision.

Source: `hermes:/opt/hermes-tavle/kanban/workspaces/t_ae885840/out/fields` · ingested `2026-12-08T21:48:26Z` · card `t_ae885840` · tool `scripts/ingest_deliverables.py` v1.0.0

Verify: `sha256sum -c SHA256SUMS` in this directory. The source manifests are kept verbatim under `manifests/`.

| File | Status | sha256 |
|---|---|---|
| `matrix_edge_N21.json` | forelopig | `dc28f9246621` |
| `matrix_edge_N31.json` | forelopig | `2b4cfcf564c5` |
| `matrix_face_N21.json` | forelopig | `01796c6cf5e2` |
| `matrix_face_N31.json` | forelopig | `6861bfcf521b` |

## Notes recorded at ingest

- The four .npz potential fields in the source are left out on purpose (binary, regenerable; hashes in ../../MANIFEST.json). The tool's 'left out' count is measured against the ingester-built manifest and therefore shows 0.
- Manifests here are not files from the source: the ingester built them in sha256sum form from the worker's MANIFEST.json (its deliverables list), which is the verbatim source of every hash.
