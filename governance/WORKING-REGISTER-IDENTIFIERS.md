# Working-register identifiers — identity form, register, and migration proposal

**Status:** proposal, 2026-12-03. **Nothing is renamed.** No card title, no file name and no published
surface has been touched. The register validates machine-side (`validation_errors=[]`), and the
migration it proposes is a plan for a human decision, not an executed change.

**Base revision:** `bbe78fc0a` · **Register:** `governance/working-register-identifiers.json` ·
**Control:** `scripts/maintenance/validate_working_register.py` ·
**Tests:** `tests/test_working_register_identifiers.py` (14, including 7 negative states)

---

## 1. What this extends, and what it does not touch

T8 (MCP-01) gave the **symbols of the physics** a namespace: 41 rows, one meaning per glyph, 13
pairwise separations. That work stands and is not revised here. This register is an **addition**,
covering the **identifiers of the work register**: task numbers, knowledge levels, contract rules,
board priorities, card titles, file names and prose.

Rows that T8 already owns carry `t8_ref` (10 of 58). Where T8 separated a pair by name only, the
register says so instead of inheriting the separation as a fact (§5.3).

## 2. The identity form

```
<SCOPE>.<AREA>.<OBJECT>[.<STEP>]
   MCP03.ADM.STEP.C2
   MCP01.STATUS.A_ASSUMED
   KANBAN.PRIORITY.P2
```

Six rules, each one earned by a measured failure in this corpus:

| # | Rule | The failure that earned it |
|---|---|---|
| 1 | **SCOPE is the owner of the list or axis**, never the document the token happens to sit in. | MCP-00 renamed `L1–L3` to `C1–C3` to leave the regime axis; the same axis then appeared as `L1–L3` on the MCP-05 card. A document-scoped name would have given one axis two identities. |
| 2 | **AREA is a closed vocabulary per scope**, declared in the register. | "Per case" naming is what produced the collision: `C` was resolved once per document and collided twice. |
| 3 | **OBJECT names what the object is.** Never an ordinal, never a bare glyph. | `T2` and `P2` are positions in a list. A position is not an identity: `T2` is "normalisation of C" in MCP-01 and "rate dependence" in MCP-04, and both lists are mutable. |
| 4 | **STEP is legal only with `list_frozen` + `list_version`.** | The Dirac chain `C1–C6` is a frozen computation list; the task list `T1–T11` is not frozen (T2 is already described as "skilt ut"). Only the first may use an ordinal. |
| 5 | **The legacy token is an alias, never an identity.** Bare use is legal only while exactly one row carries it. | This is the whole register's machine check: 19 tokens are now carried by two or more rows, so they may not be written bare. |
| 6 | **ASCII only in identifiers.** | The card's own form wrote `OMRÅDE`. Identifiers travel through file names, `grep`, URLs and case-sensitive tooling, and this repository already runs a language gate over `scripts/` and `tests/`. The letter å is not worth a second failure mode. |

Rule 1 is the one that decides the architecture. The measured defect was not that a glyph was
reused — glyphs are reused everywhere in mathematics. It was that the **scope of the glyph was the
document rather than the owner of the meaning**, so the same meaning got two names when it moved
between documents, and two meanings got one name when two documents were read side by side.

## 3. The register

58 rows, 9 families, **62 collision pairs** (two rows sharing an identical alias token), 29 distinct
alias tokens of which 19 collide.

