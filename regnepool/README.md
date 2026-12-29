# regnepool — jobs the compute pool may run

`manifest.json` lists the heavy computations Opus and its agents may order in
the compute pool (Mac mini `.14` first, Mac Studio `.13` second, `.12` third).
The pool, the queue and the security model live in the Hetzner repo:
`adr/ADR-132-regnepoolen.md`, `hermes-opus/efc-arbeid/selvplan.py`.

Rules the pool enforces, so you do not have to remember them:

- A node runs a job only from code merged to `main`, and only after the job's
  file set (this manifest, the script and every file in `filer`) has stood
  unchanged on `main` for six hours. Any change here restarts that wait for
  every job.
- Every file is fetched and checked against its git blob hash. A file not
  listed in `filer` is not there when the job runs.
- An order sends only the job name and parameters. Parameters must be declared
  here with type and limits; an `argv` element is either a literal or exactly
  one `{parameter}`.
- The script runs with the repo root as working directory, no secrets in the
  environment, and at most `tidsavbrudd_s` seconds (cap 14400, 4 h; 6600 until 2026-12-11).
- The result is the tail of stdout plus one `RESULTAT_JSON {...}` line.
  The line is written by Python's `json`, so a `NaN` in a result stays a bare
  `NaN`: the pool reads it, but a strict JSON reader (jq, `JSON.parse`) does
  not. Six MCP-05 stages (s3b, s6d, s6c, s8, s8b, s8c) have such values.

Order a job from either Hermes door:

    python3 /opt/hermes-opus/efc-arbeid/regnepool.py bestill mcp05_robusthet --param trinn=s4_convergence

A result is a computation, not a claim. Turning it into a claim goes through
the usual review.
