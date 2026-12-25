"""Run the 195 atlas cases with an external, unmodified text-mutation tool."""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from xml.etree import ElementTree

from check_revision import verify_checkout
from house_snapshot import fingerprint
from structural_cases import substitutions

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REGISTRY = ("tests/test_atlas_engine_checks.py::"
            "test_registry_checks_every_bridge_without_promoting_smoke_or_evidence")
PUBLIC = "tests/test_atlas_oppslag.py::TestDeclaredRelations"
BROWSER = "tests/test_atlas_browser.py"
LAYERS = "tests/test_atlas_layers.py"
RULES = "tests/test_regime_node_schema.py"
READERS = [PUBLIC, LAYERS]
TESTS = {
    "A": ["tests/test_atlas_calculate.py"],
    "R": READERS, "I": READERS, "L": [LAYERS],
    "S": [RULES + "::test_scoped_calculation_rejects_overclaims",
          LAYERS + "::test_schema_closes_the_scope"],
    "D": [RULES + "::test_h2o_transitions_meet_at_triple_point", REGISTRY],
    "G": [PUBLIC + "::test_only_public_pairs_reach_the_generated_views",
          BROWSER + "::test_published_contract_in_text"],
    "U": [BROWSER + "::test_public_directions_jump_targets_and_local_evidence",
          BROWSER + "::test_scoped_calculation_is_separate_from_node_questions"],
    "M": ["tests/test_atlas_engine_scopes.py::test_public_result_matches_scope"],
    "E": [REGISTRY], "B": ["tests/test_atlas_projections.py"],
    "Q": ["tests/test_atlas_units.py"], "V": ["tests/test_atlas_rotation.py"],
    "C": ["tests/test_atlas_engine_checks.py"],
    "P": ["tests/test_atlas_engine_checks.py::test_plot_dependency_does_not_select_rotation_law"],
}
COUNTS = dict(R=14, I=7, L=7, S=8, D=12, G=5, U=8, M=82, E=7, B=14, Q=15, V=12, C=3, P=1)


def declarations(root):
    edits = substitutions(root)
    faults = json.loads((HERE / "faults.json").read_text(encoding="utf-8"))
    expected = {f"{g}{i:02d}" for g, n in COUNTS.items() for i in range(1, n + 1)}
    if set(faults) != expected or set(edits) != {k for k in expected if k[0] in "SD"}:
        raise ValueError("Unexpected mutation inventory")
    operator_faults = json.loads((HERE / "operator_faults.json").read_text(encoding="utf-8"))
    if set(operator_faults) != {f"A{i:02d}" for i in range(1, 23)}:
        raise ValueError("Unexpected operator mutation inventory")
    for key, pair in operator_faults.items():
        faults[key] = ["operator", "scripts/maintenance/efc_atlas_calculate.py", *pair]
    groups = {k: [] for k in TESTS}
    for key, (_, file, old, new) in faults.items():
        if key in edits:
            old, new = edits[key]
        path = root / file
        if not path.resolve().is_relative_to(root) or not path.is_file():
            raise ValueError(f"{key}: target outside snapshot")
        raw = path.read_bytes()
        if not old or old == new or raw.count(old.encode()) != 1:
            raise ValueError(f"{key}: missing or ambiguous anchor")
        if path.suffix == ".py":
            compile(raw.replace(old.encode(), new.encode(), 1), file, "exec")
        groups[key[0]].append(dict(navn=key, fil=file, fra=old, til=new))
    return groups


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def audit(xml, verdict):
    """House verdicts stand. An unverified cause cannot pass the extra audit."""
    if not xml.is_file():
        return False, "missing junit"
    cases = list(ElementTree.parse(xml).getroot().iter("testcase"))
    if not cases or any(c.find("error") is not None or c.find("skipped") is not None
                        for c in cases):
        return False, "missing test, error or skip"
    failed = [c for c in cases if c.find("failure") is not None]
    if verdict == "control":
        return (not failed), f"{len(cases)} tests"
    if len(failed) != 1 or verdict != "DREPT":
        return False, f"{len(failed)} failed tests"
    case, = failed
    reference = xml.with_name("control.xml")
    if not reference.is_file():
        return False, "missing control"
    identity = (case.get("classname"), case.get("name"))
    if not identity[1] or identity not in {
            (c.get("classname"), c.get("name"))
            for c in ElementTree.parse(reference).iter("testcase")}:
        return False, "failure outside the baseline"
    # A call-phase timeout is also a JUnit failure. Keep the raw verdict in
    # the CSV but flag it for review unless the cause is a tested rejection.
    message = case.find("failure").get("message", "")
    group = xml.stem[0]
    if message.startswith(("AssertionError", "assert ", "Failed: DID NOT RAISE")):
        kind = "assertion"
    elif group == "M" and message.startswith("atlas_probe.ProbeMismatch:"):
        kind = "numerical probe"
    elif group == "D" and message.startswith("ValueError: invalid relation at index "):
        kind = "relation contract"
    elif group == "C" and message.startswith("ValueError: efc.") and (
            "unexpected capability before numerical checks" in message):
        kind = "capability contract"
    elif group == "E" and message.startswith((
            "ValueError: Gamma or its local derivative differs from the contract",
            "ValueError: H(z) violates ", "ValueError: H(z) returned values at the closed density wall")):
        kind = "expansion contract"
    else:
        return False, "inspect failure: " + message[:120]
    return True, kind + " / " + "::".join(part for part in identity if part)


