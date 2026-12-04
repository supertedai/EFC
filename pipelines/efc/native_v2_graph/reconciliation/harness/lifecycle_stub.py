#!/usr/bin/env python3
"""Stub worker/solver used only by the lifecycle test and the demo (card t_d73cba46).

It exercises the real lifecycle module with cheap processes:

  worker : claim, launch the solver in an owned group, print pids, then wait
           for SIGTERM (a simulated reclaim) or ``--seconds``.
  solver : spawn a grandchild in the same process group, write heartbeats,
           optionally install the parent-pipe watchdog.
  child  : grandchild that only writes heartbeats.
  probe  : attempt a second dispatch (claim only) and report refusal/takeover.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import lifecycle  # noqa: E402


def _beat(path: str, who: str) -> None:
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(f"{who} pid={os.getpid()} pgid={os.getpgid(0)} t={time.time():.3f}\n")


def _loop(heartbeat: str, who: str, seconds: float) -> None:
    for _ in range(max(1, int(seconds / 0.1))):
        _beat(heartbeat, who)
        time.sleep(0.1)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["worker", "solver", "child", "probe"])
    ap.add_argument("--run-dir", default=None)
    ap.add_argument("--label", default="lifecycle-stub")
    ap.add_argument("--heartbeat", default=None)
    ap.add_argument("--log", default=None)
    ap.add_argument("--seconds", type=float, default=120.0)
    ap.add_argument("--watch-parent-pipe", action="store_true")
    ap.add_argument("--probe-child", action="store_true",
                    help="probe mode: also start a grandchild (never reached if refused)")
    args = ap.parse_args(argv)

    if args.mode == "worker":
        argv_solver = [sys.executable, os.path.abspath(__file__), "solver",
                       "--heartbeat", args.heartbeat]
        if args.watch_parent_pipe:
            argv_solver.append("--watch-parent-pipe")
        with lifecycle.owned_solver(
            argv_solver, run_dir=args.run_dir, label=args.label,
            log_path=args.log or os.path.join(args.run_dir, "stub_solver.log"),
        ) as handle:
            print(json.dumps({
                "mode": "worker",
                "worker_pid": os.getpid(),
                "worker_pgid": os.getpgid(0),
                "solver_pid": handle.pid,
                "solver_pgid": handle.pgid,
                "registry": handle.registry_path,
            }), flush=True)
            time.sleep(args.seconds)
        return 0

    if args.mode == "solver":
        if args.watch_parent_pipe:
            lifecycle.install_parent_pipe_watchdog()
        grand = subprocess.Popen(
            [sys.executable, os.path.abspath(__file__), "child",
             "--heartbeat", args.heartbeat])
        print(json.dumps({
            "mode": "solver",
            "solver_pid": os.getpid(),
            "solver_pgid": os.getpgid(0),
            "grandchild_pid": grand.pid,
        }), flush=True)
        _loop(args.heartbeat, "solver", args.seconds)
        grand.terminate()
        return 0

    if args.mode == "child":
        _loop(args.heartbeat, "grandchild", args.seconds)
        return 0

    # probe: a second dispatch that must not start a duplicate job
    try:
        claim = lifecycle.claim_run(args.run_dir, args.label)
    except lifecycle.ClaimError as exc:
        print(json.dumps({"probe": "refused", "reason": str(exc)}), flush=True)
        return 3
    print(json.dumps({
        "probe": claim["status"],
        "takeover_of_holder_pid": (claim.get("takeover_of") or {}).get("holder_pid"),
        "takeover_of_archive": claim.get("takeover_of_archive"),
    }), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
