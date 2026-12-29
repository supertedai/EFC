"""Tests for the sparc_rar pool job.

None of these tests fits the real g_obs: the end-to-end test replaces V_obs by
a synthetic curve from known parameters, so running the suite does not reveal
what the real data give (ADR-142: commitment before disclosure).
"""
import importlib.util
import json
import math
import os

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
spec = importlib.util.spec_from_file_location("pool_rar", os.path.join(HERE, "pool_rar.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)


@pytest.fixture(scope="module")
def data():
    return R.les_kurver(), R.les_katalog(), R.les_regimer()


def test_selvtest_finner_injiserte_parametre():
    row = R.selvtest()
    assert row["ok"], row


def test_utvalg_teller(data):
    kurver, katalog, regimer = data
    assert len(kurver) == 175
    assert sum(len(c["R"]) for c in kurver.values()) == 3391
    tell = {u: len(R.velg(kurver, katalog, regimer, u, "alle", "alle")) for u in R.UTVALG}
    # The published paper states Q <= 2 and i > 30 deg and 174 galaxies; the
    # catalogue gives 149 for those cuts. The job reports this, it does not hide it.
    assert tell == {"alle": 175, "q12": 163, "q12_inc30": 149}


def test_regime_bruker_killtest(data):
    kurver, katalog, regimer = data
    n = {r: len(R.velg(kurver, katalog, regimer, "alle", r, "alle")) for r in R.REGIMER[1:]}
    assert n == {"FLOW": 71, "TRANSITION": 84, "LATENT": 16}


def test_halvdeler_er_disjunkte_og_dekker_alt(data):
    kurver, katalog, regimer = data
    a = set(R.velg(kurver, katalog, regimer, "alle", "alle", "a"))
    b = set(R.velg(kurver, katalog, regimer, "alle", "alle", "b"))
    assert not a & b and a | b == set(kurver)
    assert 60 < len(a) < 115


def test_manifest_stemmer_med_skriptet():
    with open(os.path.join(REPO, "regnepool", "manifest.json")) as f:
        j = json.load(f)["jobber"]["sparc_rar"]
    assert j["skript"] == "reports/sparc-rar/pool_rar.py"
    for sti in [j["skript"], *j["filer"]]:
        assert os.path.isfile(os.path.join(REPO, sti)), sti
        # the pool's path rule (Hetzner selvplan._trygg_sti): a path it refuses
        # makes the whole job invalid, silently for anyone reading only this repo
        assert len(sti) <= 200 and all(c.isalnum() or c in "_.-/" for c in sti), sti
    p = j["parametre"]
    assert tuple(p["utvalg"]["valg"]) == R.UTVALG
    assert tuple(p["regime"]["valg"]) == R.REGIMER
    assert tuple(p["halvdel"]["valg"]) == R.HALVDELER
    for navn in ("ydisk", "ybul"):
        assert p[navn]["min"] >= 0.1 and p[navn]["max"] <= 1.5
    assert p["bootstrap"]["min"] == 0 and p["bootstrap"]["max"] <= 1000
    # every parameter appears exactly once in argv
    for navn in p:
        assert j["argv"].count("{%s}" % navn) == 1


def test_ende_til_ende_med_syntetisk_vobs(monkeypatch, capsys):
    ekte = R.les_kurver()
    sann_k, sann_gd = 0.35, 3.0e-10
    rng = np.random.default_rng(1)
    syn = {}
    for n, c in ekte.items():
        c = {k: v.copy() for k, v in c.items()}
        r = np.where(c["R"] > 0, c["R"], np.nan)
        gbar = R.gbar_av(c, 0.5, 0.7)
        ok = gbar > 0
        gobs = np.where(ok, gbar * (1 + sann_gd / np.where(ok, gbar, 1)) ** sann_k, 0)
        gobs = gobs * np.exp(rng.normal(0, 0.1, len(gobs)))
        c["Vobs"] = np.where(ok, np.sqrt(np.abs(gobs) * r / R.KMS2_PER_KPC), 0.0)
        c["errV"] = np.maximum(0.03 * c["Vobs"], 1.0)
        syn[n] = c
    monkeypatch.setattr(R, "les_kurver", lambda *a: syn)
    row = R.main(["--halvdel", "holdout_ab", "--bootstrap", "5"])
    assert row["konvergert"]
    assert abs(row["k"] - sann_k) < 0.03
    assert abs(math.log(row["g_dagger"] / sann_gd)) < 0.3
    assert row["holdout"]["halvdel"] == "b" and row["holdout"]["n_pts"] > 0
    assert math.isfinite(row["holdout"]["nll_per_pkt"])
    assert set(row["bootstrap_k"]) == {"median", "std", "p16", "p84"}
    # resampling, not the full sample each time: the spread is real
    assert 0 < row["bootstrap_k"]["std"] < 20 * row["k_err"] + 0.05
    ut = capsys.readouterr().out.strip().splitlines()[-1]
    assert ut.startswith("RESULTAT_JSON ")
    assert json.loads(ut[len("RESULTAT_JSON "):])["job"] == "sparc_rar"


def test_killtest_kopien_er_byte_lik():
    original = os.path.join(REPO, "docs", "papers", "efc", "Kill-Test v6 Universality_SPARC175",
                            "data", "sparc175_killtest_results.json")
    assert R.sha256(R.KT_PATH) == R.sha256(original)


def test_enhetskonstanten_er_kms2_per_kpc():
    # 1 kpc = 3.0856775814913673e19 m (IAU); (1 km/s)^2 / kpc in m/s^2
    assert R.KMS2_PER_KPC == pytest.approx(3.2407792894e-14, rel=1e-9)


def test_gbar_bruker_fortegnet_paa_vgas():
    c = {"R": np.array([2.0]), "Vgas": np.array([-10.0]), "Vdisk": np.array([20.0]),
         "Vbul": np.array([0.0])}
    forventet = (-100.0 + 0.5 * 400.0) / 2.0 * 3.2407792894e-14
    assert R.gbar_av(c, 0.5, 0.7)[0] == pytest.approx(forventet, rel=1e-9)


def test_sigma_y_er_feil_i_ln_v_kvadrat():
    c = {"errV": np.array([3.0]), "Vobs": np.array([100.0])}
    assert R.sigma_y_av(c)[0] == pytest.approx(0.06)


def test_bootstrap_en_avvises_og_nan_blir_null():
    with pytest.raises(SystemExit):
        R.main(["--bootstrap", "1"])
    assert R.endelig({"a": float("nan"), "b": [float("inf"), 1.0]}) == {"a": None, "b": [None, 1.0]}
