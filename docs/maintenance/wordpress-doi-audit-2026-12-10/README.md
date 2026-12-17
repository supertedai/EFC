# DOI audit of the WordPress surfaces against the ORCID canon — 2026-12-10

**Programme card:** `t_c809e05b` (Morten board, triage, proposed by GPT through the bridge, ADR-129 F3)
**Method:** read-only, no login, through the open REST API `/wp-json/wp/v2/{posts,pages}`.
**Canon:** the ORCID corpus, 166 works with a DOI, fetched live.
**Reproduce:** `python3 -I scripts/wp_doi_audit.py <site> <out-prefix>`. Regex and normalisation are the same as in `public_pages_doi_drift.py`.
**Raw data:** `efc-result.json`, `efc-resolve.json`, `magnusson-result.json`, `magnusson-resolve.json` in this folder.

Nothing has been changed on either site. Write paths other than the one in this repository were not measured by this audit and are discussed on the programme card, not here. Correcting the posts means writing to a public surface, and that is Morten's decision.

## Summary

| | energyflow-cosmology.com | magnusson.as |
|---|---|---|
| Published items | 72 (55 posts, 17 pages) | 94 (72 posts, 22 pages) |
| Items without any DOI | 9 | 77 |
| Distinct DOIs | 84 | 23 |
| In the ORCID canon | 56 | 16 |
| Not in the canon | 28 | 7 |
| – does not exist (doi.org handle unknown, HTTP 404) | **9** | **1** |
| – exists, but points to a different work than the one cited | **8** | 0 |
| – correct external citations | 11 | 6 |
| Own canonical DOIs cited under a title other than the ORCID title | 3 DOIs, 10 occurrences (verify) | 0 (no JSON-LD) |

On the EFC site almost all errors sit in JSON-LD blocks (`"@type": "ScholarlyArticle"`) in 40 posts from Oct–Nov 2025.
They are not shown on the page, but search engines and LLM crawlers read them.
The pattern resembles LLM-generated reference lists: the citations name well-known authors and works, while the DOI does not match. Whether the cited works exist under another DOI was not checked.
The 15 EFC posts from 2026 have no findings.

## energyflow-cosmology.com

### A. Own work under a DOI that does not exist — most serious

| DOI | Appears in | Cited as |
|---|---|---|
| `10.6084/m9.figshare.27452213` | posts 206, 196, 33 (**body text**) | "Magnusson (2025), EFC v2.1: Modular Synthesis Across Structure, Dynamics and Cognition" |

### B. Does not exist (doi.org 404)

| DOI | Post | Cited as |
|---|---|---|
| `10.3389/frai.2025.00045` | 206 (**body text**) | Frontiers in AI 2025, "Recursive Modelling and Synthetic Theory of Mind" |
| `10.1088/0004-637X/xxx` | 267 | Riess et al. 2025 — placeholder |
| `10.1088/1475-7516/xxx` | 267 | Abbott et al. 2025 — placeholder |
| `10.1038/s41550-023-02024-9` | 267 | Harikane et al. 2023 |
| `10.3847/2041-8213/acd2d2` | 267 | Finkelstein et al. 2023 (CEERS) |
| `10.1038/s41583-019-0196-0` | 373 | Friston 2019 |
| `10.1088/0264-9381/20/22/302` | 336 | Magueijo 2003, VSL |
| `10.1093/oso/9780198817986.001.0001` | 361 | Rovelli 2020, The Order of Time |

### C. Exists, but points to a different work

| DOI | Post | Cited as | Actually points to |
|---|---|---|---|
| `10.1002/pol.1978.130161013` | 368 | Prigogine & Nicolis 1977 | book review, "Polymer drugs" |
| `10.1002/9780470142578` | 368 | Prigogine & Nicolis 1977 | the book series *Advances in Chemical Physics* |
| `10.1038/nrn3833` | 373, 368 | Tononi & Koch 2015, IIT | "Telling the truth, honestly…" |
| `10.1038/s41583-019-0197-2` | 455 | Friston 2019 | "Optical control of neuronal ion channels and receptors" |
| `10.1063/1.4918557` | 455 | England 2015, self-replication | "Computational study of trimer self-assembly…" |
| `10.3390/e21030239` | 239 | Chaisson 2019 | "High-pressure phase transitions in high-entropy alloys" |
| `10.3390/e21121160` | 479, 476, 472, 469 | Chaisson, Entropy 21(12) 1160 | Haun & Tononi, "Why does space feel the way it does?" |
| `10.3389/fpsyg.2015.00200` | 373, 368 | link from "…Integrated Information Theory" | "The mirror illusion…" |

