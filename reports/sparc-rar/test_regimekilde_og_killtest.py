"""Tests for regimekilde=baryon in sparc_rar and for the sparc_killtest job.

The baryon tests, like the rest of sparc_rar's suite, never fit the real
g_obs: they read only baryonic columns, or replace V_obs with a synthetic
curve. The Kill-Test test runs on real data on purpose: it is the known
answer (171/175, 60.2 %), published since 2026-04-11.
"""
import importlib.util
import json
import os

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))


def _last(navn):
    spec = importlib.util.spec_from_file_location(navn, os.path.join(HERE, navn + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


R = _last("pool_rar")
K = _last("pool_killtest")
KT_PUBLISERT = os.path.join(REPO, "docs", "papers", "efc", "Kill-Test v6 Universality_SPARC175")


@pytest.fixture(scope="module")
def kurver():
    return R.les_kurver()


def test_baryonregimet_gjenskapes_fra_dataene(kurver):
    with open(R.BARYON_PREREG) as f:
        pre = json.load(f)
    kart = R.les_baryonregimer(kurver)
    assert kart == pre["per_galakse"] and len(kart) == 175
    tell = {r: sum(v == r for v in kart.values()) for r in R.REGIMER[1:]}
    assert tell == pre["fordeling"] == {"FLOW": 116, "TRANSITION": 53, "LATENT": 6}


def test_baryonregimet_leser_ikke_vobs(kurver):
    rng = np.random.default_rng(3)
    endret = {n: {**c, "Vobs": c["Vobs"] * rng.uniform(0.2, 5.0, len(c["Vobs"])),
                  "errV": c["errV"] * 7.0} for n, c in kurver.items()}
    assert R.les_baryonregimer(endret) == R.les_baryonregimer(kurver)


def test_endret_forhaandsregistrering_avvises(kurver, tmp_path):
    with open(R.BARYON_PREREG) as f:
        pre = json.load(f)
    navn = next(n for n, r in pre["per_galakse"].items() if r == "LATENT")
    pre["per_galakse"][navn] = "FLOW"
    p = tmp_path / "regime_baryon.json"
    p.write_text(json.dumps(pre))
    with pytest.raises(SystemExit):
        R.les_baryonregimer(kurver, str(p))


def test_endret_definisjon_avvises(kurver, tmp_path):
    """Redefining the regime and recomputing its map must still be refused."""
    with open(R.BARYON_PREREG) as f:
        pre = json.load(f)
    pre["grenser_i_g_ref"] = [0.12, 1.0]
    pre["per_galakse"] = {n: R.baryonregime_av(c, pre) for n, c in kurver.items()}
    p = tmp_path / "regime_baryon.json"
    p.write_text(json.dumps(pre))
    with pytest.raises(SystemExit, match="definisjon"):
        R.les_baryonregimer(kurver, str(p))


def test_holdout_med_baryonregime_lekker_ikke(kurver, monkeypatch, capsys):
    """End-to-end run of a baryon-regime holdout on synthetic V_obs: the fit on
    half a ignores half b's V_obs, the held-out score uses it, and training plus
    test galaxies are exactly the pre-registered FLOW set. That a regime reading
    V_obs is refused is shown by the map check and the V_obs test above."""
    rng = np.random.default_rng(5)
    syn = {}
    for n, c in kurver.items():
        c = {k: v.copy() for k, v in c.items()}
        r = np.where(c["R"] > 0, c["R"], np.nan)
        gbar = R.gbar_av(c, 0.5, 0.7)
        ok = gbar > 0
        gobs = np.where(ok, gbar * (1 + 3e-10 / np.where(ok, gbar, 1)) ** 0.4, 0)
        gobs = gobs * np.exp(rng.normal(0, 0.1, len(gobs)))
        c["Vobs"] = np.where(ok, np.sqrt(np.abs(gobs) * r / R.KMS2_PER_KPC), 0.0)
        c["errV"] = np.maximum(0.03 * c["Vobs"], 1.0)
        syn[n] = c
    argv = ["--regime", "FLOW", "--regimekilde", "baryon", "--halvdel", "holdout_ab"]
    monkeypatch.setattr(R, "les_kurver", lambda *a: syn)
    foer = R.main(argv)
    endret = {n: ({**c, "Vobs": c["Vobs"] * 2.0} if R.halvdel_av(n) == "b" else c)
              for n, c in syn.items()}
    monkeypatch.setattr(R, "les_kurver", lambda *a: endret)
    etter = R.main(argv)
    capsys.readouterr()
    assert foer["regimekilde"] == "baryon"
    assert foer["regimefordeling"] == {"FLOW": 116, "TRANSITION": 53, "LATENT": 6}
    assert (foer["k"], foer["g_dagger"], foer["n_gal"]) == (etter["k"], etter["g_dagger"], etter["n_gal"])
    assert foer["holdout"]["nll_per_pkt"] != etter["holdout"]["nll_per_pkt"]
    flow = sum(r == "FLOW" for r in R.les_baryonregimer(syn).values())
    assert foer["n_gal"] + foer["holdout"]["n_gal"] == flow


def test_manifestet():
    with open(os.path.join(REPO, "regnepool", "manifest.json")) as f:
        jobber = json.load(f)["jobber"]
    assert tuple(jobber["sparc_rar"]["parametre"]["regimekilde"]["valg"]) == R.REGIMEKILDER
    assert "reports/sparc-rar/regime_baryon.json" in jobber["sparc_rar"]["filer"]
    j = jobber["sparc_killtest"]
    assert j["skript"] == "reports/sparc-rar/pool_killtest.py"
    assert j["parametre"] == {} and j["argv"] == []
    for sti in [j["skript"], *j["filer"]]:
        assert os.path.isfile(os.path.join(REPO, sti)), sti
        assert len(sti) <= 200 and all(c.isalnum() or c in "_.-/" for c in sti), sti
    assert os.path.relpath(K.KT_SCRIPT, REPO) in j["filer"]
    assert os.path.relpath(K.RC_PATH, REPO) in j["filer"]


def test_killtest_skriptet_er_det_publiserte():
    assert K.sha256(K.KT_SCRIPT) == K.sha256(
        os.path.join(KT_PUBLISERT, "src", "sparc175_killtest_universality.py"))


def test_killtest_gjenskaper_kjent_svar(capsys):
    """About 30 s. The published result file, field by field and per galaxy."""
    row = K.main()
    capsys.readouterr()
    with open(os.path.join(KT_PUBLISERT, "data", "sparc175_killtest_results.json")) as f:
        pub = json.load(f)
    s, r = pub["summary"], row["resultat"]
    assert (r["n_galakser"], r["n_tilpasset"], r["n_feilet"]) == (175, 171, 4)
    assert r["feilet"] == sorted(g["name"] for g in pub["failed_galaxies"])
    assert r["dommer"] == s["verdict_distribution"]
    assert r["regimefordeling"] == s["regime_distribution"]
    assert r["efc_seier_prosent"] == s["efc_win_rate_percent"] == 60.2
    assert r["lcdm_seier_prosent"] == s["lcdm_win_rate_percent"]
    assert r["uavgjort_prosent"] == s["tie_rate_percent"]
    assert abs(r["median_delta_aic"] - s["median_delta_aic"]) < 0.01
    assert abs(r["median_chi2_red_efc"] - s["median_chi2_red_efc"]) < 1e-3
    assert abs(r["median_chi2_red_nfw"] - s["median_chi2_red_nfw"]) < 1e-3
    pub_d = {g["name"]: g["comparison"]["delta_aic"] for g in pub["per_galaxy_results"]}
    assert set(r["delta_aic_per_galakse"]) == set(pub_d)
    for n, d in pub_d.items():
        assert abs(r["delta_aic_per_galakse"][n] - d) < 1e-3, n
