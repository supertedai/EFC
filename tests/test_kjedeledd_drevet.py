"""The gate behind `status: "drevet"` in `measure.kjedeledd`.

The schema used to reject `drevet` outright, in its own words: "a hand-written
`drevet` would claim an engine binding nothing checks". Morten decided on
2026-12-27 to open it under a gate: the atlas keeps ownership of the step and
the gate carries the binding. This is that gate.

WHAT IT CHECKS, exactly:

  1. the step's `motor` parses as `<module>.py:<ClassName>`,
  2. the module imports and the class exists and instantiates,
  3. `metode` names an attribute on it that is callable,
  4. and when the node is registered in `efc_bro_synk.BROER`, the step's
     module and class are the SAME ones the bridge registered.

WHAT IT DOES NOT CHECK, and must not be read as checking: that the method
computes what the step says it computes. A green gate says the address
resolves and the atlas agrees with itself about which engine sits there. The
physics is Morten's claim, and the schema says so.

WHY THERE IS A SELF-TEST BELOW. Today no node carries a `drevet` step, so the
node sweep has nothing to iterate and would pass vacuously -- and would keep
passing if the resolver itself were broken, right up until the first real step
was written. A check that cannot fail is not a check. So the resolver is also
run against synthetic steps with known answers: one that must resolve, and one
per way of being wrong, each of which must be caught. Those do not touch the
atlas file.
"""

from __future__ import annotations

import json
import pathlib
import sys
import warnings

import pytest

ROT = pathlib.Path(__file__).resolve().parents[1]
ATLAS = ROT / "schema" / "regime_nodes.jsonld"
SKJEMA = ROT / "schema" / "regime_node.schema.json"

# The step fields and the fourth status carry the schema's own (Norwegian)
# names. Read from the schema and escaped rather than written out, so the
# language gate does not count a field name as prose -- the same convention
# tests/test_regime_node_schema.py already follows for the same reason.
_LEDD = (json.loads(SKJEMA.read_text(encoding="utf-8"))
         ["$defs"]["RegimeNode"]["properties"]["measure"]["properties"]
         ["kjedeledd"]["items"])
_FELT = list(_LEDD["properties"])
_PAAKREVD = list(_LEDD["required"])
# Looked up by position in the schema's own list, then checked by name: the
# first version took _FELT[0]/[1] on trust, and reordering the schema's
# `properties` would have silently changed which keys the synthetic step
# carries, with nothing going red -- the synthetic nodes are never
# schema-validated and the sweep reads only status/motor/metode.
_FRA, _TIL = _FELT[0], _FELT[1]
# Pinned against the schema's own `required` list rather than against written-out
# names: the field names are Norwegian and the language gate counts them as
# prose, which is why they are read from the schema in the first place. A guard
# that reintroduced them as literals turned that gate red (measured), so the
# order is checked schema-against-schema. Reordering `properties` alone now
# aborts collection instead of silently changing which keys the synthetic step
# carries -- the synthetic nodes are never schema-validated, and the sweep reads
# only status/motor/metode, so nothing else would have gone red.
assert _FELT[:2] == _PAAKREVD[:2], (
    f"the step's first two fields moved: properties {_FELT[:2]}, "
    f"required {_PAAKREVD[:2]}")
_MAALT = "m\u00e5lt"

if str(ROT / "scripts" / "maintenance") not in sys.path:
    sys.path.insert(0, str(ROT / "scripts" / "maintenance"))


class Ubundet(Exception):
    """The step names an engine address that does not resolve."""


def _broer() -> dict:
    import efc_bro_synk

    return dict(efc_bro_synk.BROER)


