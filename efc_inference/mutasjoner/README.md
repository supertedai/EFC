# Mutation declarations for the engines

Each file declares the mutations a module's tests must kill. The runner is the
house tool in the Hetzner repo; it copies the tree and mutates the COPY, never
the source:

    python3 <hetzner>/hermes-opus/mutasjonstest.py efc_inference/mutasjoner/<name>.json

Run it from this repo's root — the tool resolves each `fil` against the tree it
copies, so a declaration here measures this repo even though the tool lives in
another one.

The keys are the tool's own schema and are in Norwegian (`tester`,
`mutasjoner`, `navn`, `fil`, `fra`, `til`). They cannot be translated without
breaking the runner, which is why the declarations live HERE and not under
`tests/`: `efc_spraakvakt` guards `tests/`, `scripts/`, `public/` and the
`docs/` surfaces, and this path is outside it. That is a placement choice, not
an exemption — no guard was loosened.

`?? IKKE FUNNET` is an exit code, not a line of output: a `fra` string that is
absent, or present more often than declared, stops the whole run. A declaration
lives next to what it measures so the kill count can be re-measured instead of
trusted.

| Declaration | Measures | Tests | Mutations |
|---|---|---|---|
| `kleiber.json` | `efc_inference/engine/kleiber.py` | `tests/test_kleiber_engine.py` | 15 |
| `atlas_proveniens.json` | the provenance gate in `tests/test_atlas_proveniens.py` | same file | 4 |
| `kjedeledd_drevet.json` | the `drevet` gate in `tests/test_kjedeledd_drevet.py` | same file | 23 |

A declaration may measure a gate rather than a module, as `atlas_proveniens.json`
does. Mutating a test against itself is meaningless — a test that tests nothing
passes — so the check it guards is extracted as a pure function and fed a
known-bad register, the way `tests/test_bro_konvensjon._sammenlign` is. The kill
counts from any one day belong in that day's commit message, not here: a number
in a standing document rots, and this house has paid for that before. Run the
declaration if you want the figure.
