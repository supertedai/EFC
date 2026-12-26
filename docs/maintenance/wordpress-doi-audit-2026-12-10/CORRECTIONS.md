# WordPress DOI correction list — proposal, 2026-12-11

**Status: proposal.** Nothing has been written to WordPress. Each row is applied only after Morten approves it, through the WP Agent, by hand.
**Source:** the audit in [`README.md`](README.md) (EFC#737), groups A, B and C, and the magnusson.as 404.
**Machine-readable:** [`correction-list.json`](correction-list.json), same numbering.
**Method:** post content read again through the public REST API on 2026-12-11. Every proposed DOI was looked up in Crossref or DataCite the same day.

## Summary

| | Rows | Posts affected |
|---|---|---|
| DOI does not exist (A + B + magnusson.as) | 10 | 8 (7 EFC, 1 magnusson.as) |
| DOI exists but points to another work (C) | 8 | 8 EFC |
| Total, distinct posts | 18 | 15 (14 EFC, 1 magnusson.as) |

By action:

- **Replace with a verified DOI or link:** 14 rows. Nine are the same work as cited (high confidence). Five swap a nonexistent work for the closest real one (nos. 3, 4, 7, 14, 17); those need a choice.
- **Remove the DOI or link, keep the citation:** 3 rows (no. 9 Rovelli, nos. 11 and 12 Nicolis & Prigogine). These books have no DOI.
- **Remove the citation:** 1 row (no. 2). This one is editorial, see below.

**Confidence rule:** *high* means a real work exists with the same author(s), year and topic, and only the cited title or DOI is garbled (for example nos. 5, 6, 13). *Medium* means no such work exists, so a different real work is proposed as a substitute.

## Decisions only Morten can make

1. **No. 1 — your own EFC v2.1 (posts 33, 196, 206).** The dead DOI `27452213` should become `30478916`, which is in the ORCID canon. Its title on DataCite is "Energy-Flow Cosmology (EFC-v2.1): Unified Thermodynamic Framework across Structure, Dynamics, and Cognition", not "Modular Synthesis…". In posts 33 and 206 the link already points to `30478916`; only the visible text and JSON-LD are wrong.
2. **No. 2 — post 206, section 4.** A sentence says "researchers show…" and rests only on a Frontiers in AI paper that does not exist. Rewrite or remove the sentence. Do not swap in another paper without reading it.
3. **Nos. 3, 4, 7, 14, 17 — invented works.** The cited titles do not exist. For each one, choose to replace it with the real work proposed or to remove the entry.

## Correction list

| # | Site / post | Where | Current DOI | Action | Proposed | Confidence |
|---|---|---|---|---|---|---|
| 1 | EFC 33, 196, 206 | body + JSON-LD | `10.6084/m9.figshare.27452213` | replace | `10.6084/m9.figshare.30478916` (EFC-v2.1, DataCite title) | high · **Morten** |
| 2 | EFC 206 | body ×2 + JSON-LD | `10.3389/frai.2025.00045` | remove | — (editorial) | **Morten** |
| 3 | EFC 267 | JSON-LD | `10.1088/0004-637X/xxx` | replace or remove | `10.3847/2041-8213/ac5c5b` Riess et al. 2022, ApJL 934 L7 | medium · **Morten** |
| 4 | EFC 267 | JSON-LD | `10.1088/1475-7516/xxx` | replace or remove | `10.1103/PhysRevD.105.023520` DES Y3, Abbott et al. 2022 | medium · **Morten** |
| 5 | EFC 267 | JSON-LD | `10.1038/s41550-023-02024-9` | replace | `10.3847/1538-4365/acaaa9` Harikane et al. 2023, ApJS 265 5 | high |
| 6 | EFC 267 | JSON-LD | `10.3847/2041-8213/acd2d2` | replace | `10.3847/2041-8213/acade4` Finkelstein et al. 2023, CEERS Key Paper I | high |
| 7 | EFC 373 | JSON-LD | `10.1038/s41583-019-0196-0` | replace or remove | `10.1038/nrn2787` Friston 2010 | medium · **Morten** |
| 8 | EFC 336 | JSON-LD | `10.1088/0264-9381/20/22/302` | replace | `10.1088/0034-4885/66/11/R04` Magueijo 2003, Rep. Prog. Phys. | high |
| 9 | EFC 361 | JSON-LD | `10.1093/oso/9780198817986.001.0001` | remove DOI | Book: Rovelli (2018), *The Order of Time*, Riverhead | high |
| 10 | magnusson.as 305 | body (href + text) | `10.1029/JA074i012p03017` | replace | `10.1023/A:1016578408204` Penrose, GRG 34 (2002) reprint of 1969 | high |
| 11 | EFC 368 | JSON-LD | `10.1002/pol.1978.130161013` | remove DOI | Book: Nicolis & Prigogine (1977), Wiley | high |
| 12 | EFC 368 | body href | `10.1002/9780470142578` | remove link | keep the text, drop the href | high |
| 13 | EFC 373, 368 | JSON-LD | `10.1038/nrn3833` | replace | `10.1098/rstb.2014.0167` Tononi & Koch 2015, "Consciousness: here, there and everywhere?" | high |
| 14 | EFC 455 | JSON-LD | `10.1038/s41583-019-0197-2` | replace or remove | `10.1038/nrn2787` Friston 2010 | medium · **Morten** |
| 15 | EFC 455 | JSON-LD | `10.1063/1.4918557` | replace | `10.1063/1.4818538` England 2013 (not 2015), J. Chem. Phys. 139 | high |
| 16 | EFC 239 | JSON-LD | `10.3390/e21030239` | replace | `10.1002/cplx.20323` Chaisson 2011, Complexity 16(3) | high |
| 17 | EFC 469, 472, 476, 479 | JSON-LD | `10.3390/e21121160` | replace or remove | `10.1002/cplx.20323` Chaisson 2011 | medium · **Morten** |
| 18 | EFC 373, 368 | body href | `10.3389/fpsyg.2015.00200` | replace link | `https://doi.org/10.1098/rstb.2014.0167` | high |

Full proposed citation strings, the evidence for each row, and the exact location are in `correction-list.json`.

## How to apply, once approved

1. Morten marks each row as approved, changed or rejected (in the PR or on card `t_c809e05b`).
2. The approved rows are applied by hand through the WP Agent, one post at a time. The DOI-vakt never writes.
3. After that, the next DOI-vakt run should show the findings as closed. Any row still open is a miss.

## Not covered

- Group D in the audit (own canonical DOIs cited under another title). Those need the works read, and stay as they are.
- Group E (correct external citations) needs no change. It should be registered as an allowlist so it stops showing as anomalies.
- Whether other claims in these posts are correct. This list covers DOIs only.
