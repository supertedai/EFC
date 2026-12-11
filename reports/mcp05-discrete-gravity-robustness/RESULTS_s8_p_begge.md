# S8 results: `p` for both operators

Pre-registration: `PREREG_s8_p_begge.md`, §1–§5 plus amendments A1–A3. The
base text and the A1+A2 version were written to the action ledger (SHA-256,
trace `adr142-d6-k3`) before any output was read. A3 was written after the
first S8c run (see *Deviations*). Its version was not hashed to the ledger
before the rerun; the ledger entry for it comes with this commit.

Run on 2026-12-11 on a local Mac (arm64, Python 3.11.9, numpy 1.26.4, scipy
1.16.3). This is not a pool job.

Card: `t_a9a74d1e`.

**Interpretation is Morten's.** This file holds the numbers and the verdicts
that the pre-registration defines mechanically. It contains no reading of what
they mean.

The comparison between the two normalised arms (`normalized` and `published`)
is a controlled study of the operator. It is **not** an exact reproduction of
the paper (A1). The paper's solver is not shipped, and its setting for KT3 is
not stated.

Every row has a check column. The Gauss flux `flux/(4πGM)` is the identity
proved in Lean in PR #744: `normalized` and `published` must give `−1`, and
`published_raw` must give `−1/h²`. Every row in every table below has
converged with residual `< 1e-9`.

## S8: identical conditions, the same mass range at every `h` (`s8_p_begge.py`)

`L = 6`, `R_bc = 3`, `r_M = geomspace(0.65, 1.8, 6)`, linear start.

| arm | `h` | `p` | `SE(p)` | scatter | `n` | NaN | flux | `p` six-neighbour (SE / scatter, `n`) |
|---|---|---|---|---|---|---|---|---|
| normalized | 0.25 | 0.5059 | 0.0037 | 0.0063 | 6 | 0 | −1.0000 | 0.5091 (0.0037 / 0.0033, 4) |
| normalized | 0.125 | 0.5023 | 0.0016 | 0.0028 | 6 | 0 | −1.0000 | 0.4997 (0.0002 / 0.0002, 4) |
| normalized | 0.0625 | **0.5002** | 0.0005 | 0.0009 | 6 | 0 | −1.0000 | 0.4982 (0.0011 / 0.0010, 4) |
| published (`ρh²`) | 0.25 | 0.4884 | 0.0050 | 0.0084 | 6 | 0 | −1.0000 | 0.4432 (0.0230 / 0.0209, 4) |
| published (`ρh²`) | 0.125 | 0.4957 | 0.0013 | 0.0022 | 6 | 0 | −1.0000 | 0.4474 (0.0190 / 0.0173, 4) |
| published (`ρh²`) | 0.0625 | **0.4937** | 0.0012 | 0.0021 | 6 | 0 | −1.0000 | 0.4433 (0.0186 / 0.0170, 4) |
| published_raw (`s8b`) | 0.25 / 0.125 / 0.0625 | — | — | — | 0 | 6 / 6 / 6 | −16 / −64 / −256 (`= −1/h²`) | — |

**Secondary observable, dropped rows (§4).** In every arm and at every `h`, the
six-neighbour fit uses 4 of the 6 masses. For `M = 2.1558` and `M = 3.2400`,
`g_six` stays above `a₀` on every shell up to `r = 0.92 R_bc`, so those two
rows have no six-neighbour crossing. The primary fit (centred) uses all 6.

### Verdicts (§3, at `h* = 0.0625`, tolerance 0.01)

| hypothesis | measured | verdict |
|---|---|---|
| H1: `|p_norm − 0.5| ≤ 0.01` | 0.0002 | **holds** |
| H2: `|p_pub − 0.5| ≤ 0.01` | 0.0063 | **holds** |
| H3: `|p_pub − p_norm| ≤ 0.01` | 0.0065 | **holds** |
| H4: `|p_raw − p_pub| ≤ 0.01` (A1) | `published_raw` has 0 of 6 valid rows at every `h` | **undecided** (invalid per §4) |

