# Reconciliation — Addendum 01

**Cited by** ADR `ADR-EFC-EVIDENCE-STATUS-FRAMEWORK-2026-12-02`, record **C-6** (`09-records-addendum-01.md` on `main`). C-6's provenance reference resolves once this package lands. For a permanent, branch-independent pointer this file was first committed as **`881a0d0f`** on `wt/t_d73cba46`; later revisions on the same branch supersede it, and the merged `main` copy is canonical. Recorded because review `deleg_28474fdd` flagged the citation as a non-blocking gap.

**Written 2026-12-03, after partial results existed. This is NOT part of the ex-ante protocol.**

Frozen protocol: `00-PROTOCOL-FROZEN.md`, commit `9af091e4`, sha256
`4ff4a109a3a363334e3bbf659d61b5bc8b266f26ec920ae155815c561abd2bbb`, 247 lines — **unchanged**.
No tolerance, window, mask, parameter, source convention or observable is altered by this addendum.

Owner decisions implemented here (2026-12-03): keep both window interpretations, evaluate both on
identical stored data without a new solver run, record Gate A as PASS for historical reproduction,
keep T1–T4 unchanged, and record the reclaim event with its unresolved actor.

---

## A1. Timeline (UTC, measured from file mtimes and run logs)

| Time | Event |
|---|---|
| 20:22:11 | run 966 claims the card (`researcher`, max_runtime 10 800 s) |
| 20:37:24 | Gate B driver starts |
| 20:39:54 – 20:40:04 | N=21 cells written: face/edge × normalized/legacy_continuum |
| 20:41:36 | `matrix_face_N31.json` written |
| **20:41:53** | **worker reclaimed with `manual_reclaim lock=Hermes:3140647`, `terminated: true`, `sigkill: false` (SIGTERM)** |
| 20:43:02 | `matrix_edge_N31.json` — **after the worker was gone** |
| 20:51:40 | `matrix_face_N41.json` — after |
| 20:59:57 | `matrix_edge_N41.json`, `matrix/manifest.json`, `matrix_run4.log` — after |
| 21:08:32 | Gate B result + manifest written — after |

**Finding A1:** the solver child survived the worker's SIGTERM and continued for 27 minutes.
Results produced after 20:41:53 were written by an orphaned process whose parent worker no longer existed.
This is why the cell set is larger than the first rescue snapshot (taken 20:56) suggested.

## A2. Provenance gap: `manifest.json` is overwritten per invocation

`matrix/manifest.json` was rewritten at 20:59:57 by the final invocation. The manifests of the four
earlier invocations are gone; only their logs survive (`matrix_run.log`, `run2`…`run5`). The
cell-to-invocation mapping below is therefore **reconstructed**, and where the evidence does not
decide it, the cell is marked `GAP`.

| Invocation log | Cells (from log) | Exit | Reconstructed attribution |
|---|---|---|---|
| `matrix_run.log` | N=21 edge, N=21 face, N=31 edge (no `src` field in log) | **143** | superseded; early harness version |
| `matrix_run2.log` | N=21 edge, N=21 face (`normalized`) | **143** | superseded |
| `matrix_run3.log` | N=21 edge, N=21 face (`legacy_continuum`) | 0 | files at 20:39:57 / 20:40:04 |
| `matrix_run4.log` | N=21 face+edge, N=31 face+edge, N=41 face, N=41 edge (`normalized`) | 0 | N=21 at 20:39:54/20:40:00; N=31 at 20:41:36/20:43:02; N=41 at 20:51:40/20:59:57 |
| `matrix_run5.log` | N=21 face+edge (`legacy_continuum`) | 0 | re-run of the same two cells; produced identical values to run3 (deterministic) |

`GAP`: which invocation wrote `matrix_face_N31.json` cannot be decided from the surviving logs
(run4's log line for it exists, but run4's log was itself rewritten at 20:59:57). The file's mtime
(20:41:36) places it before the reclaim, so it is a worker-era product; that is the strongest
statement the evidence supports.

