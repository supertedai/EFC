"""The six restricted operations are callable without opening a default route."""
from copy import deepcopy
import json
import math
from pathlib import Path
import subprocess
import sys

import pytest

from scripts.maintenance import efc_atlas_calculate as api


LENS = dict(radius_kpc=[0., 4.], sigma0_km_s=180., core_kpc=3., cut_kpc=12., sigma_crit=2e9)
HALO = dict(mass=[1e11], sigma=[1.686], dlnsigma_dlnm=[-.25], rho_m=4e10, prescription="PS")
ROT = dict(r_kpc=[1., 2.], phi_n=[-2., -1.], dphi_n_dr=[1., 1.], potential_reference=3.,
           alpha=.5, S_c=.2, S_inf=.8, r_S=1.)
FIELD = dict(a=1., k=2., gamma0=0., rho_bar=2., rho_crit=4., alpha=.5, phi_bar=2.)
PERT = dict(FIELD, gamma0=9., delta_rho=-.125)


def request_for(name, inputs):
    spec = api.OPERATORS[name]
    return dict(node=spec.node, method=name, regime=spec.regime,
                inputs=deepcopy(inputs), units=spec.units.copy())


def test_catalogue_matches_the_checked_atlas_and_preserves_units():
    rows = api.catalogue()
    assert len(rows) == 6
    assert {(row["node"], row["method"]) for row in rows} == {
        (f"efc.{module}_engine", method)
        for module, methods in api.checks.CONDITIONAL_METHODS.items() for method in methods
    }
    rows[0]["units"]["radius_kpc"] = "m"
    assert api.OPERATORS["piemd_kappa"].units["radius_kpc"] == "kpc"


@pytest.mark.parametrize("method,inputs,expected,unit,default", [
    ("piemd_kappa", LENS, [180**2 / (2 * 4.3009e-6 * 2e9) * x
                            for x in (1/3, 4/3 * (.2 - 1/math.sqrt(160)))], "1", "blocked_stub"),
    ("dn_dln_mass", HALO, [.1 * math.sqrt(2/(math.pi*math.e))], "h^3/Mpc^3", "blocked_stub"),
    ("dn_dmass", dict(HALO, prescription="ST"), [3.202258495937225e-13],
     "h^4/(Mpc^3 Msun)", "blocked_stub"),
    ("efc_r_velocity", ROT, [math.sqrt(1.4 - .9/math.e), math.sqrt(2.8 - 1.2/math.e**2)],
     "km/s", "blocked_parameter_blind"),
    ("delta_phi", PERT, -1/32, "1", "blocked_units"),
    ("mu_zero_source", FIELD, .5, "1", "blocked_units"),
])
def test_explicit_operators(method, inputs, expected, unit, default):
    request = request_for(method, inputs)
    result = api.calculate(request)
    assert request == request_for(method, inputs)
    assert result["value"] == pytest.approx(expected, rel=1e-12, abs=0.)
    assert result["unit"] == unit
    assert result["default_status"] == default
    assert result["source"].endswith("." + method)
    assert result["node"] == request["node"]
    assert result["limits"] and result["transfers_evidence"] is False
    json.dumps(result, allow_nan=False)


@pytest.mark.parametrize("change", [
    {"method": "compute"}, {"method": "mu_at"}, {"method": "__class__"},
    {"method": "dn_dmass"}, {"node": "efc.lag_d"}, {"regime": "cluster"},
    {"units": {}}, {"transfers_evidence": True}, {"method": []},
])
def test_no_route_to_defaults_or_other_nodes(change):
    with pytest.raises(ValueError):
        api.calculate({**request_for("piemd_kappa", LENS), **change})


def test_wrong_dimensions_and_hidden_units_rejected():
    request = request_for("piemd_kappa", LENS)
    request["units"]["sigma_crit"] = "Msun/pc^2"
    with pytest.raises(ValueError, match="units"):
        api.calculate(request)
    with pytest.raises(ValueError, match="units"):
        api.calculate({**request_for("mu_zero_source", FIELD), "units": None})


