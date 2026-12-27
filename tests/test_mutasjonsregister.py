"""The mutation table in `efc_inference/mutasjoner/README.md` against the directory.

Both ways. A row without a file and a file without a row are both findings: a
check that only walks the table cannot, by construction, see what is missing
from the table. The Hetzner repo learned this by measurement -- its table had
stood at 9 rows while the directory grew to 23, and a one-way check would have
caught the one wrong row and said nothing about the fourteen absent ones.

Until this file existed, nothing in EFC held the two together (measured: one
grep hit for the directory across tests/, scripts/ and the workflows, and it
was a declaration reading its own file). The next declaration could be added
without a row, and nothing would say so.
"""
from __future__ import annotations

import re
from pathlib import Path

ROT = Path(__file__).resolve().parents[1]
KATALOG = ROT / "efc_inference" / "mutasjoner"
README = KATALOG / "README.md"

_RAD = re.compile(r"^\|\s*`([^`]+\.json)`\s*\|", re.MULTILINE)


def _rader() -> set[str]:
    return set(_RAD.findall(README.read_text(encoding="utf-8")))


def _filer() -> set[str]:
    return {p.name for p in KATALOG.glob("*.json")}


def test_the_register_and_the_directory_are_both_readable():
    """Absence of data is not a positive finding: an unreadable table or an
    empty directory must refuse, not report a clean reconciliation."""
    assert README.is_file(), f"{README} is missing -- nothing to reconcile"
    assert _filer(), f"{KATALOG} holds no declaration -- nothing to reconcile"
    assert _rader(), f"{README} holds no table row -- the pattern or the table moved"


def test_every_row_names_a_declaration_that_exists():
    mangler = sorted(_rader() - _filer())
    assert not mangler, f"rows in the table with no file: {mangler}"


def test_every_declaration_has_a_row():
    mangler = sorted(_filer() - _rader())
    assert not mangler, (
        f"declarations with no row in {README.relative_to(ROT)}: {mangler} -- "
        "add the row in the same commit as the declaration")
