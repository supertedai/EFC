"""Regression test: the background no-go package must not conflate two evidence objects.

Measurement that motivated this test (2026-12-02, repo commit bbe78fc0a):

* DOI 10.6084/m9.figshare.31985163 is the *structural* BAO-CMB no-go:
  any observable background H(z) modification is excluded at current
  precision (DataCite title: "No-Go for Observable EFC Background
  Modifications from BAO-CMB Joint Constraints").
* DOI 10.6084/m9.figshare.31333414 is the *conditional* sign lemma:
  ΔE²(z) = A[g(z) - g(0)] ≤ 0 under E(0)=1 closure, additive monotone
  gate, A > 0 (DataCite title: "EFCgate Technical Note I: Sign structure
  of an additive gate-function modification to the Friedmann equation
  in CLASS").

The package carried the 31985163 DOI with the 31333414 title, listed
neither DOI as its own source, advertised an undocumented "three-pillar
proof", and its module cited 31985163 while implementing the sign lemma.
An agent reading the metadata would inherit the wrong premise: the sign
lemma permits A > 0 background modifications, the BAO-CMB no-go forbids
observable ones.

These assertions pin the split so it cannot silently re-merge.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PKG = REPO / "docs" / "papers" / "efc" / "EFC_Background_NoGo_Theorem"

# Authoritative titles read from DataCite on 2026-12-02.
#   https://api.datacite.org/dois/10.6084/m9.figshare.31985163
#   https://api.datacite.org/dois/10.6084/m9.figshare.31333414
AUTHORITATIVE_TITLE = (
    "No-Go for Observable EFC Background Modifications from BAO–CMB Joint Constraints"
)
SIGN_LEMMA_DOI = "10.6084/m9.figshare.31333414"
SIGN_LEMMA_TITLE = (
    "EFCgate Technical Note I: Sign structure of an additive gate-function "
    "modification to the Friedmann equation in CLASS"
)
NOGO_DOI = "10.6084/m9.figshare.31985163"


def _load(name: str) -> dict:
    return json.loads((PKG / name).read_text(encoding="utf-8"))


def test_one_authoritative_title_across_package_metadata():
    """index.json, metadata.json and CITATION.cff must agree on the title."""
    index_title = _load("index.json")["title"]
    metadata_title = _load("metadata.json")["title"]
    cff = (PKG / "CITATION.cff").read_text(encoding="utf-8")
    match = re.search(r'^title:\s*"(.*)"\s*$', cff, re.MULTILINE)
    assert match is not None, "CITATION.cff has no quoted top-level title"
    cff_title = match.group(1)

    assert index_title == AUTHORITATIVE_TITLE
    assert metadata_title == AUTHORITATIVE_TITLE
    assert cff_title == AUTHORITATIVE_TITLE


def test_package_lists_its_own_doi_as_a_source():
    """A package whose DOI is X must name X among its sources."""
    index = _load("index.json")
    assert index["doi"] == NOGO_DOI
    assert NOGO_DOI in index["source_dois"]


def test_evidence_objects_keep_separate_provenance():
    """Each evidence object names a DOI declared in source_dois, and the
    conditional lemma is not presented as structural."""
    index = _load("index.json")
    sources = set(index["source_dois"])
    objects = index["evidence_objects"]
    assert objects, "package must declare its evidence objects"

    by_doi = {obj["doi"]: obj for obj in objects}
    assert NOGO_DOI in by_doi
    assert SIGN_LEMMA_DOI in by_doi

    for obj in objects:
        assert obj["doi"] in sources, f'{obj["doi"]} not in source_dois'
        assert obj.get("scope"), f'{obj["doi"]} has no declared scope'

    assert by_doi[NOGO_DOI]["status"] == "structural"
    assert by_doi[SIGN_LEMMA_DOI]["status"] == "conditional"


def test_no_undocumented_three_pillar_composite():
    """The 'three-pillar proof' claim asserted a composite demonstration that
    no single paper performs; it must not come back."""
    index = _load("index.json")
    assert "three_pillars" not in index
    blob = json.dumps(index, ensure_ascii=False).lower()
    assert "three-pillar" not in blob
    assert "three_pillar" not in blob


def test_module_cites_the_lemma_it_implements():
    """background_nogo.py implements the sign lemma, so it cites 31333414."""
    src = (PKG / "src" / "background_nogo.py").read_text(encoding="utf-8")
    assert SIGN_LEMMA_DOI in src
    assert NOGO_DOI not in src


def test_package_name_note_survives():
    """The directory name is historical; metadata must say so and name the
    contents' own DOI separately from the structural no-go."""
    for name in ("index.json", "metadata.json"):
        note = _load(name)["package_note"]
        assert note["package_name"] == "EFC_Background_NoGo_Theorem"
        assert note["contents_doi"] == SIGN_LEMMA_DOI
        assert note["structural_no_go_doi"] == NOGO_DOI
        assert "historical" in note["package_name_status"]
    readme = (PKG / "README.md").read_text(encoding="utf-8")
    assert "Package name note" in readme


