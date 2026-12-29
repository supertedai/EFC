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

## Running an isolated revision

For an independent worker, create a disposable checkout outside the production
tree with a trusted Python environment. Use the reviewed 40-character commit
ID from the assignment as EXPECTED. Do not derive it from the fetched branch.
Use a separate output directory. Do not run unreviewed code with credentials.

```sh
set -eu
: "${EXPECTED:?Set the reviewed full commit ID}"
work=$(mktemp -d)
git init -q "$work/src"
git -C "$work/src" fetch --no-tags --depth=1 https://github.com/supertedai/EFC.git "$EXPECTED"
test "$(git -C "$work/src" rev-parse FETCH_HEAD)" = "$EXPECTED"
git -C "$work/src" checkout -q --detach "$EXPECTED"
cd "$work/src"
export PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
python3 -B reports/atlas-779/check_revision.py --expect "$EXPECTED" > "$work/checks.json"
```

A worker with an existing trusted checkout at the reviewed SHA can run the last
command directly. The runner checks the full ID, clean tree and bridge fields.
It uses synthetic examples without external data, writes only to stdout and
never fetches code itself. A zero exit means the checks ran successfully.
Read each `bridges` entry's `status` for the default interface. A restricted
entry can also supply `checked_methods`. A partial calculation never unlocks
a different method. The wider suite includes five tests that read the actual remote-tracking
ref `origin/main`. The detached fetch above is enough for the revision runner
but does not create that ref. Before the wider suite in a fresh checkout, run
`git fetch --no-tags --depth=1 https://github.com/supertedai/EFC.git refs/heads/main:refs/remotes/origin/main`
and record `git rev-parse origin/main` separately. Leave HEAD on the reviewed
commit. Use the commands at the top or replay with `python3 reports/atlas-779/replay.py . "$work/replay"`.

## Resolving nodes in an isolated checkout

Use the same independently reviewed `EXPECTED` as above. The local JSON report
now separates three questions. Which software was exercised? Which directed
calculation can a source node request? What evidence belongs to that source?
The runner answers the first two and never changes the third.

```sh
python3 -B reports/atlas-779/check_revision.py --expect "$EXPECTED" --emne "tilbakekobling"
python3 -B reports/atlas-779/check_revision.py --expect "$EXPECTED" --node efc.rotation_engine
python3 -B reports/atlas-779/check_revision.py --expect "$EXPECTED" --node homo.fluxus
python3 -B reports/atlas-779/check_revision.py --expect "$EXPECTED" --node efc.lag_d --input-unit 1 --values 0 1
python3 -B reports/atlas-779/check_revision.py --expect "$EXPECTED" --node h2o.liquid --preview-water --input-unit K --values 273.16 300
```

The declared expansion calculation and the separate water preview use the repository reference parameters. No fitting
or live data are involved. The CLI rejects the entire request on an unknown
node, wrong unit, unreviewed direction or out-of-window coordinate.

| Source | Output | Checked input window | Limit |
| --- | --- | --- | --- |
| `efc.lag_d` | Expansion rate in km/s/Mpc | Redshift 0 to 2 | No independent entropy dynamics or estimate of g and T |
| `h2o.liquid` | Saturation pressure in Pa | Temperature 273.16 to 373.15 K | Liquid-vapour boundary only. The triple point is an input |

The liquid-water calculation is an isolated preview. Calling it directly
requires `--preview-water`. The comparison always marks it as undeclared.
The water probe compares adjacent log pressure ratios with a separate
Gauss-Legendre integration of the same constitutive law. This checks the
implementation. It provides no independent experimental measurement.
The gas node also refers to sublimation, and the other water nodes describe
different domains. None inherits this calculation. A climate temperature
does not compute the clarity field. Orbital energy does not give impact risk.

The topic-only mode translates the exact Norwegian search terms
`tilbakekobling` and `entropitilbakekobling` for lookup. It runs no calculation.

Without `--node` or `--emne` the report includes all 127 local routes, including internal
nodes. Keep it local. The public atlas continues to exclude internal nodes.

| Kind | Count | Behaviour |
| --- | ---: | --- |
| engine | 20 | 16 checked defaults and four blocked defaults with six restricted operations |
| synthetic_only | 12 | Explicitly named example cases with reference outputs, rejection and repeatability checks |
| calculation | 1 | Directed, unit-checked calculation using the reference fixtures |
| association_only | 8 | File association with no executable edge |
| no_calculation | 86 | No approved route |

The 12 examples exercise abstract models. Eleven lack a canonical parameter
source. The remaining example needs no parameters. The report shows differences
between generated regime text and curated text. It leaves both intact. Example
output units describe only the exercised method. A passing example grants no
permission to route other nodes or promote any hypothesis.