def bind(motor: str, metode: str, *, node: str | None = None):
    """Resolve a `drevet` step's binding, or raise `Ubundet` saying why.

    Returns the callable. Every failure is a raise, never a falsy return: a
    caller that forgot to check a return value would otherwise read "could not
    resolve" as "fine", which is the failure mode this whole gate exists for.
    """
    import efc_bro_synk

    if ".." in motor.split(":", 1)[0].split("/"):
        raise Ubundet(f"{motor!r} leaves the repo -- the pattern admits '..' "
                      "and `(ROT / modul).is_file()` would follow it")
    if motor.count(":") != 1:
        raise Ubundet(f"motor {motor!r} is not '<module>.py:<ClassName>'")
    modul, klasse = motor.split(":", 1)
    if not modul.endswith(".py") or not klasse:
        raise Ubundet(f"motor {motor!r} is not '<module>.py:<ClassName>'")
    if not (ROT / modul).is_file():
        raise Ubundet(f"{modul} does not exist in the repo")

    if node is not None:
        bro = _broer().get(node)
        if bro is not None and (bro[0], bro[1]) != (modul, klasse):
            raise Ubundet(
                f"node {node} is registered in BROER as {bro[0]}:{bro[1]}, but the "
                f"step names {modul}:{klasse} -- the atlas disagrees with itself"
            )

    try:
        instans = efc_bro_synk.motoren(modul, klasse)
    except AttributeError as e:
        raise Ubundet(f"{modul} has no class {klasse}: {e}") from e
    except Exception as e:  # import error, constructor error, anything
        raise Ubundet(f"{modul}:{klasse} could not be instantiated: {e!r}") from e

    kall = getattr(instans, metode, None)
    if kall is None:
        raise Ubundet(f"{klasse} has no attribute {metode!r}")
    if not callable(kall):
        raise Ubundet(f"{klasse}.{metode} is {type(kall).__name__}, not callable")
    return kall


# ---------------------------------------------------------------------------
# The self-test: the resolver must be able to fail, and must fail for the
# right reason. A known-positive first, so a resolver that rejects everything
# cannot look thorough.
# ---------------------------------------------------------------------------

GYLDIG_MOTOR = "efc_inference/engine/rotation.py:EFCRotation"
GYLDIG_METODE = "efc_r_velocity"


def test_resolver_binds_a_known_good_address():
    assert callable(bind(GYLDIG_MOTOR, GYLDIG_METODE))


def test_resolver_accepts_the_bridge_it_registered():
    node, (modul, klasse, _) = next(iter(sorted(_broer().items())))
    assert callable(bind(f"{modul}:{klasse}", "regime_node", node=node))


@pytest.mark.parametrize(
    "motor, metode, biten",
    [
        (GYLDIG_MOTOR, "ingen_slik_metode", "no attribute"),
        ("efc_inference/engine/rotation.py:IngenSlikKlasse", GYLDIG_METODE, "no class"),
        ("efc_inference/engine/finnes_ikke.py:X", GYLDIG_METODE, "does not exist"),
        ("efc_inference/engine/rotation.py", GYLDIG_METODE, "is not"),
        ("rotation:EFCRotation", GYLDIG_METODE, "is not"),
        (GYLDIG_MOTOR, "__doc__", "not callable"),
    ],
)
def test_resolver_refuses_a_broken_address(motor, metode, biten):
    with pytest.raises(Ubundet) as e:
        bind(motor, metode)
    assert biten in str(e.value)


@pytest.mark.parametrize("adresse", [
    "../../etc/passwd.py:X",
    "efc_inference/../engine/rotation.py:EFCRotation",
    "../EFC/efc_inference/engine/rotation.py:EFCRotation",
])
def test_resolver_refuses_an_address_that_leaves_the_repo(adresse: str):
    """The pattern admits '..', and `(ROT / modul).is_file()` would follow it.

    A review raised this as an unrun hypothesis; it was then guarded, and the
    guard was measured BY HAND and survived its own mutation -- a hand-run
    probe is not a test, and the declaration said so by going green. This is
    the test.
    """
    with pytest.raises(Ubundet) as e:
        bind(adresse, "efc_r_velocity")
    assert "leaves the repo" in str(e.value)


def test_resolver_refuses_a_class_that_cannot_be_constructed():
    """The module imports and the class exists, and it still is not an engine.

    EFCEngine is abstract, so `motoren` raises TypeError rather than returning
    an instance. A mutation run showed this path uncovered: swallowing the
    constructor failure and returning a stand-in callable SURVIVED the suite.
    """
    with pytest.raises(Ubundet) as e:
        bind("efc_inference/engine/base_engine.py:EFCEngine", "compute")
    assert "could not be instantiated" in str(e.value)


def test_resolver_refuses_an_engine_the_bridge_did_not_register():
    node, (modul, klasse, _) = next(iter(sorted(_broer().items())))
    annen = "efc_inference/engine/rotation.py:EFCRotation"
    if f"{modul}:{klasse}" == annen:  # pick a different one than the bridge's own
        node, (modul, klasse, _) = sorted(_broer().items())[1]
    with pytest.raises(Ubundet) as e:
        bind(annen, GYLDIG_METODE, node=node)
    assert "disagrees with itself" in str(e.value)


# ---------------------------------------------------------------------------
# The atlas sweep.
# ---------------------------------------------------------------------------


