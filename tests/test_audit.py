"""The Audit page payload matches what it is drawn from."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "dashboard"))
import audit  # noqa: E402


class AuditPayload(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = audit.payload()

    def test_panels_match_sources(self):
        lines = lambda f: [l for l in (ROOT / f).read_text(encoding="utf-8").splitlines() if l.strip()]
        self.assertEqual(len(self.p["label_mapping"]), len(lines("data/label_mapping.jsonl")))
        self.assertEqual(len(self.p["discards"]), len(lines("reports/discarded.jsonl")))
        xref = (ROOT / "reports" / "xref.md").read_text(encoding="utf-8")
        self.assertEqual(len(self.p["side_by_side"]), xref.count(" — values differ\n"))
        conflicts = sum(len(lines(f"data/conflicts/{f.name}")) for f in (ROOT / "data" / "conflicts").glob("*.jsonl"))
        self.assertEqual(len(self.p["conflicts"]), conflicts)
        self.assertEqual(sum(self.p["counts"]["records_by_repo"].values()), self.p["counts"]["tables"]["record"])

    def test_reports_present(self):
        self.assertTrue(self.p["residuals"]["engine"])
        self.assertTrue(self.p["trace"]["markdown"].startswith("# System trace"))
        json.dumps(self.p)

    def test_static_files(self):
        html = (ROOT / "dashboard" / "static" / "audit.html").read_text(encoding="utf-8")
        for ref in ("audit.css", "audit.js"):
            self.assertIn(ref, html)
            self.assertTrue((ROOT / "dashboard" / "static" / ref).is_file())
        for panel in ("counts", "mapping", "conflicts", "discards", "residuals", "trace"):
            self.assertIn(f'data-panel="{panel}"', html)


if __name__ == "__main__":
    unittest.main()