| Family | Rows | Pairs | Identity statuses | What the namespace buys |
|---|---|---|---|---|
| `C1_C3` | 17 | 12 | 12 distinct | coverage levels (MCP-00) / Dirac-ADM steps (MCP-03) / contract rules (MCP-04) |
| `T_SLOT` | 6 | 3 | 3 distinct | two task lists, resolvable only through the list they sit in |
| `R` | 5 | 6 | 3 label_only, 3 distinct | resistance / response surface / stiffness / Ricci / smoothing scale |
| `S` | 4 | 3 | 2 distinct, 1 **contradicted** | entropy field / structural maturity / action functional |
| `P2` | 4 | 6 | 6 distinct | board priority / sealed prediction / pre-registration item / note proposition |
| `A` | 5 | 6 | 6 distinct | evidence status / normalisation convention / gate amplitude / architecture axis |
| `L` | 5 | 10 | 10 distinct | five measured L-tables plus the knowledge levels |
| `C` | 5 | 10 | 9 distinct, 1 **undetermined** | capacity / two calibrations / Dirac constraint / phase gain |
| `Γ` | 7 | 6 | 6 **undetermined** | four objects whose identity is author-gated; three declared forms |

The identity statuses are the register's own honesty scale:

- **distinct** — different objects, with a discriminator that can be checked in the source.
- **label_only** — separated by namespace, but no measurement shows the objects differ.
- **undetermined** — not established; a named gate decides, and the register does not guess.
- **contradicted** — the corpus asserts sameness in one place and proves difference in another.
- **variant_of** — a declared form of another object (carried on the row, not as a pair).

## 4. Findings that contradict the card that commissioned this work

Stated first, because they change what K3 has to do.

### 4.1 The number 36 is not reproducible

The card states "36 kollisjonspar i 9 familier", also in `GOVERNANCE-MALING-2026-12-03.md` §3. No
derivation accompanies it. Three definitions give three different numbers:

| Definition | Count |
|---|---|
| unordered pairs of **distinct meanings** in the card's own nine-family table | **21** |
| unordered pairs of **rows** in this register sharing an identical alias token | **62** |
| bare-alias **sites** in the swept corpus (screening, upper bound, §6) | **3 376** |

21 is what the table yields if you count the way the table is written. 62 is what the rows yield.
3376 is what a matcher yields. 36 matches none of them, and I could not construct a definition that
produces it. The honest statement is therefore: **the nine families are real and measured; the number
36 is not.** A count without a definition is prose, which is the failure mode this whole register
exists to name — the count should be replaced by a definition, not by a different number.

### 4.2 The families are larger than the card's table

| The card says | Measured | Where |
|---|---|---|
| `C1/C2/C3` is a triple collision | `C1–C6` collide: the Dirac chain is C1–C6 and the axis contract is C1–C8 | `MCP03-C-DIRAC-FASE1` §5; `MCP04-03` §7 |
| `T2` collides | `T1` and `T3` collide identically (T1 = the bridge vs continuity; T3 = consistency vs the MCP-03 interface) | `Gate0_v0.5` §6; `MCP04-01` §3, §8 |
| `P2` has three meanings | four: the EFCLASS sign note has its own P2 (`ΔE²(z) ≤ 0`) | `EFCLASS_Technical_Note…/README.md:26` |
| `A` has three meanings | four: "amplitude A / A(z) / A-akse" bundles two different objects — a dimensional amplitude and an axis of organisation phases | `EFCLASS…/README.md:19`; `MCP04-A` §4 |
| `L1–L3` has two meanings | five L-tables were already measured, plus the knowledge levels = six uses | `MCP04-01` §6.1 |

None of this is a new discovery about the world: every one of these is stated in the documents the
card cites. What is new is that the register counts them, so the family sizes stop being a matter of
which three examples came to mind.

### 4.3 `S` is not a collision — it is a contradiction between two of our own documents

This is the one that matters for the physics, and it is the falsifier test applied, with a
result that is worse than the falsifier anticipated.

- `MCP04-01` §2 locks the state variable as **`S ∈ [0,1]` — "strukturmodenhet / entropitilstand"**.
- `MCP04-03` §1 repeats it: `S ∈ [0,1]`, "strukturmodenhet / entropitilstand", a coordinate.
- The paper that **defines** `R(k,S)` defines structural maturity as
  `S(z) ≡ ln[σ²(R₈,z) / σ²_lin(R₈,z)]` — an unbounded log-ratio, `S ≈ 0` in L1 and **`S > 1` in late
  L2** by its own table (`R_kS_paper.tex:124–150`).

