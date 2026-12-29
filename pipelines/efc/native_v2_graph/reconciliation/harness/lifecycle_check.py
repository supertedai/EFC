#!/usr/bin/env python3
"""Lifecycle demonstration for card t_d73cba46 (owner decision 2026-12-03, item 2).

Prints a transcript: every command it runs and every observed result. It must
pass *before* the first solver call of this card.

  1. spawn a worker with a solver that has its own grandchild; record pid + pgid
  2. second dispatch while that group is alive      -> refused (no duplicate job)
  3. simulate reclaim: SIGTERM the worker            -> whole group must die
  4. `ps -o pid,pgid,cmd -g <pgid>` + /proc scan     -> empty
  5. new dispatch after reclaim                      -> explicit stale takeover
  6. write-once: existing cell JSON and manifest     -> FileExistsError, intact
  7. abrupt worker death (SIGKILL, no handler)       -> solver self-terminates
"""
from __future__ import annotations

import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import lifecycle  # noqa: E402
from controlled_matrix import _write_new  # noqa: E402

STUB = os.path.join(HERE, "lifecycle_stub.py")
PY = sys.executable


def show(cmd: str, out: str = "", erc: int | None = None) -> None:
    print(f"$ {cmd}")
    if out.strip():
        for line in out.strip().splitlines():
            print(f"  {line}")
    if erc is not None:
        print(f"  [exit={erc}]")
    print()


def wait_registry(path: str, timeout: float = 20.0) -> dict:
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
    raise TimeoutError(f"registry not written: {path}")


def run(cmd, **kw):
    proc = subprocess.run(cmd, capture_output=True, text=True, **kw)
    return proc.returncode, (proc.stdout + proc.stderr)


def main() -> int:
    work = tempfile.mkdtemp(prefix="lifecycle_check_")
    run_dir = os.path.join(work, "run")
    heartbeat = os.path.join(work, "heartbeat.txt")
    print(f"workdir: {work}\n")
    failures = []

    # ---- 1. worker + solver group -----------------------------------------
    print("[1] spawn worker (solver in its own process group)")
    worker = subprocess.Popen(
        [PY, STUB, "worker", "--run-dir", run_dir, "--label", "demo",
         "--heartbeat", heartbeat, "--log", os.path.join(work, "solver.log"),
         "--seconds", "120"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    reg = wait_registry(os.path.join(run_dir, "solver_demo.json"))
    print(f"$ {PY} {STUB} worker --run-dir {run_dir} --label demo ...")
    print(f"  worker pid={worker.pid} pgid={os.getpgid(worker.pid)}")
    print(f"  registry: solver_pid={reg['solver_pid']} solver_pgid={reg['solver_pgid']} "
          f"holder_pid={reg['holder_pid']}")
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline and not os.path.exists(heartbeat):
        time.sleep(0.05)
    print(f"  group members now: {lifecycle.group_pids(reg['solver_pgid'])}")
    print(f"  heartbeats: {sum(1 for _ in open(heartbeat))} lines\n")

    # ---- 2. duplicate dispatch while alive --------------------------------
    print("[2] second dispatch while the group is alive")
    cmd = f"{PY} {STUB} probe --run-dir {run_dir} --label demo"
    erc, out = run(cmd.split())
    show(cmd, out, erc)
    if erc != 3:
        failures.append("second dispatch was not refused")

    # ---- 3. simulated reclaim ---------------------------------------------
    print("[3] simulate reclaim: SIGTERM the worker (no SIGKILL)")
    os.kill(worker.pid, signal.SIGTERM)
    print(f"$ kill -TERM {worker.pid}")
    try:
        wout, _ = worker.communicate(timeout=20)
    except subprocess.TimeoutExpired:
        worker.kill()
        failures.append("worker did not exit after SIGTERM")
        wout = ""
    print(f"  worker exit={worker.returncode} stdout={wout.strip()}\n")

    # ---- 4. survivors ------------------------------------------------------
    print("[4] survivors in the solver group")
    pgid = reg["solver_pgid"]
    empty = lifecycle.wait_group_empty(pgid, timeout=10)
    cmd = f"ps -o pid,pgid,cmd -g {pgid}"
    erc, out = run(cmd.split())
    show(cmd, out or "<empty>", erc)
    print(f"  /proc scan for pgid={pgid}: {lifecycle.group_pids(pgid) or '<empty>'}")
    print(f"  group_empty={lifecycle.group_empty(pgid)}\n")
    if not empty:
        failures.append("processes survived the reclaim")

    # ---- 5. new dispatch after reclaim ------------------------------------
    print("[5] new dispatch after the reclaim (stale claim takeover)")
    cmd = f"{PY} {STUB} probe --run-dir {run_dir} --label demo"
    erc, out = run(cmd.split())
    show(cmd, out, erc)
    if erc != 0:
        failures.append("stale claim was not taken over")

    # ---- 6. write-once ----------------------------------------------------
    print("[6] write-once refusals")
    cell = os.path.join(work, "matrix_edge_legacy_continuum_N31.json")
    _write_new(cell, {"cell": "original"})
    before = open(cell, "rb").read()
    try:
        _write_new(cell, {"cell": "duplicate"})
        failures.append("cell JSON was overwritten")
        cell_out, cell_erc = "OVERWRITTEN", 0
    except FileExistsError as exc:
        cell_out, cell_erc = str(exc), 1
    show(f"_write_new({os.path.basename(cell)}, ...)", cell_out, cell_erc)

    manifest = os.path.join(work, "manifest_2026-12-03T20-00-00Z.json")
    _write_new(manifest, {"runs": 1})
    try:
        _write_new(manifest, {"runs": 2})
        failures.append("manifest was overwritten")
        man_out, man_erc = "OVERWRITTEN", 0
    except FileExistsError as exc:
        man_out, man_erc = str(exc), 1
    show(f"_write_new({os.path.basename(manifest)}, ...)", man_out, man_erc)
    print(f"  cell file unchanged: {open(cell,'rb').read() == before}\n")
    if open(cell, "rb").read() != before:
        failures.append("cell file content changed")

    # ---- 7. abrupt death failsafe ----------------------------------------
    print("[7] abrupt worker death (SIGKILL, no handler can run)")
    hb2 = os.path.join(work, "heartbeat2.txt")
    worker2 = subprocess.Popen(
        [PY, STUB, "worker", "--run-dir", run_dir, "--label", "demo-abrupt",
         "--heartbeat", hb2, "--log", os.path.join(work, "solver2.log"),
         "--watch-parent-pipe", "--seconds", "120"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    reg2 = wait_registry(os.path.join(run_dir, "solver_demo-abrupt.json"))
    print(f"  worker2 pid={worker2.pid} solver group={reg2['solver_pgid']} "
          f"members={lifecycle.group_pids(reg2['solver_pgid'])}")
    os.kill(worker2.pid, signal.SIGKILL)
    print(f"$ kill -KILL {worker2.pid}")
    worker2.wait(timeout=10)
    gone = lifecycle.wait_group_empty(reg2["solver_pgid"], timeout=15)
    print(f"  after SIGKILL: group_empty={lifecycle.group_empty(reg2['solver_pgid'])} "
          f"members={lifecycle.group_pids(reg2['solver_pgid']) or '<empty>'}\n")
    if not gone:
        failures.append("solver survived an abrupt worker death")

    # ---- verdict ----------------------------------------------------------
    print("=" * 68)
    if failures:
        print("FAILED:", failures)
        return 1
    print("ALL LIFECYCLE CHECKS PASSED")
    print("=" * 68)
    shutil.rmtree(work, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
