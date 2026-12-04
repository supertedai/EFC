# Coverage and knowledge status — programme standard

**Version:** v0.2 · **Date:** 2026-12-02
**Status:** **DRAFT — not adopted.** Proposed owner: Gate 0 (`t_ed275ec0`, owner Morten), because the standard governs every MCP card and the programme's evidence model, not one card's footnote.
**Supersedes:** the Norwegian draft v0.1 (`MCP-00_metodestandard_dekning_og_kunnskapsstatus_v0.1.md`, 2026-12-02). That file stays as the working draft; this is the canonical path.
**Foranledning:** Morten, 2026-12-02: «Dekning av en konkret revisjon er ikke det samme som samlet kunnskapsstatus for EFC», and: «En revisjon må aldri forveksles med kunnskapsbasen den reviderer.»

---

## 1. The problem this standard solves

A working round examines something. It does not examine everything. Without a separation between the two, a status report quietly becomes a claim about the world that it has no basis for:

- "not found in this round" becomes "does not exist"
- "this round found nothing" becomes "the earlier finding is withdrawn"
- "not examined" becomes "unknown"

The last one is the dangerous one, because it looks honest. It is not: it blends a claim about the *work* with a claim about the *world*.

**The rule in one sentence:** a round may lower its own coverage without lowering the programme's knowledge status. Only evidence lowers knowledge status.

## 2. Four coverage categories — always bound to a revision

Each category applies to **one question in one named round** (`MCP-05 v0.1`, `2026-12-02`). Without the revision name the category is meaningless.

| Code | Category | Means | Requires |
|---|---|---|---|
| **N** | not assessed | no investigation in this round | the revision name |
| **D** | partially assessed | investigated, incomplete | what is missing |
| **V** | assessed | investigated with documented basis | pointer to the evidence |
| **U** | unknown | investigated; available evidence does not settle it | what would settle it |

**N is not U.** N describes the work; U describes the world. Writing U where N belongs claims the world is unclear when the work simply was not done.

**U is not "no".** U means the evidence does not decide; "no" is a finding.

## 3. Three levels

| Level | Question | Lifetime | Changed by |
|---|---|---|---|
| **L1 — review coverage** | what did this round actually examine? | per round | a new round (may drop freely) |
| **L2 — cumulative evidence** | what has been examined and documented across earlier rounds? | append-only | new findings; old ones stay, with a pointer |
| **L3 — current status** | what is known now, and how strongly? | running | **evidence only** |

Three consequences:

1. **L1 is local and perishable.** A round that does not repeat an investigation lowers L1 and nothing else.
2. **L2 is never deleted.** An entry may be superseded, but it stays with a pointer to what superseded it.
3. **L3 moves only on evidence.** Absence of a new review is not evidence.

## 4. Mandatory block per card

Every MCP card carries this block, and every deliverable fills it for its own scope:

```markdown
### Knowledge status — <card> <revision>, <date>

| Question | L1 this round | L2 cumulative | L3 status now |
|---|---|---|---|
| ... | N / D / V / U + revision | pointer or "—" | uavklart / forelopig / settled / falsified / inconclusive |

L1 scope: what this round actually covered.
L2 pointers: where the earlier findings live.
L3 basis: what carries the status now.
```

The block is not prose. It is a table, because every row must be checkable against a pointer.

**Vocabulary:** reuse the working memory's (`uavklart` / `forelopig` / `settled` / `falsified` / `inconclusive`). A second vocabulary drifts.

## 5. Anti-patterns the standard forbids

| Pattern | Why it is wrong | Write instead |
|---|---|---|
| "not found this round" → "does not exist" | turns N into a negative finding | "N this round; L2: see <pointer>" |
| "this round found nothing" → "the earlier finding is withdrawn" | lowers L1 and silently lowers L3 | "L1 = N; L3 unchanged, basis: <pointer>" |
| "unknown" where "not examined" belongs | asserts the world is unclear | "N (not assessed in <revision>)" |
| a conclusion not repeated is described as gone | confuses repetition with validity | show the L2 pointer |
| status without a revision name | cannot be checked | always `<revision>, <date>` |

## 6. Worked example — the correction of 2026-12-02 (Candidate D / D9a)

This is the real case the standard was written against, not a hypothetical.

A round reported the four review axes of Candidate D/D9a. It wrote "not assessed" for ONT, MAT and REG. That was a statement about **that round's coverage**. Read as a knowledge status, it silently erased earlier work on three axes.

| Axis | L1 this round | L2 cumulative | L3 status now |
|---|---|---|---|
| **ONT** | **N** | asserted by the owner to exist; **revision not cited here — unverified** | **forelopig**, unchanged by this round |
| **MAT** | **N** | asserted by the owner to exist; **revision not cited here — unverified** | **forelopig**, unchanged by this round |
| **REG** | **N** | asserted by the owner to exist; **revision not cited here — unverified** | **forelopig**, unchanged by this round |
| **EMP** | **N** | none — this axis was already unassessed before this round | **uavklart** |

The difference between the rows matters: for ONT/MAT/REG, L1 = N is new and L3 is old. For EMP, L1 = N and L3 = "uavklart" happen to agree — but they agree for different reasons, and collapsing them would hide that EMP was never assessed at all.

**Auditability caveat — this example is PARTIAL.** The L2 pointers are not filled. Morten stated on 2026-12-02 that earlier ONT/MAT/REG work exists («De tre andre aksene har tidligere arbeid som ikke skal nullstilles»), but this document does not cite their revisions, and no such source was found in the repository during the 2026-12-02 review. The claim that earlier assessments exist is therefore **an owner statement, not a verified pointer**. It is written as such above rather than filled in with a plausible-looking reference. Filling it is the next thing to do, and it needs the actual reviews.

## 7. Placement and adoption

- This belongs at **programme level**, not per artifact. Put the standard where the programme is scoped (the Gate 0 / scope card), have each artifact reference it by path, and let each card keep only its own L1/L2/L3 block.
- If a card invents a private variant of the vocabulary, the standard has already failed.
- **Producing the standard is not adopting it.** This file is a draft. It is not written into any owner's decision field, and no card's `Vedtak:` line is touched by it.
- Adoption is one line from the owner; until then this document is a proposal with a version number.

## 8. What the standard does not do

- It does not decide whether a conclusion is right — only whether it is *accounted for*.
- It does not replace falsifiers; it stops the absence of a review from being used as one.
- It does not require every round to cover everything. On the contrary: it makes it safe to cover little, as long as what was not covered is stated.

## 9. Open points

1. **Owner:** Gate 0, or a dedicated MCP-00 context? (Draft assumes Gate 0.)
2. **L2 storage:** a separate append-only file in the repo (`governance/mcp-evidensregister.jsonl`), or pointers in the cards only?
3. **Enforcement:** nothing here is machine-checked yet. A card block that is absent or unfilled is currently invisible to `efc_verify.py` and to the kanban kernel.

## 10. Application to MCP-05

MCP-05 (`t_16b31076`) carries its own block under this standard, in the card body on the `energy-flow-cosmology` board — **not** in this repository, so this document cannot verify it. Its two closing criteria are separate questions and get separate rows: the background sector and the perturbation sector. The reproducibility gap is a third row — it is an L1/L2 distinction in its own right (the BAO–CMB numbers are documented but not reproducible), and collapsing it into "verified" is the same error at a different level.

See `docs/papers/efc/EFC_Background_NoGo_Theorem/REPRODUCIBILITY.md`.