class Umaalt(Exception):
    """The sweep could not read what it is supposed to sweep."""


def _vist(sti: pathlib.Path) -> str:
    """Repo-relative where possible. A path outside the repo must not make the
    message builder itself raise -- a check that falls over while saying why it
    could not run reports the wrong failure."""
    try:
        return str(sti.relative_to(ROT))
    except ValueError:
        return str(sti)


def _noder(kilde=None):
    """The atlas node list, or an injected one.

    Injectable because of a measurement on this very file: with no `drevet`
    step in the atlas -- today's state, and the state until Morten writes the
    first one -- the sweep below has nothing to iterate, and a mutation run
    showed seven of twelve deliberate breakages SURVIVING for exactly that
    reason. A gate whose own logic only runs once someone writes the data it
    guards is vacuously green until then. The synthetic nodes under
    `test_sweep_*` are what makes it fail.
    """
    if kilde is not None:
        return kilde
    if not ATLAS.is_file():
        raise Umaalt(f"{_vist(ATLAS)} is missing -- the sweep cannot run")
    noder = json.loads(ATLAS.read_text(encoding="utf-8")).get("nodes")
    if not noder:
        raise Umaalt(f"{_vist(ATLAS)} has no nodes -- the sweep cannot run")
    return noder


def _steg(kilde=None):
    """Every (node id, step) whose status is 'drevet'."""
    ut = []
    for n in _noder(kilde):
        m = n.get("measure")
        if not isinstance(m, dict):
            continue
        for s in m.get("kjedeledd") or []:
            if isinstance(s, dict) and s.get("status") == "drevet":
                ut.append((n.get("id"), s))
    return ut


def _ider(noder) -> frozenset:
    """Which nodes a sweep actually saw, by id.

    Identity, not cardinality, and the difference was measured. The first
    version returned a COUNT, which killed the realistic way of making this
    gate vacuous (`bindingsfeil([])`) and not the next one: a review handed it
    `[{"id": "x"}] * 128` and the count matched, so 128 fabricated nodes read
    as the atlas and the mutation survived. A set of ids cannot be forged by
    padding.
    """
    return frozenset(n.get("id") for n in noder)


def atlas_ider() -> frozenset:
    """The ids in the atlas on disk, for the real-file tests to compare against."""
    return _ider(_noder())


def bindingsfeil(kilde=None) -> tuple[list[str], frozenset]:
    """The findings, AND which nodes were swept to get them.

    The second value is not decoration. A mutation run showed the quietest way
    to make this gate vacuous again: change `bindingsfeil()` to
    `bindingsfeil([])` in the real-file test below. Nothing failed -- the sweep
    reported no findings because it had been handed nothing to sweep, which
    reads exactly like a clean atlas. Returning what it swept lets the
    real-file test assert it swept the atlas, so any substitution goes red.
    """
    noder = _noder(kilde)
    feil = []
    for nid, s in _steg(noder):
        motor, metode = s.get("motor"), s.get("metode")
        if not motor or not metode:
            # The schema requires both; if this fires, the schema check ran on
            # a different file than this sweep did.
            feil.append(f"{nid}: status 'drevet' without motor/metode")
            continue
        try:
            bind(motor, metode, node=nid)
        except Ubundet as e:
            feil.append(f"{nid}: {e}")
    return feil, _ider(noder)


def test_every_drevet_step_binds():
    feil, sveipet = bindingsfeil()
    assert sveipet == atlas_ider(), (
        "the sweep did not sweep the atlas -- it was handed something else")
    assert not feil, "drevet steps that do not bind:\n  " + "\n  ".join(feil)


def udeklarerte_bindinger(kilde=None) -> tuple[list[str], frozenset]:
    noder = _noder(kilde)
    return ([
        f"{n.get('id')}: status {s.get('status')!r} carries "
        f"{sorted(k for k in ('motor', 'metode') if k in s)}"
        for n in noder
        if isinstance(n.get("measure"), dict)
        for s in (n["measure"].get("kjedeledd") or [])
        if isinstance(s, dict)
        and s.get("status") != "drevet"
        and ("motor" in s or "metode" in s)
    ], _ider(noder))


