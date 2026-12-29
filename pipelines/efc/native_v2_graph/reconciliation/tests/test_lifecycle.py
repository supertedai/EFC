#!/usr/bin/env python3
"""Behaviour-level tests for the worker-owned solver lifecycle (card t_d73cba46).

These spawn real processes. They assert the owner's five requirements from
2026-12-03, item 2, plus the abrupt-death failsafe:

  * a second dispatch is refused while the solver group is alive;
  * SIGTERM (what a reclaim sends) takes the whole group down, including a
    grandchild, and `ps -g <pgid>` is empty afterwards;
  * a stale claim is taken over explicitly and archives the old claim;
  * an abrupt worker death (SIGKILL) still ends the solver group;
  * write-once refuses to overwrite a cell file, a manifest, or a journal.

Run: env -u PYTHONPATH <venv>/bin/python -m pytest \
        pipelines/efc/native_v2_graph/reconciliation/tests -q
"""
import json
import os
import signal
import subprocess
import sys
import time

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
RECON = os.path.dirname(HERE)
HARNESS = os.path.join(RECON, "harness")
sys.path.insert(0, os.path.join(os.path.dirname(RECON), ""))
sys.path.insert(0, HARNESS)

import controlled_matrix as cm  # noqa: E402
import lifecycle  # noqa: E402

STUB = os.path.join(HARNESS, "lifecycle_stub.py")
PY = sys.executable


def _wait_registry(path, timeout=20.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as fh:
                    data = json.load(fh)
                if data.get("solver_pgid"):
                    return data
            except (json.JSONDecodeError, OSError):
                pass
        time.sleep(0.05)
    raise TimeoutError(path)


def _spawn_worker(run_dir, label, heartbeat, extra=None, watch_pipe=False):
    argv = [PY, STUB, "worker", "--run-dir", run_dir, "--label", label,
            "--heartbeat", heartbeat, "--log",
            os.path.join(run_dir, "solver.log"), "--seconds", "120"]
    if watch_pipe:
        argv.append("--watch-parent-pipe")
    argv.extend(extra or [])
    proc = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True)
    reg = _wait_registry(os.path.join(run_dir, f"solver_{label}.json"))
    return proc, reg


def test_sigterm_reclaim_kills_whole_group_and_refuses_duplicate(tmp_path):
    run_dir = str(tmp_path / "run")
    hb = str(tmp_path / "hb.txt")
    worker, reg = _spawn_worker(run_dir, "t1", hb)
    pgid = reg["solver_pgid"]
    try:
        # the group really contains the solver and its grandchild
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and len(lifecycle.group_pids(pgid)) < 2:
            time.sleep(0.05)
        assert len(lifecycle.group_pids(pgid)) >= 2

        # a second dispatch must be refused while the group lives
        with pytest.raises(lifecycle.ClaimError):
            lifecycle.claim_run(run_dir, "t1")

        # simulated reclaim
        os.kill(worker.pid, signal.SIGTERM)
        worker.wait(timeout=20)
        assert worker.returncode == 143
        assert lifecycle.wait_group_empty(pgid, timeout=10), lifecycle.group_pids(pgid)
        assert subprocess.run(["ps", "-o", "pid,pgid,cmd", "-g", str(pgid)],
                              capture_output=True, text=True).stdout.split() in ([], ["PID", "PGID", "CMD"])

        # after the group is gone the claim is stale and takeover is explicit
        claim = lifecycle.claim_run(run_dir, "t1")
        assert claim["status"] == "taken_over"
        assert claim["takeover_of"]["holder_pid"] == worker.pid
        assert os.path.exists(os.path.join(run_dir, claim["takeover_of_archive"]))
    finally:
        if worker.poll() is None:
            worker.kill()
        lifecycle.terminate_group(pgid)


def test_abrupt_worker_death_still_ends_solver_group(tmp_path):
    """SIGKILL leaves no handler to run; the parent-pipe watchdog must fire."""
    run_dir = str(tmp_path / "run")
    hb = str(tmp_path / "hb.txt")
    worker, reg = _spawn_worker(run_dir, "t2", hb, watch_pipe=True)
    pgid = reg["solver_pgid"]
    try:
        time.sleep(0.5)  # let the grandchild start and the watchdog block on the pipe
        os.kill(worker.pid, signal.SIGKILL)
        worker.wait(timeout=10)
        assert lifecycle.wait_group_empty(pgid, timeout=15), lifecycle.group_pids(pgid)
    finally:
        if worker.poll() is None:
            worker.kill()
        lifecycle.terminate_group(pgid)


def test_write_once_refuses_cell_manifest_and_journal(tmp_path):
    cell = str(tmp_path / "matrix_edge_legacy_continuum_N31.json")
    cm._write_new(cell, {"a": 1})
    original = open(cell, "rb").read()
    with pytest.raises(FileExistsError):
        cm._write_new(cell, {"a": 2})
    assert open(cell, "rb").read() == original

    manifest = str(tmp_path / "manifest_2026-12-03T20-00-00Z.json")
    cm._write_new(manifest, {"runs": 1})
    with pytest.raises(FileExistsError):
        cm._write_new(manifest, {"runs": 2})

    journal = str(tmp_path / "journal_x.jsonl")
    open(journal, "x").write("{}\n")
    with pytest.raises(FileExistsError):
        open(journal, "x")


def test_journal_is_incremental_and_write_once(tmp_path):
    """Incremental evidence/heartbeat: one flushed line per Picard iteration."""
    journal = str(tmp_path / "journal_edge_N11.jsonl")
    rec = cm.run(11, "edge", out_dir=None, journal_path=journal, progress=False)
    lines = [json.loads(l) for l in open(journal) if l.strip()]
    assert rec["converged"] is True
    assert len(lines) == rec["iterations"] >= 1
    assert lines[-1]["change"] < 1e-4
    assert all("wall_since_start_s" in row for row in lines)
    # the same journal path is never reused
    with pytest.raises(FileExistsError):
        cm.run(11, "edge", out_dir=None, journal_path=journal)


def test_solver_rerun_refuses_existing_cell(tmp_path):
    out = str(tmp_path / "out")
    cm.run(11, "edge", out_dir=out, source_mode="legacy_continuum")
    assert os.path.exists(os.path.join(out, "matrix_edge_legacy_continuum_N11.json"))
    with pytest.raises(FileExistsError):
        cm.run(11, "edge", out_dir=out, source_mode="legacy_continuum")
