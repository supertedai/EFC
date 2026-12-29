# Records addendum 01 — reproduction claim (2026-12-03)

This file **adds** records. It does not edit `03-decision.md` or any earlier record. The framework's
rule is append-only: a status change is a dated entry, not a rewrite.

## C-6 — the historical KT2 run is reproducible from its pinned code

- `statement`: "The frozen KT2 output `20260216_173103` is reproducible from the pinned legacy code at `63ce0de8` with its frozen inputs."
- `historical_result`: no such claim had been recorded before; it was tested for the first time on 2026-12-02 (Gate A of `t_d73cba46`).
- `evidence_class` / `class_basis`: `NUMERICALLY VERIFIED` — an executable rerun of the pinned code with the same inputs reproduced the frozen JSON.
- `resolution`: `RESOLVED` — the claim **as posed** (reproducibility of the run) is settled. It says nothing about what the number means physically, and nothing about whether the series converges.
- `parameter_value`: cubic `2.44311536814994 / 2.3544985464922945 / 2.3198280825101283` for N=21/31/41; spherical `2.44311536814994 / 2.366418423298264 / 2.320905658155853`. Largest deviation from the frozen JSON `~2.2e-15`, against a pre-declared gate of `1e-6` (byte-level) and `0.005` (published table).
- `validity_domain`: legacy edge-`μ` operator; `h = 1` fixed; box `(N−1)h` = 20/30/40; `M=50`, `G_eff=1`, `a0=2`, `r_source=2`; Dirichlet `r > r_max − 1.5h`; windows as defined by the legacy runner.
- `model_version`: `pipelines/efc/native_v2_graph` at `63ce0de8d1a1f7d7ad56162a901be3035bdccc8e`.
- `run_manifest`: `.recon/raw/gateA_kt2_repro/kt2_C_convergence.json` sha256 `c9ec5b5ed89ae8aa39df349ec172c6aa082bef30a5fc605484753f0bea1df7a8`; `run.log` `6ba25d498dff99900be1c141a82f7d171660d5e1690d219b552190e7d352b446`; `environment.json` `5b9da802d929bcc05ffaf7e08b673e200a444ca96d41c7b06bb0a99108193123`.
- `provenance`: card `t_d73cba46`; `pipelines/efc/native_v2_graph/reconciliation/00-PROTOCOL-ADDENDUM-01.md` §A5; frozen protocol `9af091e4`.
- `status_history`: 2026-12-03 — assigned `NUMERICALLY VERIFIED / RESOLVED` (initial entry, Opus; Gate A result, reviewed in the card thread).

**What C-6 does not do:** it does not resolve C-1, C-2 or C-5, and it is not evidence that `2.32` is a structural constant or physically valid. It removes one specific uncertainty: whether the published number can be regenerated from the code that produced it.

## C-1 — dated status entry (append; class and resolution unchanged)

`status_history` gains: 2026-12-03 — reproduction confirmed by C-6; **no change of class or resolution**. The earlier reason for `UNRESOLVED` ("not independently re-run in the current tree") is hereby narrowed to the reasons that remain: the averaging window differs per N, and the series varies the domain at fixed `h`, so it is a domain-size trend rather than a continuum limit. The run itself is no longer in question.

## Cross-reference

Gate B (KT6 reproduction, `C_KT6,face` variant D) reproduced `1.161688 / 1.152630 / 1.158414` to `~4e-7`. That result belongs to `t_d73cba46` and is reported there; it is not entered here as a separate record because C-4 already covers the KT6 calibration and already carries `RESOLVED` **as that calibration**.