@pytest.mark.parametrize("method,inputs", [
    ("piemd_kappa", dict(LENS, radius_kpc=[True, 4.])),
    ("piemd_kappa", dict(LENS, radius_kpc=[[], 4.])),
    ("piemd_kappa", dict(LENS, radius_kpc=[-1.])),
    ("piemd_kappa", dict(LENS, sigma_crit="200000")),
    ("piemd_kappa", dict(LENS, sigma_crit=float("inf"))),
    ("piemd_kappa", dict(LENS, alpha_lens=.5)),
    ("piemd_kappa", dict(LENS, cut_kpc=1.)),
    ("dn_dmass", dict(HALO, prescription="EFC")),
    ("dn_dln_mass", {k: v for k, v in HALO.items() if k != "sigma"}),
    ("dn_dmass", dict(HALO, mass=[1., 2.])),
    ("efc_r_velocity", dict(ROT, S_inf=.2)),
    ("efc_r_velocity", dict(ROT, potential_reference=2.)),
    ("efc_r_velocity", dict(ROT, phi_n=[-99., -98.], potential_reference=100.)),
    ("mu_zero_source", dict(FIELD, gamma0=1e-30)),
    ("delta_phi", dict(PERT, alpha=-1.)),
    ("delta_phi", dict(PERT, rho_bar=4.)),
    ("delta_phi", dict(PERT, a=True)),
    ("delta_phi", dict(PERT, k=0.)),
    ("delta_phi", dict(PERT, delta_rho=float("nan"))),
])
def test_invalid_inputs_cannot_yield_results(method, inputs):
    with pytest.raises(ValueError):
        api.calculate(request_for(method, inputs))


def test_point_mass_zero_at_infinity(monkeypatch):
    from efc_inference.engine.rotation import EFCRotation

    # A finite, unsampled reference could produce the same speed. Check
    # exactly what reaches the real operator, including the requested zero.
    original = EFCRotation.efc_r_velocity
    references = []

    def observe(*args, **kwargs):
        references.append(kwargs["potential_reference"])
        return original(*args, **kwargs)

    monkeypatch.setattr(EFCRotation, "efc_r_velocity", staticmethod(observe))
    point = dict(ROT, phi_n=[-1., -.5], dphi_n_dr=[1., .25], alpha=0.,
                 potential_reference="infinity")
    assert api.calculate(request_for("efc_r_velocity", point))["value"] == pytest.approx([1., 2**-.5])
    assert references[-1] == math.inf


def test_runtime_gate_is_mandatory(monkeypatch):
    monkeypatch.setattr(api.checks, "check_local",
                        lambda *a: {"checked_methods": [], "status": "blocked_units"})
    with pytest.raises(ValueError, match="Review"):
        api.calculate(request_for("mu_zero_source", FIELD))


def test_cli_performs_real_calculation_and_rejects_duplicate_or_underflowed_source():
    def run(text):
        return subprocess.run([sys.executable, "-B", str(Path(api.__file__).resolve())],
                              input=text, text=True, capture_output=True, timeout=30)
    raw = json.dumps(request_for("mu_zero_source", FIELD))
    ok = run(raw)
    assert ok.returncode == 0, ok.stderr
    assert json.loads(ok.stdout)["value"] == .5
    for bad in ('{"method":"compute",' + raw[1:], raw.replace('"gamma0": 0.0', '"gamma0": 1e-999')):
        failure = run(bad)
        assert failure.returncode != 0 and not failure.stdout


def test_overclaimed_relation_invalidates_calculations(monkeypatch):
    bank = api.checks.convention.les_atlas(api.checks.ROOT)
    edge = next(e for e in bank["relations"] if e["predicate"] == "COMPUTED_BY")
    edge["calculation"]["transfers_evidence"] = True
    monkeypatch.setattr(api.checks.convention, "les_atlas", lambda root: bank)
    with pytest.raises(ValueError, match="evidence"):
        api.calculate(request_for("piemd_kappa", LENS))


def test_no_operator_drift(monkeypatch):
    monkeypatch.setitem(api.checks.CONDITIONAL_METHODS, "mu_kz", ("mu_zero_source",))
    with pytest.raises(ValueError, match="disagree"):
        api.catalogue()


@pytest.mark.parametrize("bad", [float("nan"), [1.], True])
def test_bad_output_cannot_pass_as_valid_scalar(monkeypatch, bad):
    from efc_inference.engine.mu_kz import MuKZEngine

    real = MuKZEngine.mu_zero_source

    def for_one_mode(self, params, a, k):
        if k == 12.:
            return bad
        return real(self, params, a, k)

    monkeypatch.setattr(MuKZEngine, "mu_zero_source", for_one_mode)
    with pytest.raises(ValueError, match="output"):
        api.calculate(request_for("mu_zero_source", dict(FIELD, k=12.)))
