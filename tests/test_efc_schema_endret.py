"""The decision behind the required `schema-gate` check (t_8a2df9c1).

`changes` runs `efc_schema_endret.py` to decide whether the full schema job
is needed. A wrong «no» is the dangerous direction: the schema job is skipped,
the gate reads «skipped on purpose» and is green without measuring anything.
These tests therefore bind the glob rules the old `on.<event>.paths` filter
used, and that every kind of doubt means «run».
"""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

ROT = Path(__file__).resolve().parents[1]
SKRIPT = ROT / "scripts" / "maintenance" / "efc_schema_endret.py"

_spec = importlib.util.spec_from_file_location("efc_schema_endret", SKRIPT)
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)


def _watched() -> list[str]:
    wf = yaml.safe_load((ROT / ".github/workflows/efc-schema.yml").read_text(encoding="utf-8"))
    return mod.parse_patterns(wf["jobs"]["changes"]["env"]["WATCHED"])


@pytest.mark.parametrize("pattern,path,hit", [
    ("efc_inference/engine/**", "efc_inference/engine/a/b.py", True),
    ("efc_inference/engine/**", "efc_inference/engine.py", False),
    ("schema/framework_atlas.*", "schema/framework_atlas.jsonld", True),
    ("schema/framework_atlas.*", "schema/framework_atlas/x.json", False),
    (".github/workflows/*.yml", ".github/workflows/efc-schema.yml", True),
    (".github/workflows/*.yml", ".github/workflows/sub/x.yml", False),
    ("Makefile", "Makefile", True),
    ("Makefile", "docs/Makefile", False),
    ("Makefile", "Makefile.bak", False),
    ("efc_inference/__init__.py", "efc_inference/__init__.pyc", False),
    ("docs/**/x.md", "docs/x.md", True),
    ("docs/**/x.md", "docs/a/b/x.md", True),
    ("docs/concepts.jsonld", "docs/conceptsXjsonld", False),
])
def test_glob_follows_github_path_filter_rules(pattern, path, hit):
    assert bool(mod.matching([path], [pattern])) is hit


def test_watched_list_is_the_one_in_the_workflow_and_not_empty():
    stier = _watched()
    assert len(stier) >= 40, f"WATCHED has only {len(stier)} entries"
    for sti in ("scripts/maintenance/efc_schema_endret.py",
                "tests/test_efc_schema_endret.py",
                ".github/workflows/efc-schema.yml"):
        assert sti in stier, f"{sti} is not watched — a change to it skips the check of itself"


def test_a_change_outside_the_watched_list_skips():
    run, _ = mod.decide("pull_request", ["README.md", "docs/public/x.html"], _watched())
    assert run is False


def test_a_watched_change_runs():
    run, why = mod.decide("pull_request", ["README.md", "docs/efc-atlas/atlas/data.mjs"], _watched())
    assert run is True and "data.mjs" in why


@pytest.mark.parametrize("event,before", [
    ("workflow_dispatch", None),
    ("schedule", None),
    ("", None),
    ("push", None),
    ("push", "0" * 40),
])
def test_doubt_means_run(event, before):
    assert mod.changed_files(event, before) is None
    run, _ = mod.decide(event, None, _watched())
    assert run is True


# --- the script as CI runs it, in a real repository -------------------------

def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
        cwd=cwd, check=True, capture_output=True, text=True,
        env={"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1",
             "HOME": str(cwd), "PATH": os.environ.get("PATH", "/usr/bin:/bin")}).stdout.strip()


def _run(cwd: Path, event: str, before: str = "", watched: str = "Makefile\n") -> tuple[int, str]:
    out = cwd / "out.txt"
    out.write_text("", encoding="utf-8")
    r = subprocess.run(["python3", str(SKRIPT)], cwd=cwd, capture_output=True, text=True,
                       env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                            "GITHUB_EVENT_NAME": event, "BEFORE": before,
                            "GITHUB_OUTPUT": str(out), "WATCHED": watched,
                            "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1",
                            "HOME": str(cwd)})
    return r.returncode, out.read_text(encoding="utf-8")


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    if not shutil.which("git"):
        pytest.skip("git is not installed")
    (tmp_path / "README.md").write_text("a\n", encoding="utf-8")
    (tmp_path / "Makefile").write_text("a:\n", encoding="utf-8")
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "base")
    return tmp_path


def test_script_skips_an_unwatched_pr(repo: Path):
    (repo / "README.md").write_text("b\n", encoding="utf-8")
    _git(repo, "commit", "-qam", "readme")
    assert _run(repo, "pull_request") == (0, "schema=false\n")


def test_script_runs_a_watched_pr(repo: Path):
    (repo / "Makefile").write_text("b:\n", encoding="utf-8")
    _git(repo, "commit", "-qam", "make")
    assert _run(repo, "pull_request") == (0, "schema=true\n")


def test_script_reads_a_push_from_before(repo: Path):
    before = _git(repo, "rev-parse", "HEAD")
    (repo / "Makefile").write_text("b:\n", encoding="utf-8")
    _git(repo, "commit", "-qam", "make")
    (repo / "README.md").write_text("b\n", encoding="utf-8")
    _git(repo, "commit", "-qam", "readme")
    # The watched change is in the OLDER of the two commits: the range must
    # cover the whole push, not only its last commit.
    assert _run(repo, "push", before=before) == (0, "schema=true\n")


def test_script_runs_when_git_cannot_answer(repo: Path):
    # A `before` that is not in the history (force push) is doubt.
    assert _run(repo, "push", before="1" * 40) == (0, "schema=true\n")
    # A PR merge commit without a parent (shallow clone) is doubt too.
    assert _run(repo, "pull_request") == (0, "schema=true\n")


def test_an_empty_watched_list_is_a_failure_not_a_skip(repo: Path):
    rc, out = _run(repo, "pull_request", watched="\n  \n")
    assert rc != 0 and out == ""
