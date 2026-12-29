"""EFC-S split into the form SPARC tested and the static constraint (t_5e121999).

Measured 2026-12-22: the SPARC/NFW comparison (pool job ``sparc_nfw``) ran the
screening form ``V = V_bar sqrt(mu)``, ``mu = (1 + g_dagger/g_bar)^k`` in
``reports/sparc-rar/pool_nfw.py``. The atlas tied ``efc.lag_s`` to the engine
``rotation`` (EFCRotation), whose core fixes rho and S and returns the same
curve for any parameters. A verdict on the form was therefore landing on a
node whose declared engine never computed it.

The split, pinned here:

* ``efc.lag_s`` stays as the sector, with no engine of its own.
* ``efc.lag_s_rotation`` is the form the SPARC run tested.
* ``efc.lag_s_equilibrium`` is the static constraint rho(1 - S) = E0.
* both children hang under the parent ONLY through ``nivaa.forelder`` — the
  atlas's own convention for level and parent — and through no relation.
* no node in the split names an engine that does not compute it.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROT / "scripts" / "maintenance"))

import efc_bro_konvensjon as K  # noqa: E402

FORELDER = "efc.lag_s"
BARN = ("efc.lag_s_rotation", "efc.lag_s_equilibrium")


@pytest.fixture(scope="module")
def atlas() -> dict:
    return json.loads((ROT / "schema" / "regime_nodes.jsonld").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def noder(atlas: dict) -> dict:
    return {n["id"]: n for n in atlas["nodes"]}


def test_forelder_og_barn_finnes(noder: dict) -> None:
    assert FORELDER in noder
    for b in BARN:
        assert b in noder, b


@pytest.mark.parametrize("barn", BARN)
def test_barnet_henger_under_forelderen_etter_nivaakonvensjonen(noder: dict, barn: str) -> None:
    """Parent by ``nivaa.forelder``, one level below, same sector."""
    n, f = noder[barn], noder[FORELDER]
    assert n["nivaa"]["forelder"] == FORELDER
    assert n["nivaa"]["indeks"] == f["nivaa"]["indeks"] + 1
    assert n["maale_paradigme"]["sektor"] == f["maale_paradigme"]["sektor"] == "S"


def test_splittingen_lager_ingen_relasjon(atlas: dict) -> None:
    """No new causal (or any other) relation: the tie is the level, not an edge."""
    berort = set(BARN) | {FORELDER}
    treff = [r for r in atlas["relations"]
             if r["subject"] in berort or r["object"] in berort]
    assert treff == [], treff


@pytest.mark.parametrize("nid", (FORELDER,) + BARN)
def test_ingen_node_i_splittingen_paastaar_en_motor(noder: dict, nid: str) -> None:
    """None of the three is computed by a file in efc_inference/engine. Each
    says why in motor_status — and the parent no longer borrows the rotation
    engine through K.MOTOR_DELT."""
    st = noder[nid]["stipulasjoner"]
    assert "motor" not in st, f"{nid}: names engine {st.get('motor')!r}"
    assert str(st.get("motor_status", "")).strip(), nid
    assert nid not in K.MOTOR_DELT


def test_rotasjonsbarnet_peker_paa_koden_som_faktisk_regner(noder: dict) -> None:
    n = noder["efc.lag_s_rotation"]
    kilde = "reports/sparc-rar/pool_nfw.py"
    assert (ROT / kilde).is_file()
    assert kilde in n["measure"]["instrument"]
    assert kilde in n["stipulasjoner"]["motor_status"]
    assert "(1 + g_dagger/g_bar)^k" in n["regime"]["law_form"]
    # the form in the node is the form in the code
    assert "(1.0 + gd / gbar) ** (k / 2.0)" in (ROT / kilde).read_text(encoding="utf-8")


def test_likevektsbarnet_peker_paa_teorien(noder: dict) -> None:
    n = noder["efc.lag_s_equilibrium"]
    kilde = "theory/formal/efc-s-model/index.tex"
    assert (ROT / kilde).is_file()
    assert n["ontology"]["source"] == kilde
    assert "rho(1 - S) = E0" in n["regime"]["law_form"]
    assert "E_0" in (ROT / kilde).read_text(encoding="utf-8")



def test_forelderens_falsifikator_er_ordrett(noder: dict) -> None:
    """Review runde 1: the split may not rewrite the parent's falsifier after a
    negative result. The note about the split lives in the provenance."""
    vf = noder[FORELDER]["ville_falsifisere"]
    assert vf.startswith("would be falsified if rotation curves in SPARC")
    assert "SPLIT" not in vf and "efc.lag_s_rotation" not in vf
    assert "efc.lag_s_rotation" in noder[FORELDER]["ontology"]["proveniens"]["begrensning"]


def test_likevekten_velger_ikke_fortegn_og_kan_ikke_felles_ennaa(noder: dict) -> None:
    """The sign conflict (rho = E0/(1-S) rises with S; theory §4 says density
    falls outward) is open in EFC#775 §4.2. The node names it, picks no side,
    and is not counted as falsifiable."""
    n = noder["efc.lag_s_equilibrium"]
    tekst = json.dumps(n["emergence"], ensure_ascii=False)
    assert "OPEN" in tekst and "EFC#775" in tekst
    assert "follows" not in tekst
    assert "ville_falsifisere" not in n
    assert n["falsifiserbarhet"]["status"] == "terskel_ikke_fastsatt"
    assert "NOT fixed" in n["falsifiserbarhet"]["grunn"]


@pytest.mark.parametrize("barn", BARN)
def test_barna_arver_ikke_bussruten(noder: dict, barn: str) -> None:
    """No measured route yet: no buss_domene, and buss_status says why."""
    assert "buss_domene" not in noder[barn]
    assert noder[barn]["stipulasjoner"]["buss_status"].strip()