def test_reproducibility_flag_matches_disk():
    """The reproducibility flag must not claim more than the tree can show.
    Absent script -> listed as missing and status is not 'full'."""
    rep = _load("index.json")["reproducibility"]
    script_present = (PKG / "background_gate_test.py").exists()
    if script_present:
        assert "background_gate_test.py" not in rep["missing_artifacts"]
    else:
        assert "background_gate_test.py" in rep["missing_artifacts"]
        assert rep["status"] != "full"
    assert (PKG / "REPRODUCIBILITY.md").exists()


def _scholarly_articles(obj, out):
    if isinstance(obj, dict):
        if obj.get("@type") == "ScholarlyArticle":
            out.append(obj)
        for v in obj.values():
            _scholarly_articles(v, out)
    elif isinstance(obj, list):
        for v in obj:
            _scholarly_articles(v, out)


def test_repo_level_metadata_names_the_two_results_separately():
    """ecosystem.jsonld and the root CITATION.cff are metadata surfaces an
    agent reads; both carried the composite claim after the package fix."""
    eco_text = (REPO / "ecosystem.jsonld").read_text(encoding="utf-8")
    cff_text = (REPO / "CITATION.cff").read_text(encoding="utf-8")

    for blob, label in ((eco_text, "ecosystem.jsonld"), (cff_text, "CITATION.cff")):
        assert "three-pillar" not in blob.lower(), f"{label} still says three-pillar"

    articles = []
    _scholarly_articles(json.loads(eco_text), articles)
    by_id = {a.get("identifier"): a for a in articles}

    lemma = by_id.get("figshare:31333414")
    nogo = by_id.get("figshare:31985163")
    assert lemma is not None and nogo is not None
    assert lemma["name"] == SIGN_LEMMA_TITLE, lemma["name"]
    assert nogo["name"] == AUTHORITATIVE_TITLE, nogo["name"]
    assert "cannot suppress" not in lemma["description"].lower()


def test_citation_cff_descriptions_for_the_two_background_dois():
    """Scope: the two DOIs in this change. Repo-wide, 28 of 30 descriptions in
    CITATION.cff are working labels, not DataCite titles (kanban t_bb62f112);
    this test deliberately does not claim otherwise."""
    cff = (REPO / "CITATION.cff").read_text(encoding="utf-8")
    pairs = dict(
        (value, desc)
        for value, desc in re.findall(
            r'- type: doi\s*\n\s*value: "([^"]+)"\s*\n\s*description: "([^"]+)"', cff
        )
    )
    assert pairs.get(SIGN_LEMMA_DOI) == SIGN_LEMMA_TITLE, pairs.get(SIGN_LEMMA_DOI)
    assert pairs.get(NOGO_DOI) == AUTHORITATIVE_TITLE, pairs.get(NOGO_DOI)


def test_package_readme_covers_every_declared_evidence_object():
    """The README must name every DOI in source_dois - it said 'two evidence
    objects' while index.json declared three."""
    index = _load("index.json")
    readme = (PKG / "README.md").read_text(encoding="utf-8")
    for doi in index["source_dois"]:
        short = doi.rsplit(".", 1)[-1]
        assert short in readme, f"{doi} missing from package README"
    assert len(index["evidence_objects"]) == len(index["source_dois"])


def test_doi_title_status_covers_citation_cff():
    """A YAML comment is invisible to a parser, so the working-label disclosure
    must also exist as structured data covering every DOI in CITATION.cff."""
    status = json.loads((REPO / "governance" / "doi-title-status.json").read_text(encoding="utf-8"))
    cff = (REPO / "CITATION.cff").read_text(encoding="utf-8")
    cff_dois = re.findall(r'- type: doi\s*\n\s*value: "([^"]+)"', cff)

    entries = {e["doi"]: e for e in status["entries"]}
    assert set(cff_dois) == set(entries), (
        sorted(set(cff_dois) ^ set(entries))
    )
    assert len(status["entries"]) == len(cff_dois)

    # the two DOIs this change fixed must be authoritative and must match
    for doi in (NOGO_DOI, SIGN_LEMMA_DOI):
        assert entries[doi]["status"] == "authoritative", entries[doi]
    # and no entry may be flagged as a broken fix
    assert not [e for e in status["entries"] if e["status"] == "authoritative-but-mismatched"]

    # a working label must differ from the registered title, by definition
    for e in status["entries"]:
        if e["status"] == "working-label":
            assert e["datacite_title"] and e["cff_description"].lower() != e["datacite_title"].lower()


# ---------------------------------------------------------------- round 6

def _all_dois(obj, out):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k.endswith("doi") and isinstance(v, str):
                out.add(v)
            else:
                _all_dois(v, out)
    elif isinstance(obj, list):
        for v in obj:
            _all_dois(v, out)


def test_every_doi_inside_evidence_objects_is_declared_as_a_source():
    """The four-channel result carried DOI 31304980 while sitting inside an
    object whose DOI was 31368433. Every DOI named anywhere in the objects must
    be declared in source_dois."""
    index = _load("index.json")
    doi_set = set()
    _all_dois(index["evidence_objects"], doi_set)
    declared = set(index["source_dois"])
    assert doi_set <= declared, sorted(doi_set - declared)


