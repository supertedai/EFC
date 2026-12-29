"""Replay selected atlas faults in disposable offline Git repositories.

Each fresh copy uses the exact source bytes recorded in inputs.tsv. Only an
explicit rejection or a regression assertion counts. The control for each
group must pass first. See README.md for prerequisites and interpretation.
"""
from collections import Counter
from pathlib import Path
import concurrent.futures as futures
import copy
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
mut = json.loads((HERE / "faults.json").read_text(encoding="utf-8"))
schema = "schema/regime_node.schema.json"
gen = "scripts/maintenance/efc_atlas_generator.py"


def apply(root, key):
    _, path, old, new = mut[key]
    if path not in FILES:
        raise ValueError(f'Undeclared target for {key}')
    f = root / path
    s = f.read_text()
    if old is not None:
        if s.count(old) != 1:
            raise ValueError((key, old, s.count(old)))
        val = s.replace(old, new)
    elif path == schema:
        # Each S case loosens exactly one constraint on ComputedBy metadata.
        j = json.loads(s)
        c = j['$defs']['CalculationRelation']['properties']['calculation']
        p = c['properties']
        if key == 'S01':
            p['transfers_evidence'] = {'type': 'boolean'}
        if key == 'S02':
            c['required'].remove('unit')
        if key == 'S03':
            p['regime'].pop('pattern')
        if key == 'S04':
            p['unresolved']['additionalProperties'] = True
        if key == 'S05':
            p['source'].pop('pattern')
        if key == 'S06':
            p['unresolved']['properties']['status'] = {'type': ['string', 'number']}
        if key == 'S07':
            p['sensitivity']['properties']['input'].pop('pattern')
        if key == 'S08':
            p['unresolved']['properties']['parameters']['uniqueItems'] = False
        val = json.dumps(j, ensure_ascii=False, indent=2) + '\n'
    else:
        # D cases make valid-looking but unreviewed statements in the bank.
        j = json.loads(s)
        rs = j['relations']
        r = next((x for x in rs if x['predicate'] == 'COMPUTED_BY'))
        c = r['calculation']
        if key == 'D01':
            c['observable'] = 'E(z)'
        if key == 'D02':
            c['unit'] = 's^-1'
        if key == 'D03':
            c['limits'] = 'The model solves an independent entropy equation.'
        if key == 'D04':
            c['regime'] = 'Only valid at rho_m/rho_crit > 1'
        if key == 'D05':
            z = copy.deepcopy(r)
            z.update(subject='h2o.solid', object='efc.water_phase_engine')
            z['calculation']['source'] = 'efc_inference/engine/water.py#WaterPhaseEngine.compute'
            rs.append(z)
        if key == 'D06':
            rs.append(copy.deepcopy(rs[0]))
        if key == 'D07':
            c['transfers_evidence'] = True
        if key == 'D08':
            rs[0]['subject'], rs[0]['object'] = (rs[0]['object'], rs[0]['subject'])
        if key == 'D09':
            c['source'] = 'efc_inference/engine/hubble.py#EFCHubble.compute'
        if key == 'D10':
            c['unresolved']['reason'] = 'The gain g=6 has been measured and confirmed.'
        if key == 'D11':
            c['sensitivity']['derivative'] = '-gamma0/(1+x)^2'
        if key == 'D12':
            c.pop('unresolved')
        val = json.dumps(j, ensure_ascii=False, indent=2) + '\n'
    if val == s:
        raise ValueError('unchanged fixture ' + key)
    f.write_text(val)
    if path.endswith('.py'):
        compile(val, path, 'exec')


