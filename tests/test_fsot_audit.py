"""fsot_audit is report-only: the data map must be current and must not move the scored total."""
import hashlib
import json
import unittest
from pathlib import Path

from fsot_audit import __main__ as M

ROOT = Path(__file__).resolve().parent.parent


class FsotAudit(unittest.TestCase):
    def test_report_is_current(self):
        self.assertEqual(M.main(["--check"]), 0, "run `python -m fsot_audit` and commit reports/fsot_data_map.*")

    def test_engine_untouched_and_total_matches(self):
        sha = hashlib.sha256((ROOT / "engine/FSOT-2.1-Lean/vendor/fsot_compute.py").read_bytes()).hexdigest()
        self.assertEqual(sha, M.PIN)
        d = json.loads((ROOT / "reports/fsot_data_map.json").read_text(encoding="utf-8"))
        ref = json.loads((ROOT / "reports/fsot_refine.json").read_text(encoding="utf-8"))
        self.assertAlmostEqual(d["total_sum_z2"], ref["sum_z2_baseline"], places=6)
        self.assertEqual(d["n_leaves"], 36)

    def test_marked_report_only(self):
        self.assertIn("report-only", (ROOT / "reports/fsot_data_map.md").read_text(encoding="utf-8"))

    def test_engine_restored_after_ablation(self):
        import sys
        M.build()  # the ablation swaps modules in memory; the real engine must be back afterwards
        F = sys.modules["fsot_compute"]
        self.assertAlmostEqual(float(F.POOF), 0.15348, places=5)
