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


def test_fri_ups_brukes_av_begge(kt, grunnlag):
    """Data drawn at Y_disk = 1.0 while the reference is 0.5: with ``ups`` the
    EFC fit must find the disk value, and both models must fit no worse than
    with Y fixed."""
    kurver, _, navn = grunnlag
    syn = N.syntetiske(kurver, navn[:6], "efc", kt, np.random.default_rng(6), yd=1.0)
    funnet = []
    for n in syn:
        p = N.kurvepunkter(syn[n])
        u = N.tilpass_galakse(kt, p, 0.4, 1.5e-10, "ups", 0.5, 0.7)
        f = N.tilpass_galakse(kt, p, 0.4, 1.5e-10, "fast", 0.5, 0.7)
        assert u["chi2_efc"] <= f["chi2_efc"] + 1e-6 and u["chi2_nfw"] <= f["chi2_nfw"] + 1e-6
        funnet.append(u["ups_efc"][0])
    assert np.median(funnet) == pytest.approx(1.0, abs=0.15)


def test_holdout_lekker_ikke_med_ups(kt, grunnlag):
    kurver, katalog, navn = grunnlag
    syn = N.syntetiske(kurver, navn[:10], "nfw", kt, np.random.default_rng(7))
    regimer = {n: "alle" for n in syn}
    foer = N.analyse(syn, katalog, regimer, _arg(), kt)
    endret = {n: ({**c, "Vobs": c["Vobs"] * 0.8} if R.halvdel_av(n) == "b" else c)
              for n, c in syn.items()}
    etter = N.analyse(endret, katalog, regimer, _arg(), kt)
    assert foer["rar"] == etter["rar"] and foer["i_utvalget"] == etter["i_utvalget"]
    assert foer["holdt_ute"]["per_galakse"] != etter["holdt_ute"]["per_galakse"]


def test_punkter_med_negativ_vbar2_tas_ut_for_begge(grunnlag):
    kurver, _, navn = grunnlag
    c = {k: v.copy() for k, v in kurver[navn[0]].items()}
    c["Vgas"][0] = -3.0 * np.sqrt(0.5 * c["Vdisk"][0] ** 2 + 0.7 * c["Vbul"][0] ** 2 + 1.0)
    p = N.kurvepunkter(c)
    assert len(p["R"]) == len(N.kurvepunkter(kurver[navn[0]])["R"]) - 1
    assert np.all(N.vbar2(p, 0.5, 0.7) > 0)


def test_for_faa_punkter_hoppes_over_og_listes(kt, grunnlag):
    kurver, katalog, navn = grunnlag
    syn = N.syntetiske(kurver, navn, "efc", kt, np.random.default_rng(8))
    kort = next(n for n in syn if R.halvdel_av(n) == "b")
    syn[kort] = {k: v[:3] for k, v in syn[kort].items()}
    r = N.analyse(syn, katalog, {n: "alle" for n in syn}, _arg(frihet="fast"), kt)
    assert r["holdt_ute"]["hoppet_over"] == [kort]
    assert kort not in r["holdt_ute"]["per_galakse"]


def test_raden_melder_regimefordelingen(kt, grunnlag, monkeypatch, capsys):
    """The row reports the distribution of the regime source used. Kill-Test
    regimes come from a static file, so a synthetic subset is enough."""
    kurver, _, navn = grunnlag
    syn = N.syntetiske(kurver, navn, "efc", kt, np.random.default_rng(9))
    monkeypatch.setattr(N.R, "les_kurver", lambda *a: syn)
    row = N.main(["--regimekilde", "killtest", "--halvdel", "alle", "--frihet", "fast"])
    capsys.readouterr()
    assert row["regimefordeling"] == {"FLOW": 71, "TRANSITION": 84, "LATENT": 16}
    assert row["i_utvalget"]["n_galakser"] == len(navn)


# ── the pre-registered held-out verdict (t_0984f63c, 2026-12-21) ─────────────

_KT = []


def _verdikt(d):
    if not _KT:
        _KT.append(K.last_kt())
    return _KT[0].assign_verdict(d)


