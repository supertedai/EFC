# Verification

## What was checked for this ADR

| Check | Method | Result |
|---|---|---|
| Every quoted number exists in the tree | Read each file directly: `kt2_C_convergence.json` (run `20260216_173103`), `kt6_fixed_box_20261116/manifest.json`, `docs/validation-ledger/index.md`, `…/Discrete_Entropic_Gravity…/README.md`, `…/lcdm_special_case_data.json` | Values match the sources as cited |
| KT6 self-description | `manifest.json` fields `status` and `model`; ADR-EFC-GRAPHAQUAL `08-closeout.md:14` | Quoted verbatim; no strengthening |
| λCDM examples keep their type | `lcdm_special_case_data.json:92` (PASS label) vs `README.md:25` (P1 prediction with falsifier) | Recorded as two different kinds of statement; P1's falsifier preserved verbatim |
| Diff scope | `git diff --stat origin/main` | Only `adr/ADR-EFC-EVIDENCE-STATUS-FRAMEWORK-2026-12-02/` |
| Repository gates | `efc_verify.py`, `efc_spraakvakt.py --referanse origin/main`, `git diff --check` | Recorded in the PR body with exit status |
| Independent review | Separate reviewer on the exact head | See `06-review.md` |

## What would show the framework is not fit for purpose

- Two claims in the pilot need different vocabularies → the vocabulary is too narrow.
- A record cannot be written without inventing a fifth axis → the axes are wrong.
- Applying the framework requires rewriting historical text rather than appending → the additive rule fails.
- `2.32` and `1.16` still get compared as one series after mapping → the dimensions are not doing work.

## Not verified here

The framework says nothing about whether any C value is correct. That question belongs to `t_d73cba46`, and its result may change a record's class or resolution — which is the intended behaviour, not a defect of the framework.
