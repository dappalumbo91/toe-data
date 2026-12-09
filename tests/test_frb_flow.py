"""frb_flow is report-only: the report must be current and sourced. Results never fail this test; only code correctness and
data checksums are checked."""
import math
import unittest
from pathlib import Path

from frb_flow import __main__ as FF
from frb_flow import analysis as A
from frb_flow import data as D
from frb_flow import fsot_map as FM
from frb_flow.sources import SOURCES

ROOT = Path(__file__).resolve().parent.parent


class FrbFlow(unittest.TestCase):
    def test_report_is_current(self):
        self.assertEqual(FF.main(["--check"]), 0, "run `python -m frb_flow` and commit reports/frb_flow.*")

    def test_marked_as_hypothesis_test(self):
        self.assertIn("HYPOTHESIS TEST / PROPOSAL awaiting Damian's review", (ROOT / "reports/frb_flow.md").read_text(encoding="utf-8"))

    def test_sources(self):
        for k, s in SOURCES.items():
            self.assertTrue(s["cite"] and s["url"] and s["printed"], k)
            self.assertIn("fetched", s, k)

    def test_fast_checksums_and_rows(self):
        self.assertEqual(D.sha256(D.FAST_BURSTS), "eaf3053fdbc8764aef1cdb75f161eb78c40f1d326a4036cb6ebeb777249adf49")
        self.assertEqual(D.sha256(D.FAST_WAITS), "977529283facd9a6b7a378e6ee2110632d48867d386d80663043a80c2b437d6f")
        self.assertEqual(len(D.load_fast()), 1863)

    def test_rayleigh_coefficient(self):
        self.assertAlmostEqual(FM.analogue_numbers()["rayleigh_collapse_coefficient"], 0.9147, places=4)

    def test_choked_ratio(self):
        self.assertAlmostEqual(FM.analogue_numbers()["choked_critical_pressure_ratio"]["γ=7/5"], 0.5283, places=4)

    def test_spearman_and_slope(self):
        self.assertAlmostEqual(A.spearman([1, 2, 3, 4], [10, 20, 30, 40]), 1.0)
        self.assertAlmostEqual(A.spearman([1, 2, 3, 4], [4, 3, 2, 1]), -1.0)
        self.assertAlmostEqual(A.ols_slope([0, 1, 2], [1, 3, 5]), 2.0)

    def test_gmm_prefers_two_components_on_bimodal_data(self):
        import random
        rng = random.Random(2)
        x = [rng.gauss(-1.3, 0.2) for _ in range(200)] + [rng.gauss(2.0, 0.3) for _ in range(200)]
        b1, b2, _ = A._gmm_bic(x)
        self.assertLess(b2, b1)

    def test_look_elsewhere_counts_own_hits(self):
        r = FM.look_elsewhere({"a": 0.5}, 0.49, 0.51, n_mc=10)
        self.assertTrue(any(n == "1−a" or n == "a" for n, _ in r["hits"]))


if __name__ == "__main__":
    unittest.main()
