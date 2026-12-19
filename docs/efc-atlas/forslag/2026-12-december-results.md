# Atlas proposals for the December 2026 results (O15)

**Status: proposals for Morten to read. Nothing here is a decision.** The
content of each proposal is Morten's to accept, amend or reject (Hetzner
#2170 §12.4 and §12.5 point 5). This document chooses no scientific reading of
any result. Where it names an atlas node, it names the node a result *would*
touch. It does not say what the node should then say.

What this change does **not** do:

* It does not edit `schema/regime_nodes.jsonld` or any other atlas surface.
* It does not touch a frozen result, a preregistration or a canonical file.
  Every source below is cited by path, commit and sha256. None of them is
  changed.
* It does not use the atlas intake queue (`scripts/atlas_lesing.py --innta`,
  `data/inntak/`). Where that queue should live is still open (ADR-134
  open item 2, O6 in the Hetzner plan). Until it is decided, a proposal can
  only reach the atlas as a PR that Morten reads.
* It writes nothing to the `efc` or `ego` memory banks.

Card: `t_ddac02ea` (board `default`). Plan:
`docs/tdl-atlas-samlet-utviklingsplan-20261211.md` in supertedai/Hetzner (O15).

## How to read a proposal

Each proposal has the same fields:

| Field | What it holds |
|---|---|
| Sources | path, the commit that last changed it, and its sha256, all read at EFC `7cf802d5e7b391383164283def24323873cf81f2` |
| Preregistration | whether there was one, its hash, and what the result says about how it was fixed |
| Assumptions | what the result itself states it assumed |
| Code versions | scripts, commits, library versions and pool jobs, as recorded |
| Status as stated | the result's own verdict words, with file and line |
| Category | positive, negative, undecided, or *measurement, no verdict*. This is a sorting aid only. Where the result uses one of those words, it is copied. Otherwise the rule is mechanical: a verdict of PASS, ACCEPT or "holds" is positive; FALSIFISERT, REJECT, "not reproduced", "not supported", "contradicted" or "negative" is negative; uavklart, UNRESOLVED, BLOCKED, REVISE or undecided is undecided; a result that reports a count, a build or a reproduction without a verdict word of its own is *measurement, no verdict*, with its own words quoted |
| Limits stated | what the result says it does not show |
| Origin flags | GPT involvement, and anything else Morten needs before he reads the content |
| Atlas node | the node or nodes it would touch, as `atlas:<node-id>@<efc-sha>`, or "no node" |

Verdict tokens are quoted verbatim in code font. Longer quotes from Norwegian
sources are translated and marked *(tr.)*. The file and line point to the
original.

### The atlas this was read against

`schema/regime_nodes.jsonld` at `7cf802d5`: 125 nodes, sha256
`2a063e5aa5daa5fccca5d7fc5bd7659f10ed08a8d620a6fbe782eeea1c038fdf`. Every
`atlas:` reference below uses that commit. Every node id was checked to exist
in that file.

**One finding about the atlas itself, before the proposals.** Searched by DOI
in `schema/regime_nodes.jsonld` at that commit, **no node carries**:

* DOI `10.6084/m9.figshare.31348411`, *Discrete Entropic Gravity on a Cubic
  Graph: Emergent Newtonian and MOND Regimes with Λ-Locked Screening*. That is
  the published object of MCP-02, of the MCP-05 robustness study and of S8,
  and TDL phases 1 and 1.1 run on the same Graph-AQUAL operator.
* DOI `31941465`, *EFC Gradient-Coupled Grid Action*, the source of MCP-05 E4.
* DOI `31224538`, *EFC Phase 3: SPARC Validation*, the source of the SPARC jobs.

So for most results below, the atlas has no node whose subject is the object
the result is about. Hetzner #2170 §12.2 row 1 (confirmed as direction in
§12.5) makes "no atlas node exists" a valid outcome: the result then becomes a
placement proposal, not an error. The nearest existing nodes are named in each
proposal. Whether a node for the Graph-AQUAL operator should exist, and what it
would hold, is Morten's question, not this document's.

MCP-02's own report marks the operator as a *postulated effective model* whose
bridge to EFC's mechanism is `UNMAPPED`
(`pipelines/efc/native_v2_graph/reconciliation/REPORT.md:614`). Any placement
inherits that.

## Summary

| # | Result | Date | Category, as stated | Would touch |
|---|---|---|---|---|
| P1 | TDL phase 1 (MCP-01/02) | 2026-12-08 | mixed: 2 accepted, 4 expectations rejected, 1 blocked. GPT sources, held | no node; nearest `efc.grid_higgs` |
| P2 | TDL phase 1.1 (MCP-01/02) | 2026-12-08 to 12-11 | mixed: 4 predictions falsified (one partly), 7 passed, residual undecided | no node; nearest `efc.grid_higgs`, `efc.grid_mikrofysikk` |
| P3 | MCP-01/02 T1–T4 independent check | 2026-12-08 | mostly positive (`ACCEPT`), three `REVISE`, one part `REJECT` | no node identified |
| P4 | MCP-02 reconciliation, DOI 31348411 vs KT6 | 2026-12-03/04 | undecided (`NUMERICALLY VERIFIED / UNRESOLVED`), with one negative part | no node; nearest `efc.grid_higgs`, `obs.rar` |
| P5 | MCP-05 robustness of C and the exponent 0.18 | 2026-12-04/05 | negative (not reproduced) | no node; nearest `efc.grid_higgs`, `obs.rar` |
| P6 | MCP-05 S8: the exponent p for both operators | 2026-12-11 | positive for H1–H3 (`holds`), undecided for H4 | no node; nearest `efc.grid_higgs` |
| P7 | MCP-05 V5: discrete Gauss law in Lean 4 | 2026-12-11 | measurement, no verdict (local build; "not an ADR-141 verdict") | no node |
| P8 | MCP-05 pilot B1b: dust action and active FLRW | 2026-12-06 | negative, as the result says | `efc.efc_background_engine`, `efc.lensing_engine` |
| P9 | MCP-05 deliverables 2026-12-04 | 2026-12-04 | E4.2 negative (analytic); part B code findings; P0b and P0c frozen as research steps; rest provisional | no node for DOI 31941465; part B: `efc.efc_background_engine` |
| P10 | ADR-142 D6 calibration round 1 | 2026-12-11 | positive, as stated ("the prediction holds"), a reproduction | no node; same object as P2 |
| P11 | ADR-139 D6 `tdl_trening` | 2026-12-11 | undecided ("no measurable difference") | no node (self-model, O11) |
| P12 | ADR-083 GNN phase 1 re-measurement | 2026-12-10 | measurement, no verdict word (0 of 113 782; "not a training basis") | no node (self-model, O11) |
| P13 | TDL phase 1.2 | in progress | **undecided, in progress** when written; the report is now merged, and its instrument finding is P14 | none proposed |
| P14 | TDL phase 1.2 instrument finding and the I3 premise check | 2026-12-13 to 12-19 | measurement of the instrument/operator, no verdict on H_mek or EFC (verdict words `FALSIFISERT`, `FEILET`, premise does not hold) | no node; nearest `efc.grid_mikro_engine`, `efc.grid_higgs` |

Not proposed, and why:

