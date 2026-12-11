"""Tests for the sparc_nfw job (EFC screening form against NFW with baryons).

Like the rest of the sparc-rar suite, these never score the real V_obs: every
fit runs on synthetic curves built on the real baryons. K1 is not blind, and
the method is locked before more analyses are run (Morten, 2026-12-11).
"""
import argparse
import importlib.util
import json
import os
import re

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))

spec = importlib.util.spec_from_file_location("pool_nfw", os.path.join(HERE, "pool_nfw.py"))
N = importlib.util.module_from_spec(spec)
spec.loader.exec_module(N)
R, K = N.R, N.K


@pytest.fixture(scope="module")
def kt():
    return K.last_kt()


@pytest.fixture(scope="module")
def grunnlag():
    kurver, katalog = R.les_kurver(), R.les_katalog()
    navn = [n for n in sorted(kurver) if N.kurvepunkter(kurver[n]) is not None][:14]
    return kurver, katalog, navn


def _arg(**kw):
    a = dict(utvalg="alle", regime="alle", halvdel="holdout_ab", frihet="ups",
             ydisk=0.5, ybul=0.7)
    a.update(kw)
    return argparse.Namespace(**a)


@pytest.mark.parametrize("frihet", N.FRIHET)
def test_selvtest_finner_modellen_som_laget_dataene(kt, frihet):
    r = N.selvtest(kt, 12, frihet)
    assert r["ok"], r
    assert r["efc"]["median_delta_aic"] > 0 > r["nfw"]["median_delta_aic"]
    assert abs(r["efc"]["k"] - 0.4) < 0.05


def test_frihetsgradene_telles_likt_for_baryonene(kt, grunnlag):
    kurver, _, _ = grunnlag
    alle = [n for n in sorted(kurver) if N.kurvepunkter(kurver[n]) is not None]
    med = next(n for n in alle if N.har_bulge(N.kurvepunkter(kurver[n])))
    uten = next(n for n in alle if not N.har_bulge(N.kurvepunkter(kurver[n])))
    syn = N.syntetiske(kurver, [med, uten], "efc", kt, np.random.default_rng(1))
    for n, n_ups in ((med, 2), (uten, 1)):
        p = N.kurvepunkter(syn[n])
        r = N.tilpass_galakse(kt, p, 0.4, 1.5e-10, "ups", 0.5, 0.7)
        assert (r["frie_efc"], r["frie_nfw"]) == (n_ups, n_ups + 2)
        assert r["delta_aic"] == pytest.approx(
            (r["chi2_nfw"] + 2 * r["frie_nfw"]) - (r["chi2_efc"] + 2 * r["frie_efc"]), abs=1e-3)
        assert all(N.UPS_GRENSER[0] <= u <= N.UPS_GRENSER[1] for u in r["ups_efc"] + r["ups_nfw"])
    r = N.tilpass_galakse(kt, N.kurvepunkter(syn[med]), 0.4, 1.5e-10, "fast", 0.5, 0.7)
    assert (r["frie_efc"], r["frie_nfw"]) == (0, 2)
    assert r["ups_efc"] == r["ups_nfw"] == [0.5, 0.7]


def test_samme_baryonmodell_i_begge(kt, grunnlag):
    """With no screening (k = 0) and a vanishing halo, both curves are V_bar."""
    kurver, _, navn = grunnlag
    p = N.kurvepunkter(kurver[navn[0]])
    vb = np.sqrt(np.maximum(N.vbar2(p, 0.6, 0.8), 0.0))
    np.testing.assert_allclose(N.efc_v(p, 0.6, 0.8, 0.0, 1e-10), vb, rtol=1e-12)
    np.testing.assert_allclose(N.nfw_v(kt, p, 0.6, 0.8, 1e-6, 5.0), vb, rtol=1e-6, atol=1e-6)


