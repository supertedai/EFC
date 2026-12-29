"""The id-bro (S6, t_f22d6367): phenomenon surface <-> node surface.

One id, two surfaces. The phenomenon register (docs/validation-ledger/data/
atlas.json → phenomena) and the node register (schema/regime_nodes.jsonld →
nodes) name the same observation with DIFFERENT ids — `BAO_scale` is the
phenomenon, `obs.bao` the node that reads it. The `alias` field on the node
is the bridge: a node carries the phenomenon ids it observes.

The binding tested here is mechanical, not semantic:

  * every alias value is an EXISTING phenomenon id (no invented ids, no
    reclassification — the phenomenon register is untouched);
  * every observation node that corresponds to a phenomenon carries the alias,
    and no node carries a phenomenon id another node already claims
    (the mapping is a reference, not a total 1:1 — but a claimed id must be
    unique so the bridge reads one way);
  * the H0 channel diagnostics (H0_background / H0_ratio / H0_structure) stay
    UNMAPPED — no node claims them, and alias_til_node answers [] for them;
  * atlas_lesing resolves the bridge in both directions.

The bridge is register-side only: the phenomenon surface is NOT reclassified
by this file, and a phenomenon id that no node observes is a visible [] — not
a guessed node.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROT = Path(__file__).resolve().parents[1]
for _sti in (str(ROT), str(ROT / "scripts")):
    if _sti not in sys.path:
        sys.path.insert(0, _sti)

import atlas_lesing  # noqa: E402

NODES = ROT / "schema" / "regime_nodes.jsonld"
PHEN = ROT / "docs" / "validation-ledger" / "data" / "atlas.json"


def _atlas() -> dict:
    return json.loads(NODES.read_text(encoding="utf-8"))


def _fenomener() -> set[str]:
    d = json.loads(PHEN.read_text(encoding="utf-8"))
    return {p["id"] for p in d["phenomena"]}


@pytest.fixture(scope="module")
def atlas() -> dict:
    return atlas_lesing.les_atlas(ROT, ref="HEAD")


#: The observation nodes that correspond to a phenomenon, and the phenomenon
#: they observe. Curated from the node's own observable text (measure.target /
#: rcmp.observabel) against the phenomenon register — existing ids, no guesses.
BRO = {
    "obs.bao": "BAO_scale",
    "obs.bbn": "BBN_abundances",
    "obs.cmb_tt": "CMB_acoustic_peaks",
    "obs.cmb_lensing": "CMB_lensing",
    "obs.eg": "EG_statistic",
    "obs.fsigma8": "sigma8_growth",
    "obs.s8": "S8_tension",
    "obs.isw": "ISW_cross_correlation",
    "obs.ksz": "kSZ_velocity",
    "obs.cluster_mass": "cluster_scaling",
    "obs.cluster_hmf": "halo_mass_function",
    "obs.rar": "RAR",
    "obs.bullet": "bullet_dkappa",
    "obs.satellites": "missing_satellites",
    "obs.jwst_ems": "early_structure_JWST",
    "obs.gw_ct": "gravitational_wave_speed",
    "obs.pta_gwb": "PTA_gwb",
    "obs.h0_tension": "H0_tension",
    "obs.w0wa": "w0wa_preference",
    "obs.cc": "vacuum_energy_problem",
}

#: Phenomena that must NOT be claimed by any node. The H0 channel diagnostics
#: decompose the H0 tension into channels no single observation node reads;
#: the rest are regime/theory phenomena with no observation node at all.
#: A bridge that assigned these to a node would be a reclassification.
UFORDELT = frozenset({
    "H0_background", "H0_ratio", "H0_structure",
    "a0_scale", "background_expansion_sign_structure", "bar_instability_L3",
    "disk_evolutionary_state", "global_joint_fit", "growth_index_gamma",
    "mu_sigma_plane", "phi_psi_slip", "solar_system_screening",
    "sparc_f_SCC",
})


def test_hver_alias_er_et_eksisterende_fenomen_id() -> None:
    """No invented ids, no reclassification: an alias must name a phenomenon."""
    fenomener = _fenomener()
    for n in _atlas()["nodes"]:
        for a in n.get("alias") or []:
            assert a in fenomener, (
                f"{n['id']}: alias {a!r} is not a phenomenon id in "
                "docs/validation-ledger/data/atlas.json")


def test_observasjonsnodene_baerer_sin_bro() -> None:
    """Every node in the curated table carries exactly the alias it should."""
    by_id = {n["id"]: n for n in _atlas()["nodes"]}
    for nid, pid in sorted(BRO.items()):
        assert nid in by_id, f"{nid}: missing node"
        assert by_id[nid].get("alias") == [pid], (
            f"{nid}: expected alias [{pid!r}], got {by_id[nid].get('alias')!r}")


def test_ingen_node_hever_et_fenomen_en_annen_node_eier() -> None:
    """A claimed phenomenon id is unique — the bridge reads one way."""
    sett: dict[str, str] = {}
    for n in _atlas()["nodes"]:
        for a in n.get("alias") or []:
            assert a not in sett, (
                f"{n['id']} and {sett[a]} both claim phenomenon {a!r}")
            sett[a] = n["id"]


def test_h0_kanaldiagnostikken_staar_ufordelt() -> None:
    """H0_background / H0_ratio / H0_structure must NOT be forced onto a node.

    They decompose the H0 tension into channels; no single observation node
    reads them. A bridge that mapped them would be a reclassification.
    """
    at = _atlas()
    claimed = {a for n in at["nodes"] for a in n.get("alias") or []}
    for pid in sorted(UFORDELT):
        assert pid not in claimed, f"{pid} is claimed by a node — reclassification"


def test_alias_til_node_loeser_og_besvarer_tomt() -> None:
    """The reader resolves both directions, and an unmapped id answers []."""
    at = atlas_lesing.les_atlas(ROT, ref="HEAD")
    assert atlas_lesing.alias_til_node(at, "BAO_scale") == ["obs.bao"]
    assert atlas_lesing.node_til_alias(at, "obs.bao") == ["BAO_scale"]
    # Unmapped phenomena answer [] — visible, not a guessed node.
    assert atlas_lesing.alias_til_node(at, "H0_background") == []
    assert atlas_lesing.alias_til_node(at, "H0_ratio") == []
    assert atlas_lesing.alias_til_node(at, "H0_structure") == []


def test_alias_til_noder_er_reversen_av_nodetilalias(atlas: dict) -> None:
    """The two directions agree: every alias lands back on its node."""
    rev = atlas_lesing.alias_til_noder(atlas)
    for pid, node_ids in rev.items():
        for nid in node_ids:
            assert pid in atlas_lesing.node_til_alias(atlas, nid)


def test_finn_loeser_et_fenomen_id_til_noden(atlas: dict) -> None:
    """The lookup entrance hits the node from the phenomenon id (trefftype alias)."""
    svar = atlas_lesing.finn(ROT, "BAO_scale", ref="HEAD")
    treff = [t for t in svar["treff"] if t["id"] == "obs.bao"]
    assert treff, "obs.bao not reachable from the phenomenon id BAO_scale"
    assert treff[0]["trefftype"] == "alias", treff[0]["trefftype"]


def test_alias_lookup_does_not_discard_collisions(monkeypatch):
    """A normalized search must not silently pick the last observation."""
    nodes = [{"id": "obs.one", "alias": ["Test_scale"]},
             {"id": "obs.two", "alias": ["Test-scale"]}]
    sample = {"noder": nodes, "relasjoner": [], "ref": "HEAD",
              "kilde": "git:HEAD", "commit": "dummy"}
    monkeypatch.setattr(atlas_lesing, "les_atlas", lambda *a, **kw: sample)
    monkeypatch.setattr(atlas_lesing, "_dekning", lambda *a: {})
    monkeypatch.setattr(atlas_lesing, "_navnerom", lambda *a: [])

    def matches(query):
        result = atlas_lesing.finn(ROT, query, ref="HEAD")
        return [hit["id"] for hit in result["treff"] if hit["trefftype"] == "alias"]

    for _ in range(2):
        assert matches("Test_scale") == ["obs.one"]
        assert matches("Test-scale") == ["obs.two"]
        assert matches("test scale") == ["obs.one", "obs.two"]
        assert matches("unknown_alias") == []
        nodes.reverse()


def test_all_registered_aliases_and_unmapped_channels(atlas):
    for node, alias in BRO.items():
        assert atlas_lesing.alias_til_node(atlas, alias) == [node]
        result = atlas_lesing.finn(ROT, alias, ref="HEAD")
        assert [hit["id"] for hit in result["treff"]
                if hit["trefftype"] == "alias"] == [node]
    for alias in UFORDELT:
        assert atlas_lesing.alias_til_node(atlas, alias) == []
    with pytest.raises(KeyError):
        atlas_lesing.node_til_alias(atlas, "obs.not_registered")