def test_four_channel_result_has_its_own_evidence_object():
    """β=0.08 / Δχ²=−3.89 is a separate publication (31304980), not part of the
    α-collapse."""
    index = _load("index.json")
    by_id = {o["id"]: o for o in index["evidence_objects"]}
    assert "EFC-FOUR-CHANNEL" in by_id
    four = by_id["EFC-FOUR-CHANNEL"]
    assert four["doi"] == "10.6084/m9.figshare.31304980"
    assert four["observational_results"]["parameter"] == "β = 0.08"

    alpha = by_id["EFC-ALPHA-COLLAPSE"]["observational_results"]
    assert "four_channel_test" not in alpha
    assert "four_channel_reference" in alpha


def test_observational_constraints_has_no_composite_conclusion():
    """The file must not restate the lemma + α-collapse + no-go as one result."""
    data = json.loads(
        (PKG / "data" / "observational_constraints.json").read_text(encoding="utf-8")
    )
    assert "conclusion" not in data, data.get("conclusion")
    conclusions = data["conclusions"]
    for key in ("alpha_collapse", "four_channel", "scope"):
        assert key in conclusions, key
    # no single conclusion may name both the lemma and the α-collapse as one claim
    for key, text in conclusions.items():
        low = text.lower()
        if "sign lemma" in low:
            assert "α → 0" not in text and "alpha-collapse" not in low, key


def test_class_table_is_marked_as_reference_data():
    """The stored ΔH/H table comes from CLASS v3.3.4 and is NOT reproduced by
    this module at stored precision. The declaration must match the measurement."""
    import sys

    sys.path.insert(0, str(PKG))
    try:
        from src.background_nogo import BackgroundNoGo
    finally:
        sys.path.pop(0)

    index = _load("index.json")
    by_id = {o["id"]: o for o in index["evidence_objects"]}
    nv = by_id["EFC-SIGN-LEMMA"]["numerical_verification"]

    ref = nv["reference_data"]
    assert "CLASS" in ref["source"]
    assert ref["reproduced_by_this_module"] == "partly"

    runner = BackgroundNoGo()
    measured = sum(
        1
        for row in nv["results"]
        if abs(round(runner.delta_H_over_H(row["z"]), 3) - row["delta_H_over_H_pct"]) < 1e-9
    )
    assert measured == ref["matches_at_stored_precision"], (
        f"declared {ref['matches_at_stored_precision']}, measured {measured}"
    )
    assert measured < len(nv["results"]), "if all rows match, the reference-data label is obsolete"


def test_growth_values_are_declared_as_stored_reference_values():
    """fσ₈ is hardcoded; only the ratio is computed — and by full_diagnostic(),
    not by compute_growth_enhance(), which returns ΔH/H."""
    src = (PKG / "src" / "background_nogo.py").read_text(encoding="utf-8")

    def body(name: str) -> str:
        start = src.index(f"    def {name}(")
        rest = src[start:]
        nxt = rest.find("\n    def ", 1)
        return rest if nxt == -1 else rest[:nxt]

    assert "lcdm_fsigma8" in body("full_diagnostic")
    assert "lcdm_fsigma8" not in body("compute_growth_enhancement")
    assert "delta_H_over_H" in body("compute_growth_enhancement")

    index = _load("index.json")
    by_id = {o["id"]: o for o in index["evidence_objects"]}
    note = by_id["EFC-SIGN-LEMMA"]["numerical_verification"]["growth_enhancement_note"].lower()
    assert "hardcoded" in note
    assert "full_diagnostic()" in note
    assert "does not compute this ratio" in note or "does not compute" in note
    assert "solves the growth equation" in note
    assert "never solves" in note or "does not solve" in note

    reproduced = " ".join(index["reproducibility"]["reproduced"]).lower()
    assert "full_diagnostic()" in reproduced
    assert "not compute_growth_enhancement()" in reproduced


def test_package_prose_does_not_claim_a_growth_computation():
    """Round 8: the module and class docstrings still said they computed growth,
    and the example printed an unqualified 'Growth is ENHANCED'."""
    src = (PKG / "src" / "background_nogo.py").read_text(encoding="utf-8")
    ex = (PKG / "examples" / "verify_nogo.py").read_text(encoding="utf-8")

    assert "growth enhancement computation" not in src.lower()
    assert "the resulting growth enhancement numerically" not in src.lower()

    assert "Growth is ENHANCED" not in ex
    assert "Stored reference fσ₈" in ex
    assert "no growth equation is solved" in ex
    assert "All growth enhanced" not in ex
    assert "All stored Δfσ₈ > 0" in ex
    assert "not computed by this script" in ex

    # the stored conclusions must not restate a computed growth history
    index_blob = (PKG / "index.json").read_text(encoding="utf-8")
    assert "Growth is enhanced at all redshifts" not in index_blob
    data = json.loads((PKG / "data" / "sign_lemma_verification.json").read_text(encoding="utf-8"))
    assert "not a growth calculation" in data["conclusion"]
    init = (PKG / "src" / "__init__.py").read_text(encoding="utf-8")
    assert "growth enhancement computation" not in init.lower()