## A3. Window interpretation — both evaluated, no new solver call

Protocol §6 text: common window `W = [5.0, 7.5]` (bins 5.5, 6.5, 7.5).
Harness default: `--window 5.0 8.0`, with the comment that the half-open interval reproduces the same
three bins. With strict `r < r_max`, the literal protocol text selects **two** bins; the harness
selects **three**.

Both are computed from the stored per-bin values in the existing JSONs — no solver run, no field re-read.

| Cell (N, operator, source, mask) | O2 strict (5.5, 6.5) | O2 inclusive (5.5, 6.5, 7.5) | Δ | O1 strict | O1 inclusive | Δ |
|---|---|---|---|---|---|---|
| 21, edge, normalized, cubic | 1.3930 | 1.3805 | +0.91 % | 2.7860 | 2.7610 | +0.91 % |
| 31, edge, normalized, cubic | 1.3862 | 1.3763 | +0.72 % | 2.7724 | 2.7526 | +0.72 % |
| 41, edge, normalized, cubic | 1.3961 | 1.3825 | +0.98 % | 2.7922 | 2.7649 | +0.99 % |
| 21, face, normalized, cubic | 1.2011 | 1.1783 | +1.93 % | 2.4021 | 2.3566 | +1.93 % |
| 31, face, normalized, cubic | 1.1925 | 1.1716 | +1.78 % | 2.3850 | 2.3431 | +1.79 % |
| 41, face, normalized, cubic | 1.2011 | 1.1758 | +2.15 % | 2.4022 | 2.3516 | +2.15 % |
| 21, edge, legacy_continuum, cubic | 1.2216 | 1.2143 | +0.60 % | 2.4431 | 2.4287 | +0.59 % |
| 21, face, legacy_continuum, cubic | 1.0424 | 1.0265 | +1.55 % | 2.0848 | 2.0530 | +1.55 % |

**T1 consequence:** under the strict reading the window holds 2 bins and T1's own rule
("`UNRESOLVED` if … the window holds fewer than 3 occupied bins") applies to every cell.
Under the inclusive reading the gate is evaluable. Neither interpretation is chosen here on the
basis of its result. The window sensitivity (0.6–2.2 %) is small relative to the operator gap
(below), but it is recorded, not absorbed.

## A4. The geometry axis is inert in the common window

Every cubic/sphere pair in the table above (and in all 24 stored cell-mask combinations) has
**identical** C to four decimals. The reason is structural: `W ⊂ {r < 8}` at every N, so the
sphere mask — which only removes nodes outside `R_s = 8` — selects exactly the same nodes as the
cubic mask inside the window.

**Consequence:** the headline 2×2 collapses to 2 operators × 1 geometry. T3 (geometry robustness,
`|C_A − C_B|/C_A ≤ 0.05`) passes trivially at 0.00 % and carries no information. Geometry can only
be tested on mask-native wider windows, which the protocol already classifies as secondary and
non-substitutable. This is a design consequence to be stated in the report, not a defect in the runs.

## A5. Gate results (from the stored artifacts)

**Gate A — KT2 reproduction: PASS.**
Pinned legacy code at `63ce0de8`, same frozen inputs. Deviation from the frozen JSON:

| N | rerun cubic | frozen cubic | abs. diff |
|---|---|---|---|
| 21 | 2.44311536814994 | 2.4431153681499387 | ~1e-15 |
| 31 | 2.3544985464922945 | 2.3544985464922923 | ~2e-15 |
| 41 | 2.3198280825101283 | 2.3198280825101265 | ~2e-15 |

Both tolerances pass (≤1e-6 vs frozen JSON; ≤0.005 vs published table). Wall time 612.9 s.

**Gate B — KT6 reproduction: PASS.**
Variant D (`normalized source, corrected observable`):

