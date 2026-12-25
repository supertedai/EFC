"""Exercise the generated public atlas offline with real browser events.

Set ATLAS_BROWSER_REQUIRED=1 to fail rather than skip without Playwright.
CHROMIUM_PATH optionally points to a local Chromium executable.
"""
import json
import os
from pathlib import Path
import shutil

import pytest


ROOT = Path(__file__).resolve().parents[1]
ATLAS = ROOT / "docs/efc-atlas"
BANK = json.loads((ROOT / "schema/regime_nodes.jsonld").read_text(encoding="utf-8"))
PUBLIC = {n["id"]: n for n in BANK["nodes"] if n["synlighet"] == "offentlig"}
EDGES = [r for r in BANK["relations"] if {r["subject"], r["object"]} <= PUBLIC.keys()]
BLOCKED = {"efc.mu_kz_engine"}
NOTICE = "Checks run separately. This description reports no result and adds no evidence."


def public_scopes():
    specs = json.loads((ROOT / "scripts/atlas_engine_scopes.json").read_text(encoding="utf-8"))
    fields = ("observable", "unit", "regime", "check", "limits", "source")
    return {name: {key: spec[key] for key in fields}
            for name, spec in specs.items() if name in PUBLIC}


def test_software_scopes_and_visibility_in_public_files():
    scopes = public_scopes()
    assert len(scopes) == 18
    private = {n["id"] for n in BANK["nodes"]} - PUBLIC.keys()
    assert "efc.victron_cccv_engine" in private
    for filename in ("atlas.html", "atlas/data.mjs", "SYSTEM.md"):
        text = (ATLAS / filename).read_text(encoding="utf-8")
        assert all(name not in text for name in private)
        assert "victron" not in text.lower()
    md = (ATLAS / "SYSTEM.md").read_text(encoding="utf-8")
    sections = {section.splitlines()[0].split(" · ")[1].split()[0]: section
                for section in md.split("\n#### ")[1:]}
    assert {name for name, s in sections.items() if "**Software check scope**" in s} == scopes.keys()
    for name, spec in scopes.items():
        section = sections[name]
        assert NOTICE in section
        assert f"**Software check scope** · {spec['observable']} ({spec['unit']})" in section
        assert all(value in section for value in spec.values())
        assert ("> **Unit restriction**" in section) == (name in BLOCKED)


def test_published_contract_in_text():
    md = (ATLAS / "SYSTEM.md").read_text(encoding="utf-8")
    for edge in EDGES:
        if edge["predicate"] == "COMPUTED_BY":
            c = edge["calculation"]
            for key in ("observable", "unit", "limits", "check", "source", "regime"):
                assert c[key] in md
    assert "not switched on" not in md.lower()


@pytest.fixture(scope="module")
def browser():
    if os.getenv("ATLAS_BROWSER_REQUIRED") == "1":
        from playwright.sync_api import sync_playwright
    else:
        sync_playwright = pytest.importorskip("playwright.sync_api").sync_playwright
    with sync_playwright() as api:
        executable = os.getenv("CHROMIUM_PATH") or shutil.which("chromium")
        if (not executable and not Path(api.chromium.executable_path).exists()
                and os.getenv("ATLAS_BROWSER_REQUIRED") != "1"):
            pytest.skip("Install Chromium or set CHROMIUM_PATH")
        instance = api.chromium.launch(executable_path=executable)
        yield instance
        instance.close()


def page_for(browser, mobile=False):
    page = browser.new_page(viewport={"width": 390 if mobile else 1480, "height": 844},
                            offline=True, reduced_motion="reduce", has_touch=mobile, is_mobile=mobile)
    page.set_default_timeout(5000)
    page.route("**/*", lambda r: r.continue_() if r.request.url.startswith("file:") else r.abort())
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto((ATLAS / "atlas.html").as_uri())
    return page, errors


def test_static_engine_scopes_stay_on_their_own_nodes(browser):
    page, errors = page_for(browser)
    page.locator("#rail .ch").last.click()
    scopes = public_scopes()
    exported = page.evaluate("""() => Object.fromEntries(
        NODES.filter(n => n.engineCheck).map(n => [n.name, n.engineCheck]))""")
    assert exported == {name: dict(spec, blocked=name in BLOCKED) for name, spec in scopes.items()}
    for name, spec in scopes.items():
        page.evaluate("name => select(byName.get(name).id)", name)
        card = page.locator("#body .engine-check")
        assert card.count() == 1 and card.is_visible()
        assert card.locator(".unit").inner_text() == spec["unit"]
        assert NOTICE in card.inner_text()
        assert not card.locator("button").count()
        warning = page.locator("#body .engine-caution.blocked")
        assert warning.is_visible() == (name in BLOCKED)
        if name == "efc.jordskjelv_engine":
            assert "slip_m" in card.inner_text()
            assert "N m" in card.inner_text()
        elif name == "efc.mu_kz_engine":
            assert "unit rescaling" in warning.inner_text()
        card.locator("summary").click()
        assert all(value in card.inner_text() for value in spec.values())
    assert not errors
    page.close()


