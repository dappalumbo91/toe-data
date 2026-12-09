"""The vendored FSOT-2.1-Lean engine files are byte-for-byte what PROVENANCE.json records."""

import hashlib
import json
import unittest

from tests.helpers import ROOT

TREE = ROOT / "engine" / "FSOT-2.1-Lean"
AUTHORITY_AEB2AD = "aeb2adad6e80f487772c5df90a2e3dda71624ab831a6a83b94ab471ac9aac170"


class EnginePin(unittest.TestCase):
    def test_files_match_provenance(self):
        prov = json.loads((TREE / "PROVENANCE.json").read_text(encoding="utf-8"))
        self.assertEqual(len(prov["origin_commit"]), 40)
        for rel, digest in prov["files_sha256"].items():
            self.assertEqual(hashlib.sha256((TREE / rel).read_bytes()).hexdigest(), digest, rel)

    def test_engine_is_the_authority_edition(self):
        prov = json.loads((TREE / "PROVENANCE.json").read_text(encoding="utf-8"))
        self.assertEqual(prov["files_sha256"]["vendor/fsot_compute.py"], AUTHORITY_AEB2AD)
        import lean_anchors
        self.assertEqual(lean_anchors.ENGINE_SHA256, AUTHORITY_AEB2AD)


if __name__ == "__main__":
    unittest.main()