By codomain these cannot be the same object: one is bounded by 1, the other is required to exceed 1.
So either `R(k,S)` is evaluated on a different `S` than the one MCP-04 locks (and then it needs its
own identity, e.g. `S_LN`), or the `[0,1]` reading of "strukturmodenhet" in `MCP04-01` §2 is wrong.

The register records this as `contradicted`, with the adjudication named as author-gated. Namespacing
cannot repair it: giving the two `S`s different prefixes would leave two documents asserting that the
same symbol means the same thing while the mathematics says it does not. That is precisely the
"missing identification" the falsifier asks about, one level up from where it was expected.

### 4.4 The falsifier's own case exists, and it is an identification

`R_8 = 8 h⁻¹ Mpc` is written `R_8` in the `R(k,S)` paper and `R=8` in the MCP-06 probe. Both name the
same standard smoothing scale. That pair is **not** a collision: it is one object under two spellings,
and the register's answer is one row with two locations — not a namespace. This is the distinction
the card's falsifier is about, and it is worth keeping in view: of everything measured here, exactly
one pair turned out to be a naming problem rather than an identity problem.

### 4.5 `Γ` is a missing identification, not a collision to be renamed

`EFC_Model_Family_Reconciliation.tex:128–154` states, in its own words, that whether the effective
response `dS/dρ`, the source term in `□φ = Γ(ρ)` and the grid-action `Γ` **are the same normalized
physical object is not established, and that the identification is author-gated**. A fourth object,
`Γ′ = dΓ/dρ` in the per-mode couplings (`efc_perturbation_sector.tex:177`), does not even say which
`Γ` it differentiates.

All six Γ pairs are therefore `undetermined`. Namespacing them would make the corpus *look* resolved
while leaving the physics unidentified — the same failure as T8's row for `C_KT6`, which records that
the constant is "not a physical EFC C" without any measurement establishing that.

### 4.6 T8's `R` separations are label-only, and `C_AQUAL`/`C_KT6` are not decided

- `R_grid`, `R_resp` and `R_stiff` are separate rows in T8 with separate namespaces. Nothing in the
  corpus shows they are different objects; T4 (dimension closure of `R`) is open and owns that
  question. Status: `label_only`.
- `C_AQUAL ≈ 2.32` and `C_KT6 ≈ 1.16` are separate T8 rows, but task T2 asks literally "whether 2.32
  and 1.16 are the same estimand" (`Gate0_v0.5` §6). Status: `undetermined`, gate named.

### 4.7 The one namespaced identifier in the entire swept corpus is the card's own example

The sweep found **1** qualified occurrence out of 3 376 hits: the string `MCP03.DIRAC.ADM.PHASE.C2`
in the body of the card that commissioned this work. Nothing else in the corpus writes an identifier
with a namespace. The rule does not exist in practice yet — which is the honest reading of
"navnerommet ble innført per tilfelle, ikke som regel".

## 5. The distance to the exit criterion

The card's exit is a state of the world: *no glyph carries two meanings in cards, file names or prose
without a namespace qualifier*. That state cannot be reached by writing a register, because reaching
it means renaming card titles and published files — explicitly a human decision (§ out of scope).

