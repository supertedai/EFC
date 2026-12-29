"""Tests for the efc_c_bridge pool job.

The numbers asserted here are the ones the draft prints (section 7.2 and the
table in section 8). They pin the job to the reference model: a change in the
equations moves them.
"""
import importlib.util
import json
import os
import subprocess
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
SKRIPT = os.path.join(HERE, "pool_bridge.py")
spec = importlib.util.spec_from_file_location("pool_bridge", SKRIPT)
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)


def kjoer(*argv):
    r = subprocess.run([sys.executable, SKRIPT, *argv], capture_output=True, text=True,
                       cwd=REPO, timeout=600)
    linje = [l for l in r.stdout.splitlines() if l.startswith("RESULTAT_JSON ")]
    assert linje, (r.returncode, r.stdout[-2000:], r.stderr[-2000:])
    return r.returncode, json.loads(linje[-1][len("RESULTAT_JSON "):])


def test_likevekter_og_stabilitet_som_utkastet():
    lv = B.likevekter(0.4, 0.36)
    assert [round(e["x"], 6) for e in lv] == [0.038653, 0.117916, 0.226367]
    assert [e["stabil"] for e in lv] == [True, False, True]


def test_likevekter_paa_gridpunkt_telles():
    # At u = 0.5 mu is exactly 1, and the equilibria for a = 0.34 are 0.05, 0.12
    # and 0.2. On the default grid 0.05 and 0.2 make F exactly 0, so a strict
    # sign test dropped them (pool job acdd45c42a14 listed only 0.12).
    xs = np.linspace(0.0, 1.5, 300001)
    v = B.F(xs, 0.5, 0.34)
    assert set(np.round(xs[v == 0], 12)) >= {0.05, 0.2}
    rot = B.likevekter(0.5, 0.34)
    assert [round(e["x"], 9) for e in rot] == [0.05, 0.12, 0.2]
    assert [e["stabil"] for e in rot] == [True, False, True]


def test_roetter_teller_eksakt_null_en_gang():
    xs = np.linspace(-1.0, 1.0, 21)          # 0.0 is a grid point
    assert B.roetter(lambda x: x, xs) == [0.0]
    assert B.roetter(lambda x: x - 0.05, xs) == pytest.approx([0.05])
    assert B.roetter(lambda x: (x - 0.5) * (x + 0.5) * x, xs) == pytest.approx([-0.5, 0.0, 0.5])


def test_historikk_ender_paa_listede_likevekter_ved_mu_1():
    _, r = kjoer("--modus", "historikk", "--a", "0.34", "--u", "0.5", "--hold", "3000")
    h = r["resultat"]["historier"]
    assert h["nedenfra"]["naermeste_likevekt"]["x"] == pytest.approx(0.05, abs=1e-9)
    assert h["ovenfra"]["naermeste_likevekt"]["x"] == pytest.approx(0.2, abs=1e-9)
    assert h["nedenfra"]["naermeste_likevekt"]["stabil"] and h["ovenfra"]["naermeste_likevekt"]["stabil"]


@pytest.mark.parametrize("a,ned,opp,tol", [(0.36, 0.294251, 0.515631, 5e-7),
                                           (0.34, 0.44905, 0.56736, 5e-6),
                                           (0.38, 0.13092, 0.47125, 5e-6)])
def test_folder_som_utkastet(a, ned, opp, tol):
    n, o = B.folder_u(a)
    assert abs(n - ned) <= tol and abs(o - opp) <= tol


def test_sveip_areal_t300():
    r = B.sveip(0.36, 300.0, "LSODA", 1e-10, 30001)
    assert abs(r["areal"] - 0.110884) <= 5e-7, r["areal"]
    assert all(i["suksess"] for i in r["loeser"])


