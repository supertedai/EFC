"""Check the separate mutation experiment without depending on its external tool."""
from __future__ import annotations

import json
from pathlib import Path
import runpy
import shutil
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / "reports/atlas-779"


@pytest.fixture
def house(monkeypatch):
    monkeypatch.syspath_prepend(str(SUITE))
    import house_check
    return house_check


def test_independent_edits_represent_the_same_195_inputs(house, tmp_path):
    from house_snapshot import edited_bytes
    declarations = house.declarations(ROOT)
    assert {name: len(group) for name, group in declarations.items()} == {
        **house.COUNTS, "A": 22}
    assert sum(house.COUNTS.values()) == 195
    # This comparison belongs in CI, outside both verdict paths.
    reference = runpy.run_path(str(SUITE / "replay.py"))
    cases = reference["mut"]
    paths = set((SUITE / "paths.txt").read_text().splitlines())
    original = {path: (ROOT / path).read_bytes() for path in paths}
    apply = reference["apply"]
    apply.__globals__["FILES"] = original
    for group in house.COUNTS:
        for edit in declarations[group]:
            path = edit["fil"]
            assert path == cases[edit["navn"]][1]
            source = original[path]
            target = tmp_path / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source)
            apply(tmp_path, edit["navn"])
            result = edited_bytes(source, edit)
            if group in {"S", "D"}:
                # Compare canonical JSON including the distinction between booleans and numbers.
                assert json.dumps(json.loads(result), sort_keys=True) == json.dumps(
                    json.loads(target.read_bytes()), sort_keys=True)
            else:
                assert result == target.read_bytes()


def test_independent_build_uses_edited_template_in_a_disposable_git_tree(house, tmp_path):
    from house_snapshot import checkout
    stage, work = tmp_path / "inputs", tmp_path / "snapshot"
    stage.mkdir()
    for name in (SUITE / "paths.txt").read_text().splitlines():
        (stage / name).parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(ROOT / name, stage / name)
    template = stage / "docs/efc-atlas/atlas/template.html"
    page = Path("docs/efc-atlas/atlas.html")
    untouched = (stage / page).read_bytes()
    template.write_bytes(template.read_bytes() + b"\n<!-- snapshot-probe -->\n")
    checkout(stage, work, build=True)
    assert not (stage / ".git").exists()
    assert (stage / page).read_bytes() == untouched
    built = subprocess.check_output(["git", "show", f"origin/main:{page}"], cwd=work)
    assert b"snapshot-probe" in built and built == (work / page).read_bytes()
    assert subprocess.check_output(["git", "status", "--porcelain"], cwd=work) == b""


@pytest.mark.parametrize("verdict,body,ok", [
    ("DREPT", '<testcase name="active"><failure message="assert 1 == 2"/></testcase>', True),
    ("DREPT", '<testcase name="active"><failure message="TimeoutError"/></testcase>', False),
    ("DREPT", '<testcase name="active"><failure message="KeyError"/></testcase>', False),
    ("DREPT", '<testcase name="active"><error/></testcase>', False),
    ("DREPT", '<testcase name="active"><skipped/></testcase>', False),
    ("DREPT", '<testcase name="other"><failure message="assert False"/></testcase>', False),
    ("DREPT", '<testcase name="active"/>', False),
    ("DREPT", '', False),
    ("OVERLEVDE", '<testcase name="active"/>', False),
])
def test_errors_and_missing_measurements_do_not_count(house, tmp_path, verdict, body, ok):
    (tmp_path / "control.xml").write_text('<testsuite><testcase name="active"/></testsuite>')
    report = tmp_path / "case.xml"
    assert not house.audit(report, verdict)[0]
    report.write_text(f'<testsuite>{body}</testsuite>')
    assert house.audit(report, verdict)[0] is ok