DECL = 'tests/test_atlas_oppslag.py::TestDeclaredRelations'
RULES = 'tests/test_regime_node_schema.py'
LAYERS = 'tests/test_atlas_layers.py'
ENG = 'tests/test_atlas_engine_checks.py::test_registry_checks_every_bridge_without_promoting_smoke_or_evidence'
UI = 'tests/test_atlas_browser.py'
LOCAL = 'tests/test_atlas_engine_scopes.py::test_public_result_matches_scope'
TARGETS = {
    'R': [DECL, LAYERS],
    'I': [DECL, LAYERS],
    'S': [RULES + '::test_scoped_calculation_rejects_overclaims', LAYERS],
    'D': [RULES + '::test_h2o_transitions_meet_at_triple_point', ENG],
    'E': [ENG],
    'G': [DECL + '::test_only_public_pairs_reach_the_generated_views',
          UI + '::test_published_contract_in_text'],
    'U': [UI],
    'L': [LAYERS],
    'M': [LOCAL],
    'Q': ['tests/test_atlas_units.py'],
    'V': ['tests/test_atlas_rotation.py'],
    'B': ['tests/test_atlas_projections.py'],
    'C': ['tests/test_atlas_engine_checks.py'],
    'P': ['tests/test_atlas_engine_checks.py::test_plot_dependency_does_not_select_rotation_law'],
}

REJECTIONS = (
    'Gamma or its local derivative differs from the contract',
    'H(z) violates the flat zero-coupling limit or output scale',
    'H(z) violates the active initial slope',
    'H(z) returned values at the closed density wall',
)


def snapshot():
    """Read all input bytes once and record the Git blob IDs."""
    result = {}
    lines = []
    for rel in (HERE / 'paths.txt').read_text().splitlines():
        if not rel or Path(rel).is_absolute() or '..' in Path(rel).parts or ('.git' in Path(rel).parts):
            raise ValueError(rel)
        raw = (SRC / rel).read_bytes()
        sha = hashlib.sha1(b'blob %d\x00' % len(raw) + raw).hexdigest()
        result[rel] = raw
        lines.append(sha + '\t' + rel + '\n')
    (OUT / 'inputs.tsv').write_text(''.join(lines))
    return result


def run(key):
    control = key.startswith('control-')
    group = key[-1] if control else key[0]
    tests = TARGETS[group]
    if group == 'M' and not control:
        module = Path(mut[key][1]).stem
        tests = [f"{LOCAL}[{module}]"]
    # Controls always run the full browser set. Individual cases target one behavior.
    if not control and group == 'U':
        test = ('test_scoped_calculation_is_separate_from_node_questions'
                if key in ('U05', 'U06', 'U08')
                else 'test_public_directions_jump_targets_and_local_evidence')
        tests = [UI + '::' + test]
    logfile = LOGS / (key + '.log')
    log = []
    with tempfile.TemporaryDirectory(prefix='efc779-') as tmp:
        wd = Path(tmp)
        env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        env.update(
            OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1',
            PYTEST_DISABLE_PLUGIN_AUTOLOAD='1', ATLAS_BROWSER_REQUIRED='1',
            PYTHONPATH=str(wd) + os.pathsep + os.getenv('PYTHONPATH', ''),
            GIT_AUTHOR_NAME='Local review', GIT_COMMITTER_NAME='Local review',
            GIT_AUTHOR_EMAIL='review@localhost', GIT_COMMITTER_EMAIL='review@localhost',
            GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
        )

        def sh(*cmd, fail=True):
            a = subprocess.run(cmd, cwd=wd, capture_output=True, text=True, env=env, timeout=150)
            if fail and a.returncode:
                raise RuntimeError([cmd, a.stderr[-350:], a.stdout[-260:]])
            return a

        def record(msg):
            log.append(msg.replace(tmp, '[worktree]').replace(str(HERE), '[suite]').replace(str(SRC), '[source]'))
            logfile.write_text('\n'.join(log))

        def finish(state, note):
            return [key, *(['No mutation', ''] if control else mut[key][:2]), state, note]
        for rel, raw in FILES.items():
            (wd / rel).parent.mkdir(parents=True, exist_ok=True)
            (wd / rel).write_bytes(raw)
        sh('git', 'init', '-q', '-b', 'review')
        if not control:
            apply(wd, key)
        sh('git', 'add', '.')
        sh('git', 'commit', '-qm', 'isolated ' + key)
        sh('git', 'update-ref', 'refs/remotes/origin/main', 'HEAD')
        rejection = False
        # Regenerate derived surfaces so stale output alone cannot kill a mutant.
        if group in 'DGU':
            result = sh(sys.executable, gen, fail=False)
            record('Generator exit ' + str(result.returncode) + '\n' + result.stdout + result.stderr)
            if result.returncode:
                if group == 'D' and result.returncode == 1 and ('ERROR: invalid relation at index' in result.stdout):
                    rejection = True
                else:
                    return finish('error', 'unexpected build failure')
            elif control and sh('git', 'status', '--porcelain').stdout:
                return finish('error', 'stale generated control')
            else:
                sh('git', 'add', 'docs/efc-atlas/')
                sh('git', 'commit', '--allow-empty', '-qm', 'refresh generated atlas views for test')
                sh('git', 'update-ref', 'refs/remotes/origin/main', 'HEAD')
        a = sh(sys.executable, '-m', 'pytest', '-q', '-x', '-ra', '--tb=short', '-p', 'no:cacheprovider', *tests, fail=False)
        output = a.stdout + a.stderr
        record('pytest ' + ' '.join(tests) + '\n' + output)
        match = re.search('^FAILED ([^\\s]+)', output, re.MULTILINE)
        if a.returncode == 0 and 'skipped' not in output and ('passed' in output) and (not rejection):
            return finish('control' if control else 'survived', '')
        if not control and a.returncode == 1 and match and ('ERROR collecting' not in output):
            assertion = re.search('^E\\s+(?:assert |AssertionError|Failed: DID NOT RAISE)', output, re.MULTILINE)
            refusal = 'ValueError: invalid relation at index' in output
            if refusal and rejection:
                return finish('detected', 'generator + ' + match.group(1))
            # These are explicit numerical contract violations from the real probe.
            if (group == 'E' and match.group(1) == ENG
                    and any('ValueError: ' + m in output for m in REJECTIONS)):
                return finish('detected', match.group(1))
            if (group == 'M' and match.group(1) == tests[0]
                    and f'ProbeMismatch: {module}:' in output):
                return finish('detected', match.group(1))
            if (key in ('C01', 'C02') and 'unexpected capability before numerical checks' in output
                    and match.group(1) == ENG):
                return finish('detected', match.group(1))
            if group in ('B', 'V', 'Q'):
                if assertion and match.group(1).startswith(tests[0] + '::'):
                    return finish('detected', match.group(1))
                return finish('error', 'expected an assertion in the selected engine tests')
            if assertion and (not rejection) and group != 'M':
                return finish('detected', match.group(1))
        return finish('error', 'inspect log')


