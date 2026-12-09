"""fsot_rebuild is report-only. These tests check code and provenance only; candidate results never fail them."""
import hashlib
import json
import re
import unittest
from pathlib import Path

from fsot_rebuild import __main__ as M
from fsot_rebuild import compute as C
from fsot_rebuild.cosmo import Model
from fsot_rebuild.sources import SOURCES

ROOT = Path(__file__).resolve().parent.parent


class FsotRebuild(unittest.TestCase):
    def test_engine_untouched(self):
        self.assertEqual(hashlib.sha256((ROOT / "engine/FSOT-2.1-Lean/vendor/fsot_compute.py").read_bytes()).hexdigest(), C.PIN)

    def test_report_renders_from_json(self):
        self.assertEqual(M.main(["--check"]), 0, "run `python -m fsot_rebuild` and commit reports/fsot_rebuild.*")

    def test_report_is_proposal(self):
        d = json.loads((ROOT / "reports/fsot_rebuild.json").read_text(encoding="utf-8"))
        self.assertEqual(d["status"], "proposal awaiting Damian's review")
        self.assertEqual(len(d["targets"]), 5)
        for t in d["targets"]:
            self.assertGreaterEqual(t["trials"], 1)

    def test_cosmo_reproduces_planck(self):
        m = Model(0.02237, 0.1200, 0.6736)
        rs = m.rs(1089.92)
        self.assertAlmostEqual(rs, 144.43, delta=0.05)                 # Planck 2018 VI Table 2 r*
        self.assertAlmostEqual(100 * rs / m.DM(1089.92), 1.04110, delta=0.0002)
        self.assertAlmostEqual(m.r_drag(), 147.09, delta=0.1)
        h, _, _ = C.CMB().h(0.02237, 0.1200, 3.046)
        self.assertAlmostEqual(100 * h, 67.36, delta=0.1)

    def test_vendored_checksums(self):
        for folder in ("desi-dr2-bao", "bbn-prymordial-rebuild", "fsot-rebuild-sn"):
            text = (ROOT / "vendor" / folder / "SOURCES.md").read_text(encoding="utf-8")
            for name, sha in re.findall(r"`([^`]+\.(?:txt|json|py))`[^`]*?`([0-9a-f]{64})`", text):
                p = ROOT / "vendor" / folder / name
                if p.exists():
                    self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), sha, name)
        self.assertTrue((ROOT / "vendor/nufit-6.1-chi2/SOURCES.md").exists())

    def test_sources_have_urls(self):
        for k, s in SOURCES.items():
            self.assertTrue(s["url"].startswith("http"), k)
