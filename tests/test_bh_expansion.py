"""bh_expansion is a report-only hypothesis test: the report must be current, sourced and marked as a proposal.

Results (how well the hypothesis does) never fail this test. Only code correctness is checked: the probe pipelines must
reproduce the published fits they imitate when run on the real data.
"""
import hashlib
import json
import unittest
from pathlib import Path

from bh_expansion import __main__ as M
from bh_expansion import model as BM
from bh_expansion.sources import SOURCES
from fsot_refine.__main__ import PIN

ROOT = Path(__file__).resolve().parent.parent


class BhExpansion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.js = json.loads((ROOT / "reports/bh_expansion.json").read_text(encoding="utf-8"))

    def test_engine_untouched(self):
        sha = hashlib.sha256((ROOT / "engine/FSOT-2.1-Lean/vendor/fsot_compute.py").read_bytes()).hexdigest()
        self.assertEqual(sha, PIN)

    def test_report_is_current(self):
        self.assertEqual(M.main(["--check"]), 0, "run `python -m bh_expansion` and commit reports/bh_expansion.*")

    def test_marked_as_hypothesis_test(self):
        md = (ROOT / "reports/bh_expansion.md").read_text(encoding="utf-8")
        self.assertIn("HYPOTHESIS TEST / PROPOSAL awaiting Damian's review", md)
        for s in self.js["scenarios"]:
            if "fitted" in s["name"]:
                self.assertTrue(s["kind"].startswith("FIT"))

    def test_sources(self):
        for k, s in SOURCES.items():
            self.assertTrue(s["url"] and s["cite"] and s["printed"], k)
        for c in M.CONTEXT:
            self.assertIn(c["src"], SOURCES)
        for lit in self.js["literature"]:
            for s in lit["sources"]:
                self.assertIn(s, SOURCES)

    def test_imf_fraction(self):
        # Salpeter 0.1-100 M⊙, mass above 20 M⊙: (20^-0.35 - 100^-0.35)/(0.1^-0.35 - 100^-0.35)
        exp = (20 ** -0.35 - 100 ** -0.35) / (0.1 ** -0.35 - 100 ** -0.35)
        self.assertAlmostEqual(BM.imf_mass_fraction_above(20, "salpeter"), exp, places=12)

    def test_pipelines_reproduce_published_fits(self):
        v = self.js["validation"]
        self.assertLess(abs(v["bao_bbn"]["code"]["H0"] - 68.51), 0.3)
        self.assertLess(abs(v["bao_bbn_theta"]["code"]["H0"] - 68.45), 0.3)
        self.assertLess(abs(v["cmb"]["code"]["H0"] - 67.36), 0.05)
        self.assertLess(abs(v["local_ladder"]["code"]["H0"] - 73.04), 0.5)

    def test_zero_coupling_is_lcdm(self):
        base = self.js["scenarios"][0]
        self.assertEqual(base["Xi"], 0.0)
        self.assertEqual(base["Omega_BH0"], 0.0)
        self.assertAlmostEqual(base["baryon_survival"], 1.0, places=12)


if __name__ == "__main__":
    unittest.main()
