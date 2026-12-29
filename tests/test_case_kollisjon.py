"""Case-only path collisions (kanban t_e505c64c).

docs/papers/efc/EFC-R-SPARC/ once tracked EFC-R-SPARC.jsonld and
efc-r-sparc.jsonld: one file on macOS/Windows, two on Linux. These tests pin
the three guards: efc_verify C14 refuses such a pair, and the two package
writers write into an existing case variant instead of beside it. The writers
are tested with a case-sensitive os.path.exists, so the test means the same
on a Mac as in CI.
"""
from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

_MAINT = Path(__file__).resolve().parents[1] / "scripts" / "maintenance"
if str(_MAINT) not in sys.path:
    sys.path.insert(0, str(_MAINT))

import efc_verify  # noqa: E402
import efc_gen_ai_friendly  # noqa: E402


def _c14(paths):
    issues = []
    efc_verify.check_c14_case_collisions(issues, paths)
    return issues


def _case_sensitive_exists(real):
    def exists(p):
        d, name = os.path.split(p)
        return real(p) and name in os.listdir(d or ".")
    return exists


class C14(unittest.TestCase):
    def test_file_pair_is_an_error(self):
        issues = _c14(["d/EFC-R-SPARC.jsonld", "d/efc-r-sparc.jsonld"])
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0].code, "C14")

    def test_directory_pair_and_spaces(self):
        self.assertEqual(len(_c14(["A B/x", "a b/y"])), 1)
        self.assertEqual(len(_c14(["Dir", "dir/x"])), 1)

    def test_distinct_paths_pass(self):
        self.assertEqual(_c14(["a/b.json", "a/c.json", "B/x"]), [])

    def test_tracked_tree_is_clean(self):
        self.assertEqual(_c14(efc_verify._tracked_paths()), [])


class GenAiFriendly(unittest.TestCase):
    def test_does_not_write_beside_a_case_variant(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "EFC-R-SPARC.jsonld").write_text("x")
            with mock.patch("os.path.exists", _case_sensitive_exists(os.path.exists)):
                wrote = efc_gen_ai_friendly.write_if_absent(os.path.join(d, "efc-r-sparc.jsonld"), "y")
            self.assertFalse(wrote)
            self.assertEqual(sorted(os.listdir(d)), ["EFC-R-SPARC.jsonld"])
            self.assertEqual(Path(d, "EFC-R-SPARC.jsonld").read_text(), "x")

    def test_new_file_is_still_written(self):
        with tempfile.TemporaryDirectory() as d:
            with mock.patch("os.path.exists", _case_sensitive_exists(os.path.exists)):
                self.assertTrue(efc_gen_ai_friendly.write_if_absent(os.path.join(d, "new.jsonld"), "y"))
            self.assertEqual(os.listdir(d), ["new.jsonld"])


if __name__ == "__main__":
    unittest.main()
