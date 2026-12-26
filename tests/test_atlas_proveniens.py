"""Proveniens er obligatorisk for hver node i EFC-atlaset."""
import json
import re
from pathlib import Path


ROT = Path(__file__).resolve().parents[1]
ATLAS = ROT / "schema" / "regime_nodes.jsonld"
KLAUSUL = "DOI establishes identity and persistence, not truth"
# The anchoring is expressed TWICE on purpose, and measured 2026-12-26: neither
# half alone is a defect. Dropping the ^ changes nothing, because re.match only
# ever matches at string start; swapping match for search changes nothing while
# the pattern keeps its ^. Only losing BOTH lets "doi:10.x" back through, which
# is what the declaration in efc_inference/mutasjoner/atlas_proveniens.json
# mutates — by making the pattern itself admit a prefix. Review's first proposed
# mutation for this (assigning DOI.match = DOI.search) dies with AttributeError
# at import, which mutasjonstest.py reports as killed while the gate never ran.
# $ matches before a trailing newline; harmless here because the counter uses
# the same pattern, so there is no half coupling, but \Z is the honest anchor
# if this ever has to mean form on its own.
DOI = re.compile(r"^10\.\d{4,9}/\S+$")


def _doi_uten_tellbar_form(node: dict) -> list[str]:
    """Every doi-typed ref in the node that the counter CANNOT count.

    THE DEFECT THIS BINDS, measured 2026-12-26: efc.kleiber_engine arrived with
    "doi:10.1126/science.276.5309.122". The pattern is ANCHORED, so the prefix
    made the ref invisible to the counter — and that node was the atlas's only
    one with a real external paper DOI. The floor below (then > 10) kept the
    test green, so the defect was silent: the house's worst half-coupling, a
    counter that does not count.

    It is a PURE FUNCTION rather than a loop inside the test, for the reason
    test_mutasjonsregister._sammenlign is: a gate only ever run against a
    healthy repo is green without anyone knowing whether it CAN go red.
    test_the_gate_catches_an_uncountable_doi feeds it a known-bad register.
    """
    return [f"{node['id']}: ref «{k['ref']}»"
            for k in node["ontology"]["proveniens"]["kilder"]
            if k["type"] == "doi" and not DOI.match(k["ref"])]


def test_the_gate_catches_an_uncountable_doi():
    """That the gate can go red — the binding, not a claim about it."""
    daarlig = {"id": "prove.node", "ontology": {"proveniens": {"kilder": [
        {"type": "doi", "ref": "doi:10.1126/science.276.5309.122"}]}}}
    bar = {"id": "prove.node", "ontology": {"proveniens": {"kilder": [
        {"type": "doi", "ref": "10.1126/science.276.5309.122"}]}}}
    annen = {"id": "prove.node", "ontology": {"proveniens": {"kilder": [
        {"type": "url", "ref": "doi:10.1126/science.276.5309.122"}]}}}
    assert _doi_uten_tellbar_form(daarlig) == [
        "prove.node: ref «doi:10.1126/science.276.5309.122»"]
    assert _doi_uten_tellbar_form(bar) == []
    # A url ref carrying the same text is NOT this gate's business: the counter
    # only looks at doi-typed refs, so a url that resembles a DOI is no half
    # coupling.
    #
    # THE BOUNDARY, so nobody trusts one that was never drawn: this closes
    # "right type, wrong form". It leaves open "right form, wrong type" — a DOI
    # written under type url or artikkel is still uncounted AND unflagged, and
    # with doi_noder pinned it would fail to move the count silently.
    assert _doi_uten_tellbar_form(annen) == []


def test_alle_atlasnoder_har_proveniens_og_doi_telles(capsys):
    atlas = json.loads(ATLAS.read_text(encoding="utf-8"))
    noder = atlas["nodes"]
    assert len(noder) == 128  # 2026-12-26: + efc.kleiber_engine (t_ac8a553f); 2026-12-22: efc.lag_s split into _rotation + _equilibrium (t_5e121999)
    doi_noder = 0
    feil_form: list[str] = []
    for node in noder:
        prov = node["ontology"]["proveniens"]
        assert prov["kilder"], node["id"]
        assert KLAUSUL in prov["begrensning"], node["id"]
        assert isinstance(prov["fullstendig"], bool), node["id"]
        for kilde in prov["kilder"]:
            assert kilde["type"] in {"doi", "url", "stroem", "laerebok", "artikkel", "intern"}
            assert kilde["ref"]
            assert kilde["hentet"]
        feil_form += _doi_uten_tellbar_form(node)
        if any(k["type"] == "doi" and DOI.match(k["ref"]) for k in prov["kilder"]):
            doi_noder += 1
    assert not feil_form, (
        "these refs are doi-typed but fall outside the anchored pattern, so "
        "they are not counted — write the DOI bare (10.xxxx/...); the doi: "
        "prefix belongs in prose, not in a machine field:\n  "
        + "\n  ".join(feil_form))
    print(f"Proveniens: {len(noder)} noder; DOI-koblede: {doi_noder}")
    # Pinned, not a floor (2026-12-26, t_d7154d17): the floor is what made the
    # defect above silent. The house pattern elsewhere in this test family is a
    # pinned number with a dated comment. What moves it is narrower than "a node
    # gains a DOI": only a node gaining its FIRST or losing its LAST countable
    # doi-typed ref. A sixth DOI on a node that already has one moves nothing,
    # and node add/remove is already pinned by len(noder) above.
    assert doi_noder == 25, (
        f"DOI-linked nodes: {doi_noder} — expected 25 (24 + efc.kleiber_engine, "
        f"the atlas's first with an external paper DOI, t_ac8a553f)")