def _rad(dchi2, halvdel="holdout_ab", konvergert=True, **konfig):
    """A row whose held-out galaxies have the given dchi2 = chi2_NFW - chi2_EFC.
    The AIC verdicts are what pool_nfw would give with frihet ups (dAIC =
    dchi2 + 4), so a test can see that they are not what decides."""
    kfg = dict(N.FORHAANDSREGISTRERING["konfig"], **konfig)
    per = {f"G{i:03d}": {"chi2_efc": 50.0, "chi2_nfw": 50.0 + d,
                         "n_pkt_avvik": 8, "chi2_efc_avvik": 30.0,
                         "chi2_nfw_avvik": 30.0 + d,
                         "delta_aic": d + 4, "dom": _verdikt(d + 4)}
           for i, d in enumerate(dchi2)}
    doms = {v: sum(r["dom"] == v for r in per.values()) for v in N.DOMMER}
    return {**kfg, "halvdel": halvdel, "rar": {"konvergert": konvergert},
            "holdt_ute": {"n_galakser": len(per), "per_galakse": per, "dommer": doms,
                          "median_delta_aic": float(np.median([d + 4 for d in dchi2]))
                          if dchi2 else None}}


def _sett(e, f, t, de=5.0, df=-5.0, dt=0.0):
    return [de] * e + [df] * f + [dt] * t


@pytest.fixture(scope="module")
def laast():
    """The real held-out name list, from the split alone (no V_obs read)."""
    kurver, katalog = R.les_kurver(), R.les_katalog()
    regimer = R.les_baryonregimer(kurver)
    return {"holdout_ab": R.velg(kurver, katalog, regimer, "alle", "alle", "b"),
            "holdout_ba": R.velg(kurver, katalog, regimer, "alle", "alle", "a")}


def test_laast_utvalg_er_det_splitten_gir(laast):
    reg = N.FORHAANDSREGISTRERING["holdt_ute_sha256"]
    assert set(reg) == {"holdout_ab"}
    assert N.navneliste_sha256(laast["holdout_ab"]) == reg["holdout_ab"]
    assert len(laast["holdout_ab"]) == 84


def test_dommen_er_speilvendt(laast):
    """Mirroring every galaxy's dchi2 swaps the verdict, on a grid that
    crosses the galaxy band, the share margin and the median threshold."""
    navn = laast["holdout_ab"]
    for e in range(0, 31, 3):
        for f in range(0, 31, 3):
            for d in (2.0, 2.01, 5.0):
                for dt in (-1.5, 0.0, 1.5):
                    v = _sett(e, f, 30, de=d, df=-d, dt=dt)
                    a = N.konklusjon(_rad(v), navn)["dom_holdt_ute"]
                    b = N.konklusjon(_rad([-x for x in v]), navn)["dom_holdt_ute"]
                    speil = {"efc": "nfw", "nfw": "efc"}.get(a, a)
                    assert b == speil, (e, f, d, dt, a, b)


def test_lik_tilpasning_er_uavgjort_ikke_efc(laast):
    """E1: with AIC, equal fits give every held-out galaxy to EFC (dAIC = +4,
    the 'EFC' band). On dchi2 they are tied, and the verdict is uavgjort."""
    rad = _rad([0.0] * 50)
    assert set(rad["holdt_ute"]["dommer"]) and rad["holdt_ute"]["dommer"]["EFC"] == 50
    r = N.konklusjon(rad, laast["holdout_ab"])
    assert r["dom_holdt_ute"] == "uavgjort"
    assert r["raa"]["aic_dommer"]["EFC"] == 50 and r["raa"]["median_delta_aic"] == 4.0


def test_uavgjort_er_standarden_ved_tersklene(laast):
    navn = laast["holdout_ab"]
    dom = lambda v: N.konklusjon(_rad(v), navn)["dom_holdt_ute"]
    assert dom(_sett(20, 15, 15, de=3.0)) == "uavgjort"  # median 0 (tied in the middle)
    # n = 50: the margin is exactly 5 galaxies, and 5 is enough.
    assert dom(_sett(27, 22, 1, de=3.0, df=-3.0)) == "efc"     # exactly 5
    assert dom(_sett(22, 27, 1, de=3.0, df=-3.0)) == "nfw"
    assert dom(_sett(27, 23, 0, de=3.0, df=-3.0)) == "uavgjort"   # 4 < 5
    assert dom(_sett(20, 30, 0, de=3.0, df=-3.0)) == "nfw"
    # n = 55: the margin is 5.5, so 5 is not enough.
    assert dom(_sett(30, 25, 0, de=3.0, df=-3.0)) == "uavgjort"
    assert dom([2.0] * 50) == "uavgjort"     # on the galaxy band: no fit wins
    assert dom([2.01] * 50) == "efc"
    assert dom([-2.0] * 50) == "uavgjort"
    assert dom(_sett(40, 10, 0, de=2.5, df=-30.0)) == "efc"   # median 2.5
    assert dom(_sett(40, 0, 10, de=2.5, dt=0.0)) == "efc"
    assert dom(_sett(0, 0, 50)) == "uavgjort"


