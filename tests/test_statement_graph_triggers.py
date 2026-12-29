"""The statement-graph job must start when something it reads changes.

A PR that changed only governance/ownership-register.json got no ownership
verdict (measured on #722, t_7862b67e), because the trigger list named what the
job inspects and not what it reads. The rule here is derived where it can be:
every script and test a `run:` line names, and every sibling module those import
(followed transitively), must be covered by the trigger list.

LIMIT: data files are not derivable from imports, so they are listed by hand in
DATA. A new data input still needs a human to add it there.
"""
from __future__ import annotations

import ast
import fnmatch
import re
from pathlib import Path

import yaml

ROT = Path(__file__).resolve().parents[1]
WORKFLOW = ROT / ".github" / "workflows" / "efc-statement-graph.yml"
STI = re.compile(r"(?:scripts|tests)/[A-Za-z0-9_./-]+\.(?:py|json)")


def _dok() -> dict:
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))


def _wf() -> dict:
    d = _dok()
    # YAML 1.1 reads a bare `on` key as boolean True. The document is still the
    # contract; only the key's spelling is a parser accident.
    return d.get(True) or d.get("on") or {}


def _paths(hendelse: str) -> list[str]:
    return list(_wf()[hendelse]["paths"])


def _run_lines() -> list[str]:
    return [s["run"] for s in _dok()["jobs"]["statement-graph"]["steps"] if "run" in s]


def test_pull_request_and_push_paths_are_identical():
    on = _wf()
    assert _paths("pull_request") == _paths("push"), (
        "the PR list and the main list answer the same question and must not "
        "drift apart; edit both")
    assert on["push"]["branches"] == ["main"]


# Read by the job's steps, not reachable through imports.
DATA = (
    ".github/workflows/efc-statement-graph.yml",  # the job itself
    "governance/ownership-register.json",        # validate_ownership.py
    "wiki/Home.md",                              # owned content in the register
    "public/graph/x.yaml",                       # statement_graph_check.py
    "public/page-meta/x.yaml",                   # statement_graph_check.py
    "public/candidates/open/x.yaml",             # validate_repo.py
    "logs/activity.jsonl",                       # validate_activity_log.py
    "schemas/insight-candidate.schema.json",     # triage_insikt.py
)


def _uncovered(files) -> list[str]:
    paths = _paths("pull_request")
    return sorted(f for f in files if not any(fnmatch.fnmatch(f, g) for g in paths))


def _siblings(rel: str) -> set[str]:
    """Modules under scripts/maintenance/ that `rel` imports, at any depth.
    Also names given as strings, for `importlib` and path-based loading."""
    tree = ast.parse((ROT / rel).read_text(encoding="utf-8"))
    names: set[str] = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            names |= {a.name.split(".")[-1] for a in n.names}
        elif isinstance(n, ast.ImportFrom):
            names |= {(n.module or "").split(".")[-1], *(a.name for a in n.names)}
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and len(n.value) < 80:
            names.add(n.value.rsplit("/", 1)[-1].removesuffix(".py"))
    out = {f"scripts/maintenance/{n}.py" for n in names if re.fullmatch(r"\w+", n)}
    return {f for f in out if (ROT / f).is_file()}


def _closure() -> set[str]:
    seen: set[str] = set()
    queue = [f for run in _run_lines() for f in STI.findall(run)]
    while queue:
        f = queue.pop()
        if f not in seen:
            seen.add(f)
            queue += _siblings(f) if f.endswith(".py") else []
    return seen


def test_the_data_the_job_reads_starts_it():
    assert _uncovered(DATA) == []


def test_everything_the_job_runs_or_imports_starts_it():
    closure = _closure()
    assert "scripts/maintenance/_repo_tre.py" in closure, "imports are not followed"
    assert "scripts/maintenance/kanon_hash.py" in closure, "imports are not followed"
    assert _uncovered(closure) == []


def test_this_test_is_run_by_the_job():
    """A test that CI never runs is documentation, not a gate."""
    assert any("tests/test_statement_graph_triggers.py" in run for run in _run_lines())
