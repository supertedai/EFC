"""The atlas generator must be a gate, not a script someone remembers.

Measured 2026-12-22 (t_582d0728): `efc_atlas_generator.py` stopped on
«kosmos.stjerner -> ST» — a code for a node removed from the bank on
2026-11-17 — and stayed broken for five weeks. `make check` was green the
whole time, because nothing in it ran the generator, and no CI job did
either. These tests bind the two places the build now runs, so removing
either one turns this file red instead of silently reopening the hole.
"""
from __future__ import annotations

import re
from pathlib import Path

ROT = Path(__file__).resolve().parents[1]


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
    assert any(ln.startswith("git diff --exit-code") and "docs/efc-atlas/" in ln
               for ln in oppskrift), (
        "atlas-check does not compare the committed surfaces with the build")


def test_ci_kjoerer_atlasbygget():
    wf = (ROT / ".github" / "workflows" / "efc-schema.yml").read_text(encoding="utf-8")
    assert re.search(r"^\s+run: make atlas-check\b", wf, re.M), (
        "efc-schema.yml does not run `make atlas-check`")
    for sti in ("scripts/maintenance/efc_atlas_generator.py", "docs/efc-atlas/**"):
        assert wf.count(f'- "{sti}"') == 2, (
            f"{sti} must trigger the job on both push and pull_request")