def run_group(tool, stage, out, group, mutations, env):
    folder = out / group
    folder.mkdir()
    decl = folder / "cases.json"
    write_json(decl, {"tester": TESTS[group], "mutasjoner": mutations})
    targets = sorted({m["fil"] for m in mutations})
    names = {fingerprint(stage, targets): "control"}
    for m in mutations:
        names[fingerprint(stage, targets, m)] = m["navn"]
    if len(names) != len(mutations) + 1:
        raise ValueError(f"{group}: duplicate materialized inputs")
    write_json(folder / "inputs.json", dict(group=group, targets=targets, names=names))
    proc = subprocess.run([sys.executable, "-B", str(tool), "--rot", str(stage),
                           "--tidsgrense", "180", str(decl)], cwd=stage, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          env=dict(env, ATLAS_CASE_LOGS=str(folder)))
    (folder / "house.log").write_text(proc.stdout, encoding="utf-8")
    results = dict((key, status) for status, key in re.findall(
        r"^(\S+)\s+([A-Z]\d{2})\s+\(", proc.stdout, re.MULTILINE))
    rows = []
    for name in names.values():
        status = "control" if name == "control" else results.get(name, "missing")
        good, detail = audit(folder / (name + ".xml"), status)
        if name == "control" and not good:
            status = "invalid_control"
        rows.append([group, name, status, good, detail])
    ok = (proc.returncode == 0 and all(row[3] for row in rows)
          and set(results) == {m["navn"] for m in mutations})
    print(group, "OK" if ok else "CHECK", len(mutations), flush=True)
    return ok, rows


def snapshot(stage, env):
    manifest = {}
    for rel in (HERE / "paths.txt").read_text().splitlines():
        path = ROOT / rel
        if not rel or Path(rel).is_absolute() or set(Path(rel).parts) & {"..", ".git"}:
            raise ValueError(f"unsafe path: {rel}")
        if path.is_symlink() or not path.resolve().is_relative_to(ROOT):
            raise ValueError(f"not a regular input: {rel}")
        target = stage / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        manifest[rel] = hashlib.sha256(target.read_bytes()).hexdigest()
    for args in (["init", "-q"], ["add", "-f", "."]):
        subprocess.run(["git", *args], cwd=stage, env=env, check=True)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tool", type=Path, required=True)
    parser.add_argument("--expect", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--groups", nargs="+", choices=TESTS, default=list(COUNTS))
    parser.add_argument("--workers", type=int, choices=range(1, 9), default=2)
    args = parser.parse_args()
    rev = verify_checkout(args.expect)
    out, tool = args.out.resolve(), args.tool.resolve(strict=True)
    if out.is_relative_to(ROOT) or len(set(args.groups)) != len(args.groups):
        parser.error("Use a new output directory outside the checkout and distinct groups")
    out.mkdir(parents=True, exist_ok=False)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "PYTEST_"))}
    env.update(PYTHONPATH=os.pathsep.join(filter(None, [str(HERE), env.get("PYTHONPATH")])),
               PYTEST_PLUGINS="house_snapshot", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
               ATLAS_BROWSER_REQUIRED="1", PYTHONDONTWRITEBYTECODE="1",
               OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    with tempfile.TemporaryDirectory(prefix="atlas-input-") as temp:
        stage = Path(temp)
        inputs = snapshot(stage, env)
        cases = declarations(stage)
        write_json(out / "manifest.json", dict(revision=rev, inputs=inputs,
                   tool_sha256=hashlib.sha256(tool.read_bytes()).hexdigest(), groups=args.groups))
        with ThreadPoolExecutor(args.workers) as pool:
            jobs = [pool.submit(run_group, tool, stage, out, g, cases[g], env) for g in args.groups]
            results = [job.result() for job in jobs]
    rows = [row for _, records in results for row in records]
    with (out / "cases.csv").open("w", newline="", encoding="utf-8") as fp:
        writer = csv.writer(fp)
        writer.writerow(["group", "id", "house", "audit_ok", "test"])
        writer.writerows(rows)
    verify_checkout(rev)
    print(dict(Counter(row[2] for row in rows)))
    return 0 if all(ok for ok, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
