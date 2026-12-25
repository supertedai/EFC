"""A checkout must match its reviewed revision before any engine runs."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "reports/atlas-779/check_revision.py"


def load_runner():
    spec = importlib.util.spec_from_file_location("check_revision", RUNNER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_refuses_unpinned_wrong_or_dirty_checkout(monkeypatch):
    module = load_runner()
    head = "a" * 40
    monkeypatch.setattr(module, "git", lambda *cmd: head if cmd[0] == "rev-parse" else "")
    assert module.verify_checkout(head) == head
    for requested in ("HEAD", head[:8], "b" * 40, ""):
        with pytest.raises(ValueError, match="reviewed"):
            module.verify_checkout(requested)
    monkeypatch.setattr(module, "git", lambda *cmd: head if cmd[0] == "rev-parse" else " M test")
    with pytest.raises(ValueError, match="clean"):
        module.verify_checkout(head)


def test_runner_stops_before_importing_engines_on_wrong_revision():
    proc = subprocess.run([sys.executable, "-S", "-B", str(RUNNER), "--expect", "0"*40],
                          capture_output=True, text=True, cwd=ROOT)
    assert proc.returncode == 1 and "reviewed full commit" in proc.stderr
    assert not proc.stdout


def test_references_still_contain_the_reviewed_contracts():
    # Read source only. The published research scripts are not runtime plugins.
    papers = ROOT / "docs/papers/efc"
    lens = (papers / "bullet_cluster_efc/src/asig_2d_piemd.py").read_text()
    assert "G_KPC_KMS = 4.3009e-6" in lens
    assert "return Sigma / sigma_crit_Msun_per_kpc2" in lens
    hmf = (papers / "jwst_hmf_prereg_v4/src/jwst_hmf_prereg_v4.py").read_text()
    assert "DELTA_C = 1.686" in hmf
    assert "RHO_M0 / M * f_val * abs(dlnsigma_inv_dlnM)" in hmf
    rotation = (ROOT / "theory/formal/efc-r-model/minimal_spec.tex").read_text()
    assert r"+ \alpha\,\Phi_N\,\frac{dS}{dr}" in rotation
    action = json.loads((papers / "EFC_Relativistic_Action_Field_Equations_Perturbation_"
                         "Theory_and_Extraction/index.json").read_text())
    assert "delta_phi = (a^2/k^2) Gamma'(rho_bar) delta_rho" in json.dumps(action)