def test_globale_parametre_belastes_bare_der_de_ble_tilpasset(kt, grunnlag):
    kurver, katalog, navn = grunnlag
    syn = N.syntetiske(kurver, navn, "efc", kt, np.random.default_rng(2))
    r = N.analyse(syn, katalog, {n: "alle" for n in syn}, _arg(frihet="fast"), kt)
    for sett, g in (("i_utvalget", N.GLOBALE_EFC), ("holdt_ute", 0)):
        s = r[sett]
        assert s["globale_efc_parametre_belastet"] == g
        rå = sum(x["delta_aic"] for x in s["per_galakse"].values())
        assert s["sum_delta_aic"] == pytest.approx(rå - 2 * g, abs=1e-2)
    assert not set(r["i_utvalget"]["per_galakse"]) & set(r["holdt_ute"]["per_galakse"])
    assert all(R.halvdel_av(n) == "a" for n in r["i_utvalget"]["per_galakse"])
    assert all(R.halvdel_av(n) == "b" for n in r["holdt_ute"]["per_galakse"])


def test_holdout_lekker_ikke(kt, grunnlag):
    """Changing V_obs on the held-out half must leave k and the in-sample scores
    unchanged, and change the held-out scores."""
    kurver, katalog, navn = grunnlag
    syn = N.syntetiske(kurver, navn, "efc", kt, np.random.default_rng(3))
    regimer = {n: "alle" for n in syn}
    foer = N.analyse(syn, katalog, regimer, _arg(frihet="fast"), kt)
    endret = {n: ({**c, "Vobs": c["Vobs"] * 1.3} if R.halvdel_av(n) == "b" else c)
              for n, c in syn.items()}
    etter = N.analyse(endret, katalog, regimer, _arg(frihet="fast"), kt)
    assert foer["rar"] == etter["rar"]
    assert foer["i_utvalget"] == etter["i_utvalget"]
    assert foer["holdt_ute"]["sum_delta_aic"] != etter["holdt_ute"]["sum_delta_aic"]


def test_halvdel_alle_har_ingen_holdt_ute(kt, grunnlag):
    kurver, katalog, navn = grunnlag
    syn = N.syntetiske(kurver, navn[:8], "efc", kt, np.random.default_rng(4))
    r = N.analyse(syn, katalog, {n: "alle" for n in syn}, _arg(halvdel="alle", frihet="fast"), kt)
    assert "holdt_ute" not in r and r["i_utvalget"]["n_galakser"] == 8


def test_regimekilde_baryon_er_standard():
    for mod in (R, N):
        with open(mod.__file__) as f:
            src = f.read()
        assert re.search(r'"--regimekilde", choices=R?\.?REGIMEKILDER, default="baryon"', src), mod.__name__
    with open(os.path.join(REPO, "regnepool", "manifest.json")) as f:
        jobber = json.load(f)["jobber"]
    for jobb in ("sparc_rar", "sparc_nfw"):
        assert jobber[jobb]["parametre"]["regimekilde"]["standard"] == "baryon", jobb


def test_manifestet_for_sparc_nfw():
    with open(os.path.join(REPO, "regnepool", "manifest.json")) as f:
        j = json.load(f)["jobber"]["sparc_nfw"]
    assert j["skript"] == "reports/sparc-rar/pool_nfw.py"
    for sti in [j["skript"], *j["filer"]]:
        assert os.path.isfile(os.path.join(REPO, sti)), sti
        assert len(sti) <= 200 and all(c.isalnum() or c in "_.-/" for c in sti), sti
    trengs = [R.RC_PATH, R.CAT_PATH, R.KT_PATH, R.BARYON_PREREG, K.KT_SCRIPT,
              os.path.join(HERE, "pool_rar.py"), os.path.join(HERE, "pool_killtest.py")]
    for sti in trengs:
        assert os.path.relpath(sti, REPO) in j["filer"], sti
    p = j["parametre"]
    assert tuple(p["frihet"]["valg"]) == N.FRIHET
    assert tuple(p["halvdel"]["valg"]) == N.HALVDELER
    assert tuple(p["regime"]["valg"]) == R.REGIMER
    assert tuple(p["utvalg"]["valg"]) == R.UTVALG
    assert {a.strip("{}") for a in j["argv"] if a.startswith("{")} == set(p)
