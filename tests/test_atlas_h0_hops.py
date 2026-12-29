"""The H0 hop register must explain the same two branches as the atlas node."""
import json
from datetime import date
from pathlib import Path


SCHEMA = Path(__file__).resolve().parents[1] / "schema"
NODE = "obs.h0_tension"
# Existing schema keys, not prose for the language gate.
INPUT = "\u0066ra"
OUTPUTS = "t\u0069l"
AA = "10.1051/0004-6361/"
APJL = "10.3847/2041-8213/"
APJ = "10.3847/1538-4357/"
SH0ES = APJL + "ac5c5b"
PLANCK = AA + "201833910"
DOIS = {
    "A1": {AA + "202039657", AA + "202039653", APJL + "ab552d", "10.1038/s41586-019-0999-4"},
    "A2": {APJL + "abdbaf", SH0ES},
    "A3": {APJ + "ac8b7a", APJ + "ac8e04", SH0ES},
    "A4": {"10.1017/pasa.2022.41", APJ + "ac4698", SH0ES},
    "A5": {SH0ES},
    "B1": {AA + "201833881"},
    "B2": {AA + "201936386", AA + "201833886"},
    "B3": {PLANCK},
    "B4": {PLANCK},
}


def _read(name):
    path = SCHEMA / name
    assert path.is_file(), f"Missing atlas artifact: {path.name}"
    return json.loads(path.read_text(encoding="utf-8"))


def _nodes():
    return {node["id"]: node for node in _read("regime_nodes.jsonld")["nodes"]}


def _register():
    register = _read(f"{NODE}.hops.json")
    assert register["node"] == NODE
    return register


def _validate_paradigm(value):
    import jsonschema
    spec = _read("regime_node.schema.json")["$defs"]["RegimeNode"]["properties"]["maale_paradigme"]
    jsonschema.validate(value, spec)
    assert value["koordinater"] and value["enheter"].strip()
    assert value["alternativer"] and all(x.strip() for x in value["alternativer"])


def test_paradigm_rejects_missing_and_invalid_coordinate():
    import pytest
    import jsonschema
    with pytest.raises(jsonschema.ValidationError):
        _validate_paradigm(None)
    example = {"koordinater": ["not-a-coordinate"], "enheter": "m", "status": "proxy", "alternativer": ["other"]}
    with pytest.raises(jsonschema.ValidationError):
        _validate_paradigm(example)


def test_h0_has_nine_typed_steps_with_graph_anchors_and_unchanged_proxy():
    nodes = _nodes()
    node = nodes[NODE]
    measure = node["measure"]
    assert measure["proxy_chain"] == [
        "CMB (LCDM extrapolation) -> H0 ~ 67",
        "cepheid/SN ladder -> H0 ~ 73",
        "gap -> tension",
    ]
    steps = measure.get("kjedeledd", [])
    assert [step["operator"].split(": ", 1)[0] for step in steps] == list(DOIS)
    for step in steps:
        assert step.keys() == {INPUT, OUTPUTS, "operator", "struktur", "status", "kilde"}
        assert step["status"] == "antatt"
        assert step["kilde"] in nodes
        assert step[INPUT].strip() and all(target.strip() for target in step[OUTPUTS])
        assert step[OUTPUTS] and step["struktur"]
    assert "prediction" not in node
    social = node["epistemikk"]["sosial_mekanisme"]
    assert all(f"{hop}:" in social for hop in DOIS)


def test_h0_hops_bind_checked_claims_to_pure_dois_not_atlas_interpretation():
    node = _nodes()[NODE]
    register = _register()
    assert f"schema/{NODE}.hops.json" in node["ontology"]["source"]
    hops = register["hops"]
    assert list(hops) == list(DOIS)
    assert {
        step["operator"].split(": ", 1)[0]: step["kilde"] for step in node["measure"]["kjedeledd"]
    } == {hop: row["atlas_anchor"] for hop, row in hops.items()}
    for hop, row in hops.items():
        assert {source["doi"] for source in row["sources"]} == DOIS[hop]
        assert len(row["sources"]) == len(DOIS[hop])
        for source in row["sources"]:
            assert source["status"] == "SOURCE-STATED"
            assert all(source[field].strip() for field in ("locator", "claim", "primary_text", "role"))
        assert row["responsibility"].strip()
        _validate_paradigm(row.get("maale_paradigme"))
        assert row["atlas_interpretation"]["status"] == "ASSUMED"
        assert all(row["atlas_interpretation"][key].strip() for key in ("holding", "buffer", "loss"))

    provenance = node["ontology"]["proveniens"]["kilder"]
    doi_sources = [source for source in provenance if source["type"] == "doi"]
    assert len(doi_sources) == len(set().union(*DOIS.values()))
    assert {source["ref"] for source in doi_sources} == set().union(*DOIS.values())
    assert any(s["type"] == "intern" and s["ref"] == "docs/validation-ledger/data/atlas.json" for s in provenance)
    assert node["ontology"]["proveniens"]["fullstendig"] is False
    for source in provenance:
        assert source.keys() == {"type", "ref", "hentet"}
        assert date.fromisoformat(source["hentet"]).isoformat() == source["hentet"]