### D. Own canonical DOIs under a different title (verify)

This may be correct if the framework is a chapter of the work. The works were not read to decide it.

| DOI | ORCID title | Cited as | Posts |
|---|---|---|---|
| `…figshare.30402427` | EFC: A Thermodynamic Bridge Between GR and QFT | "Grid–Higgs Framework" | 510, 39, 43 |
| `…figshare.30421807` | EFC: Field Equations for Entropy-Driven Spacetime | "Halo Model of Entropy (HME)" | 499, 510, 631, 35, 41, 43 |
| `…figshare.30275947` | CEM-Cosmos: A Field-Theoretic Model of Consciousness… | "IMX – The Metacognitive Extension" | 368 |

### E. Correct external citations

Verlinde 2017, Jacobson 1995, Milgrom 1983, Van Raamsdonk 2010, Easson–Frampton–Smoot 2011, Bianconi 2025,
Colella–Overhauser–Werner 1975, Friston 2010 (`nrn2787`), Tononi et al. 2016 (`nrn.2016.44`),
Chaisson 2011 (`cplx.20323`), Beggs & Plenz 2003.

These should be registered as verified `:ExternalReference` nodes. Otherwise they reappear as anomalies on every run.

## magnusson.as

All seven DOIs outside the canon are in post 305, "References and Further Reading on Singularities and Ultimate Dispersion" (2024-12-29).

| DOI | Status | Cited as |
|---|---|---|
| `10.1029/JA074i012p03017` | **404** | Penrose, "Gravitational Collapse: The Role of General Relativity" |
| `10.1007/BF02345020` | OK | Hawking 1975 |
| `10.1103/PhysRevD.7.2333` | OK | Bekenstein 1973 |
| `10.12942/lrr-2001-6` | OK | Wald 2001 |
| `10.1051/0004-6361/201833910` | OK | Planck 2018 |
| `10.1103/PhysRevLett.116.061102` | OK | LIGO 2016 |
| `10.3847/2041-8213/ab0ec7` | OK | EHT M87 2019 |

The 16 canonical DOIs were not checked against titles, because the site has no JSON-LD pairs to compare with.

## Write paths — what the audit found about the control chain

- **`integrations/mcp/efc_mcp_server.py`** has `wp_create_post` with no approval gate. The function sends the content with whatever `status` the caller passes, and `full_sync` does not cover WordPress. But `main()` registers no MCP tools ("Full MCP server implementation would go here"), and no process by that name was running on Hermes when measured. So this is not a working controlled write path. It is unused code that becomes an uncontrolled path the day someone wires it up.
- **`docs/maintenance/PUBLIC_SURFACE_TRUTH_POLICY.md`** covers only the 14 pages under `docs/public/`. The WordPress surfaces, with 166 published items, are outside the policy and outside `public_pages_doi_drift.py`.

## What the audit does not cover

- Drafts and private pages.
- Write access on the sites (application passwords, connected apps). The audit reads without logging in and cannot see them.
- Claims, numbers and status against `ledger_truth.json`. Card `t_c809e05b` lists several such items, but they are not measured here.
- Version mismatches. Version suffixes (`.v1`, `.v2`) are stripped before comparison, as in `public_pages_doi_drift.py`, so a citation of the wrong version of a canonical work is not detected.
- Canonical DOIs attached to the wrong claim. Canonical DOIs are not resolved; the title comparison (D) applies only to JSON-LD pairs, and a wrong canonical DOI in plain body text is not caught by it.
- The `:ExternalReference` allowlist in the graph was not read. Group E is classified by hand from Crossref titles.