`SE(p) ≤ 0.0012` at `h*` in both arms, so neither arm is undecided on SE.

Convergence over `h` is reported, not judged (§3):

* `normalized`: 0.5059 → 0.5023 → 0.5002, a monotone approach toward 0.5.
* `published`: 0.4884 → 0.4957 → 0.4937, not monotone.

### `published_raw`: no crossing in the measured shells

Measured: on every shell up to `r = 0.92 R_bc = 2.76`, the shell mean `g` is
above `a₀` for every mass and every `h`. The smallest value is `1.254`, at
`h = 0.25` and `M = 0.4225`. At `h = 0.0625` the smallest value is `13.8`.
The Gauss flux is `4πGM/h²` (Lean: `gauss_law_published_flux`). Nothing was
changed to bring a crossing into the box.

## S8c: the robustness study's own refinement series (`s8c_kjent_svar.py`, A2/A3)

### K, the known-answer gate: passed

Replaying with `normalized` exactly as the study ran it reproduces s6c and S1a
to within `5e-16`:

* `p = 0.5299 / 0.5059 / 0.5015`
* `C(10 r_M) = 0.92506 / 0.96883 / 0.99621`

### P, the s6c grid

`L = 6`, `R_bc = 3`, the s6c masses at each `h` (the mass range changes with
`h`, as in s6c), linear start.

| arm | `h` | `p` | `SE(p)` | scatter | `n` | NaN | flux |
|---|---|---|---|---|---|---|---|
| normalized (control) | 0.5 | 0.5299 | 0.0331 | 0.0180 | 6 | 0 | −1.0000 |
| normalized (control) | 0.25 | 0.5059 | 0.0037 | 0.0063 | 6 | 0 | −1.0000 |
| normalized (control) | 0.125 | 0.5015 | 0.0007 | 0.0013 | 6 | 0 | −1.0000 |
| published (`ρh²`) | 0.5 | 0.4890 | 0.0207 | 0.0113 | 6 | 0 | −1.0000 |
| published (`ρh²`) | 0.25 | 0.4884 | 0.0050 | 0.0084 | 6 | 0 | −1.0000 |
| published (`ρh²`) | 0.125 | 0.4960 | 0.0010 | 0.0019 | 6 | 0 | −1.0000 |
| published_raw | 0.5 / 0.25 / 0.125 | — | — | — | 0 | 6 / 6 / 6 | −4 / −16 / −64 |

Observed: the control arm starts linear and reproduces the analytically
warm-started s6c `p` to four decimals at every `h`.

### C, `C(10 r_M)`

S1a: `R_bc = 4`, `M = 0.01`, `a₀ = 1`, `r_M = 0.1`. `C = g/√(a₀ g_N)` uses the
physical `M`.

| arm | `h = 0.5` | `h = 0.25` | `h = 0.125` | flux |
|---|---|---|---|---|
| normalized, centred | 0.92506 | 0.96883 | 0.99621 | −1 |
| normalized, six-neighbour | 1.85011 | 1.93766 | 1.99242 | −1 |
| published (`ρh²`), centred | 1.13898 | 1.17067 | 1.20782 | −1 |
| published (`ρh²`), six-neighbour | 2.27797 | 2.34134 | 2.41564 | −1 |
| published_raw, centred | 2.29281 | 4.80519 | 10.77357 | −4 / −16 / −64 |
| published_raw, six-neighbour | 4.58562 | 9.61038 | 21.54715 | −4 / −16 / −64 |

In `published_raw` the Gauss flux is `4πGM/h²` (the flux column), while `C`
is formed with the physical `M`. It is reported as computed.

## Deviations from the pre-registration

* **A3.** The first S8c run gave the control arm `ρh¹`, a script error. That
  run is kept as `results_s8c_A2_feil_normalized_hpow1.json` and `.log`. Its
  `normalized_linear` numbers are invalid. The error was found from the Gauss
  flux, which was `−h` where `−1` is required. One digit was corrected, and
  S8c was run again in full.
* Nothing else was changed after a run.
