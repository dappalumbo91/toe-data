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

    def test_bbn_outputs_have_provenance(self):
        js = json.loads((ROOT / "vendor/bbn-prymordial/results.json").read_text(encoding="utf-8"))
        self.assertEqual(js["commit"], "725d8a8db3ad5ea2630580d825c9d0d69ed76533")
        self.assertIn("arXiv:2307.07061", js["paper"])
        self.assertEqual(js["settings"]["tau_n_s"], 878.4)
        self.assertTrue(js["runs"])

    def test_weak_spots_are_report_only(self):
        w = self.d["weak_spots"]
        for k in ("h0_reading", "early_routes", "bbn", "vud", "theta23"):
            self.assertIn(k, w)
        v = w["early_routes"]["validation_at_planck"]
        self.assertLess(abs(v["D_M_code_over_printed_r_star_over_theta_star_minus_1"]), 1e-4)
        self.assertLess(abs(v["age_code_gyr"] - v["age_printed_gyr"]), 0.01)

    def test_lithium_pattern_is_report_only(self):
        li = self.d["lithium_pattern"]
        self.assertIn("report-only", li["status"])
        self.assertTrue(li["rows"] and li["shared_misses"] and li["literature"] and li["gap_predictions"]["statements"])
        js = json.loads((ROOT / "vendor/bbn-prymordial/li_grid.json").read_text(encoding="utf-8"))
        self.assertEqual(js["commit"], "725d8a8db3ad5ea2630580d825c9d0d69ed76533")

    def test_li_lower_bound_and_correction_light(self):
        cl = self.d["correction_light"]
        lb = cl["li_bound"]
        self.assertEqual(lb["row_lower_bound"]["limit_kind"], "lower")
        self.assertEqual(lb["row_lower_bound"]["printed"], lb["row_two_sided"]["printed"])
        self.assertEqual(lb["row_lower_bound"]["label_pgi"], "standard uncertainty")
        base = next(r for r in lb["rows"] if r["config"] == "base")
        self.assertEqual(base["z_lower_bound"], 0.0)
        self.assertGreater(base["z_two_sided"], 10)
        self.assertAlmostEqual(lb["total_z2_baseline"], self.d["sum_z2_baseline"])
        from toedata import labels
        rows = [json.loads(l) for l in (ROOT / "data/label_mapping.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        have = {r["row"] for r in rows}
        for m in cl["proposed_mapping_rows"]:
            self.assertTrue(m["decision"].startswith("PROPOSED"))
            self.assertNotIn(m["row"], have)
            self.assertIn(m["pgi_label"], labels.ALLOWED_LABELS)
        from fsot_refine.sources import CORRECTION_LIGHT_SOURCES as CS
        for x in cl["staged"]:
            if x["source"] != "pdg-2026":
                self.assertIn(x["source"], CS)
                self.assertEqual(len(CS[x["source"]]["sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
