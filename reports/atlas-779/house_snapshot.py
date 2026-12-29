"""Opt-in pytest preparation for the external text-mutation runner.

The host keeps its original copy guard, pytest command and verdict policy.
This plugin never changes test outcomes. It saves the original JUnit reports
and provides real Git snapshots for tests that read committed content.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def edited_bytes(source, edit):
    """Translate the runner's declaration to its expected bytes for verification."""
    return source.replace(edit["fra"].encode(), edit["til"].encode(), 1)


def fingerprint(root, targets, replacement=None):
    """Identify the input bytes before a build, independent of run order."""
    digest = hashlib.sha256()
    for path in sorted(targets):
        data = (root / path).read_bytes()
        if replacement and path == replacement["fil"]:
            data = edited_bytes(data, replacement)
        digest.update(path.encode() + b"\0" + hashlib.sha256(data).digest())
    return digest.hexdigest()


def checkout(source, work, build):
    """Never create a .git directory or change a file in the host's copy."""
    shutil.copytree(source, work)

    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

    def run(*cmd):
        subprocess.run(cmd, cwd=work, env=env, check=True, timeout=90, capture_output=True)

    run("git", "init", "-q", "-b", "snapshot")
    if build:
        run(sys.executable, "-B", "scripts/maintenance/efc_atlas_generator.py")
    run("git", "add", "-f", ".")
    run("git", "-c", "user.name=Atlas test", "-c", "user.email=atlas@localhost",
        "commit", "-qm", "Test snapshot")
    run("git", "update-ref", "refs/remotes/origin/main", "HEAD")


def pytest_sessionstart(session):
    # The runner sets these variables for one group in an isolated process.
    folder = Path(os.environ["ATLAS_CASE_LOGS"])
    spec = json.loads((folder / "inputs.json").read_text(encoding="utf-8"))
    source = Path.cwd()
    name = spec["names"][fingerprint(source, spec["targets"])]
    session.config._atlas_xml = folder / (name + ".xml")
    if spec["group"] not in {"R", "I", "L", "S", "G", "U"}:
        return
    scratch = tempfile.TemporaryDirectory(prefix="atlas-check-")
    session.config.add_cleanup(scratch.cleanup)
    work = Path(scratch.name) / "repo"
    checkout(source, work, spec["group"] in {"G", "U"})
    # Keep the same test selectors, with file paths in the rebuilt snapshot.
    session.config.args = [str(work / arg) for arg in session.config.args]
    sys.path.insert(0, str(work))


def pytest_unconfigure(config):
    dest = getattr(config, "_atlas_xml", None)
    if dest and config.option.xmlpath and Path(config.option.xmlpath).is_file():
        shutil.copyfile(config.option.xmlpath, dest)
