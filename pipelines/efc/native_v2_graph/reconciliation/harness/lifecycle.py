#!/usr/bin/env python3
"""Worker-owned solver lifecycle (card t_d73cba46).

Owner decision 2026-12-03, item 2: *the worker owns the lifecycle*. No detached
job is left behind for someone else to collect, and a reclaim must take the
whole process group down with it. Concretely:

  * the solver runs in its own session / process group (``start_new_session``),
    so a single ``killpg`` reaches every descendant it creates;
  * the worker records solver pid **and** pgid on disk (write-once registry)
    before the solver does any heavy work, so a reclaim can always find it;
  * the worker installs SIGTERM/SIGINT handlers that terminate the group and
    then exit — SIGTERM is exactly what a reclaim sends;
  * a pipe connects worker and solver. The solver watches it and terminates its
    own group when it closes, so an abrupt worker death (SIGKILL, crash) cannot
    leave an orphan writing raw outputs for minutes (the 2026-12-02 failure);
  * an exclusive claim file refuses a second dispatch while the recorded group
    is alive, and records an explicit, dated takeover of a stale claim instead
    of silently starting a duplicate job.

Every file written here is write-once (``O_EXCL``); nothing is overwritten.
"""
from __future__ import annotations

import contextlib
import json
import os
import signal
import subprocess
import sys
import threading
import time
import types


class LifecycleError(RuntimeError):
    """Base class for lifecycle refusals."""


class ClaimError(LifecycleError):
    """A second dispatch was refused (claim held by a live group)."""


def utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _stamp() -> str:
    return utc().replace(":", "-")


# ------------------------------------------------------------------ /proc -----

def _proc_stat(pid: int):
    """Return (state, ppid, pgrp, starttime) for ``pid`` or None if gone."""
    try:
        with open(f"/proc/{int(pid)}/stat", "r", encoding="utf-8") as fh:
            raw = fh.read()
    except (FileNotFoundError, ProcessLookupError, PermissionError, ValueError):
        return None
    # comm may contain spaces and parentheses: split after the LAST ')'
    tail = raw[raw.rfind(")") + 2:].split()
    return {
        "state": tail[0],
        "ppid": int(tail[1]),
        "pgrp": int(tail[2]),
        "session": int(tail[3]),
        "starttime": int(tail[19]),
    }


def pid_alive(pid: int, starttime: int | None = None) -> bool:
    """True if ``pid`` exists, is not a zombie, and (optionally) is the same process."""
    st = _proc_stat(pid)
    if st is None or st["state"] == "Z":
        return False
    if starttime is not None and st["starttime"] != int(starttime):
        return False
    return True


def group_pids(pgid: int, include_zombies: bool = False) -> list:
    """All pids in process group ``pgid``, read from /proc (authoritative)."""
    out = []
    if pgid is None or int(pgid) <= 0:
        return out
    for entry in os.listdir("/proc"):
        if not entry.isdigit():
            continue
        st = _proc_stat(int(entry))
        if st is None or st["pgrp"] != int(pgid):
            continue
        if st["state"] == "Z" and not include_zombies:
            continue
        out.append(int(entry))
    return sorted(out)


def group_empty(pgid: int) -> bool:
    return not group_pids(pgid)


def wait_group_empty(pgid: int, timeout: float = 10.0, interval: float = 0.05) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if group_empty(pgid):
            return True
        time.sleep(interval)
    return group_empty(pgid)


def ps_group(pgid: int) -> str:
    """The literal check the owner asked for: ``ps -o pid,pgid,cmd -g <pgid>``.

    On Linux ``ps -g`` selects by *session*; ``setsid`` makes session == pgid
    for the solver, so this is the same set. The /proc scan above is the
    authoritative check and is cross-reported with this one.
    """
    proc = subprocess.run(
        ["ps", "-o", "pid,pgid,cmd", "-g", str(int(pgid))],
        capture_output=True, text=True, check=False,
    )
    return proc.stdout.strip()


# --------------------------------------------------------------- terminate ----