`--sweep` measures the distance. It is a **screening (`D` in MCP-00's vocabulary), never a coverage
(`V`)**: the matcher cannot tell a homograph from a meaning (a bare `R` in `R=8` counts, and `A` as a
variable in an unrelated equation counts), so every number is an upper bound on sites and a lower
bound on nothing.

| Surface | Files | Mchar | Hits |
|---|---|---|---|
| `repo_register_sources` (the cited packages + the engine) | 172 | 1.59 | 1 539 |
| `mcp_projects` (the six MCP folders + the programme workbase) | 35 | 0.24 | 672 |
| `mcp_workspaces` (MCP-00 v0.2, MCP04-01/02/03, MCP04-A) | 11 | 0.12 | 548 |
| `mcp01_frozen` (the frozen MCP-01 deliverable, incl. T8) | 9 | 0.09 | 423 |
| `kanban_cards` (cards mentioning MCP, title + body) | 32 | 0.10 | 194 |
| **total** | **259** | **2.14** | **3 376** (1 qualified) |

Per token: `S` 747, `R` 607, `A` 487, `C` 468, `Γ` 155, `L0` 134, `L3` 133, `L2` 129, `L1` 92,
`P2` 93, `T1` 83, `C1` 57, `C3` 47, `T2` 45, `C2` 43, `C4` 23, `T3` 18, `C5` 8, `C6` 7.

The rest of the corpus is **not measured** and is reported as unmeasured, not as clean. Reproduce
with:

```bash
python3 scripts/maintenance/validate_working_register.py --sweep
```

## 6. Migration proposal — for a human decision, not for execution

Ordering principle: **the register first, the prose next, the titles last.** A card title is a
published identifier on the board and in every link to it; it moves only when the two cheaper layers
are already consistent, and only with the owner's word.

| Phase | Scope | Change | Requires | Rollback |
|---|---|---|---|---|
| **M0** | this file + the register | nothing renamed; the register and its control land | review of this diff | delete two files and one test |
| **M1** | machine-readable files under `governance/` | new rows write `MCPxx.AREA.OBJECT`; the validator runs (see §7 on arming) | this proposal accepted as a proposal | the control is advisory; no file changes |
| **M2** | prose in new documents (MCP-00, MCP04-01/02/03, MCP04-A, the MCP-project notes) | an identifier is written with its namespace **on first use per document**; existing documents are migrated only when they are otherwise edited (MCP04-02's rule R5) | the author of each document | per document |
| **M3** | card titles and bodies | `[T2]` → `[MCP01.NORM]`, `P2` → `KANBAN.PRIORITY.P2` etc. only where the title is ambiguous | **owner word** | per card, by re-editing the title |
| **M4** | published files, DOIs, frozen deliverables | **nothing here is proposed.** A DOI is a statement about what was in the text | not proposed | — |

Per-family mapping (M1–M3):

| Token | New identity | Where it must be written | Owner |
|---|---|---|---|
| `C1`–`C3` (coverage) | `MCP00.COVERAGE.C1_ROUND_COVERAGE` … `.C3_CURRENT_STATUS` | MCP-00 v0.2, status blocks | MCP-00 |
| `C1`–`C6` (ADM) | `MCP03.ADM.STEP.C1` … `.C6` (STEP legal: list frozen) | MCP-03 Dirac notes | MCP-03 |
| `C1`–`C8` (contract) | `MCP04.CONTRACT.RULE.C1` … `.C8` (STEP legal: list frozen) | MCP04-03 §7 | MCP-04 |
| `T1`–`T3` (MCP-01) | `MCP01.BRIDGE.MU_ETA_SIGMA_DERIVATION`, `MCP01.NORM.C_DEFINITION_OF_RECORD`, `MCP01.CONSISTENCY.MU_TRIPLET_SELECTION` | Gate0 §6; cite by name, not by slot | MCP-01 |
| `T1`–`T3` (MCP-04) | `MCP04.REGIME.CONTINUITY`, `MCP04.REGIME.RATE_DEPENDENCE`, `MCP04.THEORY_INTERFACE.MCP03_BOUNDARY` | MCP04-01 §3/§5/§8 | MCP-04 |
| `R` | `EFC.PHEN.R_GRID`, `EFC.RESP.R_REGIME_RESPONSE`, `EFC.PERT.R_STIFFNESS`, `MCP03.ADM.R_RICCI_SCALAR` | new prose; T8 rows keep their ids | MCP-01 (T4 owns identity) |
| `S` | `EFC.PHEN.S_ENTROPY_FIELD`, `EFC.RESP.S_STRUCTURAL_MATURITY`, `EFC.ACTION.S_ACTION_FUNCTIONAL` | new prose — **and the contradiction in §4.3 must be adjudicated first** | owner / MCP-04 |
| `P2` | `KANBAN.PRIORITY.P2`, `MCP03.PREDICTION.P2_SEALED_SLIP`, `MCP06.PREREG.P2_GATE_MONOTONICITY`, `EFC.CLASS_SIGN.P2_NO_POSITIVE_DELTA_E2` | card bodies; MCP-03/MCP-06 notes | kanban / MCP-03 / MCP-06 |
| `A` | `MCP01.STATUS.A_ASSUMED`, `MCP06.NORM.CONVENTION_A`, `EFC.CLASS_SIGN.GATE_AMPLITUDE_A`, `MCP04.AXIS.ARCHITECTURE_PHASE` | status blocks; MCP-06 normalisation note; MCP04-A | MCP-01 / MCP-06 / MCP-04 |
| `L0`–`L3` | `MCP04.REGIME.VALIDITY_LEVEL`, `MCP05.EPISTEMIC.LEGACY_KNOWLEDGE_LEVEL`, `EFC.ARCH.MISLABELLED_PHASE_LEVEL`, `EFC.REGIME.Z_INTERVAL_LEGACY`, `EFC.REGIME.SCALE_LEVEL_LEGACY` | MCP-05's card is the residual: it still writes `L1/L2/L3` for the knowledge levels that MCP-00 already renamed | MCP-04 / MCP-05 |
| `C` | `EFC.PHEN.C_CAPACITY`, `EFC.GRID.C_AQUAL_PREFACTOR`, `EFC.GRID.C_KT6_CALIBRATION`, `MCP03.ADM.C_CONSTRAINT`, `EFC.SCREEN.C_PHASE_GAIN` | new prose; C_AQUAL/KT6 wait for T2 | MCP-01 / MCP-03 |
| `Γ` | `EFC.GRID.GAMMA_EFF_RESPONSE`, `MCP03.PERT.GAMMA_SOURCE_TERM`, `EFC.GRID.GAMMA_GRID_ACTION`, `MCP03.PERT.GAMMA_PRIME_PER_MODE` (+ the three declared forms) | **nothing is renamed before the identification is decided** | author-gated |

Three decisions cannot be made by a worker and are named here so they are not lost:

1. **The `S` contradiction (4.3).** Does `R(k,S)` use the MCP-04 state variable, or a second object?
2. **`Γ` identification (4.5).** Are the four Γs one object? The Reconciliation paper already says the
   answer is author-gated; the register only makes that gate visible in a machine-readable place.
3. **Arming the control.** See §7.

## 7. Built, installed, active, virksom — where this control stands

This repository's own governance note (`GOVERNANCE-SOM-OBJEKT.md`) distinguishes four states that do
not follow from each other. This control is deliberately at the first:

| State | This control |
|---|---|
| **Built** | yes — validator and 14 tests, 7 of them negative states |
| **Installed** | no — it is not called from `make check` or from any workflow |
| **Active** | no |
| **Virksom** | no — it has never rejected anything in operation |

That is intentional and it is the same distinction the MCP programme measured for the delivery gate:
a control that is built is not a control that stands in the way of anything. **Arming a new
fail-closed gate is a human decision**, because it can block other people's work on a register that is
still a proposal. The command to run it by hand is in §5 and in the module docstring.

## 8. Limits

- **Line pins** are from revision `bbe78fc0a`. They are citations, not links; a moving document
  invalidates them silently, which is why every row also carries the document's own section name in
  `source_status`.
- **`EFC.GRID.GAMMA_GRID_ACTION` is `verified: partial`** — the grid-action `Γ` is named in `R-02`
  (`Gate0_v0.5:383`) and in T8's collision note, but I did not locate it in the grid-action README at
  this revision. Marked, not smoothed over.
- **The sweep is a matcher, not a reader.** It cannot distinguish a symbol from a letter.
- **The corpus outside the declared surfaces is unmeasured.** "Not measured" is not "clean".
- **This register does not decide any physics.** It records who may decide, where, and on what.