def test_hukommelse_bare_ekstern_gir_tabellen_i_seksjon_8():
    r = B.hukommelse(0.4, 0.0, 0.36, 2.0, 2.0, 0.2, 0.8, 0.0, "LSODA", 1e-10)
    ek = r["konfig"]["bare_ekstern"]
    p = ek["preparater"]
    assert round(p["lokal_lav_ekstern_lav"]["startstigning_k"], 5) == -0.02296
    assert round(p["lokal_lav_ekstern_hoey"]["startstigning_k"], 5) == 0.19304
    assert round(p["lokal_hoey_ekstern_lav"]["startstigning_k"], 5) == -0.02296
    assert abs(ek["kontrast_ekstern_startstigning"] - 0.216) < 1e-12
    assert abs(ek["kontrast_lokal_startstigning"]) < 1e-12
    assert round(ek["momentan_startstigning"], 5) == -0.07547


def test_hukommelse_lokal_buffer_snur_rollene():
    r = B.hukommelse(0.4, 0.36, 0.0, 2.0, 2.0, 0.2, 0.8, 0.0, "LSODA", 1e-10)
    lo = r["konfig"]["bare_lokal"]
    assert abs(lo["kontrast_lokal_startstigning"] - 0.216) < 1e-12
    assert abs(lo["kontrast_ekstern_startstigning"]) < 1e-12


def test_hukommelse_kombinert_deler_kontrasten():
    r = B.hukommelse(0.4, 0.12, 0.24, 2.0, 2.0, 0.2, 0.8, 0.0, "LSODA", 1e-10)
    k = r["konfig"]["kombinert"]
    assert abs(k["kontrast_lokal_startstigning"] - 0.12 * 0.6) < 1e-12
    assert abs(k["kontrast_ekstern_startstigning"] - 0.24 * 0.6) < 1e-12


def test_hukommelse_hold_ender_paa_grenene():
    r = B.hukommelse(0.4, 0.0, 0.36, 2.0, 2.0, 0.2, 0.8, 3000.0, "LSODA", 1e-10)
    p = r["konfig"]["bare_ekstern"]["preparater"]
    assert abs(p["lokal_lav_ekstern_lav"]["x_etter_hold"] - 0.038653) < 1e-5
    assert abs(p["lokal_lav_ekstern_hoey"]["x_etter_hold"] - 0.226367) < 1e-5


def test_historikk_to_historier_to_grener():
    r = B.historikk(0.36, 0.4, 300.0, 3000.0, "LSODA", 1e-10)
    h = r["historier"]
    assert abs(h["nedenfra"]["x_etter_hold"] - 0.038653) < 1e-5
    assert abs(h["ovenfra"]["x_etter_hold"] - 0.226367) < 1e-5


def test_historikk_uten_bistabilitet_moetes():
    r = B.historikk(0.20, 0.4, 300.0, 3000.0, "LSODA", 1e-10)
    assert r["avstand_mellom_historier"] < 1e-6


def test_hukommelse_egne_tidskonstanter():
    """tau er det utvidelsen legger til: en treg buffer henger etter, og
    tau virker bare på bufferen som faktisk mater kilden."""
    def x_etter(al, ae, tl, te, hold=20.0):
        r = B.hukommelse(0.4, al, ae, tl, te, 0.2, 0.8, hold, "LSODA", 1e-10)
        navn = "bare_lokal" if ae == 0 else "bare_ekstern"
        return r["konfig"][navn]["preparater"]["lokal_hoey_ekstern_hoey"]["x_etter_hold"]

    # ekstern buffer: tregere ekstern tau holder x høyere lenger (minnet varer)
    rask, treg = x_etter(0.0, 0.36, 2.0, 2.0), x_etter(0.0, 0.36, 2.0, 20.0)
    assert treg != pytest.approx(rask, abs=1e-4)
    # tau for den bufferen som IKKE mater kilden, endrer ingenting
    assert x_etter(0.0, 0.36, 20.0, 2.0) == pytest.approx(rask, abs=1e-9)
    # og rollene snur for lokal buffer
    lrask, ltreg = x_etter(0.36, 0.0, 2.0, 2.0), x_etter(0.36, 0.0, 20.0, 2.0)
    assert ltreg != pytest.approx(lrask, abs=1e-4)
    assert x_etter(0.36, 0.0, 2.0, 20.0) == pytest.approx(lrask, abs=1e-9)
    # likt oppsett, speilet: lokal med tau_l = ekstern med tau_e
    assert ltreg == pytest.approx(treg, abs=1e-9)


