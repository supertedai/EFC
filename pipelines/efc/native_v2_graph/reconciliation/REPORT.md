# Reconciliation report — published DOI `10.6084/m9.figshare.31348411` (Graph-AQUAL) vs KT6

**Card:** `t_d73cba46` · **Status:** evidence package for the owner's MCP-02 decision.
This report creates no DOI, edits no DOI package, changes no validation-ledger or public
status, and is not merged. Human landing word is separate.

| Object | Pin |
|---|---|
| Frozen protocol | `00-PROTOCOL-FROZEN.md`, commit `9af091e4`, sha256 `4ff4a109…bd2bbb`, 247 lines |
| Addendum 01 | `00-PROTOCOL-ADDENDUM-01.md`, first committed `881a0d0f`, C-6 pin added in `3847075b` |
| Frozen decomposition factors | `02-DECOMPOSITION-FACTORS-FROZEN.md`, commit `02367462` |
| Frozen K(h) prediction | `03-KH-HYPOTHESIS-FROZEN.md`, commit `0f4acabf` (`20:01:06Z`) |
| Lifecycle proof | commit `a3cea070`; `harness/lifecycle_check.py`, `tests/test_lifecycle.py` |
| Published artifact | DOI `31348411`, v1, 2026-02-16, one file (PDF 205 203 B), sha256 `558a6604…a64` |
| KT2 producer | commit `63ce0de8`; solver `82e15f4b…`, runner `84049f06…`, operator `72c118ce…` |
| KT6 producer | PR #657 merge `25d29435` (ancestor of HEAD) |
| This run | worker pid 3825631 / solver pgid 3825770, `2026-12-03T19:52:16Z` → `20:12:54Z` |

---

## 0. Answer in one paragraph

Both historical numbers reproduce from their own code and frozen inputs: Gate A (KT2) to
~1e-15 against the frozen JSON for both masks, and within the 0.005 tolerance against the
published table for cubic (all N) and sphere N=41 — with a pre-existing code-vs-paper-table
discrepancy at sphere N=21 (+0.010) and N=31 (+0.017), recorded as an artifact finding, not a
reproduction failure (§5.5). Gate B (KT6) to ≤4e-7. The two formulations are **not the same model**: the DOI's
edge-directional weight has an anisotropic per-axis continuum limit, KT6's full-vector face
weight has the isotropic AQUAL limit, and the two coincide only in the Newtonian limit or on
axis-degenerate fields. The measured operator gap is 15–18 % depending on which denominator
and window are used; the operator regularity is **numerically supported** at a mean of
**17.73 %** over the six face-relative, inclusive-window pairs (range 1.14 pp), not a
structural invariant. The frozen N=21 factor decomposition is an arithmetic identity there and
a **failed blind generalisation** at N=31/41 (+9.04 % / +9.68 % of the measured value; the
frozen factors are not refitted). The separate `K(h) ≈ 1/√f_h` hypothesis is
**`NUMERICALLY VERIFIED / UNRESOLVED`** (one prospective point, +0.65 %). The arm is
**`NOT COMPARABLE BY DESIGN`** to the pinned KT2 series for N>21 (fixed-domain refinement vs
growing domain). `C` is not shown to be a structural EFC constant, geometry robustness is
**unresolved**, the Λ-locked chain is **unresolved** on both sides, and physical EFC-C
validation is **not established**.

**Disposition proposed to the owner:**
`MCP-02: COMPLETED / FROZEN — numerisk reconciliation gjennomført, delvis forklaring etablert, strukturell og fysisk ekvivalens fortsatt uavklart.`

---

## 1. What was run, and the integrity of what came out

### 1.1 Command (only the four missing cells)

```
env -u PYTHONPATH /opt/venvs/t_123ed6d9/bin/python \
  pipelines/efc/native_v2_graph/reconciliation/harness/controlled_matrix.py \
  --out .recon/raw/matrix --N 31 41 --modes edge face \
  --source-modes legacy_continuum --dump-field --label matrix_legacy_hi
```

The worker launched the solver in its own process group after the lifecycle test had passed
(card comment 2026-12-03; commit `a3cea070`). Per-iteration JSONL journals were written as
incremental evidence and heartbeat. No parameter, tolerance, window, mask or factor was
changed before, during or after the run.

| Cell | written (UTC) | iterations | converged | final change | wall |
|---|---|---|---|---|---|
| edge / legacy / N=31 | 19:53 | 13 | True | 9.51e-05 | 95.3 s |
| face / legacy / N=31 | 19:54 | 14 | True | 6.62e-05 | 103.0 s |
| edge / legacy / N=41 | 20:04:27 | 13 | True | 8.70e-05 | 520.8 s |
| face / legacy / N=41 | 20:12:54 | 13 | True | 8.64e-05 | 514.5 s |

### 1.2 Integrity (recomputed here, not inherited)

All **12** matrix cells exist, parse, carry 13 radial bins and 22–23 KB, and record
`converged=True`. SHA-256 prefixes (first 12 hex) match the operator's independent readback:

| source | operator | N=21 | N=31 | N=41 |
|---|---|---|---|---|
| normalized | edge | `75261659f626` | `729ff1928517` | `dc8faee75b0e` |
| legacy | edge | `411f6eb09a9a` | `0b17f06fe190` | `0c8a72c697ab` |
| normalized | face | `fbe982c59e42` | `3c1b31ab426c` | `7a94fddc6598` |
| legacy | face | `c4ee05e54804` | `cc2cc59deb5c` | `4ce551d74dfe` |

Full list: `raw/SHA256SUMS`. It contains 34 payload entries and deliberately excludes the manifest itself (a self-entry cannot remain valid after the manifest is written). From `reconciliation/raw/`, `sha256sum -c SHA256SUMS` exits 0; independent review must repeat this check rather than inherit it.

### 1.3 Process exit status — a separate technical failure

Numerically and artifact-wise the run is complete. The **process** did not exit cleanly:
after both N=41 cells were written and the per-invocation manifest was closed, the solver
aborted at interpreter shutdown with

