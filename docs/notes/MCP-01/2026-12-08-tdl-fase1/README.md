# MCP-01 deliverables (2026-12-08-tdl-fase1)

**Status: working material.** 8 of 8 files are `forelopig` (provisional) and must not be cited as a settled result. A file marked `settled` names the working-memory entry that records the settlement in `INGEST.json`.

No DOI, Figshare record, validation-ledger entry or public page is created or changed by this directory. Merge and publication are the owner's decision.

Source: `hermes:/opt/hermes-tavle/kanban/workspaces/t_ae885840` · ingested `2026-12-08T21:48:26Z` · card `t_ae885840` · tool `scripts/ingest_deliverables.py` v1.0.0

Verify: `sha256sum -c SHA256SUMS` in this directory. The source manifests are kept verbatim under `manifests/`.

| File | Status | sha256 |
|---|---|---|
| `MANIFEST.json` | forelopig | `49f07235f765` |
| `PREREG.md` | forelopig | `bab1af4a41f8` |
| `RAPPORT.md` | forelopig | `b67aa12c673f` |
| `f1a_chain_complex.py` | forelopig | `3d21d2328ba9` |
| `f1b_efc_artifacts.py` | forelopig | `093cc137e0b4` |
| `f1c_persistent.py` | forelopig | `7e7f5de16470` |
| `f1d_inference.py` | forelopig | `f89bb8323bd3` |
| `lib_chain.py` | forelopig | `f517de54715c` |

## Notes recorded at ingest

- MANIFEST.json itself is pinned by the hash the worker posted on the card at 21:40Z. The RAPPORT.md hash in that card comment has a typo (one extra character); MANIFEST.json and the file agree.
- Results are in out/, out/fields/ and logs/ (separate ingests, one per directory, since the tool takes flat directories). Left out: the four out/fields/*.npz potential fields (3.6 MB binary; regenerable exactly, sha256 in MANIFEST.json), make_manifest.py (tooling, not in the worker's deliverables) and t_ae885840-repro.tar.gz (duplicate).
- Executed by the researcher profile on model deepseek-flash; no external party has run the code (no VERIFIED status). Verdicts are not settled by this ingest.
- The ADR-132 pool was not used: a new pool job needs a merge to main plus 6 h quarantine, and the worker judged the run light (report section 1.3). Measured in MANIFEST.json resource_usage: four solver runs of 6.6, 6.9, 86.6 and 95.1 s, and 2.5 / 37.9 / 2.8 / 0.1 s for f1a-f1d.
- Manifests here are not files from the source: the ingester built them in sha256sum form from the worker's MANIFEST.json (its deliverables list), which is the verbatim source of every hash.