@pytest.mark.parametrize("modus", ["hukommelse", "historikk"])
@pytest.mark.parametrize("hold", [0.0, 0.05, 0.1])
def test_kort_hold_krasjer_ikke(modus, hold):
    rc, d = kjoer("--modus", modus, "--hold", repr(hold), "--varighet", "10")
    assert rc == 0, d


def test_holdetider_innenfor_hold():
    for h in (0.0, 0.01, 0.05, 0.1, 1.0, 1e6):
        t = B.holdetider(h)
        assert t[0] == 0.0 and max(t) == pytest.approx(h) and all(0 <= x <= h for x in t)


def test_historikk_sveipetid_er_varighet_ganger_avstand():
    r = B.historikk(0.36, 0.4, 50.0, 0.0, "LSODA", 1e-10)
    assert r["historier"]["nedenfra"]["sveipetid"] == pytest.approx(50.0 * 0.4)
    assert r["historier"]["ovenfra"]["sveipetid"] == pytest.approx(50.0 * 0.6)
    # et raskt sveip kommer fram et annet sted enn et langsomt
    sakte = B.historikk(0.36, 0.4, 3000.0, 0.0, "LSODA", 1e-10)
    assert r["historier"]["ovenfra"]["x_ved_ankomst"] != pytest.approx(
        sakte["historier"]["ovenfra"]["x_ved_ankomst"], abs=1e-4)


def test_reproduser_avvik_gir_exit_1(tmp_path, monkeypatch):
    falsk = tmp_path / "ref.py"
    falsk.write_text("print('AVVIK noe: beregnet 1 skrevet 2')\nprint('1 AVVIK')\nraise SystemExit(1)\n")
    monkeypatch.setattr(B, "REFERANSE", str(falsk))
    assert B.main(["--modus", "reproduser"]) == 1
    r = B.reproduser()
    assert r["exit"] == 1 and r["avvik_antall"] == 1 and not r["alt_stemmer"]


def test_reproduser_krasj_er_et_resultat(tmp_path, monkeypatch):
    falsk = tmp_path / "ref.py"
    falsk.write_text("import numpy as np\nnp.finnes_ikke()\n")
    monkeypatch.setattr(B, "REFERANSE", str(falsk))
    r = B.reproduser()
    assert r["exit"] == -1 and r["krasj"] and not r["alt_stemmer"]


def test_reproduser_stemmer():
    rc, d = kjoer("--modus", "reproduser")
    r = d["resultat"]
    assert rc == 0 and r["alt_stemmer"] and r["avvik_antall"] == 0, r
    assert r["referanse_sha256"] == B.sha256(B.REFERANSE)


def test_reproduser_shim_naar_trapz_mangler(monkeypatch, capsys):
    """NumPy 2.x har ikke np.trapz; poolkjøringen cf585fcfe0c1 krasjet der."""
    if not hasattr(np, "trapezoid"):
        monkeypatch.setattr(np, "trapezoid", np.trapz, raising=False)
    if hasattr(np, "trapz"):
        monkeypatch.delattr(np, "trapz")
    r = B.reproduser()
    assert r["trapz_shim"] is True
    assert r["alt_stemmer"], r


def test_manifestet_beskriver_jobben():
    with open(os.path.join(REPO, "regnepool", "manifest.json"), encoding="utf-8") as f:
        j = json.load(f)["jobber"]["efc_c_bridge"]
    assert j["skript"] == "reports/efc-c-bridge/pool_bridge.py"
    assert "docs/drafts/verify_efc_c_bridge.py" in j["filer"]
    assert len(j["parametre"]) <= 16
    for p, spek in j["parametre"].items():
        assert f"--{p}" in j["argv"] and f"{{{p}}}" in j["argv"], p
    # standardverdiene i manifestet og i skriptet er de samme
    standard = vars(B.parser().parse_args([]))
    for p, spek in j["parametre"].items():
        assert standard[p] == spek["standard"], p
