# Atlas review and mutation replay

Run from the root of a clean checkout of this PR. Use the Python dependencies
in the schema workflow, Git, Node.js and Playwright with Chromium installed.
The browser runs offline. Set CHROMIUM_PATH to use a local Chromium binary.
Use new output directories outside the checkout for every replay.

```sh
python3 scripts/maintenance/efc_atlas_check_engines.py
ATLAS_BROWSER_REQUIRED=1 python3 -m pytest -q -ra $(cat reports/atlas-779/tests.txt)
python3 reports/atlas-779/replay.py . /tmp/atlas-replay
python3 reports/atlas-779/replay.py . /tmp/atlas-focused D05 E03 L07 P01 M01 M82
```

The first command checks all registered bridges at this revision. A smoke
result only checks output shape, finiteness and repeatability. The H(z)
contract also checks the physical observable, flat limit with the
couplings off, source derivative, active initial slope and density wall.
A blocked status reports a known limitation. No result updates evidence.

## Local engine checks

The sixteen additional scopes in `scripts/atlas_engine_scopes.json`
require 135 named checks. They describe each engine's own output.
Only an independently reviewed COMPUTED_BY pair can authorize a calculation
for a different node. The public view omits internal nodes.

| Module | Examples of checks and limits |
| --- | --- |
| enerflyt | Balance, scaling and deficit at an empty buffer |
| grid_mikro | Two activation laws, density scaling and saturation |
| growth | Matter-only growth and an independent flux integral |
| hubble | H(0), redshift bounds, matter limit and response sign |
| jordskjelv | Area scaling and stress threshold. Blocked because the formula lacks slip length for a moment in N m. |
| klima | Power balance, albedo domain and the strict freezing cutoff |
| mu_kz | GR limit, fixed k/a and density boundary. Blocked because the dimensionless response changes under the tested mass-unit conversion. |
| oekonomi | Threshold equality and drift over a year |
| orbital | Circular energy, mass scaling and the unbound branch |
| romvaer | Field direction, saturation, invalid inputs and discharge |
| samfunn | Balance of fractions, time scaling and zero transfer |
| solar_flare | Field squared, volume and charging time |
| tidevann | Independent gravity derivative and distance scaling |
| transient | Radius and mass dependence, duration and light curve |
| victron | Synthetic voltage plateau, rate units and persistence |
| water | Pressure anchors, latent heat and calibration limits |

A change to a local scope needs review of the source, observable, unit,
regime, limits and case list. Update its digest in `scripts/atlas_contracts.py`
only after reviewing these fields and the independent probe. Run the checker
and regenerate the atlas. A digest detects drift. It cannot establish the
physical correctness of a model.

## Replaying the checks

The second command selects the broader regression suite. The replay uses a
smaller test selection for each fault group. Each case gets a temporary Git
repository made from the same snapshot of the files in paths.txt. The
runner reads local bytes, so start from a clean tree. It never writes to the
source checkout. WORKERS defaults to 4. The outputs are inputs.tsv (Git blob
IDs), mutants.csv and per-case logs.

The 61 original cases cover the reader, entry point, schema, declarations,
background computation, generator and browser. Ten further cases target
layer separation and engine status. P01 restores an import of plotting
software that used to change the first rotation curve on a cold start.
D05 assigns the expansion calculation to the water engine. E03 suppresses
active coupling. L07 drops the evidence record's revision.

M01 through M82 change the sixteen engine implementations one fault
at a time. Each must trigger a named ProbeMismatch for the selected
module. This includes the arithmetic checks for both blocked engines.
The complete replay has 154 selected faults and 11 clean control groups.

The runner executes each group first without a fault. A detected case requires an assertion
failure or a named contract rejection. Missing test selectors, changed
mutation anchors, timeouts and unexpected errors require inspection.
A nonzero exit means a control failed, a case survived or an error occurred.
These are selected faults. A clean run makes no claim about all possible
mutations or the empirical validity of a model.