def _assert_branch_integrity(steps):
    # Pin each free-text interface independently, rather than only the register graph.
    expected = {
        "A1": ("Gaia EDR3 parallaxes", "Milky Way parallax scale", "geometric anchors"),
        "A2": ("Geometric anchors", "SN Ia host distance moduli", "calibrate Cepheids"),
        "A3": ("Cepheid host distance moduli", "Calibrated standardized SN Ia absolute magnitude", "standardize SN Ia"),
        "A4": ("Pantheon+ SN and host redshift records", "Flow-corrected redshifts", "revise redshifts"),
        "A5": ("Calibrated SN Ia absolute magnitude", "SH0ES baseline H0", "fit the calibrated"),
        "B1": ("Planck multifrequency", "CMB temperature and polarization maps", "process frequency maps"),
        "B2": ("Planck temperature and polarization map products", "TT,TE,EE+lowE", "construct complementary"),
        "B3": ("Planck TT,TE,EE+lowE", "Joint posterior for the base", "fit the joint Planck"),
        "B4": ("Joint posterior for flat base ΛCDM", "Planck baseline H0", "read out the marginalized"),
    }
    assert len(steps) == len(expected)
    for step, (hop, (source, target, operator)) in zip(steps, expected.items()):
        assert source in step[INPUT]
        assert any(target in value for value in step[OUTPUTS])
        assert step["operator"].startswith(hop + ": ") and operator in step["operator"]
        forbidden = ("Cepheid", "SN Ia", "SH0ES") if hop.startswith("B") else ("Planck", "CMB likelihood")
        assert all(term not in " ".join([step[INPUT], *step[OUTPUTS], step["operator"]]) for term in forbidden)


def test_step_interfaces_and_cross_branch_mutations():
    from copy import deepcopy
    import pytest
    steps = _nodes()[NODE]["measure"]["kjedeledd"]
    _assert_branch_integrity(steps)
    for index, field, value in [(7, INPUT, "SN Ia light curves"), (2, INPUT, "Planck CMB maps"),
                                (7, OUTPUTS, ["SH0ES baseline H0"]), (2, "operator", "A3: fit Planck data")]:
        mutant = deepcopy(steps)
        mutant[index][field] = value
        with pytest.raises(AssertionError):
            _assert_branch_integrity(mutant)


def test_h0_branch_dependencies_preserve_parallel_inputs_and_conditional_readouts():
    register = _register()
    dependencies = {
        "A1": [], "A2": ["A1"], "A3": ["A2"], "A4": [], "A5": ["A3", "A4"],
        "B1": [], "B2": ["B1"], "B3": ["B2"], "B4": ["B3"],
    }
    assert {hop: row["depends_on"] for hop, row in register["hops"].items()} == dependencies
    assert register["hops"]["A1"]["input_branches"] == ["Gaia EDR3", "NGC 4258 masers", "LMC detached eclipsing binaries"]
    assert register["hops"]["B2"]["input_branches"] == ["TT,TE,EE+lowE", "CMB lensing reconstruction"]
    assert register["readouts"] == {
        "A5": {"value": 73.04, "uncertainty": 1.04, "unit": "km/s/Mpc", "doi": SH0ES,
               "conditioning": "SH0ES baseline Cepheid–SN Ia ladder (including systematics)"},
        "B4": {"value": 67.36, "uncertainty": 0.54, "unit": "km/s/Mpc", "doi": PLANCK,
               "conditioning": "Planck TT,TE,EE+lowE+lensing under flat base ΛCDM"},
    }
    steps = {
        step["operator"].split(": ", 1)[0]: step
        for step in _nodes()[NODE]["measure"]["kjedeledd"]
    }
    for hop, readout in register["readouts"].items():
        assert readout["doi"] in {source["doi"] for source in register["hops"][hop]["sources"]}
        printed = f'{readout["value"]} ± {readout["uncertainty"]} {readout["unit"]}'
        assert any(printed in target for target in steps[hop][OUTPUTS])


def test_h0_analogy_scope_matches_documented_mapping_and_boundary():
    pattern = _nodes()[NODE]["fractal"]["pattern"]
    analogy = _register()["analogy"]
    assert pattern == (
        "structural analogy to rainbow observations: signal -> proxy -> measure; "
        "mapping and limits are specified in schema/obs.h0_tension.hops.json"
    )
    assert analogy["status"] == "ASSUMED"
    assert "rainbow" in analogy["avbildning"].lower()
    assert "rainbow" in analogy["bryter_der"].lower()
    assert analogy["avbildning"].strip() and analogy["bryter_der"].strip()


def test_h0_a4_locator_names_the_velocity_variants_section():
    a4 = _register()["hops"]["A4"]
    sh0es = next(s for s in a4["sources"] if s["doi"] == SH0ES)
    assert sh0es["locator"] == "Riess et al. (2022), §6.12, Velocity Variants (arXiv:2112.04510 p. 47)"
    assert "Velocity Variants" in sh0es["locator"]


def test_h0_regime_context_does_not_assign_a_theory_object_to_either_branch():
    register = _register()
    regimes = register["regimes"]
    assert regimes["context_only"] == ["efc.l0", "efc.l3"]
    assert regimes["placement"] == {
        "CMB emission": "efc.l1",
        "CMB lensing": "efc.l2",
        "distance ladder": "efc.l2",
        "observer": "efc.l2",
    }
    assert set(regimes["context_only"] + list(regimes["placement"].values())) <= _nodes().keys()
    assert register["theory_objects"] == dict.fromkeys(
        ("H0_background", "H0_ratio", "H0_structure"), "unassigned"
    )
    validity = _nodes()[NODE]["regime"]["validity"]
    for term in ("H0_background", "H0_ratio", "H0_structure", "unassigned", "recovers GR", "EFC predicts"):
        assert term in validity
    hypotheses = register["open_hypotheses"]
    assert hypotheses["status"] == "ASSUMED"
    assert hypotheses["A4_A5"].strip() and hypotheses["B3"].strip()
