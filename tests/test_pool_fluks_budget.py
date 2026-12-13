"""Exercise the TDL driver's budget with real POSIX signals and IPC."""

import importlib.util
import json
import multiprocessing as mp
import os
from pathlib import Path
import signal
import struct
import sys
import time

import pytest


pytestmark = pytest.mark.skipif(
    not hasattr(signal, "setitimer") or "fork" not in mp.get_all_start_methods(),
    reason="requires POSIX timers and fork-based test fixtures",
)
SCRIPT = Path(__file__).resolve().parents[1] / "reports/mcp01-tdl/pool_fluks.py"


@pytest.fixture
def driver(monkeypatch):
    monkeypatch.setattr(sys, "path", list(sys.path))
    spec = importlib.util.spec_from_file_location("tdl11_pool_fluks", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _partial_frame(conn, *_args):
    # The pipe is readable, but recv cannot finish until the frame body arrives.
    os.write(conn.fileno(), struct.pack("!i", 32))
    time.sleep(2)


@pytest.mark.parametrize("blocked", [False, True])
def test_alarm_interrupts_receive_after_pipe_becomes_readable(driver, monkeypatch, blocked):
    monkeypatch.setattr(driver, "_row_worker", _partial_frame)
    before = {p.pid for p in mp.active_children()}
    handler = signal.getsignal(signal.SIGALRM)
    alarms = {signal.SIGALRM}
    how = signal.SIG_BLOCK if blocked else signal.SIG_UNBLOCK
    original = signal.pthread_sigmask(how, alarms)
    try:
        assert driver.run_row(mp.get_context("fork"), 21, "centred", "edge", 2.0,
                              time.monotonic() + 0.5) == ("budget", None)
        assert (signal.SIGALRM in signal.pthread_sigmask(signal.SIG_BLOCK, [])) == blocked
        assert signal.SIGALRM not in signal.sigpending()
    finally:
        signal.pthread_sigmask(signal.SIG_BLOCK, alarms)
        if signal.SIGALRM in signal.sigpending():
            signal.sigwait(alarms)
        signal.pthread_sigmask(signal.SIG_SETMASK, original)
    assert {p.pid for p in mp.active_children()} == before
    assert signal.getitimer(signal.ITIMER_REAL) == (0.0, 0.0)
    assert signal.getsignal(signal.SIGALRM) == handler


@pytest.mark.parametrize("count", [0, 1, 2, 3])
def test_cumulative_results_only_evaluate_complete_resolutions(
    driver, monkeypatch, capsys, count,
):
    ladder = [11, 15, 21]
    stop_at = ladder[count] if count < len(ladder) else None

    def compute(N, source, mode, a0):
        if N == stop_at and (source, mode) == ("dipole", "face"):
            time.sleep(4)
        value = (1 if mode == "edge" else 2) / N
        # Make incomplete centred rows fail P3c if accidentally included.
        if N == stop_at and mode == "face":
            value = 0.5 / N
        return {"N": N, "source": source, "mode": mode, "h": 1 / N,
                "coexact_euclidean": value, "seconds": 0}

    ctx = mp.get_context("fork")
    monkeypatch.setattr(driver.mp, "get_context", lambda method: ctx)
    monkeypatch.setattr(driver, "compute_row", compute)
    monkeypatch.setattr(sys, "argv", [str(SCRIPT), "--nmin=11", "--nmax", "21",
                                       "--budsjett_s=1.5"])
    driver.main()
    results = [json.loads(line.removeprefix("RESULTAT_JSON "))
               for line in capsys.readouterr().out.splitlines()]
    expected = [ladder[:i] for i in range(1, count + 1)]
    assert [r["ns_completed"] for r in results] == expected + [ladder[:count]]
    assert all(not r["avbrutt"] for r in results[:-1])
    final = results[-1]
    assert final["avbrutt"] is (stop_at is not None)
    assert final["row_errors"] == []
    assert len(final["rows"]) == 4 * count + (3 if stop_at else 0)
    if stop_at:
        assert final["avbrutt_ved"]["N"] == stop_at
        assert final["avbrutt_ved"]["mode"] == "face"
    for result in results:
        done = result["ns_completed"]
        for mode in ("edge", "face"):
            p3a = result["tests"][f"P3a_centred_{mode}"]
            if len(done) < 2:
                assert p3a["verdict"] not in ("PASS", "FAIL")
                assert p3a["why"].startswith("needs at least two resolutions")
                assert "exponent_p" not in p3a
            else:
                assert p3a["ns"] == done
                assert p3a["verdict"] == "PASS"
        p3c = result["tests"]["P3c_face_gt_edge"]
        assert set(p3c["rows"]) == {f"{s}_N{n}" for n in done for s in ("centred", "dipole")}
        assert p3c["verdict"] == ("PASS" if done else p3a["verdict"])


@pytest.mark.parametrize("budget", ["0", "-1", "nan", "inf", "6301", "6600"])
def test_invalid_budget_is_rejected_before_starting_a_worker(driver, monkeypatch, budget):
    monkeypatch.setattr(sys, "argv", [str(SCRIPT), f"--budsjett_s={budget}"])
    monkeypatch.setattr(driver.mp, "get_context", lambda _: pytest.fail("worker context requested"))
    with pytest.raises(SystemExit, match="budsjett_s"):
        driver.main()
