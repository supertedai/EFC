"""The atlas generator must be a gate, not a script someone remembers.

Measured 2026-12-22 (t_582d0728): `efc_atlas_generator.py` stopped on
«kosmos.stjerner -> ST» — a code for a node removed from the bank on
2026-11-17 — and stayed broken for five weeks. `make check` was green the
whole time, because nothing in it ran the generator, and no CI job did
either. These tests bind the two places the build now runs, so removing
either one turns this file red instead of silently reopening the hole.

Hardened 2026-12-22 (t_1f8ae492), after review of #770:
* the comparison is `git status --porcelain`, not `git diff`, and it is run
  here against a real git repository, so a deleted, added or changed surface
  is shown to turn it red — not just asserted from the recipe text;
* the CI step is read as YAML, so a step that is skipped (`if:`) or whose
  failure is swallowed (`continue-on-error:`) is red, where a text match
  would have passed it.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

ROT = Path(__file__).resolve().parents[1]
WORKFLOW = ROT / ".github" / "workflows" / "efc-schema.yml"
GENERERT = "docs/efc-atlas/"
UTLOESERE = ("scripts/maintenance/efc_atlas_generator.py", "docs/efc-atlas/**")


def _maal(tekst: str, navn: str) -> tuple[str, list[str]]:
    """Return (prerequisites, recipe lines) of a Makefile target."""
    m = re.search(rf"^{re.escape(navn)}:(.*)\n((?:\t.*\n?)*)", tekst, re.M)
    assert m, f"no `{navn}` target in the Makefile"
    return m.group(1), [ln.strip() for ln in m.group(2).splitlines()]


def test_make_check_kjoerer_atlasbygget():
    tekst = (ROT / "Makefile").read_text(encoding="utf-8")
    forutsetninger, _ = _maal(tekst, "check")
    assert "atlas-check" in forutsetninger.split(), (
        "`make check` no longer depends on atlas-check — a broken generator "
        "would be green again")
    _, oppskrift = _maal(tekst, "atlas-check")
    assert any("efc_atlas_generator.py" in ln for ln in oppskrift), (
        "atlas-check does not run the generator")
    assert any("git status --porcelain" in ln and GENERERT in ln
               for ln in oppskrift), (
        "atlas-check does not compare the generated directory with "
        "`git status --porcelain` — `git diff` misses deleted and new files")


# --- the comparison, measured against a real repository ----------------------

def _git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True,
                   env={"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1",
                        "HOME": str(cwd), "PATH": os.environ.get("PATH", "/usr/bin:/bin")})


@pytest.fixture
def lite_repo(tmp_path: Path) -> Path:
    """A git repository with this Makefile and one committed surface.

    `PYTHON=true` replaces the generator with a no-op, so what is measured is
    only the comparison step: does it see what the generator left behind?
    """
    if not shutil.which("make"):
        pytest.skip("make is not installed")
    shutil.copy(ROT / "Makefile", tmp_path / "Makefile")
    flate = tmp_path / GENERERT / "atlas" / "data.mjs"
    flate.parent.mkdir(parents=True)
    flate.write_text("export const X = 1;\n", encoding="utf-8")
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "-c", "user.name=t", "-c", "user.email=t@t",
         "-c", "commit.gpgsign=false", "commit", "-qm", "base")
    return tmp_path


def _atlas_check(repo: Path, path: str | None = None) -> int:
    env = {**os.environ, "PATH": path or os.environ.get("PATH", "/usr/bin:/bin")}
    return subprocess.run(["make", "-s", "atlas-check", "PYTHON=true"], cwd=repo,
                          capture_output=True, text=True, env=env).returncode


def test_sammenligningen_er_groenn_paa_et_rent_tre(lite_repo: Path):
    assert _atlas_check(lite_repo) == 0, (
        "the comparison is red on a clean tree — then red means nothing")


@pytest.mark.parametrize("endring", ["changed", "deleted", "new", "new_in_new_folder"])
def test_sammenligningen_ser_hver_endring(lite_repo: Path, endring: str):
    flate = lite_repo / GENERERT / "atlas" / "data.mjs"
    if endring == "changed":
        flate.write_text("export const X = 2;\n", encoding="utf-8")
    elif endring == "deleted":
        flate.unlink()
    elif endring == "new":
        (lite_repo / GENERERT / "INDEKS.md").write_text("new\n", encoding="utf-8")
    else:
        ny = lite_repo / GENERERT / "ny" / "side.html"
        ny.parent.mkdir()
        ny.write_text("<html></html>\n", encoding="utf-8")
    assert _atlas_check(lite_repo) != 0, (
        f"a {endring} surface leaves atlas-check green")


def test_a_failing_git_is_not_a_clean_tree(lite_repo: Path, tmp_path_factory):
    """Empty output is what «in sync» looks like — and also what a FAILING git
    prints. Measured in review of t_1f8ae492: `test -z "$(git status ...)"`
    gave exit 0 when git exited 128."""
    falsk = tmp_path_factory.mktemp("falsk-git")
    git = falsk / "git"
    git.write_text("#!/bin/sh\necho 'fatal: detected dubious ownership' >&2\nexit 128\n",
                   encoding="utf-8")
    git.chmod(0o755)
    sti = f"{falsk}{os.pathsep}{os.environ.get('PATH', '/usr/bin:/bin')}"
    assert _atlas_check(lite_repo, path=sti) != 0, (
        "a failing `git status` leaves atlas-check green")


def test_outside_a_repository_is_not_a_clean_tree(tmp_path: Path):
    if not shutil.which("make"):
        pytest.skip("make is not installed")
    shutil.copy(ROT / "Makefile", tmp_path / "Makefile")
    (tmp_path / GENERERT).mkdir(parents=True)
    env = {**os.environ, "GIT_CEILING_DIRECTORIES": str(tmp_path.parent)}
    r = subprocess.run(["make", "-s", "atlas-check", "PYTHON=true"], cwd=tmp_path,
                       capture_output=True, text=True, env=env)
    assert r.returncode != 0, "outside a git repository atlas-check is green"


# --- the CI step, read as YAML -------------------------------------------------

def _workflow() -> dict:
    data = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    # PyYAML reads the bare key `on` as the boolean True.
    if "on" not in data and True in data:
        data["on"] = data.pop(True)
    return data


def _atlassteg(wf: dict) -> list[tuple[str, dict, dict]]:
    treff = []
    for jobbnavn, jobb in (wf.get("jobs") or {}).items():
        for steg in jobb.get("steps") or []:
            if "make atlas-check" in str(steg.get("run", "")):
                treff.append((jobbnavn, jobb, steg))
    return treff


#: Keys that can stop the step from running, or change what `run:` means,
#: without touching the step's own `run:` line. Each was measured green
#: against the first version of this test (review of t_1f8ae492).
#:   needs     -> a needed job with `if: false` skips this job
#:   defaults  -> `defaults.run.shell` replaces the shell for every step
#:   shell     -> `shell: "true {0}"` on the step runs nothing
#: Since t_8a2df9c1 the atlas job carries exactly ONE `needs` and ONE `if`,
#: both bound below to their only allowed values; every other skip is red.
FORBUDT_JOBB = ("defaults", "continue-on-error")
FORBUDT_STEG = ("if", "shell", "continue-on-error", "working-directory")
FORBUDT_ARBEIDSFLYT = ("defaults",)
#: Environment that changes what `make atlas-check` does: MAKEFLAGS=-n makes
#: make print instead of run; PYTHON=true replaces the generator.
FORBUDT_ENV = re.compile(r"^(MAKE.*|PYTHON|GNUMAKEFLAGS)$")

#: The context branch protection requires on main (t_8a2df9c1). Renaming the
#: job renames the context, and a required context nobody reports blocks
#: every PR — so the name is bound here.
GATE_JOBB = "schema-gate"
ENDRINGSJOBB = "changes"
ENDRINGSSKRIPT = "python3 scripts/maintenance/efc_schema_endret.py"


def _slaar_av(verdi) -> bool:
    """`continue-on-error` that is anything but absent or literally false."""
    return verdi is not None and verdi is not False and str(verdi).lower() != "false"


def _uttrykk(verdi) -> str:
    """An `if:` expression without `${{ }}` and surrounding space."""
    s = str(verdi).strip()
    m = re.fullmatch(r"\$\{\{\s*(.*?)\s*\}\}", s)
    return m.group(1) if m else s


def _needs(jobb: dict) -> list[str]:
    n = jobb.get("needs")
    return [n] if isinstance(n, str) else list(n or [])


def _watched(wf: dict) -> list[str]:
    tekst = ((wf["jobs"].get(ENDRINGSJOBB) or {}).get("env") or {}).get("WATCHED", "")
    return [ln.strip() for ln in str(tekst).splitlines() if ln.strip()]


def test_ci_kjoerer_atlasbygget_og_feilen_teller():
    wf = _workflow()
    treff = _atlassteg(wf)
    assert len(treff) == 1, (
        f"expected exactly one CI step running `make atlas-check`, found {len(treff)}")
    jobbnavn, jobb, steg = treff[0]
    # PYTHON is bound to a real interpreter: `PYTHON=true` would replace the
    # generator with a no-op and compare git with git — green forever.
    assert re.fullmatch(r"make atlas-check PYTHON=python3(\.\d+)?", steg["run"].strip()), (
        f"the step must be exactly `make atlas-check PYTHON=python3` — nothing "
        f"that replaces the generator or masks the exit code: {steg['run']!r}")
    assert "uses" not in steg, "the atlas step also `uses:` an action"
    # The only way the atlas job may be skipped: the changes job said no.
    assert _needs(jobb) == [ENDRINGSJOBB], (
        f"job {jobbnavn} must need exactly [{ENDRINGSJOBB}], got {_needs(jobb)}")
    assert _uttrykk(jobb.get("if", "")) == f"needs.{ENDRINGSJOBB}.outputs.schema == 'true'", (
        f"job {jobbnavn} carries `if: {jobb.get('if')}` — the only allowed "
        f"condition is the changes job's decision")
    for navn, blokk, forbudt in (("step", steg, FORBUDT_STEG),
                                 (f"job {jobbnavn}", jobb, FORBUDT_JOBB),
                                 ("workflow", wf, FORBUDT_ARBEIDSFLYT)):
        for nokkel in forbudt:
            if nokkel == "continue-on-error":
                assert not _slaar_av(blokk.get(nokkel)), (
                    f"the {navn} carries continue-on-error — a red gate would pass")
            else:
                assert nokkel not in blokk, (
                    f"the {navn} carries `{nokkel}:` — the gate can be skipped or "
                    f"its command replaced")
        miljo = blokk.get("env") or {}
        assert not [k for k in miljo if FORBUDT_ENV.match(str(k))], (
            f"the {navn} sets {sorted(miljo)} — that changes what make runs")


def test_endringsjobben_bestemmer_og_kan_ikke_hoppes_over():
    wf = _workflow()
    jobb = wf["jobs"].get(ENDRINGSJOBB)
    assert jobb, f"no `{ENDRINGSJOBB}` job — nothing decides whether schema runs"
    for nokkel in ("if", "needs", "defaults"):
        assert nokkel not in jobb, f"the {ENDRINGSJOBB} job carries `{nokkel}:`"
    assert not _slaar_av(jobb.get("continue-on-error")), (
        f"the {ENDRINGSJOBB} job carries continue-on-error")
    stegene = [s for s in jobb.get("steps") or [] if s.get("run")]
    beslutning = [s for s in stegene if s["run"].strip() == ENDRINGSSKRIPT]
    assert len(beslutning) == 1, f"exactly one step must run `{ENDRINGSSKRIPT}`"
    steg = beslutning[0]
    for nokkel in ("if", "shell", "continue-on-error"):
        assert nokkel not in steg, f"the decision step carries `{nokkel}:`"
    assert _uttrykk(jobb.get("outputs", {}).get("schema", "")) == (
        f"steps.{steg.get('id')}.outputs.schema"), (
        "the job output `schema` is not the decision step's output")
    # A shallow checkout has no parent for HEAD^1 / no `before`; the script
    # then runs everything, which is safe but would make every skip impossible.
    checkout = [s for s in jobb.get("steps") or []
                if str(s.get("uses", "")).startswith("actions/checkout@")]
    assert checkout and (checkout[0].get("with") or {}).get("fetch-depth") == 0, (
        "the changes job must check out full history (fetch-depth: 0)")


def test_gatejobben_melder_alltid_og_bare_groent_naar_schema_bestod():
    wf = _workflow()
    jobb = wf["jobs"].get(GATE_JOBB)
    assert jobb, f"no `{GATE_JOBB}` job — the required context would never report"
    assert _uttrykk(jobb.get("if", "")) == "always()", (
        f"`{GATE_JOBB}` must carry `if: always()` — without it a failed or "
        f"skipped dependency skips the gate, and a skipped required check is green")
    treff = [j for j in wf["jobs"] if j != GATE_JOBB and
             any("make atlas-check" in str(s.get("run", "")) for s in wf["jobs"][j].get("steps") or [])]
    assert set(_needs(jobb)) >= {ENDRINGSJOBB, *treff}, (
        f"`{GATE_JOBB}` must need {ENDRINGSJOBB} and the schema job; it needs {_needs(jobb)}")
    assert set(_needs(jobb)) == set(wf["jobs"]) - {GATE_JOBB}, (
        f"`{GATE_JOBB}` must need every other job in the workflow")
    for nokkel in ("defaults", "strategy"):
        assert nokkel not in jobb, f"`{GATE_JOBB}` carries `{nokkel}:`"
    assert not _slaar_av(jobb.get("continue-on-error")), (
        f"`{GATE_JOBB}` carries continue-on-error — a red gate would pass")
    stegene = jobb.get("steps") or []
    assert len(stegene) == 1, f"`{GATE_JOBB}` must have exactly one step"
    steg = stegene[0]
    for nokkel in ("if", "shell", "continue-on-error", "uses"):
        assert nokkel not in steg, f"the gate step carries `{nokkel}:`"
    schemajobb = treff[0]
    forventet = {"CHANGES": f"needs.{ENDRINGSJOBB}.result",
                 "NEEDED": f"needs.{ENDRINGSJOBB}.outputs.schema",
                 "SCHEMA": f"needs.{schemajobb}.result"}
    miljo = {k: _uttrykk(v) for k, v in (steg.get("env") or {}).items()}
    assert miljo == forventet, f"the gate step reads {miljo}, expected {forventet}"


def _gate(changes: str, needed: str, schema: str) -> int:
    steg = _workflow()["jobs"][GATE_JOBB]["steps"][0]
    if not shutil.which("bash"):
        pytest.skip("bash is not installed")
    # GitHub runs `run:` with `bash -e {0}` on ubuntu.
    return subprocess.run(["bash", "-e", "-c", steg["run"]], capture_output=True, text=True,
                          env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                               "CHANGES": changes, "NEEDED": needed, "SCHEMA": schema}
                          ).returncode


@pytest.mark.parametrize("changes,needed,schema,groent", [
    ("success", "true", "success", True),
    ("success", "false", "skipped", True),
    ("success", "true", "failure", False),
    ("success", "true", "cancelled", False),
    ("success", "true", "skipped", False),    # needed, yet it did not run
    ("success", "false", "failure", False),
    ("success", "", "skipped", False),        # no decision was made
    ("failure", "", "skipped", False),
    ("failure", "false", "skipped", False),  # decided, then the job failed
    ("cancelled", "false", "skipped", False),
    ("cancelled", "", "skipped", False),
    ("skipped", "", "skipped", False),
])
def test_gatesteget_doemmer_hver_kombinasjon(changes, needed, schema, groent):
    rc = _gate(changes, needed, schema)
    assert (rc == 0) is groent, (
        f"changes={changes} needed={needed!r} schema={schema}: exit {rc}, "
        f"expected {'green' if groent else 'red'}")


def test_ci_utloeses_av_generatoren_og_flatene():
    wf = _workflow()
    paa = wf["on"]
    for hendelse in ("push", "pull_request"):
        blokk = paa.get(hendelse) or {}
        # A required check must report on every PR: a path filter here would
        # leave it «expected» on PRs that do not touch the filtered paths.
        assert "paths" not in blokk, f"{hendelse} has a path filter"
        assert "paths-ignore" not in blokk, f"{hendelse} uses paths-ignore"
        assert "branches-ignore" not in blokk, f"{hendelse} uses branches-ignore"
    stier = _watched(wf)
    for sti in UTLOESERE:
        assert sti in stier, f"{sti} is not in WATCHED — changing it skips the job"
    assert "main" in (paa["push"].get("branches") or []), "push does not watch main"
    pr = paa.get("pull_request") or {}
    assert "main" in (pr.get("branches") or ["main"]), (
        f"pull_request.branches {pr.get('branches')} leaves out main")
    # Absent `types` means opened, synchronize and reopened. A narrower list
    # (e.g. only [labeled]) would let a PR's new commits pass unchecked.
    typer = pr.get("types")
    assert typer is None or {"opened", "synchronize"} <= set(typer), (
        f"pull_request.types {typer} skips new commits")