def test_ugyldig_maaling_er_ikke_en_dom(laast):
    navn = laast["holdout_ab"]
    sterk = _sett(40, 0, 10, de=20.0)
    k = lambda rad, nv=navn: N.konklusjon(rad, nv)
    assert k(_rad(sterk))["dom_holdt_ute"] == "efc"
    for rad, nv, flagg in (
            (_rad(sterk, konvergert=False), navn, "k_konvergert"),
            (_rad(sterk, frihet="fast"), navn, "forhaandsregistrert"),
            (_rad(sterk, ydisk=0.6), navn, "forhaandsregistrert"),
            (_rad(sterk, utvalg="q12"), navn, "forhaandsregistrert"),
            (_rad(sterk, halvdel="holdout_ba"), laast["holdout_ba"], "forhaandsregistrert"),
            (_rad(sterk, halvdel="alle"), navn, "forhaandsregistrert"),
            (_rad(sterk), navn[1:], "utvalg_laast"),
            (_rad(sterk), laast["holdout_ba"], "utvalg_laast"),
            (_rad(sterk), None, "utvalg_laast"),
            (_rad(_sett(20, 0, 9, de=20.0)), navn, "holdt_ute_n_minst_30")):
        r = k(rad, nv)
        assert r[flagg] is False and r["dom_holdt_ute"] == "ikke_maalt", flagg
    speil = [-x for x in sterk]
    assert k(_rad(speil))["dom_holdt_ute"] == "nfw"
    assert k(_rad(speil, frihet="fast"))["dom_holdt_ute"] == "ikke_maalt"


def test_konklusjonen_melder_raa_tall(laast):
    r = N.konklusjon(_rad(_sett(20, 15, 15, de=3.0, df=-1000.0, dt=1.0)),
                     laast["holdout_ab"])
    assert r["registrering"] == N.FORHAANDSREGISTRERING["dato"]
    raa = r["raa"]
    assert (raa["n_holdt_ute"], raa["efc_bedre"], raa["nfw_bedre"], raa["uavgjort"]) == (50, 20, 15, 15)
    assert raa["andel_differanse"] == 0.1 and raa["median_delta_chi2"] == 1.0
    assert raa["sum_delta_chi2"] == round(20 * 3.0 - 15 * 1000.0 + 15 * 1.0, 3)
    assert raa["holdt_ute_sha256"] == N.FORHAANDSREGISTRERING["holdt_ute_sha256"]["holdout_ab"]
    assert set(raa["aic_dommer"]) == set(N.DOMMER) and raa["median_delta_aic"] is not None
    assert r["dom_holdt_ute"] in N.UTFALL


def test_raden_baerer_konklusjonen(kt, grunnlag, monkeypatch, capsys):
    """main() puts the verdict in the row and drops the name list it used."""
    kurver, _, navn = grunnlag
    syn = N.syntetiske(kurver, navn, "efc", kt, np.random.default_rng(9))
    monkeypatch.setattr(N.R, "les_kurver", lambda *a: syn)
    row = N.main(["--regimekilde", "killtest", "--frihet", "ups"])
    capsys.readouterr()
    assert "_holdt_ute_navn" not in row
    assert row["konklusjon"]["raa"]["n_holdt_ute"] == row["holdt_ute"]["n_galakser"]
    assert "pool_killtest" in row["data_sha256"]
    # a 14-galaxy synthetic subset is not the registered list
    assert row["konklusjon"]["utvalg_laast"] is False
    assert row["konklusjon"]["dom_holdt_ute"] == "ikke_maalt"


