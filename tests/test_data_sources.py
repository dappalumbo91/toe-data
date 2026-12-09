"""Every cited source has a stored copy or a full reference (url, sha256 or recorded reason), and the index is current."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import data_sources as D  # noqa: E402


class DataSources(unittest.TestCase):
    def test_index_current_and_nothing_missing(self):
        self.assertEqual(D.main(["--check"]), 0, "run `python3 tools/data_sources.py` (and tools/fetch_sources.py for new sources)")

    def test_stored_copies_match_log(self):
        for r in D.log_rows():
            if r.get("stored"):
                self.assertEqual(D.sha256(ROOT / r["stored"]), r.get("stored_sha256") or r["sha256"], r["stored"])

    def test_module_checksums_agree(self):
        for r in D.log_rows():
            if "matches_module_sha256" in r:
                self.assertTrue(r["matches_module_sha256"], f"{r['url']}: fetched sha256 differs from the one the module records")

    def test_every_vendor_folder_has_sources_md(self):
        for d in (ROOT / "vendor").iterdir():
            if d.is_dir() and d.name != "__pycache__":
                self.assertTrue((d / "SOURCES.md").exists(), d.name)
