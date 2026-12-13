# mcp05-discrete-gravity-robustness

Numerical robustness study of the numbers reported by
*Discrete Entropic Gravity on a Cubic Graph* (DOI
[10.6084/m9.figshare.31348411](https://doi.org/10.6084/m9.figshare.31348411)):
the prefactor `C ≈ 2.32` (KT2, sealed prediction P1) and the mass-scaling
exponent `0.18` (KT3, sealed prediction P2) in `REPORT.md`; the superposition
violation `13.7 %` (KT4), the external field effect (KT5) and the growth check
behind sealed prediction P4 (`σ₈ = 0.805`, `fσ₈ = 0.463`, `ε₀ = 0.8 %`) in
`REPORT_P4_KT4_KT5.md`.

**Read the two reports.** They contain the questions, the measured numbers with
their spreads, and the limits of the study. This file only maps the directory.

**Revision r2 (2026-12-05).** The report was corrected after an independent
two-panel review: the analytic transition-radius baseline was wrong, three
conversions and two significance figures did not match the quoted numbers, and
five claims were stated more broadly than the measurement. Every change is
listed in `REPORT.md` §13. The three headline conclusions did not change.

The package ships no solver: `src/kill_tests.py` returns hard-coded values and
`MANIFEST.md` lists a `solve_field` that does not exist. Everything here is
therefore re-implemented from the paper's equations (4)–(6) and validated against
analytic AQUAL before any number is reported.

| file | what it does |
|---|---|
| `aqual3d.py` | the instrument: discrete AQUAL on a cubic mesh, two conventions (`published` edge-`μ`, `normalized` face-`μ` + node measure), three boundary rules, three observables, matrix-free CG + Anderson-accelerated Picard, residual bookkeeping |
| `common.py` | shell measurement with an apples-to-apples analytic reference, transition-radius interpolation, power-law fit |
| `validate.py` | V1–V6 validation (Newton, pure MOND, standard AQUAL, refinement, discrete Gauss law, the six-neighbour factor) |
| `s1_s2.py` | refinement at fixed domain; domain vs spacing; reproduction at the paper's own scale |
| `s2c_fixed_h.py` | fixed spacing, varying domain: does `C` depend on `N`? |
| `s3_bc_source.py` | boundary conditions (sphere / margin shell / open) and source distribution |
| `s3b_p_variants.py` | the exponent `p` for each boundary and source variant |
| `s4_convergence.py` | stopping rules and residuals at the paper's physical box |
| `s4b_p_convergence.py` | does `p` depend on the stopping rule? |
| `s6c_fine.py` | `p` under refinement at fixed box |
| `s6d_record.py` | converged mass scans, ten masses each, two boxes |
| `s7_scale.py` | `a₀` degeneracy (`(Φ,a₀,ρ) → (λΦ,λa₀,λρ)`) and the `a₀ = c²√Λ` arithmetic |
| `s8_p_begge.py` | S8 (`PREREG_s8_p_begge.md`): `p` for the paper's operator (`published`, source `ρh²`) and `normalized` under identical conditions, `h = 0.25 → 0.0625` |
| `s8b_p_raw.py` | S8b: the paper's operator without source normalisation (eq. 6 as written), reference arm |
| `s8c_kjent_svar.py` | S8c: known-answer gate (s6c, S1a replayed), then the s6c series and `C(10 r_M)` in three arms (`published`, `published_raw`, `normalized` control); reads `results_s6c_fine.json` and `results_s1_s2.json` |
| `pool_trinn.py` | runs one stage as a compute-pool job (`regnepool/manifest.json`, job `mcp05_robusthet`) |
| `summarize.py` | aggregates the result JSONs into `results_summary.json` |
| `kt4_superposition.py` | KT4: `δΦ = Φ_joint − (Φ₁+Φ₂)` for `d = 8a`; gauge test, `a₀` scan, box/rule/boundary/smearing/separation variants, Newtonian control, noise floor, gauge-invariant gradient-level replacement |
| `kt5_efe.py` | KT5: external field effect with two explicit constructions (uniform Dirichlet gradient, neighbour mass); perpendicular-axis estimator, boost profile, slopes, Newtonian and pure-MOND controls |
| `p4_growth.py` | P4: integrates eq. (16) (validated against the paper's own ΛCDM row), shows `ε₀ ≡ 0` as written, and bounds the spread over five explicit readings of the undefined `β` |
| `summarize_p4_kt4_kt5.py` | condenses `results_kt4/kt5/p4.json` into `results_summary_p4_kt4_kt5.json` |
| `test_instrument.py` | fast pytest gate: exact Gauss law, the factor-2 observable, `C` vs the continuum value, the `a₀` degeneracy (`pytest -q test_instrument.py`, 5 passed, 9 s) |
| `test_p4_kt4_kt5.py` | fast pytest gate for r3: exact Newtonian superposition, the gauge shift law, the growth integrator against the paper's ΛCDM row, `ε₀ = 0` as written, monotone EFE and its absence for a linear operator (6 checks) |
| `run_all.sh` | runs the stages in order, one log each |

Each `results_*.json` carries the per-shell rows, residuals, iteration counts and
wall times, so a claim in the report can be traced to a row. Nothing is tuned.

Environment: `/home/morten/.venvs/efc-mcp05/bin/python` (numpy 2.5.5,
scipy 1.18.1). Pin for r2: `bbe78fc0a9b66538b0df1bc006ec0e21371c0ab6`.
Branch base for r3: `7408202b` (`wt/t_1027d784`, which carries PR #713).
No primary source, DOI, Atlas status or sealed prediction is modified by this
directory.