| N | rerun | KT6 frozen | abs. diff |
|---|---|---|---|
| 21 | 1.1616880176280118 | 1.161688 | ~2e-8 |
| 31 | 1.1526296317203224 | 1.152630 | ~4e-7 |
| 41 | 1.158413725202349 | 1.158414 | ~3e-7 |

Within the ≤1e-6 gate. Wall time per N: 69.4 / 378.7 / 1419.5 s.

**Reading:** both historical numbers are reproducible from their own code and inputs. That settles
provenance for the two numbers; it does not tell us what either number physically means, and it does
not adjudicate `2.32` against `1.16`.

## A6. Missing and aborted runs (as of this addendum)

- **Never run:** `legacy_continuum` source at N=31 and N=41 (all operators, both masks).
- **Aborted with exit=143:** `matrix_run.log`, `matrix_run2.log` (superseded; their cells were
  re-run and the retained files are from later invocations).
- **Orphan-written:** N=31 edge, N=41 face, N=41 edge, and the whole Gate B set were written after
  the worker was reclaimed (A1).
- **Not attempted:** `C_closure` at mask-native wider windows; `C_screen` outside `W`.

## A7. Reclaim event — infrastructure finding

- Mechanism: `reclaim_task()` reached through the CLI path (`kanban.py:609`), which writes
  `manual_reclaim` **without a reason**; `reassign_task` would have written `manual_reclaim: reassign`.
  So the call was an operator-style `hermes kanban reclaim t_d73cba46`, not a dispatcher path.
- Actor: **not identified**. No shell-history entry, no `actions.jsonl` entry, no cron/script match,
  no gateway log line. Recorded as an open infrastructure defect, not an EFC result.
- No OOM evidence; run duration 19 m 42 s against a 10 800 s limit.
- Effect: the worker died but its solver children did not; they wrote results for 27 more minutes
  and overwrote `matrix/manifest.json` in the process.

**Hard gate before any new solver call:**
1. per-invocation manifest file `manifest_<utc>.json`, never overwritten;
2. solver launched detached from the worker lifecycle (`setsid`/`nohup`) with incremental writes,
   and the launcher records the child PID so a reclaim can terminate the group;
3. a heartbeat during long solves;
4. no operator reclaim without a recorded reason.

## A8. Frozen raw set (sha256)

Worktree snapshot at the time of this addendum. The 20:56 rescue copy at
`/opt/agent-work/rescue/t_d73cba46-20261202-2056/` is an **earlier generation** and differs for the
files written after the reclaim (see A1).

