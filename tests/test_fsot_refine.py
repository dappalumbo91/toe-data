"""fsot_refine is report-only: the report must be current and every candidate marked as a proposal.

Candidate results (better or worse z) never fail this test.
"""
import hashlib
import json
import unittest
from pathlib import Path

from fsot_refine import __main__ as M
from fsot_refine import candidates as C
from fsot_refine.sources import SOURCES

ROOT = Path(__file__).resolve().parent.parent


class FsotRefine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = M.build()

    def test_engine_untouched(self):
        sha = hashlib.sha256((ROOT / "engine/FSOT-2.1-Lean/vendor/fsot_compute.py").read_bytes()).hexdigest()
        self.assertEqual(sha, M.PIN)

    def test_every_candidate_is_a_proposal_with_sources(self):
        for c in self.d["candidates"]:
            self.assertEqual(c["status"], C.STATUS)
            self.assertTrue(c["sources"])
            for s in c["sources"]:
                self.assertIn(s, SOURCES)
                self.assertTrue(SOURCES[s]["url"])

    def test_report_is_current(self):
        self.assertEqual(M.main(["--check"]), 0, "run `python -m fsot_refine` and commit reports/fsot_refine.*")

    def test_report_marks_proposals(self):
        md = (ROOT / "reports/fsot_refine.md").read_text(encoding="utf-8")
        self.assertIn("proposal awaiting Damian's review", md)
        js = json.loads((ROOT / "reports/fsot_refine.json").read_text(encoding="utf-8"))
        self.assertEqual(js["engine_sha256"], M.PIN)


if __name__ == "__main__":
    unittest.main()