def utenfor_broer(kilde=None) -> tuple[list[str], frozenset]:
    """`drevet` steps on nodes the bridge register does not know.

    For these the gate can check that the address resolves and the method is
    callable, but NOT that the engine is the one the atlas registered -- there
    is nothing to agree with. Measured on the atlas as it stands: 42 nodes name
    an engine (43 carry `stipulasjoner.motor`, but `opus.dommekraft` uses that
    field to say "no engine of its own"), BROER has 21 rows, and all 21 are
    engine-naming nodes -- so the split is 21 covered and 21 not, exactly half.
    An earlier draft said "most of the 42", which a review measured false. Reported rather than skipped
    in silence: an unchecked half that has to be inferred from a sentence in a
    docstring is the kind this house keeps paying for.
    """
    noder = _noder(kilde)
    return ([f"{nid} (names {s['motor']})" for nid, s in _steg(noder)
             if "motor" in s and nid not in _broer()], _ider(noder))


def meld_utenfor(funn: list[str]) -> None:
    """Surface the uncovered set. A separate function so the surfacing itself
    can be measured: a mutation that swaps the warning for a print survived
    while this lived inside the test, because the real atlas has no uncovered
    step yet and the branch never ran."""
    if funn:
        warnings.warn(
            "drevet steps with no BROER row to agree with (the engine resolves "
            "and the method is callable, but nothing confirms it is the engine "
            "the atlas registered):\n  " + "\n  ".join(funn),
            stacklevel=2)


def test_the_uncovered_set_is_warned_not_printed():
    """`pytest -q` swallows a passing test's stdout; it shows warnings. This
    asserts the mechanism, not the content -- measured, a print here leaves no
    trace in the run the workflow performs."""
    with pytest.warns(UserWarning, match="no BROER row"):
        meld_utenfor(["h2o.solid (names x.py:Y)"])


def test_nothing_is_warned_when_every_step_is_covered():
    """The other direction: a clean sweep must not emit a warning, or the
    signal means nothing."""
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        meld_utenfor([])


def test_steps_outside_the_bridge_register_are_reported_not_hidden():
    """Not an assertion that the set is empty -- it will not be, and claiming so
    would be false. The bound is declared by being surfaced instead.

    `warnings.warn`, not `print`, and that is the whole point of this docstring.
    A review measured the first version: `pytest -q` captures the stdout of a
    test that PASSES, and the workflow step is `-q` with no `-s` or `-rA`, so
    the report existed in no run that actually happens. Green test, empty log,
    and a commit message saying the set was reported -- this house's own defect
    class, one layer out from the one the change exists to close. A warning
    appears in pytest's warnings summary under plain `-q` (measured).
    """
    funn, sveipet = utenfor_broer()
    assert sveipet == atlas_ider(), (
        "the sweep did not sweep the atlas -- it was handed something else")
    meld_utenfor(funn)


def test_no_step_carries_a_binding_it_does_not_declare():
    """A leftover binding under another status is a claim nothing reads."""
    funn, sveipet = udeklarerte_bindinger()
    assert sveipet == atlas_ider(), (
        "the sweep did not sweep the atlas -- it was handed something else")
    assert not funn, "bindings under a non-drevet status:\n  " + "\n  ".join(funn)


def test_the_schema_actually_allows_drevet():
    """Guards the other half: the sweep above is silent if nothing may be drevet.

    Were `drevet` dropped from the enum again, every test here would still pass
    -- the sweep would find nothing and the self-test does not read the schema.
    """
    s = json.loads(SKJEMA.read_text(encoding="utf-8"))
    felt = (s["$defs"]["RegimeNode"]["properties"]["measure"]["properties"]
            ["kjedeledd"]["items"]["properties"])
    assert "drevet" in felt["status"]["enum"]
    assert "motor" in felt and "metode" in felt
    assert _MAALT not in felt["status"]["enum"], (
        "the measured status means compared against data; nothing here reads data"
    )


# ---------------------------------------------------------------------------
# The sweep, against synthetic nodes. Without these the sweep's own logic is
# only exercised once the atlas carries a `drevet` step -- which it does not
# today, and a mutation run proved the consequence: seven of twelve deliberate
# breakages survived, every one of them in code the real-file sweep never
# reached. These nodes are not written to the atlas; `_noder` takes them as an
# argument.
# ---------------------------------------------------------------------------

def _node(steg: dict, nid: str = "efc.rotation_engine") -> list:
    return [{"id": nid, "measure": {"kjedeledd": [steg]}}]


BUNDET = {
    _FRA: "r, phi_N, dphi_N/dr", _TIL: ["v(r)"], "operator": "EFC-R closure",
    "struktur": ["exponential entropy closure"], "status": "drevet",
    "kilde": "efc.rotation_engine", "motor": GYLDIG_MOTOR, "metode": GYLDIG_METODE,
}