def main():
    keys = args[2:] or list(mut)
    if (set(keys) - mut.keys() or len(keys) != len(set(keys))
            or any(not re.fullmatch('[A-Z][0-9]{2}', k) for k in keys)):
        raise ValueError('unknown or repeated mutation id')
    controls = sorted({'control-' + k[0] for k in keys})
    rows = []

    def stage(pool, ids):
        jobs = {pool.submit(run, k): k for k in ids}
        for task in futures.as_completed(jobs):
            k = jobs[task]
            try:
                row = task.result()
            except Exception as exc:
                row = [k, '', '', 'error', type(exc).__name__]
                (LOGS / (k + '.log')).write_text(str(exc))
            rows.append(row)
            print(*row, flush=True)
            with (OUT / 'mutants.csv').open('w', newline='') as fp:
                w = csv.writer(fp)
                w.writerow(['id', 'change', 'path', 'status', 'first_detection'])
                w.writerows(sorted(rows))
    with futures.ThreadPoolExecutor(max_workers=int(os.getenv('WORKERS', '4'))) as pool:
        stage(pool, controls)
        if any((r[3] != 'control' for r in rows)):
            raise SystemExit('control failed')
        stage(pool, keys)
    scores = Counter(r[3] for r in rows)
    print(scores)
    if scores['error'] or scores['survived']:
        raise SystemExit(1)

if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) < 2:
        raise SystemExit("usage: python3 replay.py REPO NEW_OUTPUT_DIR [CASE ...]")
    SRC, OUT = (Path(p).resolve() for p in args[:2])
    OUT.mkdir(parents=True, exist_ok=False)
    LOGS = OUT / "logs"
    LOGS.mkdir()
    FILES = snapshot()
    main()
