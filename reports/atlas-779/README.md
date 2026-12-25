# Atlas review and mutation replay

Run from the root of a clean checkout of this PR. Use the Python dependencies
in the schema workflow, Git, Node.js and Playwright with Chromium installed.
The browser runs offline. Set CHROMIUM_PATH to use a local Chromium binary.
Use new output directories outside the checkout for every replay.

```sh
python3 scripts/maintenance/efc_atlas_check_engines.py
ATLAS_BROWSER_REQUIRED=1 python3 -m pytest -q -ra $(cat reports/atlas-779/tests.txt)
python3 reports/atlas-779/replay.py . /tmp/atlas-replay
python3 reports/atlas-779/replay.py . /tmp/atlas-focused D05 E03 L07 P01
```

The first command checks all registered bridges at this revision. A smoke
result only checks output shape, finiteness and repeatability. The H(z)
contract also checks the physical observable, flat limit with the
couplings off, source derivative, active initial slope and density wall.
A blocked status reports a known limitation. No result updates evidence.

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

Run each group first without a fault. A detected case requires an assertion
failure or a named contract rejection. Missing test selectors, changed
mutation anchors, timeouts and unexpected errors require inspection.
A nonzero exit means a control failed, a case survived or an error occurred.
These are selected faults. A clean run makes no claim about all possible
mutations or the empirical validity of a model.
