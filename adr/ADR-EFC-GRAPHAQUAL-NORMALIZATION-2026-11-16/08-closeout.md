# Closeout

**Status:** Acceptance implementation and local verification were complete for run 862. Code/data commit `6960e31d3ba82e096acedb553438fb2d3bbd2fb3` is pushed to the existing branch/PR; its immediate readback was PR #657 OPEN/DRAFT with `verify=SUCCESS`, `mergeState=CLEAN`, `mergedAt=null`. A fresh independent review of the final exact PR head remains; no merge/landing or production effect.

**Post-landing (2026-12-02): this status paragraph is superseded.** PR #657 was independently approved on the exact head and then merged by the owner; see «Post-landing readback» at the end of this file. The rest of the closeout is kept as written at closeout time.

## Baseline findings

- Baseline commit: `e2e5a6c7fa244b6ec6182a3a4da7e46e45305c12`.
- Prior linear A/B/C/D Newton control supports the source-quadrature × observable-normalization hypothesis under an `h³` node measure; it does not prove the graph's physical measure.
- Prior nonlinear AQUAL A/B/C/D produced 1.392983 at N=21 and 1.329724 at N=31 with different windows; these are not converged or physical C estimates.
- The old N=41 KT2 archive was not substituted. A new fixed-box KT6 N=41 run completed on the same 20-unit box/common bins as N=21,31; raw outputs are preserved under `pipelines/efc/native_v2_graph/outputs/runs/kt6_fixed_box_20261116/`.

## Implementation, tests, review, PR

The Native v2 source/field/observable chain has been changed and tested. In run 862, the focused normalization suite passes 23/23 (8 SciPy sparse-CSR efficiency warnings); the full repository suite passes 1327 tests with one non-failing SyntaxWarning; schema, paper-integrity, language-delta, compile and diff gates pass. The acceptance-probe rerun reproduces the saved boundary-sensitivity and farther-window numerical profiles. Matched-window `D` results are 1.161688, 1.152630, 1.158414 for N=21,31,41, respectively. This is a numerical trend in generic standard AQUAL under the declared code-unit/node-volume convention, not a physical EFC `C` or a demonstrated continuum limit.

Independent review (round 1, `researcher`) returned **request changes** with three robustness/documentation findings (boundary treatment under-documented; silent source-mass shortfall at the boundary; ADR charter scope omission). All three were fixed in round 2. The round-2 reviewer (`researcher`, run 858) then requested the owner-added source-position, symmetry/margin-sensitivity, farther-window and status-reporting acceptance evidence; those items are now addressed by the run-862 tests/probes and this ADR update. A fresh independent review of the pushed exact head is still required. No merge/landing or production effect occurred.

## Acceptance clarification results

- Source-position contract: **Pass** — centered and interior-offset actual solves preserve the declared mass; near-shell support is rejected by the boundary guard. The actual solver now returns source-center provenance.
- Boundary semantics/symmetry: **Pass** — spherical margin-shell pin and graph-truncated cube-face behavior are documented and symmetry is regression-tested.
- Fixed-box boundary-margin sensitivity: **Pass** as generic numerical calibration, with preserved C(r), mean C, radial slope, counts/spread and timing in `kt6_acceptance_probes_20261116/kt6_acceptance_probes.json`.
- Farther-radius Deep-MOND status: **Unresolved** — a real [9,13] probe was run and preserved, but its finite-box profile and positive acceleration slope do not establish an asymptote. No tuning was performed.
- Review: round-2 requested changes are implemented; a fresh independent exact-head review remains required. PR #657 remained open/draft and unmerged at closeout time; it was merged later, after independent exact-head approval (see «Post-landing readback»).

## Residual questions

Pending: correctness of the declared graph node measure relative to fundamental EFC; relation between the corrected continuum-calibrated AQUAL solver and the DGS edge-graph model; physical `a0`/Lambda mapping; and cross-regime EFC validation. Existing downstream uses of historical `C=2.32` were not audited or changed by this task; treat them as frozen prior assumptions pending a separate evidence review, not as updated by KT6.

## Post-landing readback (2026-12-02)

Recorded after the fact, from `gh`, `git` and an executed test run. Nothing above is rewritten except the two status lines marked as superseded.

- **Merge.** PR #657 → `MERGED` at `2026-11-18T05:49:53Z`, merged by `supertedai` (owner), squash-merge commit `25d29435e14a35c5b634af7a755f3474d42dedc6` on `main`; reviewed head `1dae6a82aaa585dc7c45dfea58191fa7387681fc` (`gh pr view 657`). The merge followed Morten's explicit landing instruction, not an agent landing.
- **Independent review on the exact head.** Round-3 contract-lens review by `researcher` (run 863): **APPROVE**, no findings, exact head `1dae6a82`. Separate read-only delegation `deleg_e42ef3fa`: **APPROVE**, no findings, same head. Both are recorded in the Kanban comment thread of `t_bfded048`. `gh pr view 657` lists exactly one GitHub review, a `COMMENTED` automated review from `copilot-pull-request-reviewer`; **no GitHub approval review exists**, so the two independent approvals are thread-recorded, not PR-recorded. No conclusion is drawn about the branch-protection policy: `/branches/main/protection` reports no required reviews while `/branches/main/protection/required_pull_request_reviews` reports `required_approving_review_count: 1`, and `enforce_admins` is `false`. The merge was performed by the owner account.
- **Acceptance re-verification (2026-12-02).** On `main` `bbe78fc0a` with the canonical venv `/opt/venvs/t_123ed6d9/bin/python` and sanitised `PYTHONPATH`/`PYTHONHOME`/`PYTHONUSERBASE`: `pytest -q pipelines/efc/native_v2_graph/tests/test_physical_normalization.py` → **23 passed**, 8 SciPy `SparseEfficiencyWarning`, 76.38 s. `git diff --check e2e5a6c7 25d29435e` → 0. The merge touches 25 files, including the nine-file ADR package.
- **Open finding, not addressed by this PR.** An automated review (`copilot-pull-request-reviewer`) was submitted at `2026-11-18T05:53:00Z`, three minutes **after** the merge, recommending a change: `pipelines/efc/native_v2_graph/tests/kt6_acceptance_probes.py` (lines 56–60) writes `boundary_symmetry.status = "Pass"` unconditionally, without executing a check or reading a regression result, so a symmetry regression would still produce a passing artifact. The underlying regression test exists (`test_boundary_mask_is_symmetric_under_equivalent_cube_face_rotations`), so the claim is testable — but the artifact itself cannot fail. The file is unchanged since the merge. Status: **open**, tracked as Kanban card `t_fb2fb9cf` (blocked pending the owner's sequence); it does not alter any solver result or any number in this ADR.
- **Scope limit unchanged.** KT6 measures a generic standard-AQUAL numerical calibration in code units. It is not a physical EFC `C`, and it neither confirms nor falsifies the published `C≈2.32` of DOI 31348411.