| File | sha256 |
|---|---|
| `matrix/matrix_face_N21.json` | `fbe982c59e42fc9124bf573296c6a1ffe94cf46c2f4f52ebe32926e33bf91787` |
| `matrix/matrix_edge_N21.json` | `75261659f626488418f282f986096a9b1888cd2257a2aeca3a7ed92840152cca` |
| `matrix/matrix_face_legacy_continuum_N21.json` | `c4ee05e54804d7c0e667e917196acee015f07dc1d9d96cda10434dc727a53dcc` |
| `matrix/matrix_edge_legacy_continuum_N21.json` | `411f6eb09a9a12bc18d136b0a4323e1f2737a01009838fa12568c82fd3712545` |
| `matrix/matrix_face_N31.json` | `3c1b31ab426c6c59e633ba622b32f281e8c04e4f71908297cd33c0d1b294bd54` |
| `matrix/matrix_edge_N31.json` | `729ff1928517164358354dccd8888d7f1da169d44b9c6cc632072264680e0767` |
| `matrix/matrix_face_N41.json` | `7a94fddc6598fc67b3958d5a8e703fe9840b3aca957a5014e388babd03eefc32` |
| `matrix/matrix_edge_N41.json` | `dc8faee75b0e685b63c3c238335a1d682dc5702eacf7fd8a93077d89f5943fdb` |
| `matrix/manifest.json` | `210055c44fcb2724ed714bd934ba0b66494124b31f9dfa40fd45780cf05cd385` |
| `matrix/field_face_N21.npz` | `adff02099d03709b52b499e6fcc790df6c1134d30c6069ed869fe0b995c68753` |
| `matrix/field_edge_N21.npz` | `eb41f335bbde7a5cb2835a51e92baace60a1326c394907b55e2773b521632679` |
| `matrix/field_face_N31.npz` | `a464f2c9726088e0e3540610a42d9069e7217b217a601c10d82646901184478b` |
| `matrix/field_edge_N31.npz` | `9ee10c7fa5afb6226b4de702bbf018685e48d63493dcebe109a298ae2dbbe9e1` |
| `matrix/field_face_N41.npz` | `c7386c5db8bc87daec7646a0ece6fbaefba1277fddef2be70dadccb6ac4009e3` |
| `matrix/field_edge_N41.npz` | `ff43ea5f74fddc1ee8f4fc90b0604f02c938918bf2dee9b88833d0591b11a1cb` |
| `matrix/field_face_legacy_continuum_N21.npz` | `e0dc9ce2ccb23c804d2b87e0d10b5c47b3b7c7a2a7a6a1c7b9361e7dc5b1d1bc` |
| `matrix/field_edge_legacy_continuum_N21.npz` | `c55dd075443b996d2d98ca5890d666e93c13704f7a16f4c7b874b3406697e7b2` |
| `gateA_kt2_repro/kt2_C_convergence.json` | `c9ec5b5ed89ae8aa39df349ec172c6aa082bef30a5fc605484753f0bea1df7a8` |
| `gateA_kt2_repro/run.log` | `6ba25d498dff99900be1c141a82f7d171660d5e1690d219b552190e7d352b446` |
| `gateA_kt2_repro/environment.json` | `5b9da802d929bcc05ffaf7e08b673e200a444ca96d41c7b06bb0a99108193123` |
| `gateB_kt6/kt6_physical_normalization.json` | `6dbfbae2bc80844f92100bc4953ea23515876732efb08ebdc7dfd8406eb4ea9c` |
| `gateB_kt6/gateB_manifest.json` | `0de3bf2c5a879b822ea720099e83b04ed2ed364901045486cb2ed63880a59940` |
| `gateB_kt6/run.log` | `83b56629cf15faa81d630ae3924a707bfd138d01a34ed66fd6c525ec1b97b5f4` |
| `matrix_run.log` | `f80d3b959edcd605a884913011e42d2d6ee8e8abd377540fc3a810855b64af44` |
| `matrix_run2.log` | `d9e6fcf55736f9ea2c5c984a5781aefdd3443f615dd38bea84b774ace2e7ebaa` |
| `matrix_run3.log` | `3f9128356009a0dc42d08484a67dbfdf7548e9c8a887237267fdc37fc9c3f455` |
| `matrix_run4.log` | `f4342c8077d691133232df17adbb71ba7119b3fc5454be12d4e294ec5ccb7787` |
| `matrix_run5.log` | `04e77181cd28810319ca54f640d8e2cae091a3169fea1ce5540d0471612676ab` |
| `posthoc.json` | `3ad0aa46dbd04de25ae5ef346b1d43060359fb58c3a854cca4dc077defcbc02b` |

A second generation of these files exists in the worktree after the addendum is committed; from that
point the above table is the **pre-addendum** snapshot and new files must use new names.

## A9. Unchanged

T1, T2, T3, T4, the 2×2 design, the masks, the window definition (both readings stand), the source
conventions, `a0`, `M`, `G_eff`, `r_source`, box, boundary margin, damping, tolerances and the four
C definitions are exactly as frozen. No parameter was tuned. T4 remains **UNRESOLVED — no executable
Λ-locked implementation**; it is neither PASS nor FAIL.

## A10. What this addendum does not do

It does not adjudicate `2.32` vs `1.16`, does not promote the structural or physical C claims,
does not authorise a DOI, ledger or public-status change, and does not run anything.
