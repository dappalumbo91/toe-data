"""bh_expansion follow-up (clue, multi-scale Poof variant, FRB test) is report-only: the report must be current and sourced.

Results never fail this test. Only code correctness is checked: the statistics helpers on known cases, and the data checksum.
"""
import json
import math
import unittest
from pathlib import Path

from bh_expansion import followup as FU
from bh_expansion import frb as FRB
from bh_expansion import multiscale as MS
from bh_expansion.followup import SOURCES

ROOT = Path(__file__).resolve().parent.parent


class Followup(unittest.TestCase):
    def test_report_is_current(self):
        self.assertEqual(FU.main(["--check"]), 0, "run `python -m bh_expansion.followup` and commit reports/bh_expansion_followup.*")

    def test_marked_as_hypothesis_test(self):
        md = (ROOT / "reports/bh_expansion_followup.md").read_text(encoding="utf-8")
        self.assertIn("HYPOTHESIS TEST / PROPOSAL awaiting Damian's review", md)

    def test_sources(self):
        for k, s in SOURCES.items():
            self.assertTrue(s["url"] and s["cite"], k)

    def test_data_checksum(self):
        self.assertEqual(FRB.sha256(FRB.DATA), "6917b07bd48ebb7c8854d24f54609b6c6330bdbc53e79aa3e4eb4cee17d10b4c")

    def test_geometric_series(self):
        self.assertAlmostEqual(MS.series(0.5), 2.0, places=12)
        self.assertAlmostEqual(MS.series(0.5, 3), 1.75, places=12)

    def test_mann_whitney_separated(self):
        r = FRB.mann_whitney([5, 6, 7, 8], [1, 2, 3, 4])
        self.assertEqual(r["U_a"], 16)
        self.assertEqual(r["prob_a_gt_b"], 1.0)

    def test_ratio_correlation_null(self):
        # iid log-fluences: consecutive log-ratios correlate at -1/2
        import random
        rng = random.Random(1)
        x = [rng.gauss(0, 1) for _ in range(20000)]
        a = [x[i + 1] - x[i] for i in range(len(x) - 2)]
        b = [x[i + 2] - x[i + 1] for i in range(len(x) - 2)]
        self.assertLess(abs(FRB.corr(a, b) + 0.5), 0.03)

    def test_binom(self):
        self.assertAlmostEqual(FRB.binom_two_sided(5, 10), 1.0, places=9)
        self.assertAlmostEqual(FRB.binom_two_sided(0, 10), 2 / 1024, places=9)


if __name__ == "__main__":
    unittest.main()