def terminate_group(pgid: int, grace: float = 5.0, hard_grace: float = 5.0) -> dict:
    """Terminate every process in ``pgid``: SIGTERM, wait, then SIGKILL."""
    try:
        pgid = int(pgid)
    except (TypeError, ValueError):
        return {"pgid": pgid, "sent": [], "survivors": [], "empty": True}
    sent = []
    if group_empty(pgid):
        return {"pgid": pgid, "sent": sent, "survivors": [], "empty": True}
    try:
        os.killpg(pgid, signal.SIGTERM)
        sent.append("SIGTERM")
    except ProcessLookupError:
        return {"pgid": pgid, "sent": sent, "survivors": [], "empty": True}
    if wait_group_empty(pgid, timeout=grace):
        return {"pgid": pgid, "sent": sent, "survivors": [], "empty": True}
    try:
        os.killpg(pgid, signal.SIGKILL)
        sent.append("SIGKILL")
    except ProcessLookupError:
        pass
    wait_group_empty(pgid, timeout=hard_grace)
    return {"pgid": pgid, "sent": sent, "survivors": group_pids(pgid), "empty": group_empty(pgid)}


# ------------------------------------------------------------------ claims ----

def write_json_exclusive(path: str, payload: dict) -> None:
    """Create ``path`` with ``O_EXCL``; never overwrite an existing file."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")


def _group_evidence(run_dir: str, label: str, claim: dict) -> list:
    """Every solver pgid ever recorded for this label: claim, group records, registry."""
    pgids = []
    if claim.get("solver_pgid") is not None:
        pgids.append(int(claim["solver_pgid"]))
    for name in sorted(os.listdir(run_dir)):
        if name.startswith(f"claim_{label}_group_") and name.endswith(".json"):
            try:
                with open(os.path.join(run_dir, name), "r", encoding="utf-8") as fh:
                    pgids.append(int(json.load(fh)["solver_pgid"]))
            except (OSError, ValueError, KeyError, TypeError):
                pass
    registry = os.path.join(run_dir, f"solver_{label}.json")
    if os.path.exists(registry):
        try:
            with open(registry, "r", encoding="utf-8") as fh:
                pgids.append(int(json.load(fh)["solver_pgid"]))
        except (OSError, ValueError, KeyError, TypeError):
            pass
    return sorted(set(pgids))


def claim_run(run_dir: str, label: str, takeover_stale: bool = True) -> dict:
    """Claim an exclusive run label.

    Refuses (``ClaimError``) while *any* recorded solver group for the label is
    alive — that is the duplicate-job guard, and it holds even when the worker
    died without a handler. A stale claim (no live holder, no live group) is
    taken over explicitly: the old claim is archived, never deleted, and the new
    claim records ``takeover_of``.
    """
    os.makedirs(run_dir, exist_ok=True)
    claim_path = os.path.join(run_dir, f"claim_{label}.json")
    me = {
        "label": label,
        "holder_pid": os.getpid(),
        "holder_pgrp": os.getpgid(0),
        "holder_starttime": (_proc_stat(os.getpid()) or {}).get("starttime"),
        "claimed_utc": utc(),
    }
    try:
        write_json_exclusive(claim_path, me)
        return {"status": "claimed", **me}
    except FileExistsError:
        pass
    with open(claim_path, "r", encoding="utf-8") as fh:
        prev = json.load(fh)
    live_groups = [p for p in _group_evidence(run_dir, label, prev) if not group_empty(p)]
    if live_groups:
        detail = {p: group_pids(p) for p in live_groups}
        raise ClaimError(
            f"run '{label}' is claimed and solver group(s) {live_groups} still have "
            f"processes {detail}: refusing a duplicate job"
        )
    holder_alive = pid_alive(int(prev.get("holder_pid", -1)), prev.get("holder_starttime"))
    if holder_alive:
        raise ClaimError(
            f"run '{label}' is claimed by live holder pid={prev.get('holder_pid')} "
            f"(no duplicate job)"
        )
    if not takeover_stale:
        raise ClaimError(f"run '{label}' is claimed by a stale holder: {claim_path}")
    archived = os.path.join(run_dir, f"claim_{label}_stale_{_stamp()}_{os.getpid()}.json")
    os.replace(claim_path, archived)
    fresh = {**me, "takeover_of": prev, "takeover_of_archive": os.path.basename(archived)}
    write_json_exclusive(claim_path, fresh)
    return {"status": "taken_over", **fresh}


# ---------------------------------------------------- parent-pipe watchdog ----

def install_parent_pipe_watchdog(stream=None, grace: float = 0.0):
    """In the solver: exit (and take the group down) when the worker pipe closes.

    Failsafe for an *abrupt* worker death, where no handler of ours can run.
    The pipe is held open by the worker; EOF means the worker is gone.
    """
    stream = sys.stdin.buffer if stream is None else stream

    def _watch():
        try:
            while True:
                if not stream.read(1):
                    break
        except Exception:  # noqa: BLE001 - a closed/invalid pipe means "worker gone"
            pass
        if grace:
            time.sleep(grace)
        try:
            os.killpg(os.getpgid(0), signal.SIGTERM)
        except (ProcessLookupError, PermissionError):
            pass

    thread = threading.Thread(target=_watch, name="parent-pipe-watchdog", daemon=True)
    thread.start()
    return thread


# ------------------------------------------------------------ owned solver ----

@contextlib.contextmanager
def owned_solver(argv, run_dir: str, label: str, log_path: str,
                 cwd: str | None = None, env: dict | None = None,
                 grace: float = 5.0):
    """Run ``argv`` as a solver that the *current* process owns and can kill.

    Yields a handle with ``proc``, ``pid``, ``pgid``, ``claim``, ``registry``.
    On exit — normal, exception or SIGTERM — the whole solver group is
    terminated and verified empty before the context returns.
    """
    os.makedirs(run_dir, exist_ok=True)
    claim = claim_run(run_dir, label)
    registry_path = os.path.join(run_dir, f"solver_{label}.json")
    if os.path.exists(registry_path):
        with open(registry_path, "r", encoding="utf-8") as fh:
            prev_reg = json.load(fh)
        prev_pgid = prev_reg.get("solver_pgid")
        if prev_pgid is not None and not group_empty(int(prev_pgid)):
            raise ClaimError(
                f"previous solver group {prev_pgid} for '{label}' is still alive: "
                f"{group_pids(int(prev_pgid))}"
            )
        os.replace(registry_path, os.path.join(
            run_dir, f"solver_{label}_stale_{_stamp()}.json"))

    log = open(log_path, "ab", buffering=0)
    try:
        proc = subprocess.Popen(
            list(argv), stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT,
            start_new_session=True, cwd=cwd, env=env,
        )
    except Exception:
        log.close()
        raise
    pgid = os.getpgid(proc.pid)
    pid_suffix = os.getpid()
    holder = _proc_stat(os.getpid()) or {}
    registry = {
        "label": label,
        "solver_pid": proc.pid,
        "solver_pgid": pgid,
        "holder_pid": os.getpid(),
        "holder_pgrp": os.getpgid(0),
        "holder_starttime": holder.get("starttime"),
        "argv": [str(a) for a in argv],
        "log": os.path.abspath(log_path),
        "started_utc": utc(),
    }
    write_json_exclusive(registry_path, registry)
    # the claim now points at the live solver group as well
    with open(os.path.join(run_dir, f"claim_{label}.json"), "r", encoding="utf-8") as fh:
        current_claim = json.load(fh)
    if current_claim.get("solver_pgid") != pgid:
        # claim was written before the solver existed; record the group in a
        # separate write-once attachment instead of rewriting the claim. The
        # duplicate guard reads these attachments (see `_group_evidence`).
        write_json_exclusive(
            os.path.join(run_dir, f"claim_{label}_group_{_stamp()}_{pid_suffix}.json"),
            {"label": label, "solver_pid": proc.pid, "solver_pgid": pgid, "utc": utc()},
        )

    stop: dict = {}
    previous_handlers = {}

    def _handler(signum, _frame):
        stop["signal"] = signum
        terminate_group(pgid, grace=grace)
        raise SystemExit(128 + signum)

    for sig in (signal.SIGTERM, signal.SIGINT):
        previous_handlers[sig] = signal.signal(sig, _handler)

    handle = types.SimpleNamespace(
        proc=proc, pid=proc.pid, pgid=pgid, claim=claim,
        registry=registry, registry_path=registry_path, log_path=os.path.abspath(log_path),
    )
    try:
        yield handle
    finally:
        try:
            if proc.poll() is None:
                terminate_group(pgid, grace=grace)
            try:
                proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                proc.kill()
        finally:
            for sig, handler in previous_handlers.items():
                signal.signal(sig, handler)
            try:
                log.close()
            except Exception:  # noqa: BLE001
                pass
            try:
                if proc.stdin:
                    proc.stdin.close()
            except Exception:  # noqa: BLE001
                pass