def test_sweep_sees_a_drevet_step_and_binds_it():
    assert [nid for nid, _ in _steg(_node(BUNDET))] == ["efc.rotation_engine"]
    assert bindingsfeil(_node(BUNDET)) == ([], frozenset({"efc.rotation_engine"}))


def test_sweep_reports_a_step_whose_method_is_gone():
    feil, _ = bindingsfeil(_node({**BUNDET, "metode": "ingen_slik_metode"}))
    assert len(feil) == 1 and "no attribute" in feil[0]


def test_sweep_reports_a_step_with_no_binding_at_all():
    uten = {k: v for k, v in BUNDET.items() if k not in ("motor", "metode")}
    feil, _ = bindingsfeil(_node(uten))
    assert len(feil) == 1 and "without motor/metode" in feil[0]


def test_sweep_reports_a_step_naming_an_engine_the_bridge_did_not_register():
    feil, _ = bindingsfeil(_node({**BUNDET,
                               "motor": "efc_inference/engine/hubble.py:EFCHubble",
                               "metode": "regime_node"}))
    assert len(feil) == 1 and "disagrees with itself" in feil[0]


def test_sweep_ignores_a_step_that_is_not_drevet():
    assert _steg(_node({**{k: v for k, v in BUNDET.items()
                           if k not in ("motor", "metode")}, "status": "antatt"})) == []


def test_a_node_with_no_bridge_row_is_named_as_uncovered():
    """Kills the quietest way to empty this report: a review mutated the BROER
    membership test to a constant and the sweep's node list to `[]`, and both
    SURVIVED -- the function returned nothing, the test passed, and the bound
    went unreported. `h2o.solid` is in the atlas and not in BROER."""
    funn, sveipet = utenfor_broer(_node(BUNDET, nid="h2o.solid"))
    assert funn == ["h2o.solid (names %s)" % GYLDIG_MOTOR]
    assert sveipet == frozenset({"h2o.solid"}), (
        "the report must say what it swept, not what the atlas holds -- a "
        "review measured this guard unpinned: returning atlas_ider() here "
        "regardless of the sweep survived, because both synthetic tests "
        "discarded the second value")


def test_a_node_with_a_bridge_row_is_not_named_as_uncovered():
    """The other direction, so the report cannot simply name everything."""
    assert utenfor_broer(_node(BUNDET)) == ([], frozenset({"efc.rotation_engine"}))


def test_leftover_binding_under_another_status_is_reported():
    funn, _ = udeklarerte_bindinger(_node({**BUNDET, "status": "antatt"}))
    assert len(funn) == 1 and "'antatt' carries" in funn[0]


def test_a_clean_antatt_step_is_not_reported():
    uten = {k: v for k, v in BUNDET.items() if k not in ("motor", "metode")}
    assert udeklarerte_bindinger(_node({**uten, "status": "antatt"})) == (
        [], frozenset({"efc.rotation_engine"}))


@pytest.mark.parametrize("kilde", [[], [{"id": "x"}], [{"id": "x", "measure": None}]])
def test_sweep_survives_a_node_list_with_nothing_to_sweep(kilde):
    """An empty or measure-less node list is a true zero, not a refusal.

    The counts are asserted, not just the findings: `_noder` must return the
    injected list even when it is empty. Testing truthiness instead of
    `is not None` there would fall through to the real atlas for `[]`, and the
    findings would still be empty -- green over the wrong file. A mutation run
    showed exactly that survive.
    """
    assert _steg(kilde) == []
    assert bindingsfeil(kilde) == ([], _ider(kilde))
    assert udeklarerte_bindinger(kilde) == ([], _ider(kilde))


def test_missing_atlas_is_refused_not_read_as_empty(monkeypatch, tmp_path):
    monkeypatch.setattr(sys.modules[__name__], "ATLAS", tmp_path / "borte.jsonld")
    with pytest.raises(Umaalt) as e:
        _steg()
    assert "is missing" in str(e.value)


def test_atlas_without_nodes_is_refused(monkeypatch, tmp_path):
    tom = tmp_path / "tom.jsonld"
    tom.write_text(json.dumps({"nodes": []}), encoding="utf-8")
    monkeypatch.setattr(sys.modules[__name__], "ATLAS", tom)
    with pytest.raises(Umaalt) as e:
        _steg()
    assert "has no nodes" in str(e.value)
