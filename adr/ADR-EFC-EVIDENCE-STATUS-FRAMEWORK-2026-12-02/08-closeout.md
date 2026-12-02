# Closeout

**Not closed.** This package is `Proposed, pre-implementation` and stays that way until both gates below are recorded.

## Gate 1 — independent review

**Met on `e1622b01`.** Four rounds are recorded in `06-review.md`: rounds 1 and 3 returned BLOCK with six findings in total, all fixed and re-verified; rounds 2 and 4 returned APPROVE. The round-4 verdict applies to `e1622b01`; the commit that records it is the only change after that head. The ADR is therefore ready for the owner's decision, and not before it.

## Gate 2 — owner decision

Morten accepts, amends or rejects the framework. Acceptance is recorded here with date and, if amended, the exact amendment. Only then does S3 (internal application) become a candidate task; S4 (public migration) is a separate decision.

## What is already true at proposal time

- The C-track values are mapped with provenance to files that exist in this repository.
- No surface outside this directory is changed.
- The framework does not assert any new physics and does not adjudicate `2.32` versus `1.16`.

## Owner pre-approval conditions (2026-12-02)

The owner supported the direction and withheld merge approval pending five checks. Status in this revision (`83b7efb7` → this commit):

| # | Condition | Where addressed |
|---|---|---|
| 1 | Document estimator, normalisation and effective volumes for C-1 | §5.1, read from the code at `63ce0de8`; represented source mass `40.286` of declared `50`, windows of 2/7/12 (cubic) and 2/5/9 (spherical) bins |
| 2 | Separate domain-size trend from continuum convergence | §5.2: at fixed `h=1`, box, node count, boundary distance and window all change together; the spacing — the only continuum knob — does not |
| 3 | Admission criteria for all classes and for `RESOLVED`/`UNRESOLVED`, including transitions | §1 class table, §1 "Transition criteria" table, §3 rules |
| 4 | Sufficient provenance and history on every record | §2 normative schema **and** §5.3, which instantiates every field for C-1…C-5 with hashes and append-only `status_history`; E-1/E-2 carry their own history entries |
| 5 | Keep P1 falsifiable, not validated | E-2 unchanged; falsifier quoted verbatim from the paper |

No ledger, paper metadata or public surface was touched; `t_d73cba46` continues under its frozen protocol and is not affected by this revision.

## Open points for the owner

1. Whether `C-3` (`2.2895`) should be retired or kept as a provenance record once `t_d73cba46` reports.
2. Whether `PHYSICALLY VALIDATED` needs a named pre-registration artefact (a file, not just a criterion) before any claim may enter that class.