### Check the route decisions and external comparisons

Run these in the same clean, isolated checkout as above. Keep the inventory
and review local. They include nonpublic nodes and use synthetic test inputs.

```sh
python3 -B reports/atlas-779/check_revision.py --expect "$EXPECTED" --review
python3 -B scripts/maintenance/efc_atlas_calculate.py --diagnose
python3 -B reports/atlas-779/check_revision.py --expect "$EXPECTED" --compare
python3 -B reports/atlas-779/search_eval.py --expect "$EXPECTED"
```

The review reports explicit sources for one engine and local reference
values for that engine and fifteen more. The four restricted defaults
only report available methods and reasons for withholding the default.
Diagnostics demonstrate parameter blindness, dependence on additional
geometry and halo prescriptions, and the mass-unit dependence of active mu.
The twelve additional examples in the inventory bind test inputs to their
source functions and report unknown units explicitly. Their fixture hashes
document reproducibility and carry no calibration authority.

The comparison is **retrospective**. Its two JSON records include the
revision, source, unit, actual coordinates and values, attribution limits
and a digest of each record before the sha256 field is added. No verdict
is issued. No output is eligible for training or written to the ledger.

* H(z) uses all eight redshifts and total uncertainties from
  [Moresco et al., Table 4](https://arxiv.org/pdf/1201.3609#page=22).
  Compute the sum of squared residuals divided by squared total errors
  for each reduction separately, alongside flat LCDM at the same H0 and
  matter density. BC03 and MaStro reduce the same data. No covariance
  matrix or model ranking is assumed. The solver constraint residual
  is an internal diagnostic on a separate 201-point grid.
* Water uses [NISTIR 5078, table 1](https://www.nist.gov/system/files/documents/srd/NISTIR5078-Tab1.pdf)
  at 20, 40, 60, 80 and 100 degrees Celsius. The tabulated IAPWS-95
  pressures are calculated references. Convert MPa to Pa and report
  signed relative differences. There is no independent phase measurement.
* Search compares topic ranking with a phrase-count baseline over the
  public nodes. This twelve-topic set was used to develop the ranking.
  Retain broad-query warnings. Testing research decisions still requires
  new examples and independent labels.

## Local engine checks

The nineteen local scopes in `scripts/atlas_engine_scopes.json`
require 168 named checks. They describe each engine's own output.
Only an independently reviewed COMPUTED_BY pair can authorize a calculation
for a different node. The public view omits internal nodes.

| Module | Examples of checks and limits |
| --- | --- |
| enerflyt | Balance, scaling and deficit at an empty buffer |
| grid_mikro | Two activation laws, density scaling and saturation |
| growth | Matter-only growth and an independent flux integral |
| hubble | H(0), redshift bounds, matter limit and response sign |
| jordskjelv | Require mean slip in metres for M0 = rigidity × area × slip. Stress sets the trigger. |
| cluster | Conditional PS and ST abundance per logarithmic and linear mass interval |
| lensing | Circular PIEMD convergence for a supplied lens in the projected plane |
| rotation | EFC-R derivative, potential zero, sign and amplitude degeneracy. The uniform core remains parameter blind. |
| klima | Power balance, albedo domain and the strict freezing cutoff |
| mu_kz | Signed density perturbation, exact zero-source limit and density boundary. Active mu fails the mass-unit test. |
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

## What can be calculated

- **Earthquake.** The original release formula used strain in place of slip.
  Supply `slip_m` independently as required by the
  [moment definition](https://www.usgs.gov/programs/earthquake-hazards/earthquake-magnitude-energy-release-and-shaking-intensity).
  The fixture value is synthetic. No geometry or event forecast follows from it.
- **Rotation.** [EFC-R](../../theory/formal/efc-r-model/minimal_spec.tex)
  gives the full derivative of the modified potential. Call `efc_r_velocity`
  with a signed baryonic potential, its radial derivative, a declared zero,
  entropy endpoints and scale. The potential zero matters for a nonzero gradient.
  Only the products of alpha with the two endpoints enter. A speed curve cannot
  identify all three amplitudes. No sign choice for the legacy integral, fit
  to galaxies or revision to the screening-law result is made here.
- **Lensing.** [PIEMD](../../docs/papers/efc/bullet_cluster_efc/src/asig_2d_piemd.py)
  supplies the circular limit of `piemd_kappa`. A lens profile at projected
  radii does not define an EFC map at angles. The critical surface density
  and the lens geometry are external.
- **Clusters.** [HMF step 5](../../docs/papers/efc/jwst_hmf_prereg_v4/src/jwst_hmf_prereg_v4.py)
  supplies Press-Schechter and Sheth-Tormen. `dn_dln_mass` and `dn_dmass`
  require an explicit prescription, comoving mean density, sigma and its
  slope at supplied masses and a common redshift. Neither derives a spectrum
  or a collapse threshold from alpha_cluster.
- **Poisson coupling.** [Action](../../docs/papers/efc/EFC_Relativistic_Action_Field_Equations_Perturbation_Theory_and_Extraction/index.json)
  equations 17 and 48 give `delta_phi` for a supplied perturbation.
  `mu_zero_source` requires gamma0 exactly zero and F positive. The caller must
  establish the quasi-static regime. For a dimensionless field in natural units
  with mass scale doubled, the general Eq. 28 changes from 0.57576 to 0.50952
  in the test. It remains a fixed-unit diagnostic. No connection to growth
  is inferred from a shared node.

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
module. Groups B, Q and V add 41 faults in the five reviewed engines.
These require a failing assertion in the selected module tests.
The complete replay has 195 selected faults and 14 clean control groups.

The runner executes each group first without a fault. A detected case requires an assertion
failure or a named contract rejection. Missing test selectors, changed
mutation anchors, timeouts and unexpected errors require inspection.
A nonzero exit means a control failed, a case survived or an error occurred.
These are selected faults. A clean run makes no claim about all possible
mutations or the empirical validity of a model.

## Running a restricted calculation

From a trusted checkout, list the six reviewed operations and their units.

```sh
python3 -B scripts/maintenance/efc_atlas_calculate.py --list
```

Pass one JSON request on standard input. This synthetic lens example returns
two dimensionless convergence values for supplied projected radii.

```sh
python3 -B scripts/maintenance/efc_atlas_calculate.py <<'JSON'
{
  "node": "efc.lensing_engine",
  "method": "piemd_kappa",
  "regime": "circular_projected_lens",
  "inputs": {
    "radius_kpc": [0, 4], "sigma0_km_s": 180,
    "core_kpc": 3, "cut_kpc": 12, "sigma_crit": 2000000000
  },
  "units": {
    "radius_kpc": "kpc", "sigma0_km_s": "km/s",
    "core_kpc": "kpc", "cut_kpc": "kpc", "sigma_crit": "Msun/kpc^2"
  }
}
JSON
```

Supply all fields listed for the method. Arrays must be aligned. For halo
counts also set `inputs.prescription` to `PS` or `ST`. Supply the rotation
potential zero in kpc or use the literal string `"infinity"`. For the field
operators, M is one common natural mass unit. The caller must establish the
regime, including the quasi-static condition where required. A unit label
is a declaration. The program cannot verify the provenance of a number.

The command runs the implementation probes and retains the blocked default
status, method, source, limits, output unit and `transfers_evidence: false`.
An unreviewed method, a mismatched unit, or an out-of-domain request fails.
None of these operations opens the four unresolved default predictions.

## Independent text-mutation check

This optional command needs an independently supplied, trusted
`mutasjonstest.py` with the JSON declaration and JUnit interface. It executes
that file as supplied and records its SHA-256. No external tool is installed
or downloaded here. Set EXPECTED to the reviewed full commit ID, TOOL to
the absolute tool path, and OUT to a **new** directory outside the checkout.
Use the same prerequisites as the browser suite above.

```sh
python3 -B reports/atlas-779/house_check.py --expect "${EXPECTED:?}" \
    --tool "${TOOL:?}" --out "${OUT:?}" --workers 2
python3 -B reports/atlas-779/house_check.py --expect "${EXPECTED:?}" \
    --tool "${TOOL:?}" --out "${OUT:?}-operators" --groups A
```

The first command measures the original 195 cases. The second measures
22 extra faults in the new interface. To repeat only the 61 cases that
previously lacked an independent result, add `--groups R I L S D G U`
to the first command and use another new output directory.

- R, I and L read committed snapshots. S also exercises the Git-backed
  schema test. Each pytest process gets its own temporary repository.
- S and D use 20 single-span text edits. A separate regression compares
  the resulting JSON to the original replay. D tests the data contract
  directly. A rejected generator invocation cannot count as a failed test.
- G and U rebuild the public views from the actual edited sources
  before testing. The controls use the same build path. Chromium is required.
- The opt-in pytest plugin preserves the selected tests and copies their
  JUnit reports. It does not change exit codes. The tool owns the raw verdict.
  Each group has a clean control. Input fingerprints associate each XML
  file with its mutation independently of execution order.

Read `manifest.json`, `cases.csv` and each group's `house.log` and XML.
A nonzero exit requires investigation. Check the raw verdict and the
separate audit column. A missing report, skipped test, collection error,
unmatched test or unexpected failure such as a browser timeout cannot
pass the audit. The two runners share test assertions and fault definitions.
Their agreement measures reproducibility for those faults. Experimental
validation and the wider regression suite remain separate checks.