```
Fatal Python error: _enter_buffered_busy: could not acquire lock for
<_io.BufferedReader name='<stdin>'> at interpreter shutdown, possibly due to daemon threads
```

`solver_exit = -6` (SIGABRT), worker exit 250, `group_empty_after = true`. Cause: the
parent-pipe watchdog is a daemon thread blocked on `sys.stdin.buffer`; at finalisation the
interpreter cannot acquire that buffered lock. It is a **known shutdown race in the lifecycle
mechanism**, not a solver error, not an orphan process, and not data loss. Three things are
kept separate here:

1. **numerical convergence:** `conv=True`, 13/13/13/13 iterations (above);
2. **artifact integrity:** 12/12 cells parse and hash-match (§1.2);
3. **process exit status:** non-zero (SIGABRT) — recorded, not glossed.

Proposed fix, **not implemented now** (owner: no fix, no new runs): read the watchdog with
`os.read(sys.stdin.fileno(), 1)` instead of a `BufferedReader`, or stop/join the watchdog
before `main()` returns. Until then every clean-completion run of this harness will exit
non-zero.

---

## 2. Field equations, side by side

Symbols: `h` = lattice spacing (the paper's `a`), `μ(x)=x/√(1+x²)`, `a0` = MOND scale,
`G = G_eff`, `Φ` = potential, `ρ` = source density. Dimensionless code units throughout; no SI
mapping is asserted.

| | DOI `31348411` (paper eq. 3–6; legacy kernel) | KT6 (merged kernel) |
|---|---|---|
| constitutive argument | `w_ij = μ(\|Φ_i − Φ_j\| / (a0·h))` — **edge-directional** difference | `w_ij = μ(\|½(∇Φ_i + ∇Φ_j)\| / a0)` — **full-vector** face gradient, `∇Φ` centered |
| flux through a face | `w_ij (Φ_j − Φ_i)/h · h² = w_ij (Φ_j − Φ_i) h` | identical |
| field equation | paper: `Σ_{j~i} w_ij (Φ_j − Φ_i) = 4πG ρ_i` (no cell measure); legacy code: `LΦ = +4πG ρ` with `L = D−A` | `Σ_{j~i} w_ij (Φ_j − Φ_i) = −4πG ρ_i h²` |
| source measure | `4πG M/V_sph` on `r<2` nodes (`V_sph=4πr_s³/3`), **no `h³`** | `ρ_i = M·f_h/(n_src h³)`, `f_h = n_src h³/V_sph`; `Σρ h³ = M·f_h` exactly |
| Dirichlet rows | `Φ=0` on `r > r_max − 1.5h`; outer cube faces truncated, not pinned | identical |
| iteration | damped Picard 0.3, `‖ΔΦ‖∞/‖Φ‖∞ < 1e-4`, linear-Poisson init | identical |
| observable | `g_legacy = Σ_j (Φ_i−Φ_j)(r_j−r_i)/\|r_j−r_i\|²` | `g_center = \|∇Φ\|` |
| reported quantity | `C = g/√(a0 g_N)`, `g_N = GM/r²` | same formula |

The sign difference between the paper's written equation and both code paths is immaterial
for `C`, which uses magnitudes; the **`h²` factor is not**: the unscaled graph Laplacian
satisfies `LΦ ≈ −h²∇²Φ`, so the consistent graph statement carries `h²`, which the paper omits
and the legacy run hides at `h = 1`. At `h = 1` the paper's missing `h²` and the
non-cell-normalised source do **not** cancel: the discrete source represents
`n_src·h³/V_sph = 0.805722` of the declared `M`, while `g_N` in the denominator uses the full
`M`. That is a convention fact, not an error in the published number's arithmetic.

### 2.1 Continuum limits (`h → 0`)

The leading-order edge argument is a flux difference, so the nonlinear edge weight must be
expanded together with the edge difference. Writing `s_a = |∂_aΦ|/a0` and assuming
`∂_aΦ ≠ 0` for the expanded form,

```
edge:  Σ_{j~i} w_ij (Φ_j − Φ_i)
    = h² Σ_a ∂_a[ μ(s_a) ∂_aΦ ] + O(h⁴)
    = h² Σ_a [ μ(s_a) + s_a μ'(s_a) ] ∂_a²Φ + O(h⁴)       (E)
face:  Σ_{j~i} w_ij (Φ_j − Φ_i)
    = h² ∇·[ μ(|∇Φ|/a0) ∇Φ ] + O(h⁴)                       (F)
```

The first equality in `(E)` is the general form; the second is its local scalar expansion
away from zero-gradient points. Thus `(E)` is anisotropic in generic multi-axis fields: each
axis differentiates its own nonlinear flux, whereas `(F)` differentiates an isotropic
full-vector flux. In the deep-MOND limit, `(E)` has the edge-law form
`Σ_a ∂_a(|∂_aΦ|∂_aΦ) = 4πG a0 ρ` (up to the sign convention below), not
`∇·(|∇Φ|∇Φ) = 4πG a0 ρ`.

The equality claim is deliberately weaker than an `iff`: the two operators generally differ
for multi-axis fields, including a spherical field, but coincide in the Newtonian constant-`μ`
limit and for a 1-D/plane-symmetric field `Φ=f(x)` (where only one flux component is nonzero).
Special additional fields may also coincide; no exhaustive equality classification is asserted.

**Sign and `h²` convention.** Throughout this section, `S_i = Σ_{j~i}w_ij(Φ_j−Φ_i)`
is the negative of `LΦ` for `L=D−A`. With the solver's convention, `S_i = −4πGρ_i h²`
(and hence the continuum equation is `∇·(...) = −4πGρ`); reversing the potential sign
`Φ→−Φ` gives the equivalent `+4πGρ` convention used in the displayed deep-MOND shorthand
above. The paper prints `S_i = +4πGρ_i` without an `h²` factor, while its legacy code uses
`LΦ=+4πGρ`; the consistent finite-volume scaling is the solver form with `h²`. This
sign choice does not affect the magnitude-based `C`, but the `h²` factor and source measure do.

**Consequence:** the corrected edge law and `(F)` are different nonlinear continuum operators
for generic multi-axis fields; they therefore do **not** establish a shared continuum limit.
This is a derivation, not a fit, and it is the basis of the classification in §9.

---

## 3. Configuration audit — the N-axis is not a shared experiment

Full detail with file and line: `04-CONFIG-AUDIT.md`. The essential rows:

| Property | Pinned KT2 `63ce0de8` | Arm | Evidence |
|---|---|---|---|
| spacing | `1.0` fixed | `h = 20/(N−1)` | `kt2_C_convergence.py:47` → `solver.py:45-46,57`; `graph.py:10`; arm `:468,473` |
| domain | `(N−1)h` = **20 / 30 / 40** | **20 / 20 / 20** | consequence |
| C window | `(max(r_mond,5), N//2−3)` = **(5,7)/(5,12)/(5,17)** | **(5,8)**, strict **(5,7.5)** | `kt2:55-56`; arm `:471` |
| sphere mask | `(N−1)·0.5·0.8` = 8/12/16 | 8.0 fixed | `kt2:63-64`; arm `:502` |
| source | `multi_source_density` → `4πG M/V_sph` on `r<2`, no `h³` | `ρ = M·f_h/(n_src h³)`, `f_h = n_src h³/V_sph` | `solver.py:69` → `fields.py:31-45`; arm `:222,484-489` |
| represented mass | 0.805722 M at every N | 0.805722 / 0.928404 / 0.936279 M | raw `unsampled_node_mass_fraction_f_h` |

At `N=21` (`h=1`, domain 20, `R_s=8`, `f_h=0.805722`, window `(5,7)` = strict bins 5.5/6.5)
the two are the **same experiment**, which is why the arm reproduces `2.443115` exactly. At
N>21 spacing, domain, window and represented mass differ at once. The arm's
`legacy_continuum` label names a **density convention**, not the pinned run's
discretisation. Hence: **`NOT COMPARABLE BY DESIGN`** for N>21, and the +12.5 % N=31
difference is not a reproduction failure.

The arm's N-axis is therefore a **refinement study at fixed physical domain**
(`h = 20/(N−1)`); every matrix number and the operator gap below hold under refinement at
fixed domain, not under domain growth.

---

## 4. The 2×2×2 matrix, and the four `C` quantities

`C` below is always the protocol's dimensionless ratio `g/√(a0 G M/r²)`, window-mean of the
per-bin volume-weighted (`∝1/r²`) mean. Both windows are reported because the protocol text
`[5.0, 7.5)` selects **two** bins while the harness default `[5.0, 8.0)` selects three; both
were evaluated on identical stored data, with no solver re-run.

### 4.1 Primary window `[5.0, 7.5)` — bins 5.5, 6.5

| N | operator | source | mask | O1 (legacy) | O2 (centered) |
|---|---|---|---|---|---|
| 21 | edge | normalized | cubic = sphere | 2.785966 | 1.392983 |
| 21 | face | normalized | cubic = sphere | 2.402141 | 1.201071 |
| 21 | edge | legacy-continuum | cubic = sphere | **2.443115** | 1.221558 |
| 21 | face | legacy-continuum | cubic = sphere | 2.084833 | 1.042417 |
| 31 | edge | normalized | cubic = sphere | 2.772365 | 1.386182 |
| 31 | face | normalized | cubic = sphere | 2.384975 | 1.192488 |
| 31 | edge | legacy-continuum | cubic = sphere | 2.648995 | 1.324497 |
| 31 | face | legacy-continuum | cubic = sphere | 2.270207 | 1.135103 |
| 41 | edge | normalized | cubic = sphere | 2.792185 | 1.396093 |
| 41 | face | normalized | cubic = sphere | 2.402166 | 1.201083 |
| 41 | edge | legacy-continuum | cubic = sphere | 2.681638 | 1.340819 |
| 41 | face | legacy-continuum | cubic = sphere | 2.299175 | 1.149588 |

### 4.2 Secondary window `[5.0, 8.0)` — bins 5.5, 6.5, 7.5

| N | operator | source | O1 (legacy) | O2 (centered) |
|---|---|---|---|---|
| 21 | edge | normalized | 2.760992 | 1.380496 |
| 21 | face | normalized | 2.356617 | 1.178308 |
| 21 | edge | legacy-continuum | 2.428661 | 1.214331 |
| 21 | face | legacy-continuum | 2.052999 | 1.026500 |
| 31 | edge | normalized | 2.752597 | 1.376298 |
| 31 | face | normalized | 2.343106 | 1.171553 |
| 31 | edge | legacy-continuum | 2.633007 | 1.316503 |
| 31 | face | legacy-continuum | 2.233321 | 1.116660 |
| 41 | edge | normalized | 2.764914 | 1.382457 |
| 41 | face | normalized | 2.351562 | 1.175781 |
| 41 | edge | legacy-continuum | 2.658086 | 1.329043 |
| 41 | face | legacy-continuum | 2.253397 | 1.126698 |

The cubic and sphere columns are identical to four decimals for **every** cell (24/24
comparisons): inside `W`, `r < 8 = R_s` at every N, so the sphere mask removes no node the
cubic mask keeps. **The headline 2×2 collapses to 2 operators × 1 geometry.**

### 4.3 The four separately defined `C` quantities

| Symbol | Operational formula | Provenance | Value |
|---|---|---|---|
| `C_GA,edge` | `mean_W[g_legacy/√(a0 G M/r²)]`, edge-μ, legacy source, O1 | published table + frozen run `20260216_173103` (reproduced, Gate A) | 2.443 / 2.354 / 2.320 (published, growing domain). Arm at N=21 (same config): **2.443115**. Arm N=31/41 (fixed domain, *different experiment*): 2.648995 / 2.681638 |
| `C_KT6,face` | `mean_W[g_center/√(a0 G M/r²)]`, face-μ, normalized source, variant D | KT6 frozen raw `outputs/runs/kt6_fixed_box_20261116` (reproduced, Gate B) | 1.161688 / 1.152630 / 1.158414. Arm over KT6's own window `(5,9)`: identical to 1e-6; over `(5,8)`: 1.178308 / 1.171553 / 1.175781 |
| `C_screen` | `mean_W[g_r/√(a0 G M/r²)]`, `g_r = −g_vec·r̂` (O2 vectors) | this card's matrix | 0.978–0.995 × the magnitude `C` (profile tables §6.1–§6.3); edge lower than face |
| `C_closure` | `mean_W[(F(r)/4πr²)/√(a0 G M/r²)]`, `F` = Gauss flux through the shell | this card's matrix | `= f_h·(r_mond/r)` measured: **0.7816** normalized; 0.6298 / 0.7257 / 0.7318 legacy — **identical for edge and face** |

`C_closure` is a flux/mass bookkeeping check, not a constitutive-law probe: because the shell
encloses the whole source, `F/(4πGM)` is `1.00000` (normalized) or exactly `f_h` (legacy),
independent of the operator. It confirms the source measure and Gauss closure and nothing
about the two `μ` laws. `C_screen` and the magnitude `C` differ by 0.5 % (face) to 2.2 %
(edge), i.e. the edge row carries more non-radial field.

---

## 5. Gates

Verdicts use the protocol's own rules. Nothing was relaxed after seeing a result.

### 5.1 T1 — numerical convergence

*Rule (frozen):* `|C41−C31|/|C41| ≤ 0.025` **and** successive differences shrink;
`UNRESOLVED` if the window holds fewer than 3 occupied bins.

**Primary (strict) window:** holds 2 bins for every row ⇒ **`UNRESOLVED`** by the protocol's
own rule, for all 16 row/mask/observable combinations. This is a design consequence of the
protocol text, not a result.

**Secondary (inclusive) window** (3 bins):

| row | C21 | C31 | C41 | rel(41,31) | successive shrink | verdict |
|---|---|---|---|---|---|---|
| edge / normalized / O2 | 1.380496 | 1.376298 | 1.382457 | 0.45 % | **no** (0.00616 > 0.00420) | **FAIL** |
| face / normalized / O2 | 1.178308 | 1.171553 | 1.175781 | 0.36 % | yes | **PASS** |
| edge / legacy / O2 | 1.214331 | 1.316503 | 1.329043 | 0.94 % | yes | PASS* |
| face / legacy / O2 | 1.026500 | 1.116660 | 1.126698 | 0.89 % | yes | PASS* |

\* The legacy rows are **confounded**: their represented mass is `M·f_h` with `f_h`
*itself* a function of `h`, so the series is not "fixed model, resolution varies" as T1
requires. The clean rows are the normalized ones. The edge-normalized failure is only the
monotone-shrink clause (the values wiggle by ~0.3 %); the 2.5 % bound is met at 0.45 %. Both
statements stand together.

### 5.2 T2 — operator robustness

*Rule (frozen):* at N=41, same mask and observable, `C_face < C_edge` and
`|C_edge−C_face|/C_edge ∈ [0.13, 0.50]`.

| source | mask | observable | C_edge | C_face | gap (edge-relative) | verdict |
|---|---|---|---|---|---|---|
| normalized | cubic/sphere | O1, O2 | 2.792185 / 1.396093 | 2.402166 / 1.201083 | **13.97 %** | **PASS** |
| legacy | cubic/sphere | O1, O2 | 2.681638 / 1.340819 | 2.299175 / 1.149588 | **14.26 %** | **PASS** |

Ordering holds and the gap sits inside the (deliberately wide) band, near its lower bound.

### 5.3 T3 — geometry robustness

*Rule:* `|C_A−C_B|/C_A ≤ 0.05` at N=41, fixed operator.

**Formal verdict: `PASS`, 0.00 %** (all four operator/source pairs). **Scientific information
value: `NON-DISCRIMINATING`** — `W` lies inside both masks, so the two columns select the same
nodes. **Geometry dependence: `UNRESOLVED`.** The PASS must not be cited as positive evidence
of geometric robustness.

### 5.4 T4 — physical consistency with the Λ-locked chain

**`UNRESOLVED`.** No executable Λ-locked implementation exists on either side: the DOI package
defines `lambda_screening.bulk_entropic_term` but calls it nowhere, the legacy KT2 runner solves
the pure AQUAL closure, and KT6 states explicitly "generic standard AQUAL; not Λ-locked EFC
validation". The chain `source → discrete operator → entropic response → Λ-lock → observable →
C` is broken at the Λ stage in both rows. **Neither number in this report is the full
published Λ-locked model.**

### 5.5 Gate A — KT2 reproduction from its own method and inputs

*Rule (frozen §7):* two tolerances, reported **per row, per mask, per `N`** — the byte-level
check `|C_rerun − C_frozen_json| ≤ 1e-6`, and the vs-published check
`|C_rerun − C_published| ≤ 0.005`. `PASS` requires both, per row; a failing column is a finding
about the artifact and is reported as such — not averaged away.

**Byte-level reproduction (both masks, all `N`): `PASS`.** The rerun reproduces the frozen KT2
output `25371681…` (commit `63ce0de8`) to ~1e-15:

| N | rerun cubic | frozen cubic | Δ frozen | rerun sphere | frozen sphere | Δ frozen |
|---|---|---|---|---|---|---|
| 21 | 2.44311536814994 | 2.4431153681499387 | 1.3e-15 | 2.44311536814994 | 2.4431153681499387 | 1.3e-15 |
| 31 | 2.3544985464922945 | 2.3544985464922923 | 2.2e-15 | 2.366418423298264 | 2.366418423298262 | 1.8e-15 |
| 41 | 2.3198280825101283 | 2.3198280825101265 | 1.8e-15 | 2.320905658155853 | 2.320905658155851 | 2.2e-15 |

**Vs-published table (`≤0.005`): cubic all-`N` and sphere N=41 `PASS`; sphere N=21 and N=31
`FAIL`.**

| N | published cubic | Δ published | published sphere | Δ published | vs-published verdict |
|---|---|---|---|---|---|
| 21 | 2.443 | +0.000115 | 2.433 | **+0.010115** | cubic PASS · sphere **FAIL** |
| 31 | 2.354 | +0.000499 | 2.349 | **+0.017418** | cubic PASS · sphere **FAIL** |
| 41 | 2.320 | −0.000172 | 2.321 | −0.000094 | cubic PASS · sphere PASS |

**The sphere N=21/N=31 vs-published failure is a pre-existing code-vs-paper-table
discrepancy, not a reproduction failure of this card.** The frozen, committed KT2 producer
(`63ce0de8`) outputs `C_sphere = 2.443115… / 2.366418…`, while the published PDF's table
(p. table `Ccubic/Csphere = 2.443/2.433, 2.354/2.349, 2.320/2.321`; mirrored in the package's
`data/convergence_table.json`) rounds the same column to `2.433 / 2.349` — two values the frozen
code does not output (at N=21 the frozen `C_sphere` equals the frozen `C_cubic` to 15 digits,
because `R_sphere = 8.0` and the cubic mask select the same nodes, whereas the paper lists
distinct `2.443` vs `2.433`). The rerun reproduces the frozen code exactly, so the discrepancy
lives between the paper's published table and its own committed producer code, and predates
this card.

**Verdict: `Gate A` (reproduction from its own method and frozen inputs) = `PASS`** — byte-level,
both masks, all `N`. **`Gate A` vs-published sub-check = `PASS` for cubic (all `N`) and sphere
N=41; `FAIL` for sphere N=21 (+0.010115) and N=31 (+0.017418)**, recorded as a pre-existing
artifact finding, not a reproduction failure. Environment and command are in
`raw/gateA_kt2_repro/environment.json` (pinned tree, venv `/opt/venvs/t_123ed6d9`, 612.9 s).
**Gate A stands independently of the arm's N>21 comparability** (§3).

### 5.6 Gate B — KT6 reproduction

*Rule:* `|C_rerun − C_kt6_raw| ≤ 1e-6`, per N and variant.

Variant D: 1.1616880176280118 / 1.1526296317203224 / 1.1584137252023492 vs 1.161688 / 1.152630 /
1.158414 ⇒ ~2e-8 … 4e-7. **Verdict: `PASS`.** Against the frozen raw JSONs the residual is
`0.0` at N=21, 31 and 41; the `2e-8…4e-7` window is the comparison with the six-decimal printed
values and is the conservative bound. Source hashes are pinned in
`raw/gateB_kt6/gateB_manifest.json`.

### 5.7 Gate summary

| Gate | Verdict |
|---|---|
| T1 primary (strict, 2 bins) | **UNRESOLVED** (rule: <3 bins) |
| T1 secondary (inclusive) | **PASS** face-normalized, **FAIL** edge-normalized (shrink clause); legacy rows PASS but confounded |
| T2 operator | **PASS** (13.97 % / 14.26 %, ordering correct) |
| T3 geometry | **PASS 0.00 % — NON-DISCRIMINATING**; geometry dependence **UNRESOLVED** |
| T4 Λ-locked chain | **UNRESOLVED** |
| Gate A KT2 reproduction | **PASS** (byte-level, both masks, ~1e-15); vs-published sub-check **PASS** cubic+sphere N=41, **FAIL** sphere N=21/N=31 (pre-existing code-vs-paper-table discrepancy, not a reproduction failure) |
| Gate B KT6 reproduction | **PASS** |

---

## 6. Profiles: `C(r)`, stability, slope, flux, asymptotic regime

### 6.1 `C(r)` bin by bin (N=41, normalized source, cubic mask)

| r | edge C | face C | nodes |
|---|---|---|---|
| 4.5 | 1.5187 | 1.3601 | 2030 |
| 5.5 | 1.4202 | 1.2360 | 2954 |
| 6.5 | 1.3720 | 1.1662 | 4306 |
| 7.5 | 1.3552 | 1.1252 | 5558 |
| 8.5 | 1.3661 | 1.1063 | 7226 |

The edge profile flattens and then turns up at 8.5; the face profile keeps falling. The
window ends at 7.5 precisely to avoid the mask-native edge of the box, so the upturn is
outside `W`.

### 6.2 Mean-`C` stability and convergence

All 12 cells: 13–14 Picard iterations, `final_change` 6.5e-5…9.6e-5 (below `tol=1e-4`),
relative residual `max|L_wΦ−rhs|/max|rhs|` ≈ 2.9e-4…7.3e-4. Bin-to-bin spread of `C` inside the
window: 0.017–0.028 (edge), 0.031–0.046 (face). The face row is less stable bin-to-bin, which
is consistent with the larger sector spread (§6.4).

### 6.3 Slopes and asymptotic-regime classification

| row | slope `d ln g / d ln r` (N=41) |
|---|---|
| edge / normalized / O2 | −1.153 |
| face / normalized / O2 | −1.304 |
| edge / legacy / O2 | −1.139 |
| face / legacy / O2 | −1.287 |

`g/a0` over the window is **0.72–1.29** (mean 0.81–1.08) in every cell. Deep-MOND requires
`g/a0 ≤ 0.1` over the whole window, so **Deep-MOND is not claimed**; the window is a
**transition-regime** window, and the measured slopes (−1.14 … −1.30) sit between Newtonian
(−2) and MOND (−1) without reaching either. Any MOND-slope statement about this window is
labelled transition-regime.

### 6.4 Sector probe — a negative result

The pre-declared testable consequence (in `01-EQUATIONS.md` §2) was that the edge row must
show a lattice-orientation fingerprint and the face row must not, to `O(h)`. Measured sector
spread of `C` (N=41, normalized): **edge 15.3 %**, **face 23.0 %** — the face row is *more*
anisotropic, the opposite of the naive expectation. Sector means (axis / mid / diagonal):
edge 1.277 / 1.404 / 1.490; face 1.043 / 1.201 / 1.316.

This does **not** refute the continuum-limit derivation of §2.1 — that is a mathematical
statement — but it shows this probe **does not discriminate** the operators: both rows carry a
large orientation-dependent spread, plausibly dominated by the blocky source's cubic
multipoles rather than by the constitutive law. Recorded as a negative result for that specific
consequence; a cleaner probe would need a smooth analytic source or a shell-integrated flux.

---

## 7. Decomposition and generalisation tests

### 7.1 Frozen factors and the N=21 arithmetic identity

Frozen before the missing runs (`02367462`): observable `O2/O1 = 0.5000000000`, source
normalisation `1.1368372360`, operator `face/edge = 0.8535397565`.

At N=21 (inclusive window): `2.4286610670 × 0.5 × 1.1368372360 × 0.8535397565 = 1.1783083625`
= the measured face/normalized cell exactly (difference `0.0e+00`). **This is arithmetic in
the design's own axes, not evidence.** Relative to the frozen KT6 reference the same value sits
**+1.4307 %** above (`1.178308362507461` vs `1.1616880176280118`); that residual is not part of
the identity.

### 7.2 The blind generalisation test — fails

The frozen rule: `C_pred = C(edge, legacy, O1) × 0.5 × 1.1368372360 × 0.8535397565`, compared
with the measured face/normalized cell **before** commentary.

| N | base (edge, legacy, O1) | predicted | measured (face, normalized, O2) | prediction − measurement |
|---|---|---|---|---|
| 21 | 2.428661 | 1.178308 | 1.178308 | 0.00 (identity) |
| 31 | 2.633007 | 1.277450 | 1.171553 | **+9.04 % of measured** (−8.29 % of prediction) |
| 41 | 2.658086 | 1.289618 | 1.175781 | **+9.68 % of measured** (−8.83 % of prediction) |

The **source factor is blind** for N=31/41 (no legacy cell existed at freeze time); the
**operator factor was not blind** (normalized N=31/41 cells existed, so a match there would be
stability, not out-of-sample prediction). The frozen factors are **not refitted**. The blind
test fails at both N, by ~9 % of the measured value.

### 7.3 The separate `K(h) ≈ 1/√f_h` hypothesis — `NUMERICALLY VERIFIED / UNRESOLVED`

Frozen `20:01:06Z` (`0f4acabf`), before any N=41 legacy cell existed (verified: none on disk
at freeze; N=41 edge written `20:04:27Z`). Measured factor = `C(edge,normalized,O2) /
C(edge,legacy,O2)`; geometric prediction `K = 1/√f_h`.

| N | f_h | K_pred | K_measured | deviation |
|---|---|---|---|---|
| 21 | 0.805722 | 1.114057 | 1.136837 | +2.045 % (retrospective) |
| 31 | 0.928404 | 1.037843 | 1.045420 | +0.730 % (retrospective) |
| **41** | **0.936279** | **1.033469** | **1.040190** | **+0.650 % (prospective)** |

Classification per the pre-fixed 3 % band: **supported at N=41**; overall
**`NUMERICALLY VERIFIED / UNRESOLVED`**, bounded to the examined source geometry, operator and
regime. It is one prospective point, not a general derivation, not physical validation, and it
does not replace the frozen source factor. The residual excess (+0.65…+2.0 %) is unexplained
and is not fitted away. Caveats that must travel with it: the represented mass varies with `h`
(established), the factor tracks `1/√f_h` (numerically supported), and the relation does **not**
explain the whole source effect under the actual boundary and operator conditions (not
established).

---

## 8. Operator analysis — every comparable pair

Gap defined three ways because the denominator changes the number materially:
`edge-rel = (edge−face)/edge` (the protocol's T2 convention),
`face-rel = (edge−face)/face` (the convention used in the frozen factors and the mid-run
series).

| N | source | edge-rel (strict) | face-rel (strict) | edge-rel (incl.) | face-rel (incl.) |
|---|---|---|---|---|---|
| 21 | normalized | 13.78 % | 15.98 % | 14.65 % | **17.16 %** |
| 31 | normalized | 13.97 % | 16.24 % | 14.88 % | **17.48 %** |
| 41 | normalized | 13.97 % | 16.24 % | 14.95 % | **17.58 %** |
| 21 | legacy | 14.66 % | 17.19 % | 15.47 % | **18.30 %** |
| 31 | legacy | 14.30 % | 16.69 % | 15.18 % | **17.90 %** |
| 41 | legacy | 14.26 % | 16.63 % | 15.22 % | **17.96 %** |

Mandated summary: **operator regularity numerically supported**, six-pair mean **17.73 %**
(range 1.14 pp) for the bolded columns, i.e. face-relative, inclusive window. Observed structure:

* **N-dependence:** within a fixed convention, ~0.4 pp across three resolutions;
* **source-dependence:** legacy rows sit ~0.4–1.1 pp above normalized rows;
* **window-dependence:** the inclusive window sits ~1.1–1.3 pp above the strict window — as
  large as the other two effects combined, so the *value* of the gap is definition-dependent
  even though its sign and order of magnitude are stable;
* **denominator:** edge-relative ≈ 14–15 %, face-relative ≈ 16–18 % — an unqualified "≈17 %"
  is not reportable.

This is numerical support in the examined regime, **not** a structural invariant:
three resolutions do not establish a continuum limit, and no analytic derivation of the gap
for this source exists.

---

## 9. What this evidence decides

### 9.1 Classification of the relationship (exactly one, per the card)

**Separate models — the two numbers measure different discrete models whose continuum limits differ.**

This is a **mathematical** statement about the two discrete formulations, not an ontological one.
It says `(E)` and `(F)` do not share a continuum limit; it does **not** establish how either
formulation relates to EFC's declared ontology. Both are treated here as **postulated effective
models** (§9.5).

Reasoning: the card's category 1 requires the *same* continuum constitutive law **and** the
same model chain including Λ-lock; category 2 requires the *same* continuum law with a
different discrete realisation. Both fail: `(E)` and `(F)` have different continuum limits
(§2.1), and neither side implements the Λ-lock (§5.4). Category 3's definition — "the
constitutive laws do not share a continuum limit (or the equations differ), so the two numbers
measure different models" — is met. It is **not** `unresolved`: the derivation decides the
continuum-law question within these two forms, independently of any fit.

This does **not** say the DOI result is wrong. It says the published `C≈2.32` is an estimator
of a different discrete model, with a different observable convention and a different source
measure, from KT6's generic standard-AQUAL `C≈1.16`.

### 9.2 The nine closeout answers

| # | Question | Answer | Basis |
|---|---|---|---|
| 1 | reproducible KT2 | **yes (byte-level, both masks)** | Gate A byte-level ~1e-15 vs frozen; vs-published ≤0.005 PASS cubic + sphere N=41, **FAIL** sphere N=21 (+0.010115)/N=31 (+0.017418) — a pre-existing code-vs-paper-table discrepancy, not a reproduction failure (§5.5) |
| 2 | reproducible KT6 | **yes** | Gate B PASS, ≤4e-7 |
| 3 | observable convention quantified | **yes** | `g_legacy = −2∇Φ` on the interior; measured `O1/O2 = 2.0000` in every window and every N/operator (per-node median also 2.0000) |
| 4 | operator difference systematic | **numerically supported, preliminary** | 17.73 % mean over six pairs, range 1.14 pp; definition-dependent; not structural |
| 5 | source factor generalisable over N | **no / pending resolved negatively** | frozen prediction off by +9.04 % / +9.68 % of measured; no refit |
| 6 | whole KT2↔KT6 difference explained | **no** | decomposition is an identity at N=21 only; N-axis is `NOT COMPARABLE BY DESIGN` |
| 7 | `C` geometrically robust | **unresolved** | T3 formal PASS 0.00 % but non-discriminating |
| 8 | `C` a structural EFC constant | **unresolved** | `C` varies with observable (×2), source mass (≈1.04–1.14), operator (≈1.2), window (0.6–2.2 %); no derivation ties it to a structural constant |
| 9 | physical EFC-C validated | **not established** | no Λ-lock, no empirical data, no SI mapping |

A correction to the mid-run note: the observable ratio is exactly **2.000** at N=31 as well.
The `1.913` figure is `C(edge,legacy,O1)/C(edge,normalized,O2) = 2.633007/1.376298`, which
conflates the source and observable conventions; it is not the observable factor.

### 9.3 Three levels of generalisation (mandated separation)

1. **Arithmetic identity** — the product of the three frozen factors reproduces the N=21 cell
   exactly (`0.0e+00`). **Bookkeeping in the design's own axes. Not evidence.**
2. **Blind generalisation test** — the frozen source factor applied to N=31/41, which did not
   exist when it was frozen. **Fails: +9.04 % / +9.68 % of the measured value. Valid negative.**
3. **Partially independent test** — the operator factor at N=31/41, where normalized cells were
   already visible when it was frozen. **Confirms stability (17.16 → 17.48 → 17.58 %), not an
   out-of-sample prediction.**

### 9.4 Evidence status and ONT/MAT/REG/EMP coverage

`ONT` = what the claim asserts exists / identical; `MAT` = mathematical derivation or exact
identity; `REG` = regime/resolution coverage measured; `EMP` = empirical (external-data)
evidence.

| Claim | ONT | MAT | REG | EMP | Status |
|---|---|---|---|---|---|
| KT2 number reproducible | — | exact rerun | N=21/31/41 pinned config, both masks | — | **PASS (byte-level); vs-published sphere N=21/N=31 fails — pre-existing code-vs-paper-table** |
| KT6 number reproducible | — | exact rerun | N=21/31/41 KT6 config | — | **PASS** |
| observable convention = ×2 | same field, two estimators | exact on interior nodes | all cells, all N | — | **PASS** |
| operators differ (continuum) | **not assessed** — both formulations are postulated effective models | derivation `(E)` vs `(F)` | — | — | **established (mathematical distinction only)** |
| operator gap systematic | — | — | 3 N × 2 sources × 2 windows | — | **numerically supported, not invariant** |
| source factor generalises | — | frozen prediction | N=31/41 | — | **FAIL (blind test)** |
| `K(h)≈1/√f_h` | — | secondary hypothesis | 1 prospective N + 2 retrospective | — | **`NUMERICALLY VERIFIED / UNRESOLVED`** |
| whole 2.32↔1.16 difference | — | — | — | — | **not explained** |
| `C` geometry-robust | — | — | probe inert | — | **UNRESOLVED** |
| `C` structural EFC constant | unresolved | unresolved | unresolved | — | **UNRESOLVED** |
| physical EFC-C | — | — | — | none | **NOT ESTABLISHED** |

### 9.5 Premise register — against MCP-00 v1.3

Contract: `MCP00_ontologisk_kontrakt_v1.3.md`, frozen 2026-12-03, 296 lines,
sha256 `d8f9e5709e73…b6ad`, source revision `bbe78fc0a`. The contract is EFC's **declared
ontology**, not a proof of it.

| Object | Status in v1.3 | Consequence for this report |
|---|---|---|
| Pre-geometric potential | postulated; stands before EF and S | nothing here tests it |
| `E_f` and `S` | **co-primary** — "Neither is primary" (`QUICKSTART.md:9`) | no framing that privileges one over the other is used, and none should be |
| Grid | model primitive, not ontologically primary; v1.3's own word is "modell-primitiv" | "first emergent structure" is owner/task shorthand, not a v1.3 quotation |
| Continuum limit → effective metric | **`ukjent`** — link 3, the weakest link | precisely the requirement MCP-02 could not meet |
| Metric / gravity | `UTL` with chain `A`; the action presupposes `√−g R` | the operator cannot be called emergent |
| ΛCDM | `UTL`, chain `A`; established only in the perturbation sector | no background reduction is claimed here |
| Graph-AQUAL operator | **postulated effective model**; bridge to EFC's mechanism `UNMAPPED` | every result in §§4–8 is a property of that model |

Two wording cautions, both from the independent review: "first emergent structure" and
`UNMAPPED` are **owner/task shorthand**, not phrases v1.3 quotes from source; and a mathematical
distinction between two operators is not a statement about EFC's ontology.

### 9.6 Original closure requirements — met and unmet

The card's original closing criterion: *operator, normalisation and continuum limit shall be
mathematically justified and numerically reproducible.*

| Requirement | Status | Evidence |
|---|---|---|
| Operator formally defined | **met** (within the effective model) | §2; `harness/controlled_matrix.py` |
| Normalisation derived | **not met** | `C` is shown convention-dependent (§9.2 rows 8–9); no derivation |
| Continuum limit established | **not met** | v1.3 link 3 is `ukjent`; §2.1 derives per-form limits only |
| Numerically reproducible | **met** | Gates A and B; 12-cell integrity §1.2 |

**Six-dimension status:**

| Dimension | Status |
|---|---|
| Numerical investigation | `COMPLETE` |
| Structural derivation | `INCOMPLETE` |
| Ontological anchoring | `PARTIAL` |
| Continuum limit | `UNRESOLVED` |
| Empirical validation | `NOT ASSESSED` |
| Administrative closure | pending independent review and owner decision |

**Framing:** the proposed `COMPLETED / FROZEN` is an **owner scope decision** — the bounded
numerical investigation is finished — and **not** a rewrite of the original criterion. The
criterion is not met, and this report does not claim that it is.

---

## 10. Limitations and known defects

1. **Process exit race** (§1.3): clean completion still ends in SIGABRT because the watchdog
   daemon reads a buffered stdin at finalisation. Data and group lifetime are unaffected;
   the exit status is non-zero and must not be read as a solver failure. Fix proposed, not
   applied (no fix, no new runs).
2. **Geometry axis inert** (§4, §5.3): cubic and sphere masks select the same nodes inside `W`;
   T3 carries no information.
3. **Strict-window T1 rule** (§5.1): the protocol's own "<3 bins ⇒ UNRESOLVED" clause applies to
   every primary T1 row.
4. **Edge-normalized T1 shrink clause** fails at the 0.3 % wiggle level while the 2.5 % bound
   passes; both are reported.
5. **Legacy rows are confounded** in T1 because their represented mass is `h`-dependent.
6. **Sector probe does not discriminate** (§6.4) and contradicts the naive fingerprint; it is
   reported as a negative result, not reinterpreted.
7. **No Λ-lock** (T4): both sides stop at the field-operator/observable stage, so no statement
   here is about the full published Λ-locked model.
8. **Three resolutions only**; no continuum extrapolation, and the arm is a refinement study at
   fixed domain, not the published growing-domain series.
9. **Field snapshots (`.npz`) are not committed** (repo convention commits JSON evidence). The
   four new fields and the eight earlier ones are retained in `.recon/raw/matrix/` and the
   rescue copy; their identity is pinned by `field_sha256` in every cell JSON, and the solver
   is deterministic (Gate A ~1e-15, Gate B ≤4e-7).
10. **`C_screen` and `C` differ by 0.5–2.2 %**; the radial component is not the same observable
    as the magnitude and the report keeps them separate.

---

## 11. Remaining questions

1. Can an executable Λ-locked chain be reconstructed from any surviving artifact? (T4; no
   evidence of one in the DOI records — PDFs only.)
2. Why is the face row *more* sector-anisotropic than the edge row? Is the spread dominated by
   the blocky source's cubic multipoles or by the centered-gradient discretisation? A smooth
   analytic source or a shell-integrated probe would decide it.
3. Can the ~17.7 % (face-relative) operator gap be derived analytically for this source, turning
   a measured regularity into a prediction?
4. What explains the residual excess of `K` over `1/√f_h` (+2.0 % → +0.65 %, decreasing with
   `h`)? Boundary and operator corrections are the obvious candidates; nothing was fitted.
5. Should the published `C≈2.32` be re-expressed in convention-independent terms (observable
   factor 2, source measure, window) before any external comparison? Nothing in this report
   changes the published record.

---

## 12. Reproduction

```bash
# environment
/opt/venvs/t_123ed6d9/bin/python -V        # 3.12.13; numpy 2.5.3, scipy 1.18.1

# lifecycle proof (must pass before any solver call; also: harness/lifecycle_check.py)
env -u PYTHONPATH /opt/venvs/t_123ed6d9/bin/python -m pytest \
  pipelines/efc/native_v2_graph/reconciliation/tests -q     # 15 passed

# the four authorised cells (write-once; refuses to overwrite)
env -u PYTHONPATH /opt/venvs/t_123ed6d9/bin/python \
  pipelines/efc/native_v2_graph/reconciliation/harness/controlled_matrix.py \
  --out <raw>/matrix --N 31 41 --modes edge face \
  --source-modes legacy_continuum --dump-field --label matrix_legacy_hi

# gates and tables from the stored records (no solver)
env -u PYTHONPATH /opt/venvs/t_123ed6d9/bin/python \
  pipelines/efc/native_v2_graph/reconciliation/harness/final_analysis.py <raw>/matrix
```

`analysis_final.json` holds every number in §§4–8. `raw/SHA256SUMS` covers the 34 payload files; the manifest intentionally excludes itself so `sha256sum -c raw/SHA256SUMS` is mechanically exit-0.

---

## 13. Independent review

Required on the **exact head** of `wt/t_d73cba46` before any closeout: repeat the 12-cell
integrity check of §1.2 independently, re-derive the gates from `analysis_final.json`, and
check that no frozen file (`00-PROTOCOL-FROZEN.md`, sha256 `4ff4a109…bd2bbb`) was modified.
This report does not merge and does not close MCP-02; the owner decides.
