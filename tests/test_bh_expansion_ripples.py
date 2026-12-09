"""bh_expansion ripples (FRB GW tear/flap + sub-burst damping) is report-only: the report must be current and sourced.

Results never fail this test. Only code correctness is checked: the O3a energy-strain relation reproduces a printed limit,
the DM-distance helpers behave, and the fixed-ratio test responds to a planted fixed ratio.
"""
import math
import unittest
from pathlib import Path

from bh_expansion import ripples as R

ROOT = Path(__file__).resolve().parent.parent


class Ripples(unittest.TestCase):
    def test_report_is_current(self):
        self.assertEqual(R.main(["--check"]), 0, "run `python -m bh_expansion.ripples` and commit reports/bh_expansion_ripples.*")

    def test_marked_as_hypothesis_test(self):
        md = (ROOT / "reports/bh_expansion_ripples.md").read_text(encoding="utf-8")
        self.assertIn("HYPOTHESIS TEST / PROPOSAL awaiting Damian's review", md)

    def test_sources(self):
        for k, s in R.SOURCES.items():
            self.assertTrue(s["url"] and s["cite"] and s["printed"], k)

    def test_eq5_round_trip(self):
        h = R.hrss_from_egw(12.6, 70.0, 2.5e50)
        self.assertAlmostEqual(R.egw_from_hrss(12.6, 70.0, h) / 2.5e50, 1.0, places=12)
        # O3a repeater: h_rss 2.62e-22 at 1600 Hz and 148.1 Mpc printed as 5.83e55 erg
        self.assertAlmostEqual(R.egw_from_hrss(148.1, 1600.0, 2.62e-22) / 5.83e55, 1.0, delta=0.03)

    def test_dm_distance(self):
        self.assertIsNone(R.z_from_dm_excess(80.0))  # below halo + host
        z = R.z_from_dm_excess(R.dm_cosmic(0.5) + 50 / 1.5 + 50)
        self.assertAlmostEqual(z, 0.5, places=4)
        self.assertGreater(R.dm_cosmic(1.0), 800)
        self.assertLess(R.dm_cosmic(1.0), 1100)

    def test_fixed_ratio_detects_planted_ratio(self):
        import random
        rng = random.Random(1)
        groups = [[math.log(r) + rng.gauss(0, 0.01) for _ in range(4)] for r in (0.2, 0.5, 0.8, 1.2, 2.0, 0.3)]
        self.assertLess(R._within_between(groups, n_perm=500)["p_one_sided_fixed_ratio"], 0.01)


if __name__ == "__main__":
    unittest.main()