* **SPARC jobs** (`sparc_rar`, `sparc_nfw`, `sparc_killtest`, merged 2026-12-11
  in #743 and #745). Only code, tests, job definitions and a pinned regime file
  are in the repo. No result row or verdict is committed. The
  `sparc_killtest` manifest entry states a known answer to reproduce, not a
  new result. There is nothing to propose until a result exists.
* **Maintenance, not results:** the WordPress DOI drift audit (`fba77750`) and
  the EFC-R-SPARC case-collision fix (`554d0e0a`). They change no research
  result.
* **ADR-EFC-EVIDENCE-STATUS-FRAMEWORK-2026-12-02.** It is a classification
  framework, not a result. Its own status is "Proposed, pre-implementation"
  and its closeout says "Not closed" until Morten accepts, amends or rejects it
  (`00-charter.md:3`, `08-closeout.md:3`). Its vocabulary (`PROPOSED`,
  `NUMERICALLY VERIFIED`, `STRUCTURALLY DERIVED`, `PHYSICALLY VALIDATED`, and
  `RESOLVED`/`UNRESOLVED`, `03-decision.md:3-21`) is copied below where a result
  uses it. It is not imposed on results that do not.

---

## P1. TDL phase 1 (MCP-01/02), 2026-12-08

**Sources**

| File | Last commit | sha256 |
|---|---|---|
| `docs/notes/MCP-01/2026-12-08-tdl-fase1/RAPPORT.md` | `0d272d09` | `b67aa12c673f44da1c1b5bb83411a979886c9615355f61941626eed8a8c3e83c` |
| `docs/notes/MCP-01/2026-12-08-tdl-fase1/PREREG.md` | `0d272d09` | `bab1af4a41f823634d45953355ce0dbc0292a546d1597a2867ee2585122eb525` |

Outputs and logs: `718d630c`, `665b9d50`, `b0a111fe`. Card `t_ae885840`.

**Preregistration.** `PREREG.md`, stated as written before any test in the
round (`RAPPORT.md:5`). It was committed in the same commit as the results, so
the order is the report's word, not something git shows.

**Assumptions.** Cubic lattice N = 21/31/41, `h = 20/(N−1)`, Dirichlet shell
`Φ = 0` for `r > r_max − 1.5h` (`RAPPORT.md:171-175`).

**Code versions.** Python 3.12.13, numpy 2.5.3, scipy 1.18.1; gudhi and ripser
not used; no pool (`RAPPORT.md:12`, `:37-39`).

**Status as stated.** F1a: 11 `ACCEPT`, 1 `REJECT`, 1 measurement
(`RAPPORT.md:20`). F1a and F1c `ACCEPT`; four preregistered *expectations*
`REJECT` (A8, B5, B7, C3); F1d `BLOCKED` (`RAPPORT.md:25-27`). C3 `REJECT`,
0.396 > 0.25 (`:261`). B5 and B7 `REJECT` (`:334-336`). All eight files in the
directory are marked `forelopig` (provisional) in its README.

**Category.** Mixed. Negative for A8, B5, B7 and C3; positive for F1a and F1c;
undecided for F1d.

**Limits stated.** The report does not claim that EFC has or lacks
circulation, that cells are needed, that Betti numbers are stable, or that the
coexact share is physical (`RAPPORT.md:351-362`). `VERIFIED` is not used
(`:372`).

**Origin flags.** The preregistration pins two GPT documents from the efc bank
among its sources: "EFC-bank (GPT, moment/celle)" `f47a552a-…` and "EFC-bank
(GPT, syntese)" `db1ca85b-…` (`PREREG.md:241-242`). `f47a552a` is the same
document that P3 cites as its GPT mandate. The report's overall verdict is
addressed to a GPT review (`RAPPORT.md:25`). Like P3 and P8, this entry is
**held** until Morten decides under O7 whether such a result may become a
proposal.

**Atlas node.** No node carries the Graph-AQUAL operator (see "The atlas this
was read against"). Nearest: `atlas:efc.grid_higgs@7cf802d5`. The
instrument-side expectations (Betti, cells) concern the TDL engine, which has
no node of its own; that would be a self-model node (O11 in the Hetzner plan).

---

## P2. TDL phase 1.1 (MCP-01/02), 2026-12-08 to 2026-12-11

**Sources**

| File | Last commit | sha256 |
|---|---|---|
| `reports/mcp01-tdl/RAPPORT_fase11.md` | `55ec9341` | `6e3ab064fd2468c417328ccca7fca04bd35b4e1beca5b57fd6360d6d9612454f` |
| `reports/mcp01-tdl/fase11/PREREG_fase11.md` | `c4f33792` | `5432d82d603bc42b38a17f44e7718b052fa83a7b8c3fae9bd1859e26b4f2265f` |
| `reports/mcp01-tdl/MANIFEST.json` | `22db6c5f` | `06519046cb0b03a698ba282a836d11519cdaba63809cb694c431364201ca84ad` |
| `reports/mcp01-tdl/SHA256SUMS` | `22db6c5f` | `42ca55484beb9e183a6459b6531f86e41c86d49ca227237fed3bea6b184f88d4` |

First commit `c4f33792`; changes in between: `ee2be1aa`, `4daf3241`,
`2e19267c`, `9d8259bd`, `08bea032`. Card `t_3f251f83`.

**Preregistration.** sha256 `5432d82d…2265f`. The report says the timestamp is
self-reported and that the hash order is documented, not attested
(`RAPPORT_fase11.md:8`; `MANIFEST.json:8` says the same).

**Assumptions.** The report calls its object the candidate representation
"Graph-AQUAL on a cubic lattice with a solved potential" *(tr.)*
(`RAPPORT_fase11.md:24`). Constitutive law `μ(x) = x/√(1+x²)`
(`kernel/aqual.py:15-25`); flux `j_e = w_e·(Φ_j−Φ_i)/h` (`:275`). P2a: 20
realisations at N = 21, convergence at `final_change < 1e-4`. H1.3: 32 GRF
fields, σ = 2.0, 64², seeds 1001–1032. P3a: box side 20, a₀ = 2,
N = 15/21/31.

**Code versions.** Original run: CPython 3.12.13, numpy 2.5.3, scipy 1.18.1,
no gudhi, no pool; EFC head at start `e45c777c` (`RAPPORT_fase11.md:9-10`).
Pool records in `reports/mcp01-tdl/fase11/out/pool/`, each with EFC commit and
code blob SHA-1s:

| Pool job | Job name | Node | EFC commit | Code |
|---|---|---|---|---|
| `1bd56625cef4` | `tdl11_gudhi` | mini14 | `8372b03a` | `pool_persistens` `5d3122eb`, gudhi 3.13.0 |
| `70374b9be322` | `tdl11_gudhi` | mini14 | `fdfa126f` | `pool_persistens` `21791705`, `lib_tdl` `8976d3cf`, gudhi 3.13.0 |
| `ff0ee38c6190` | `tdl11_fluks` (N = 41) | mini14 | `b256f9d4` | `pool_fluks` `857beb90` |
| `a04c62b80632` | `tdl11_fluks51` (N = 51) | cpu11 | `8372b03a` | `pool_fluks` `70046cec`, aborted at 6300.2 s |

No pool record carries a container image.

**Status as stated, one row per prediction.**

| Prediction | Verdict as stated | Where |
|---|---|---|
| H1.1 Betti identity | `PASS` (9 683 levels, 0 mismatches) | `RAPPORT_fase11.md:69`, `:84` |
| H1.2 | `FALSIFISERT` (white 0.4748 > smooth 0.3961) | `:38` |
| H1.3 calibration | `PASS`, "calibration, not a blind test" *(tr.)* | `:113`, `:129` |
| H1.4 gudhi | `PASS` in the pool (`70374b9be322`, self-test `pass`) | `:135`, `:240-241` |
| P2a | `PASS` | `:281` |
| P2b | a measurement, "does not count as a prediction" *(tr.)* | `:324` |
| P2c | `FALSIFISERT` (`eight`: 0.385–0.390, threshold 0.5) | `:39`, `:326` |
| P3a-edge | `PASS` (p = 1.51, r² = 0.82) | `:358` |
| P3a-face | `FALSIFISERT` (p = −0.20) | `:40`, `:359` |
| P3b | `PASS`, weak | `:361` |
| P3c | `DELVIS FALSIFISERT` (partly falsified) | `:41`, `:365` |
| P3d | `PASS` | `:331` |
| Coexact residual, the question the card asked | `uavklart` (undecided); an earlier continuum claim is withdrawn | `:367`, `:374` |
| N = 41 and N = 51 rows | added, no new preregistered verdict; the P3a FAIL verdicts in `ff0ee38c6190` are invalid; the N = 51 record is not evaluable | `:412-463` |
| Post-hoc sphere test | hypothesis rejected; not preregistered | `:515`, `:525` |
| Point 4, time series | `BLOKKERT` (blocked) | `:562` |
| Point 5 | D1, D2 (instrument check), D3 `PASS`; D4 not triggered; called underpowered | `:623-660` |

Overall: no `VERIFIED`; the phase 1 and 1.1 numbers are provisional
(`RAPPORT_fase11.md:20-21`). `MANIFEST.json:113` gives the overall status as
provisional, with no independent run and no peer review. Nothing in phase 1.1
is labelled frozen.

**Category.** Mixed. Negative: H1.2, P2c, P3a-face; P3c partly. Positive:
H1.1, H1.3, H1.4, P2a, P3a-edge, P3b, P3d. Undecided: the coexact residual.

**Limits stated.** Nothing about EFC as a theory; nothing about the continuum
limit; the flux is derived and static, not measured; no `VERIFIED`
(`RAPPORT_fase11.md:740-749`). The gudhi check is not blind and "says nothing
about EFC" *(tr.)* (`:254-255`).

**Two inconsistencies in the sources, reported, not fixed:**

1. `MANIFEST.json:35` still records `H1.4_gudhi` as not run, while
   `MANIFEST.json:112` and the report say `PASS`.
2. `shasum -a 256 -c SHA256SUMS` in `reports/mcp01-tdl/` fails on one line:
   `../../regnepool/manifest.json`. That file was changed after the sums were
   written (last commit `e2167130`, 2026-12-11). Every other line passes.

Both belong to whoever next edits the report. This PR does not touch them.

**Origin flags.** Neither `PREREG_fase11.md` nor `RAPPORT_fase11.md` names a GPT
source or a GPT review. Phase 1.1 builds on phase 1, whose preregistration
does (P1). Whether P2 inherits P1's flag is part of the same O7 decision; this
document does not settle it.

**Atlas node.** No node carries the operator. Nearest:
`atlas:efc.grid_higgs@7cf802d5` (gravity in the Grid-Higgs frame) and
`atlas:efc.grid_mikrofysikk@7cf802d5` (grid microphysics to the RAR). H1.x
concern the instrument (the TDL engine), which has no node; that would be a
self-model node (O11).

What a proposal *could* carry, for Morten to choose or refuse: the falsified
predictions as entries for `ville_falsifisere` or `open_questions` on whatever
node holds the operator, and the undecided residual as an open question. This
document does not choose.

---

## P3. MCP-01/02 T1–T4 independent check, 2026-12-08

**Sources**

| File | Last commit | sha256 |
|---|---|---|
| `docs/notes/MCP-01/2026-12-08/MCP01-T1-T4-UAVHENGIG-KONTROLL-2026-12-08.md` | `3172334c` | `4c673a0a7e66c5c2efc358306daee7bcdaa100dad41f1e6cec055110d6a1ca96` |

The scripts and outputs (`t1_paritet.py`, `t2_t3_t4.py` and others) are pinned
in the directory's `SHA256SUMS`. Card `t_f1cfb3ee` (board `morten`).

**Preregistration.** None. Sources are pinned by hash instead
(`…KONTROLL-2026-12-08.md:16-22`).

**Assumptions.** Independent reproduction, proof check and exact rational
arithmetic of the P4d.2 line. No new law, primitive, metric or rate coupling,
and no change to the frozen update law `W` (`:4-7`). The continuous-time Markov
chain in T2 is "reference, not EFC" *(tr.)* (`:246`).

**Code versions.** Python 3.11.15, standard library only; numpy present but not
used; deterministic, no RNG (`:373-375`). Executed by the researcher profile on
model deepseek-flash (directory README).

**Status as stated** (`:30-59`, `:433-439`). T1-1…6, 8, 9, 12 `ACCEPT`. T1-7
`REVISE` (no identifiable referent). T1-10 `REVISE` (presentation). T1-11
`REVISE` on the sketch, conclusion `ACCEPT` with the report's own proof. T2-1…4
`ACCEPT`. T3-1…5 `ACCEPT`; T3-6 `DERIVED`. T3-7: not derivable `ACCEPT`, zero
dynamic information measured, "required as carrier" `REJECT` (`:331-332`).
T4-1…4 `ACCEPT`. Overall: T1 holds exactly; two text issues must be fixed
before the note can be cited; neither changes the P4d.2 verdict. All 13 files
are `forelopig`.

**Category.** Mostly positive; three `REVISE` (undecided); one negative part
(T3-7, "required as carrier").

**Limits stated.** Novelty is not assessed (`:79`). `VERIFIED` is not used
(`:10`, `:412`). Macro closure is not shown (`:364`).

**Origin flags.** The tests and the mandate came from GPT, as data
(`:16-22`: "GPT tests + mandate (DATA)", efc-bank raw document
`f47a552a-…`). Hetzner #2170 §6.3 holds GPT-originated results out of the
atlas feedback queue and leaves whether such a result may become a proposal to
O7, which is not decided. This entry is listed so that nothing is hidden. It
is **held** until Morten says whether it may count as a proposal.

**Atlas node.** No node identified for the EFC-native P4d.2 line. Placement is
Morten's.

---

## P4. MCP-02 reconciliation: DOI 31348411 vs KT6, 2026-12-03/04

**Sources**

| File | Last commit | sha256 |
|---|---|---|
| `pipelines/efc/native_v2_graph/reconciliation/REPORT.md` | `0d5807ff` | `0df8d17cc47f39631967e471049b155c495903c9b283a9916a5310416b566359` |
| `pipelines/efc/native_v2_graph/reconciliation/00-PROTOCOL-FROZEN.md` | `9af091e4` | `4ff4a109a3a363334e3bbf659d61b5bc8b266f26ec920ae155815c561abd2bbb` |
| `pipelines/efc/native_v2_graph/reconciliation/analysis_final.json` | `1ba58741` | `c6d0c912290bf09298b134e3bf4f33cadde98a9933f0608683b2443d9565367e` |

Key commits: `0f4acabf` (prediction for N = 41 frozen), `560e899c`
(prospective result), `e453413e` (Gate A split), `4e73efc2` and `0d5807ff`
(independent review fixes).

**Preregistration.** The protocol is frozen (`00-PROTOCOL-FROZEN.md`, pinned at
`REPORT.md:9` and `:723`). The K(h) prediction for N = 41 was frozen at
20:01:06Z, "before any N=41 legacy cell existed" (`REPORT.md:473-488`).

**Assumptions.** Published artifact DOI 31348411 v1, PDF sha256 `558a6604…a64`;
KT2 producer `63ce0de8`; KT6 producer PR #657 merge `25d29435`
(`REPORT.md:7-16`). Three resolutions only, no continuum extrapolation.

**Code versions.** `/opt/venvs/t_123ed6d9`, Python 3.12.13, numpy 2.5.3, scipy
1.18.1 (`REPORT.md:698`); 15 tests passed (`:702`). Run window 2026-12-03T19:52:16Z to
20:12:54Z.

**Status as stated.**

* Gate A (KT2) reproduces to about 1e-15, Gate B (KT6) to ≤ 4e-7; "the two
  formulations are **not the same model**" (`REPORT.md:23-27`).
* Operator gap: mean 17.73 % over six pairs, "numerically supported … not a
  structural invariant" (`:31-33`).
* The frozen N = 21 factor decomposition is "a **failed blind
  generalisation** at N=31/41" (`:33-35`).
* Prospective N = 41: K_pred 1.033469, K_measured 1.040190, +0.650 %, status
  `NUMERICALLY VERIFIED / UNRESOLVED`, "one prospective point, not a general
  derivation, not physical validation" (`:473-488`).
* Gate A against the published table fails for the sphere at N = 21 and 31,
  called a "pre-existing code-vs-paper-table discrepancy, not a reproduction
  failure" (`:385`).
* Continuum limit `UNRESOLVED`; empirical validation `NOT ASSESSED`
  (`:634-641`).
* Owner decision pending: "This report does not merge and does not close
  MCP-02; the owner decides" (`:724`; also `:641`). No MCP-02 decision was
  found elsewhere in the repo.

**Category.** Undecided overall (`UNRESOLVED`, as stated). Negative for the
blind generalisation of the N = 21 decomposition.

**Limits stated** (`REPORT.md` §10, about `:655-675`). The process ends with
SIGABRT after a clean completion; the geometry axis carries no information;
legacy rows are confounded; the sector probe does not discriminate; no
Λ-lock; `.npz` field snapshots are not committed.

**Origin flags.** None found.

**Atlas node.** No node carries DOI 31348411. Nearest:
`atlas:efc.grid_higgs@7cf802d5` and `atlas:obs.rar@7cf802d5` (the paper's MOND
regime is about the RAR). The report's own row at `:614` (operator is a
postulated effective model; bridge to EFC `UNMAPPED`) bears directly on where
it may be placed.

---

## P5. MCP-05: robustness of C and the mass-scaling exponent, 2026-12-04/05

**Sources**

| File | Last commit | sha256 |
|---|---|---|
| `reports/mcp05-discrete-gravity-robustness/REPORT.md` | `7408202b` | `3cb3c1e6395f1e1402eb0f0e4a0076385151925005e02f83c862c11c107b15d9` |

First commit `a3bb481c` (2026-12-04); `7408202b` (2026-12-05) corrected the
analytic baseline and narrowed five claims. Pinned EFC revision
`bbe78fc0a9b66538b0df1bc006ec0e21371c0ab6` (`REPORT.md:12`). Target: DOI
31348411.

**Preregistration.** None named. The report states that `a₀`, `C`, `h`, the
shell width and the observables are fixed before each scan
(`REPORT.md:522`).

**Assumptions.** The operator is re-implemented from the paper's eq. (4)–(6),
because the package ships no solver (`REPORT.md:36`). Two conventions:
`published` (edge-μ, no h²) and `normalized` (face-μ, ρh²) (`:53-56`).
Spherical Dirichlet boundary; CG with Picard/Anderson (depth 8);
`μ = x/√(1+x²)`.

**Code versions.** numpy 2.5.5, scipy 1.18.1 in `/home/morten/.venvs/efc-mcp05`
(`README.md:48-49`, `REPORT.md:505`).

**Status as stated.**

* Exponent: "**No — it is not reproduced by any configuration tested.**
  `p = 0.5015 ± 0.0013` at `h = 0.125`" (`REPORT.md:27`); "`0.18 ± 0.03` is
  **not** a property of the operator as specified" (`:350-351`).
* `a₀`: "Is `a₀` an independent physical parameter? **No.**" (`:29`), narrowed
  in review round 2: it "becomes measurable once the mass scale is fixed
  externally" (`:397-400`, `:560`).
* Sealed predictions: P1 "Not supported", P2 "Contradicted", P3 "Definitional,
  not predictive" (`:475-477`).
* After the independent review (`gpt-6-luna`, `BLOCK` 0.97, `:541`): "The three
  headline conclusions are unchanged" (`:564-570`).

**Category.** Negative, as stated, for the exponent ("not reproduced"), sealed P1 ("not supported") and sealed P2 ("contradicted"). Sealed P3: undecided by the rule ("definitional, not predictive").

**Limits stated** (`REPORT.md:454-467`). Nothing about the physical mechanism
of MOND, EFC's `μ(a)` or cosmology; not a replay of the paper's code; the
r_t/r_M coefficient refined only to h = 0.125; an unreconciled 0.6 % gap;
KT1, KT4, KT5 and P4 not re-measured.

**Origin flags.** The independent review panel was GPT (`:541`). The result
itself was produced on Morten's side.

**Atlas node.** No node carries DOI 31348411. Nearest:
`atlas:efc.grid_higgs@7cf802d5` and `atlas:obs.rar@7cf802d5`.

---

## P6. MCP-05 S8: the exponent p for both operators, 2026-12-11

**Sources**

| File | Last commit | sha256 |
|---|---|---|
| `reports/mcp05-discrete-gravity-robustness/PREREG_s8_p_begge.md` | `9d2b3fa0` | `b001609ac7c19f173b9bfa8027fb5cdfa6d26e84db2fd456252ea1c759465841` |
| `reports/mcp05-discrete-gravity-robustness/RESULTS_s8_p_begge.md` | `1123691b` | `f0d6e21571d0edc71ec40be11f3d07fc4ca1de601d06c77dd6c96f32fb88923f` |

Commits in order: `87ce2558` (prereg, before the run), `70499c8c` (A1, before
results were read), `02d5aea0` (A2), `9d2b3fa0` (A3, script error fixed, failed
run kept), `5593eff8` (results), `1123691b` (results after review round 1,
interpretation removed). Ledger trace `adr142-d6-k3`.

**Preregistration.** Committed before the script was run
(`PREREG_s8_p_begge.md:6-9`). A1 and A2 were written while S8 ran and before
output was read (`:86`, `:120`). A3 came after the first S8c run (`:159`).
The base text and A1+A2 were hashed to the action ledger before any output was
read; A3 was not (`RESULTS_s8_p_begge.md:3-7`).

**Assumptions** (`PREREG_s8_p_begge.md:24-38`). L = 6, Dirichlet at R_bc = 3,
a₀ = G = 1, point source; h = 0.25/0.125/0.0625; six masses; the arms differ
only in edge versus face weight; Anderson depth 8, tol 1e-9; tolerance 0.01,
"not derived from the data". A1 (`:113-118`): "**not** an exact reproduction
of the paper".

**Code versions.** Local Mac (arm64), Python 3.11.9, numpy 1.26.4, scipy
1.16.3; "This is not a pool job" (`RESULTS_s8_p_begge.md:9-10`). The pool job
`mcp05_robusthet` (`pool_trinn.py`, options added in `ba7a1c55`) exists in
`regnepool/manifest.json`; nothing records that S8 ran on the pool.

**Status as stated** (`RESULTS_s8_p_begge.md:51-54`, at h* = 0.0625).

| Hypothesis | Measured | Verdict |
|---|---|---|
| H1 | 0.0002 | `holds` |
| H2 | 0.0063 | `holds` |
| H3 | 0.0065 | `holds` |
| H4 | 0 of 6 valid rows | `undecided` (invalid per §4) |

p_norm = 0.5002, p_pub = 0.4937 (`:36`, `:39`). The known-answer gate K
passed (`:73`). The first-run `normalized_linear` numbers are invalid and must
not be quoted (`PREREG_s8_p_begge.md:172-173`).

**Category.** Positive for H1–H3, undecided for H4, as stated.

**Limits stated.** "**Interpretation is Morten's.** … It contains no reading of
what they mean" (`RESULTS_s8_p_begge.md:14-16`); not an exact reproduction of
the paper (`:18-21`).

**Origin flags.** None found.

**Atlas node.** No node carries DOI 31348411. Nearest:
`atlas:efc.grid_higgs@7cf802d5`.

---

## P7. MCP-05 V5: discrete Gauss law in Lean 4/Mathlib, 2026-12-11

**Sources**

| File | Last commit | sha256 |
|---|---|---|
| `reports/mcp05-discrete-gravity-robustness/lean/GaussLaw.lean` | `9b99ad48` | `a1a8faa7e3e5370c8e5282d56e98427978ad538b7c838b0beb5462c06e83769b` |
| `reports/mcp05-discrete-gravity-robustness/lean/build.log` | `9b99ad48` | `9048a36233f2dfb6c78bfc197d80bee01020f915268652dd72eb25c85cef63ac` |
| `reports/mcp05-discrete-gravity-robustness/lean/README.md` | `9b99ad48` | `926073eeed9f854f7c3667b21729c6af328b02240d3549152e60166c274fa85b` |

First commit `32b6944c`.

**Preregistration.** Not applicable (a proof).

**Assumptions** (file header). Finite vertex set; symmetric weights (derived
for both rules); symmetric adjacency (assumed); the equation holds exactly on
S; w = 0 for non-neighbours.

**Code versions.** Lean `v4.36.0` (commit `611c117b…`), Mathlib rev
`fc4f59e577feb1a4956671bc04ac18aaaf8cd842`; built 2026-12-11T12:39:50Z on
arm64-apple-darwin.

**Status as stated.** "Build completed successfully (18252 jobs)"
(`build.log:12`); all six theorems depend only on `propext`,
`Classical.choice` and `Quot.sound` (`build.log:4-9`). Checked locally. The
README says this is **not** an ADR-141 verdict, because the pool's `lean` kind,
the image and the independent kernel re-check are not built, "so the word
'verifisert' does not apply" (`README.md:29-34`).

**Category.** Measurement, no verdict: the build succeeded, and the README says in its own words that this is not a verdict.

**Limits stated** (`README.md:19-25`). Lean says nothing about whether a run
satisfied the hypotheses, about gravity, or about `C ≈ 2.32` and
`r_trans ∝ M^0.18`; V5 cannot distinguish the two discretisations or the
interpolation function.

**Origin flags.** None found.

**Atlas node.** No node. The theorem is about the discrete operator of DOI
31348411, which has no node.

---

## P8. MCP-05 pilot B1b: dust action and active FLRW, 2026-12-06

**Sources**

| File | Last commit | sha256 |
|---|---|---|
| `docs/notes/MCP-05/2026-12-06/B1B-STOV-FLRW-20261206.md` | `f36f2fd9` | `9f1445ce1052466c0600d35446168eb8b4834f5c74630000337397f275a72284` |

Scripts, log and JSON are pinned in the directory's `SHA256SUMS`. Pinned source:
`efc_weak_lensing_paper.tex:73-100` at `bbe78fc0`, with corrected equations
(5′)/(6′) per `MCP05-BIANCHI-rev3-20261206.md` (`B1B-…md:4-5`).

**Preregistration.** None stated.

**Assumptions.** Dust is a conditional test fixture, not EFC ontology
(`B1B-…md:7`). Units 8πG/3 = 1, ρ_c = 1, Γ(ρ) = Γ₀x^{3/2}/(1+x); κ_S = 1,
κ_J = −1, γ = 0.5, m_S = 1, S₀ = 0.5, V₀ = 0.5, Γ₀ = 0.2, ρ_m(a=1) = 0.3
(`:204-206`). The Hamilton constraint is imposed only at t₀ (`:200`).

**Code versions.** sympy 1.14.0, numpy 2.5.5, scipy 1.18.1, Python 3.12
(`B1B-…md:11`). Test log: 20 PASS, 0 FAIL.

**Status as stated.** Directory README: "Result: negative, with a concrete
contradiction; nothing here is settled." Five verdicts at `B1B-…md:17-23`; the
fourth says a Q-exchange proposed earlier must be withdrawn; the fifth, marked
measured, says the active FLRW branch does not close for `Σ ≠ 0`. The answer is
negative with a named reason (`:25`). All six files `forelopig`.

**Category.** Negative, as stated.

**Limits stated.** Perturbations open; the λ-sector T_μν blocked on the owner;
not proven that no other p exists (`:239-250`). Not a decision about A3, and
not a claim that B1b is dead (`:256-260`).

**Origin flags.** The pilot was proposed by GPT through the ADR-129 bridge and
approved by Morten in triage (directory README). It ran on Morten's side.
Whether a GPT-proposed, Morten-approved pilot may become an atlas proposal is
for O7; listed here, held like P3.

**Atlas node.** `atlas:efc.efc_background_engine@7cf802d5` (the background
expansion, which the active FLRW branch concerns) and
`atlas:efc.lensing_engine@7cf802d5` (the source is the weak-lensing paper).
Both are candidates, not a choice.

---

## P9. MCP-05 deliverables, 2026-12-04

**Sources**

| File | Last commit | sha256 |
|---|---|---|
| `docs/notes/MCP-05/2026-12-04/README.md` | `7151644a` | `07476d6af867e825ff480cbaa332da3fcc2876d8634945b3555146af655a5791` |
| `docs/notes/MCP-05/2026-12-04/SHA256SUMS` | `7151644a` | `7de4a1300cf8fec2183d4bf09a981192c5832b2f952fa786c720f4c609dba5d1` |
| `docs/notes/MCP-05/2026-12-04/MCP05-E4-IMPLKONTROLL-STATUS-20261204.md` | `7151644a` | `dd39d4635f529841485b044d614aa8771c079e5acca1e5dc8d0f809f2b550130` |
| `docs/notes/MCP-05/2026-12-04/MCP05-P0b-FROZEN-20261204.md` | `7151644a` | `94e10fe20529ab27c0407af0688eaf019fbf400093f3ba3eb5c059718b127fb7` |
| `docs/notes/MCP-05/2026-12-04/MCP05-P0c-FROZEN-20261204.md` | `7151644a` | `123454403ec095124e748cd4732b2fbbc46464b0e13839e885cacf587794a37c` |

Ingested 2026-12-04T20:43:05Z, card `t_16b31076`.

**Preregistration.** None stated.

**Assumptions.** The status file has two parts. Part A (E4.2) is analytic: it
starts from the printed lattice dispersion in DOI 31941465 §3.2 eq. (7)
(`MCP05-E4-…md:9-30`). Part B is an implementation check of
`efc_inference/engine/efc_background.py` (`:71` onwards).

**Code versions.** None recorded for E4.2, which is a derivation. Part B: the
Γ-sensitivity run (card `t_223c16c5`) could not be executed, because pytest and
scipy were unavailable in the agent's environment (`:125`).

**Status as stated.** README: "Status: working material. 32 of 34 files are
`forelopig` and must not be cited as a settled result." Only P0b and P0c are
settled, and settled means only that they are closed and frozen as research
steps, "not a claim about EFC physics". Part A: "E4.2 is reached. The result is
negative" *(tr.)* (`MCP05-E4-…md:9`). Part B, about the code, not about E4.2:
suitable for a code-level sensitivity study of its own ODE system with named
caveats, "not verified as a solution of both declared equations, and not a
physical EFC result" *(tr.)* (`:123`).

**Category.** Negative for E4.2, as stated. Part B: undecided by the rule (a
qualified suitability verdict on code). P0b and P0c frozen as steps; the rest
provisional (undecided).

**Limits stated.** No DOI, Figshare record, ledger entry or public page is
created or changed (README).

**Origin flags.** None found in the files read.

**Atlas node.** E4.2: no node carries DOI 31941465. Nearest:
`atlas:efc.grid_mikro_engine@7cf802d5` (grid-mode microphysics, DOIs
31942821/31942800), named only as nearest. Part B concerns the code behind
`atlas:efc.efc_background_engine@7cf802d5` (the node's engine is
`efc_background`).

---

## P10. ADR-142 D6 calibration round 1, 2026-12-11

This and the next two results live in supertedai/Hetzner and its action
ledger, not in this repo. They are included because Hetzner #2170 §4 lists
them as what the engines learned this month.

**Sources.** Action ledger `/opt/opus-ledger/actions.jsonl` on Hermes:
`2026-12-11T10:06:33Z` (commitment sha256
`06b9754f5c5d6825c7295cc8b4ca4a4078ce86f42029a2b1471a45338721ad79` before
ordering) and `2026-12-11T10:22:19Z` (result). Card `t_482b0e29`. Answer key:
this repo's `reports/mcp01-tdl/fase11/out/p3.json`, last commit `c4f33792`,
sha256 `b4b7600eecf1bd8beafe5f93d23bb1ba0e4aec7ef283d71d7882dc06606a82b9`. The
file is identical at `9488bc41` (the EFC commit the pool job ran from) and at
`7cf802d5`.

**Preregistration.** The commitment above, made before the order, recomputed
and matching after.

**Assumptions.** Pool job `tdl11_fluks` with `nmin=21 nmax=31 a0=2.0`, ordered
as morten, no GPT.

**Code versions.** Pool job `6e42060334f8` on mini14, EFC `9488bc41`, exit 0,
306 s, result sha256 `6834ed06…`.

**Status as stated.** 8 of 8 rows within 2e-8 of `p3.json`, 5 of 5 P3 verdicts
equal; "the prediction holds" *(tr.)*. One miss: `j_sha256` 0 of 8 bit-equal,
so the answer key must be compared with a tolerance, not by hash.

**Category.** Positive, as stated ("the prediction holds"). The result is a reproduction.

**Limits stated** (Hetzner #2170 §4). A reproduction: it shows that the loop
can commit, order, compute and settle against a known answer, not that
anything new was learned.

**Origin flags.** None (ordered as morten, no GPT, as the ledger says).

**Atlas node.** None of its own: it reproduces P2's P3 rows, so it would sit
with P2.

---

## P11. ADR-139 D6 `tdl_trening`, 2026-12-11

**Sources.** supertedai/Hetzner `adr/ADR-139-autonom-topologisk-dyplaering.md`
at Hetzner `origin/main` `6049d879e`, last commit `88b2bf376`, sha256
`70de2f0a5ff4d07779a5fe781dd19ff91ef091b6d517088fe4431bf1e755fd74`, lines
410-414. Card `t_c3b609e9`.

**Assumptions.** A synthetic b1 classification task with the answer known by
construction; about 54 test examples; three seeds with default parameters.

**Code versions.** Measured on `.13`; the torch-dependent test is skipped in CI
and run there (`ADR-139:415-416`).

**Status as stated.** SCNN 98–100 %, spectrum 100 %, baseline 91–100 %: "**no
measurable difference** between topology and geometry on this task yet"
*(tr.)* (`ADR-139:410-414`). Warm start on an unseen seed: 100 % before
training against 33 % cold.

**Category.** Undecided, as stated ("not yet").

**Limits stated** (Hetzner #2170 §4). The task has no EFC or atlas content.

**Origin flags.** The ledger entry for the pool run (`2026-12-11T08:54:43Z`)
includes seed 12, which was GPT-ordered. This entry rests only on the ADR-139
measurement on `.13`, not on that ledger line.

**Atlas node.** No node. If it belongs anywhere, it is a self-model node for
the TDL engine (O11 in the Hetzner plan), which does not exist.

---

## P12. ADR-083 GNN phase 1 re-measurement, 2026-12-10

**Sources.** supertedai/Hetzner `adr/ADR-083-gnn-motoren.md` at `6049d879e`,
last commit `8ca9efcdd`, sha256
`c835b30421470fbd106e00ac47bf99d0b0ec7b7fec175531d6cfbc9db45d426e`, lines
1108-1120. Ledger `2026-12-10T21:46:42Z`, trace `gnn-fase1-remaal`, card
`t_ca4588ba`.

**Assumptions.** Read-only against `hindsight-postgres` on `.12`, with the same
instrument as in September (`hermes-opus/gnn/fase1_maaling.py`).

**Code versions.** In supertedai/Hetzner the instrument was last changed in
`09cb47841` (2026-09-10), and it had not changed by the time of the run; at
Hetzner `origin/main` its sha256 is
`d7f4219cf8613c8229da8734f942573eb947579517bdac1758c695bd15e3e0ae`. The
ledger entry does not record which copy of the file ran or its hash, so the
version that actually ran is **not recorded**.

**Status as stated.** 1 233 543 memory units, 113 782 `caused_by` edges, of
which **0** cross documents (unchanged from 0 of 56 857 in September).

**Category.** Measurement, no verdict word. The ADR's own words: the verdict
from §17.5 stands; the Hindsight graph has no explicit, evaluated relations
between findings, and "is not a training basis for GNN" *(tr.)*
(`ADR-083:1126-1129`). No training was run.

**Origin flags.** None.

**Atlas node.** No node. Self-model (O11), as P11.

---

## P13. TDL phase 1.2: undecided, in progress

This entry is **not a proposal**. It records what stands, so that nobody reads
its absence as an outcome.

**Sources in this repo.**

| File | Last commit | sha256 |
|---|---|---|
| `reports/mcp01-tdl/fase12/PREREG_fase12.md` | `51076ba6` | `db21ee71f8342b39bcfaf78faf9ee53cd73e4bcde55e491a43b17d888f128578` |
| `reports/mcp01-tdl/fase12/analyse_fase12.py` | `7424fed3` | `221f3fae747591274976aa5f880cdb2001fdb52f8485fc4d321d345df290a44c` |
| `reports/mcp01-tdl/pool_fluks12.py` | `7424fed3` | `acb46b04e921cefcdc8a6b8f5c8192314283383172405c0b40dc3b411218bb26` |

The preregistration was locked on 2026-12-10 on Morten's word
(`PREREG_fase12.md:6-9`, commit `51076ba6`). The job `tdl12_fluks` has a 4 h
timeout from `e2167130`.

**The analysis is not in this repo.** It lives on Hermes at
`/opt/agent-work/tdl12-eps/analyse/`, written by the committed
`analyse_fase12.py` (sha256 above, matching the analysis file's own footer).
The current revision was written 2026-12-12T09:49:59Z. It replaces the
revision of 2026-12-11T18:45Z that the first version of this document cited
(`analyse_fase12.md` `524a3cec…`), which was computed on 13 rows.

| File on Hermes, revision 2026-12-12 | sha256 |
|---|---|
| `analyse_fase12.md` | `105bac7d609aa23f7f39cef9d3d01b927d078f48543e258982544e475ad60ff7` |
| `analyse_fase12.json` | `9fe33f223f7c204faba0fae62313122a8b4e1ab8a971d8c515e017979634e054` |

What the analysis says, from `analyse_fase12.md` (revision 2026-12-12), with
no reading added. Its §1 prediction table, verbatim tokens (unchanged from the
13-row revision):

| Q | Prediction (tr.) | Outcome as written |
|---|---|---|
| Q1 | centred, both operators: not `KONSTANT` | `falsifisert`; centred edge `KONSTANT`; centred face not tested (`UAVKLART`, §4.2 guard) |
| Q2 | dipole, both operators: not null-compatible | not read: the control failed (§4.1) |
| Q3 | no arm needs DROPP-21 or gets MODELLBRUDD (a premise) | `bekreftet` (confirmed) |

Its §4: the control (centred arms, PREREG §4.1) `FEILET` (failed). One centred
arm is `KONSTANT`; per §4.1 the dipole verdicts are therefore not read as
findings.

From the run log on Hermes (`analyse.log`), not from the analysis file: the
analysis finished on 16 of 17 pool rows. The third order of the N = 61 box
rows, with the 4 h timeout, returned three of the four (centred edge, centred
face, dipole face). Box N = 61 dipole edge timed out again, after 14 400 s, and
is the one row missing. The analysis's §6 box table now carries values for
those three rows.

What stands for the box rows, from the preregistration and the commit history:
per PREREG §3.6 they get no verdict; they extend the table and are
descriptive. The third order was outside PREREG §6 and descriptive only
(commit `e2167130`; ledger `2026-12-11T22:56:44Z`, card `t_6f7ae030`).

**The phase report exists, but not in this repo** (state as of 2026-12-17).
Card `t_386fae78` (board `morten`) holds a phase 1.2 report,
`RAPPORT_fase12.md`, on branch `wt/t_386fae78`:

* The first version, commit `bf6037ae44d1e06081eb81ff74e8657ac89c58fe`
  (bundle `/opt/agent-work/tdl12-rapport-t_386fae78.bundle`), was sent back in
  review round 1 with four findings (card, 2026-12-13 19:22).
* The corrected version, commit `1adb8b1580a170508e262c564da0e90966f5f6a9`, is
  in a second bundle, `/opt/agent-work/tdl12-rapport-t_386fae78-r2.bundle`
  (sha256 `7f03ceb93de4683f3c39c50c8db8d472c8c88e4c529f194dd15d3d52ab4015d1`,
  where the commit is `HEAD`). The card records it as approved in review
  round 2 (2026-12-13 19:45). Its review request names the same profile,
  `researcher`, as implementer and reviewer.
* On 2026-12-17 the card says the branch at `1adb8b15` has been fetched to the
  Mac and is under independent review before it is pushed.

This document has not read the report and cites nothing from it.

**Category.** Undecided, in progress. The verdict words above are the
analysis file's, quoted so that nothing is hidden. They are not carried into a
proposal: the phase report is not in this repository and is not merged, and
the card asks that Morten read its §1 and §4 before it is merged.

**Atlas node.** None proposed.

**Update 2026-12-19.** The phase report was merged in EFC#755 (merge `bcc82757`,
corrected in `4f4742e7`), and the analysis now sits in the repo at
`reports/mcp01-tdl/fase12/analyse/` (sha256 `105bac7d…` and `9fe33f22…`, the same
hashes P13 cites from Hermes). The sentences above saying that this document has
not read the report and cites nothing from it describe the state on 2026-12-17.
P14 reads the report and proposes the instrument finding.

---

## P14. TDL phase 1.2 and the I3 premise check: instrument and operator, 2026-12-19

Added 2026-12-19 on Morten's word (card `t_ade85726`). It joins the instrument
finding of TDL phase 1.2 with the premise check I3 (card `t_e5b4ef41`), because
both fall on the instrument side. Its category is a measurement of the
instrument/operator, with no weighting of H_mek or EFC in either direction.

**Read at.** `dfa298ba` (main, 2026-12-17), where the phase 1.2 report is
merged. The I3 note is not on main; it stands at commit `aebdc68f` on
`wt/t_e5b4ef41` (pushed as `origin/wt/t_e5b4ef41`, stacked on the I1 commits
behind it, among them `ce8d5a36`). P1–P13 keep their `7cf802d5` base.

**Sources**

| File | Last commit | sha256 |
|---|---|---|
| `reports/mcp01-tdl/RAPPORT_fase12.md` | `4f4742e7` | `821117de0cf37518d375200f7571fa7e9aefefdc9c80110ecc962b666367140e` |
| `reports/mcp01-tdl/fase12/PREREG_fase12.md` | `51076ba6` | `db21ee71f8342b39bcfaf78faf9ee53cd73e4bcde55e491a43b17d888f128578` |
| `reports/mcp01-tdl/fase12/analyse_fase12.py` | `7424fed3` | `221f3fae747591274976aa5f880cdb2001fdb52f8485fc4d321d345df290a44c` |
| `reports/mcp01-tdl/pool_fluks12.py` | `7424fed3` | `acb46b04e921cefcdc8a6b8f5c8192314283383172405c0b40dc3b411218bb26` |
| `reports/mcp01-tdl/fase12/analyse/analyse_fase12.md` | `bf6037ae` | `105bac7d609aa23f7f39cef9d3d01b927d078f48543e258982544e475ad60ff7` |
| `reports/mcp01-tdl/fase12/analyse/analyse_fase12.json` | `bf6037ae` | `9fe33f223f7c204faba0fae62313122a8b4e1ab8a971d8c515e017979634e054` |
| `reports/mcp01-tdl/fase12/analyse/kjoring.txt` | `1adb8b15` | `fa7eb5a0dbab18700777c5893b7b4ca88beaaa94cd5119c3509fda609d2387f5` |
| `reports/mcp01-tdl/fase12/styrke.py` | `bd7a8c86` | `0e9d182040692a5c303ce501cedf2640b056f5aebefb2186086c485f0df6777c` |
| `reports/mcp01-tdl/fase12/styrke_mc.py` | `7c9bcffe` | `431312947a1a345d466c7b6ee08a010e055307126cd85470d871808b75b65f59` |
| `reports/mcp01-tdl/fase12/styrke_mc.json` | `eafdcddf` | `9c88185353b029c4e10c390be5866792be41c3fdf0d94f478958f1cd4e288dfe` |
| `reports/mcp01-tdl/instrumentdiagnose/I3-PREMISSKONTROLL.md` (not on main; `wt/t_e5b4ef41`) | `aebdc68f` | `b0288afba5b08dbfd5de7321ca09c047ec5122ee16186c070e544c0618da5cfa` |
| `reports/mcp01-tdl/instrumentdiagnose/INSTRUMENTDIAGNOSE-PREREG.md` (same branch; I1) | `ce8d5a36` | `d3b70c4e3026e04d75714d8194197d890bf179ac7acf134b28e463ca2d7c0757` |
| `reports/mcp01-tdl/instrumentdiagnose/I3-premisskontroll.py` (same branch) | `aebdc68f` | `75283446fd0d6f02ad4d14c28f74c01d7f77693cd219a22feb1a07c430c69918` |
| `reports/mcp01-tdl/instrumentdiagnose/I3-premisskontroll-out.json` (same branch) | `aebdc68f` | `5561ef19236ede6b4c93f5e28ac5464b67b6f4ac07f5a60b4ab2c7821968e42b` |

The report was merged in EFC#755 (merge `bcc82757`) and corrected after an
independent review in `4f4742e7`. The `PREREG_fase12.md` hash is the one P13
already cited (`db21ee71…`, read at `7cf802d5`): the locked file did not change.

**Preregistration.** Two locked documents, both fixed before the measurements
they govern. `PREREG_fase12.md` (`db21ee71…`), locked 2026-12-10 on Morten's
word (P13 cites `:6-9`); its §4.1 is the rule that decides the reading below
(`:439-441`), and Q1 stands in it as a prediction, not a derivation (`:443`,
`:457-458`). `INSTRUMENTDIAGNOSE-PREREG.md` (`d3b70c4e…`, 1018 lines), locked
at I1 (`ce8d5a36`); its §3.6 and §4.2 register the consequence of an I3 verdict
(*tr.*: axis 6 fails when the premise does not hold;
`I3-PREMISSKONTROLL.md:32-34`).

**Assumptions.** What the two results state they assumed:

- The object is a candidate representation: Graph-AQUAL on a cubic lattice with
  a solved potential, sphere domain `R = 9` with a step-shaped boundary and a
  volume-weighted sphere source (`RAPPORT_fase12.md:22-27`). The flux `j` is
  `DERIVED` from the constitutive law on the solved potential: not a measured
  current, not a time series (`:24-26`).
- Both kernels: edge `w_ij = μ(|φ_i − φ_j|/(a0 h))`, face
  `w_ij = μ(|0.5(grad_i + grad_j)|/a0)`, on a classical AQUAL-type field
  equation `∇·(μ(|∇Φ|/a0)∇Φ) = 4πGρ` in the sphere, `Φ = 0` outside it
  (`I3-PREMISSKONTROLL.md:45-49`, `:79-80`).
- Parameters: `μ_std(x) = x/√(1+x²)`, `MU_FLOOR = 1e−6`, `a0 = 2.0`, box 20,
  `h = 20/(N−1)`, `R = 9`, Dirichlet `r > R`, volume-weighted source with 8³
  sub-points per cell (`I3-PREMISSKONTROLL.md:90`).
- Noise: `ε = max(ε_tol, ε_R, 1e-3)` per arm, largest value over N = 21 and 31
  (`PREREG_fase12.md:187`). `ε_R` is the sensitivity to moving the boundary
  `R ± h/4`; `σ_c` is nominal (report `:89-91`).
- The locked strength table covers `ε ≤ 1e−2` only (`RAPPORT_fase12.md:118-119`).
- The I3 continuum frame is `ASSUMED`, not derived from the sources: weak
  solution in `H¹_0(B_R)`, `μ` extended with a floor, radial `ρ ∈ L^∞`
  (`I3-PREMISSKONTROLL.md:91`).
- The I3 evaluations use a frozen radial test field, `φ_t = −1/(r²+1)`, which
  is not a solution of the equation: it measures operators, not an arm
  (`I3-PREMISSKONTROLL.md:187-189`, `:271-273`).

**Code versions.** Analysis `analyse_fase12.py` `221f3fae…` and
`pool_fluks12.py` `acb46b04…`, with independent review PASS before quarantine
(`symbiose-reviewer`, BLOCK in round 1, PASS in round 2, PR #736;
`RAPPORT_fase12.md:10`). Solver `controlled_matrix.solve_field`,
`μ(x) = x/√(1+x²)`, `a0 = 2.0` (`:16-18`); the pinned files and their hashes
stand in §7 (`:322-325`): lib_flux `d0f47d4e…`, lib_tdl `58e4614e…`, lib_chain
`f517de54…`, controlled_matrix `79b44572…`, aqual `a68997ce…`, styrke
`0e9d1820…` / `43131294…` / `9c881853…`, pool_fluks12 `acb46b04…`, analyse
`221f3fae…`. Runs: 32 ε probes plus sphere N = 21/31 locally, and 16 of 17 pool
rows (12 sphere + 4 box) out of 25 jobs; one row is missing (box N = 61 dipole
edge, timed out three times) (`:11`, `:296-309`). Pool entries carry
`proveniens` and `resultat.pins_ok` (`:12`); the local analysis ran in venv
`/opt/venvs/t_6f7ae030` (`:12`, `:313`). I3: `I3-premisskontroll.py`
`75283446…`, Python 3.12.13, numpy 2.5.3, scipy 1.18.1, wall time about 88 s
(`I3-PREMISSKONTROLL.md:407-412`), output `I3-premisskontroll-out.json`
`5561ef19…`.

**Status as stated.** The reports' own words, verbatim tokens in code font;
English renderings are marked *(tr.)*. File and line point to the source.

*Phase 1.2* (`RAPPORT_fase12.md`):

- Q1 (centred, both operators: not `KONSTANT`) is **`FALSIFISERT`**, carried by
  the centred edge arm (`:35`). Centred face is `UAVKLART` and counts as not
  tested for Q1 (`:37-39`). *Tr.*: it is not a small thing to falsify Q1; Q1
  was the control arm (`:41`).
- The control **`FEILET`** (`:65`); **Q2 is therefore not read** (`:66`). Both
  dipole arms are `KONSTANT` (`ĉ = 0.01202`, `ĉ = 0.005017`), a pattern the
  report says (*tr.*) fits only H_mek, yet one centred arm is `KONSTANT`, so the
  locked rule forbids reading the dipole arms as findings: they stand as
  measurements, not as evidence for H_mek (`:66-70`).
- Q3 (the premise that no arm needs DROPP-21 or gets MODELLBRUDD): confirmed,
  token `bekreftet` (`:75`). The report notes that the χ² gate could hardly fail
  here (`:75`).
- Verdict margin: the χ² minimum for centred edge landed on grid point 239
  (`p = 5.975`), not on the end point 240 (`p = 6`); the difference is
  **`1.36e‑8`** (`:43-46`). Had the minimum landed on the end point, the arm
  would have gone to DROPP-21 and then `MODELLBRUDD`, and the headline would
  have turned over (`:46-51`).
- Noise: **`ε_R` dominates `ε` in all four arms**, per-cell factor **72–632×
  `ε_tol`** (`:111-112`). **All four arms lie outside the strength table**
  (`:118-119`); the table covers `ε ≤ 1e‑2` and PREREG has no strength statement
  for `ε > 1e‑2` (`:120-121`); the report says (*tr.*) that the design had no
  tabulated 80 % power in any arm (`:122`). The false-alarm numbers in the §3.5
  table C do not cover these `ε` values, and the report claims no such
  probability (`:126-129`).
- The §3.2 assumption, that boundary sensitivity does not grow with N, is
  **broken in centred face** (`:116-117`); registered as a deviation in §5,
  items 5 and 6 (`:240-243`).
- *Tr.*: nothing about H_mek from the dipole arms; the one readable finding of
  phase 1.2 is a finding about the instrument/premise, not about the hypotheses
  (`:351-353`).
- Evidence level: everything `DERIVED`; no `VERIFIED` (`:16-20`, `:354`).

*I3* (`I3-PREMISSKONTROLL.md`):

- Verdict at `:10`: the premise does not hold (*tr.*). K1 holds; K2 holds for
  the face kernel and does not hold for the edge kernel; K3 does not hold as a
  justification; K4 does not hold.
- Edge kernel: its continuum limit is `L_aniso φ = Σ_n ∂_n(μ(|∂_n φ|/a0) ∂_n φ)`
  (`:176`), not `L_iso`. On the frozen radial test field `φ_t` the edge flux is
  not curl-free away from the symmetry planes: at x = (1,2,3),
  `(∇×p)_1 = −1.26372e−4`, `|∇×p| = 1.83627e−4`, `|p| = 3.91060e−4`, ratio
  `0.470` (the two given values give 0.4696) (`:200-203`); the isotropic flux has
  `|∇×q| ≤ 4.4e−14` (`:206-207`).
- Symmetry breaking: on the sphere `r = 3`, two `O_h` orbits give `L_aniso φ_t`
  values differing by a factor 4.33, while `L_iso φ_t` is the same in both
  (`:208-213`).
- No exact discrete spherical symmetry exists: the lattice group is `O_h` (48
  elements), not transitive on lattice spheres (`:298-302`); the discrete flux
  is not a gradient at finite `h`: plaquette circulation, measured max relative
  to `max|j|`, edge 0.1433 / 0.3352 / 0.2721 and face 0.1615 / 0.1144 / 0.0730
  at N = 21 / 31 / 41 (`:314-316`).
- The preregistered `E(N)` check is dominated by the `r = 0` node (`:435-438`),
  reported as defined and not adjusted (`:439-442`).
- What the verdict does not say (`:27-30`): nothing about H_mek, H_disk, EFC,
  ΛCDM or Q2; it changes no Q1 verdict and proposes no new reading of Q1/Q2; it
  names no cause for the measured `f` values in any arm; it does not say the
  face kernel is wrong.

**Category.** Measurement of the instrument/operator, with no verdict on H_mek
or EFC.

The mechanical rule of this document sorts the verdict words above
(`FALSIFISERT`, `FEILET`, and the I3 word) as *negative*. That sorting is about
the object each word judges: the Q1 prediction, the control, and the locked
premise. It is not a verdict on a hypothesis. The report itself says that the
dipole pattern fits only H_mek (*tr.*, `:67-68`) and that the locked rule forbids
reading it (`:69-70`), and that the one readable finding is a finding about the
instrument/premise (`:351-353`). P14 therefore carries no weighting of H_mek or
EFC in either direction: the verdict words stay quoted above and are not carried
into any hypothesis column.

**Limits stated.** The report's §8 (`:346-373`): nothing about EFC as theory,
about the ontology or about the continuum limit; the content is properties of
one discrete representation with a step-shaped sphere boundary (`:348-349`).
Nothing about `f` going to zero: no arm was `NULL-FORENLIG` (`:350`). Nothing
about H_mek from the dipole arms (`:351-353`). No `VERIFIED` (`:354`). Open
points: the cause of the failed control is not measured, and four candidates are
listed as hypotheses (`:81-95`); what `ε_R = 0.15` at N = 21 means (`:361-364`);
the missing box row (`:365-366`); how robust the verdict is, given the 1.36e‑8
margin (`:367-370`). The note adds (`I3-PREMISSKONTROLL.md:428-431`): no solver,
no pool, no new production grids; the `E(N)` figure is dominated by the `r = 0`
node; the transfer to the discrete projection stops at the named missing links
(a)–(e) (`:326-337`).

**Origin flags.** None found in the sources read. The report names researcher
(Opus) as author and claude-code (Opus 5.5) for the correction after review
(`RAPPORT_fase12.md:3`); the I3 note names researcher (Opus)
(`I3-PREMISSKONTROLL.md:6`). No O7 flag, and P14 changes nothing about the O7
holds on P1, P3 and P8.

**Atlas node.** No node.

Measured on `schema/regime_nodes.jsonld` at `dfa298ba`: 125 nodes, sha256
`2a063e5aa5daa5fccca5d7fc5bd7659f10ed08a8d620a6fbe782eeea1c038fdf`, the same hash
this document was read against at `7cf802d5`. No node's subject is the
Graph-AQUAL operator, the phase 1.2 sphere rings or the two kernels. The earlier
finding stands: no node carries DOI `10.6084/m9.figshare.31348411`. Nearest,
named as nearest only: `atlas:efc.grid_mikro_engine@7cf802d5` (its
`measure.instrument` field reads "no direct one — microphysical derivation,
model-dependent") and `atlas:efc.grid_higgs@7cf802d5`. None of the grid nodes
carries a `measure` block about this ring.

A remark about the schema, not a proposal to create a node: the atlas nodes
already carry a `measure` block (`target`, `measurer`, `instrument`,
`proxy_chain`, `placement`, `compression`). If Morten decides that a node for
the Graph-AQUAL operator should exist, an instrument finding of this kind is
what such a block would hold.

### Four outcomes an evidence graph must hold apart

The finding is of a fourth kind, and the graph must be able to say so
separately from the first three. The four outcomes of a measurement:

1. **evidence for** the hypothesis under test,
2. **evidence against** it,
3. **insufficient evidence**: the measurement ran with a valid instrument and
   does not decide,
4. **invalid or insufficient measuring instrument**: the instrument, or the
   premise it rests on, did not hold.

P14 is the fourth. It is not (1) and it is not (2): something was measured (four
arms classified, Q3 confirmed, the control failed), and the reason nothing can
be read about H_mek is that the instrument/premise failed, not that the outcome
favoured or disfavoured a hypothesis. Writing it as (2) would turn the dipole
`KONSTANT` pattern into evidence against H_mek, which the locked §4.1 rule
forbids (`RAPPORT_fase12.md:67-70`, `:351-352`); writing it as (1) is the mirror
error. Nor is it (3): (3) means the instrument was valid and the data were too
weak; here the control failed, and the report states that the design had no
tabulated power in any arm (`:121-122`). That is a different statement from
"the measurement was made and does not decide".

Measured on the two graph surfaces at `dfa298ba`:

- `public/graph/statements.yaml` (185 lines): `epistemic_level` values in use
  are `partial_support` (7), `documented` (2) and `pending_external_validation`
  (1); every statement carries `contradicts: []`.
- `public/graph/evidence.yaml` (70 lines): 7 entries, all `status: available`;
  `type` is `derived_result` (6) and `external_source` (1).

Neither surface has a field or a value for "a measurement made by an instrument
that failed its preregistered control". Without one, outcome (4) can only be
written as (1), (2) or (3). That is the ask of this proposal: the evidence graph
must be able to represent the four outcomes one by one, and the fourth must not
be recorded as either of the two first. How the graph should hold it is
Morten's call; the evidence-graph proposal is card `t_ff2095c6`, not this
document. P14 writes nothing to `public/graph/` and nothing to the atlas files.

**Consequence for what would repair the instrument.** From I3: refining the grid
alone does not repair the edge kernel. A kernel that converges to the wrong
continuum operator converges to it at every N: `L_h^edge → L_aniso ≠ L_iso`
(`I3-PREMISSKONTROLL.md:176-185`). On the frozen test field the face coexact
fraction falls with N (0.005908 → 0.002892 → 0.001100) while the edge one does
not (0.014503 → 0.042211 → 0.037328) (`:275-283`). The next step the note names
is an argument, not a finer grid: the missing links (a)–(e) (`:326-337`). The
report's own list for a phase 1.3 stands at `:375-382`.

---

## What Morten is asked

For each of P1–P12: accept as an atlas proposal, amend, or reject. For P1, P3 and
P8 (and P2, if it inherits P1's flag): first, whether a GPT-originated or GPT-proposed result may become a
proposal at all (O7). For the three DOIs without a node: whether the atlas
should get a node for them, and if so, what it holds. Nothing in this document
changes until he says so.

For P14: whether the instrument/operator finding should become an atlas entry at
all (and whether a node for the Graph-AQUAL operator should exist, the same
question as for the three DOIs), and whether the four outcomes — evidence for,
evidence against, insufficient evidence, invalid or insufficient measuring
instrument — are to be represented as separate categories in the evidence graph.
P14 decides nothing about O7; P1, P3 and P8 stay held for it as before.

## How to check the hashes

From the repository root at `7cf802d5`:

```
shasum -a 256 \
  reports/mcp01-tdl/RAPPORT_fase11.md \
  reports/mcp01-tdl/fase11/PREREG_fase11.md \
  pipelines/efc/native_v2_graph/reconciliation/REPORT.md \
  reports/mcp05-discrete-gravity-robustness/REPORT.md \
  reports/mcp05-discrete-gravity-robustness/RESULTS_s8_p_begge.md \
  reports/mcp01-tdl/fase12/PREREG_fase12.md \
  schema/regime_nodes.jsonld
```

The output must match the tables above. The Hermes-side files (P10–P13) are
checked on Hermes; since EFC#755 the P13 analysis files are in the repo too (see
the P14 block below).

At `7cf802d5` the phase 1.2 report was not on main. For P14, from the repository
root at `dfa298ba`:

```
shasum -a 256 \
  reports/mcp01-tdl/RAPPORT_fase12.md \
  reports/mcp01-tdl/fase12/analyse/analyse_fase12.md \
  reports/mcp01-tdl/fase12/analyse/analyse_fase12.json \
  reports/mcp01-tdl/fase12/analyse/kjoring.txt \
  reports/mcp01-tdl/fase12/styrke.py \
  reports/mcp01-tdl/fase12/styrke_mc.py \
  reports/mcp01-tdl/fase12/styrke_mc.json
```

The I3 files are not on main. From commit `aebdc68f` (on `wt/t_e5b4ef41`,
pushed as `origin/wt/t_e5b4ef41`):

```
git show aebdc68f:reports/mcp01-tdl/instrumentdiagnose/I3-PREMISSKONTROLL.md | shasum -a 256
git show aebdc68f:reports/mcp01-tdl/instrumentdiagnose/I3-premisskontroll.py | shasum -a 256
git show aebdc68f:reports/mcp01-tdl/instrumentdiagnose/I3-premisskontroll-out.json | shasum -a 256
git show ce8d5a36:reports/mcp01-tdl/instrumentdiagnose/INSTRUMENTDIAGNOSE-PREREG.md | shasum -a 256
```