def test_public_directions_jump_targets_and_local_evidence(browser):
    page, errors = page_for(browser)
    page.locator("#rail .ch").last.click()
    actual = page.evaluate("""() => {
        const visits=[], evidence={}, warnings={};
        for (const n of NODES) {
            select(n.id);
            evidence[n.name]=body.querySelector('.node-evidence').textContent;
            warnings[n.name]=body.querySelector('.engine-caution')?.textContent || '';
            const count=body.querySelectorAll('.relation').length;
            for(let i=0;i<count;i++){
                if (i) select(n.id);
                const row=body.querySelectorAll('.relation')[i];
                const btn=row.querySelector('button');
                const link=[n.name,row.firstChild.textContent,btn.textContent];
                btn.click();
                visits.push([...link,body.querySelector('h1').textContent]);
            }
        }
        return {visits,evidence,warnings};
    }""")
    expected = []
    for r in EDGES:
        label = r["predicate"].lower().replace("_", " ")
        for source, target, arrow in [("subject", "object", "→"), ("object", "subject", "←")]:
            if r["predicate"] == "ANALOGOUS_TO":
                arrow = "↔"
            expected.append([r[source], f"{arrow} {label}", r[target], r[target]])
    assert sorted(actual["visits"]) == sorted(expected)
    assert actual["evidence"] == {name: "Evidence on this node · " + n["epistemikk"]["evidensstatus"]
                                  for name, n in PUBLIC.items()}
    assert "UNCERTAIN" in actual["warnings"]["efc.lag_c0"]
    for name in ("efc.lensing_engine", "efc.cluster_engine"):
        assert "not implemented" in actual["warnings"][name]
    assert "Do not use it for parameter fitting" in actual["warnings"]["efc.rotation_engine"]
    assert not errors
    page.close()


def test_scoped_calculation_is_separate_from_node_questions(browser):
    page, errors = page_for(browser)
    page.locator("#rail .ch").last.click()
    assert "none is registered" not in page.locator("#body").inner_text()
    page.locator("button[data-tab=cond]").click()
    n_open = sum(isinstance(q, str) or not (q.get("to") or q.get("r"))
                 for n in PUBLIC.values() for q in n.get("open_questions", []))
    questions = page.locator("#body").inner_text()
    assert f"Node questions · {n_open} open".upper() in questions.upper()
    assert "g, T unspecified" in questions
    page.locator(".ix[data-id=efc-lag-d]").click()
    view = page.locator("#body")
    assert "No group yet".upper() in view.inner_text().upper()
    assert "Links carry no evidence between nodes." in view.inner_text()
    assert "Physical calculation".upper() in view.inner_text().upper()
    assert "g, T unspecified" in view.locator(".scope").inner_text()
    view.locator(".scope summary").click()
    calc = next(r["calculation"] for r in EDGES if r["subject"] == "efc.lag_d"
                and r["predicate"] == "COMPUTED_BY")
    for key in ("observable", "unit", "limits", "check", "regime", "source"):
        assert calc[key] in view.locator(".scope").inner_text()
    view.locator(".relation button").filter(has_text="efc.efc_background_engine").click()
    assert view.locator("h1").text_content() == "efc.efc_background_engine"
    view.locator(".relation button").filter(has_text="efc.lag_d").press("Enter")
    assert view.locator("h1").text_content() == "efc.lag_d"
    assert not errors
    page.close()


def test_illustrative_packets_resolve_visible_endpoints(browser):
    page, errors = page_for(browser)
    assert page.locator("#btnStep").is_disabled()
    page.locator("#rail .ch").last.click()
    flows = page.evaluate("FLOWS")
    assert flows
    for i, flow in enumerate(flows):
        page.locator("#flowSel button").nth(i).click()
        page.locator("#btnStep").click()
        route = page.locator("#body .route").inner_text()
        source, target = flow["hops"][0][:2]
        assert source in route and target in route
        assert "Illustrative packet".upper() in page.locator("#body").inner_text().upper()
        assert not errors
    page.close()


def test_phone_keeps_scope_and_controls_reachable(browser):
    page, errors = page_for(browser, mobile=True)
    page.locator(".ix[data-id=efc-lag-d]").tap()
    assert page.evaluate("window.innerWidth === 390 && document.body.scrollWidth <= 390")
    for selector in ("#svg", "#btnReset", ".relation button"):
        box = page.locator(selector).first.bounding_box()
        assert box["width"] > 0 and 0 <= box["x"] <= 390 - box["width"]
    page.locator(".relation button").filter(has_text="efc.efc_background_engine").tap()
    assert page.locator("#body h1").text_content() == "efc.efc_background_engine"
    assert not errors
    page.close()