def test_registreringen_er_festet_bokstavelig():
    """The registration's content is pinned here, letter for letter. A change
    to it is a new registration: new date, new hash, and the Hetzner evidence
    coupling must pin the new hash before a run counts."""
    assert N.FORHAANDSREGISTRERING == {
        "dato": "2026-12-21",
        "kort": "t_0984f63c",
        "maal": "delta_chi2",
        "regime": "g_bar < g_dagger",
        "min_punkter_i_avvik": 5,
        "galakse_baand": 2.0,
        "andel_margin": 0.10,
        "median_terskel": 2.0,
        "min_holdt_ute": 30,
        "konfig": {"utvalg": "alle", "regime": "alle", "regimekilde": "baryon",
                   "frihet": "ups", "ydisk": 0.5, "ybul": 0.7},
        "holdt_ute_sha256": {
            "holdout_ab": "defbedd3a58ee7bb22d26d2917edd4d229a51e824ceb3aa19e38049bd7516215",
        },
    }
    assert N.registrering_sha256() == (
        "9e09211773de88da3084227a47430185406002fc48c8ce18db4e5cd93ea4ec69")
    r = N.konklusjon(_rad([0.0] * 40), None)
    assert r["registrering_sha256"] == N.registrering_sha256()


# ── the deviation regime (Morten, 2026-12-21, «Ja, begge deler») ─────────────

def test_bare_avviksregimet_teller(laast):
    """Only points with g_bar < g_dagger decide. Galaxies whose difference is
    outside the regime, or that have too few regime points, do not."""
    navn = laast["holdout_ab"]
    rad = _rad([20.0] * 40)
    for r in rad["holdt_ute"]["per_galakse"].values():
        r["chi2_nfw_avvik"] = r["chi2_efc_avvik"]      # equal where EFC deviates
    k = N.konklusjon(rad, navn)
    assert k["dom_holdt_ute"] == "uavgjort"
    assert k["raa"]["median_delta_chi2"] == 0.0 and k["raa"]["median_delta_chi2_hel"] == 20.0
    rad = _rad([20.0] * 40)
    for i, r in enumerate(rad["holdt_ute"]["per_galakse"].values()):
        if i < 11:
            r["n_pkt_avvik"] = N.FORHAANDSREGISTRERING["min_punkter_i_avvik"] - 1
    k = N.konklusjon(rad, navn)
    assert (k["raa"]["n_holdt_ute"], k["raa"]["n_scoret"], k["raa"]["n_for_faa_i_avvik"]) == (29, 40, 11)
    assert k["holdt_ute_n_minst_30"] is False and k["dom_holdt_ute"] == "ikke_maalt"


def test_snittet_leser_ikke_vobs_eller_tilpasningen(grunnlag):
    """The cut is a function of the baryons, the reference Y and the frozen
    g_dagger alone: changing V_obs or the errors does not move it."""
    kurver, _, navn = grunnlag
    p = N.kurvepunkter(kurver[navn[0]])
    a = N.avviksregime(p, 1.2e-10, 0.5, 0.7)
    q = dict(p, Vobs=p["Vobs"] * 3.0 + 50.0, errV=p["errV"] * 0.1)
    assert np.array_equal(a, N.avviksregime(q, 1.2e-10, 0.5, 0.7))
    assert not N.avviksregime(p, 0.0, 0.5, 0.7).any()
    assert N.avviksregime(p, 1.0, 0.5, 0.7).all()


def test_tilpasningen_melder_regimets_chi2(kt, grunnlag):
    kurver, _, navn = grunnlag
    syn = N.syntetiske(kurver, navn[:3], "nfw", kt, np.random.default_rng(3))
    for n in navn[:3]:
        p = N.kurvepunkter(syn[n])
        for frihet in N.FRIHET:
            r = N.tilpass_galakse(kt, p, 0.4, 1.5e-10, frihet, 0.5, 0.7)
            m = N.avviksregime(p, 1.5e-10, 0.5, 0.7)
            assert r["n_pkt_avvik"] == int(m.sum())
            assert 0.0 <= r["chi2_efc_avvik"] <= r["chi2_efc"] + 1e-6
            assert 0.0 <= r["chi2_nfw_avvik"] <= r["chi2_nfw"] + 1e-6
            if not m.any():
                assert r["chi2_efc_avvik"] == r["chi2_nfw_avvik"] == 0.0
