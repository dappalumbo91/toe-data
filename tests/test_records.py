"""Records, rules, conflicts and links carried over from the audited repos."""

import os
import subprocess
import sys
import unittest
from pathlib import Path

from tests.helpers import ROOT, connect
from toedata import labels, store
from toedata.exact import as_text, parse_printed, parse_single

ROLES = {"measured", "definition", "bound", "measured_reference", "accepted_value", "catalog_row", "fit_coefficient",
         "standard_model_value", "review_average"}
RULE_CATEGORIES = {"gate", "tolerance", "freeze", "scoring", "pin", "convention", "policy", "design", "contract"}


class Records(unittest.TestCase):
    def test_record_shape(self):
        seen = set()
        for path, r in store.files("records"):
            with self.subTest(id=r.get("id")):
                self.assertEqual(tuple(r.keys()), store.RECORD_KEYS, path)
                self.assertNotIn(r["id"], seen)
                seen.add(r["id"])
                self.assertEqual(tuple(r["origin"].keys()), store.ORIGIN_KEYS)
                self.assertEqual(r["origin"]["repo"], r["repo"])
                self.assertEqual(path.parent.name, r["repo"])
                self.assertIn(r["role"], ROLES)
                self.assertEqual(r["unc_label_pgi"], labels.record_label(r), "approved label mapping")
                self.assertTrue(r["source"], "every record names its source")
                if r["role"] == "bound":
                    self.assertTrue(r["lower_text"] or r["upper_text"] or r["value_text"])
                else:
                    self.assertTrue(r["value_text"])

    def test_exact_value_is_the_parse_of_the_printed_text(self):
        for r in store.records():
            value, status = (parse_single if r["repo"] == "fsot-coffee" else parse_printed)(r["value_text"])
            if r["value_exact_status"] == "parse_mismatch":
                continue
            self.assertEqual((r["value_exact"], r["value_exact_status"]), (as_text(value), status), r["id"])

    def test_label_mapping_is_the_approved_table(self):
        rows = labels.mapping()
        self.assertTrue(all(r["approved"] == "Approved by Damian, Dec 9, 2026" for r in rows))
        self.assertTrue(all(r["pgi_label"] is None or r["pgi_label"] in labels.ALLOWED_LABELS for r in rows), "only approved labels")
        self.assertEqual(sorted({r["row"] for r in rows}), list(range(1, 34)))
        doc = (ROOT / "docs" / "LABEL_MAPPING.md").read_text(encoding="utf-8")
        self.assertIn("Approved by Damian on Dec 9, 2026", doc)
        for r in rows:
            self.assertIn(f"| {r['row']} |", doc)

    def test_references_predictions_sources_shape(self):
        for kind, keys, table in (("references", store.REFERENCE_KEYS, "reference_manifest"),
                                  ("predictions", store.PREDICTION_KEYS, "prediction_record"),
                                  ("sources", store.SOURCE_KEYS, "source_registry")):
            seen = set()
            for _, r in store.files(kind):
                self.assertEqual(tuple(r.keys()), keys, kind)
                self.assertEqual(tuple(r["origin"].keys()), store.ORIGIN_KEYS)
                self.assertNotIn(r["id"], seen)
                seen.add(r["id"])
                if kind == "references":
                    self.assertTrue(r["url"] or r["download"] or r["doi"] or any("no download URL" in n for n in r["notes"]), r["id"] + ": no way to get the data")
                    self.assertTrue(r["sha256"] or r["hash_check"] in ("content-varies", "not-applicable", "git-commit"), r["id"])
                if kind == "predictions":
                    self.assertTrue(r["engine_pin"] or r["route"], r["id"])
            self.assertEqual(connect().execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0], len(seen))
        recs = {r["id"] for r in store.records()}
        for p in store.predictions():
            self.assertNotIn(p["id"], recs, "a prediction is never a record")

    def test_bulk_prediction_shards(self):
        import json
        import tempfile
        from toedata.build import build_bulk
        main = {p["id"] for p in store.predictions()}
        recs = {r["id"] for r in store.records()}
        seen = set()
        for path, r in store.bulk_files("predictions"):
            self.assertEqual(tuple(r.keys()), store.PREDICTION_KEYS, path)
            self.assertEqual(tuple(r["origin"].keys()), store.ORIGIN_KEYS)
            self.assertTrue(r["engine_pin"] or r["route"], r["id"])
            self.assertNotIn(r["id"], seen)
            self.assertNotIn(r["id"], main)
            self.assertNotIn(r["id"], recs, "a prediction is never a record")
            v, st = parse_printed(r["value_text"])
            self.assertEqual((r["value_exact"], r["value_exact_status"]), (as_text(v), st), r["id"])
            seen.add(r["id"])
        report = json.loads((ROOT / "reports" / "lean_stage3.json").read_text(encoding="utf-8"))
        self.assertEqual(len(seen), report["predictions"]["stored"])
        with tempfile.TemporaryDirectory() as tmp:
            conn = build_bulk(Path(tmp) / "bulk.sqlite")
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM prediction_record").fetchone()[0], len(seen))
            conn.close()

    def test_rules_are_documented_only(self):
        seen = set()
        for _, r in store.files("rules"):
            self.assertEqual(tuple(r.keys()), store.RULE_KEYS)
            self.assertEqual(r["status"], "documented")
            self.assertIn(r["category"], RULE_CATEGORIES)
            self.assertTrue(r["text"].strip())
            self.assertNotIn(r["id"], seen)
            seen.add(r["id"])

    def test_conflicts_are_recorded_not_resolved(self):
        for _, c in store.files("conflicts"):
            self.assertEqual(tuple(c.keys()), store.CONFLICT_KEYS)
            self.assertEqual(c["status"], "recorded")

    def test_links_point_at_existing_rows(self):
        ledger = {m["id"] for m in store.ledger_rows("measurement")}
        recs = {r["id"] for r in store.records()}
        for path in (store.DATA / "links").glob("*.jsonl"):
            for link in store.read_jsonl(path):
                self.assertTrue(set(link["measurements"]) <= ledger, link["key"])
                self.assertTrue(set(link["records"]) <= recs, link["key"])

    def test_xref_report_is_current(self):
        out = subprocess.run([sys.executable, str(ROOT / "tools" / "xref_report.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stdout)

    def test_db_tables_hold_every_row(self):
        conn = connect()
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM record").fetchone()[0], len(store.records()))
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM rule_record").fetchone()[0], len(store.rules()))
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM conflict_record").fetchone()[0], len(store.conflicts()))


@unittest.skipUnless(os.environ.get("TOE_AUDIT_ROOT"), "set TOE_AUDIT_ROOT to the folder of repo clones")
class Origins(unittest.TestCase):
    """Local only: each origin line exists in the named clone, and the printed text is there."""

    def test_origin_lines(self):
        root = Path(os.environ["TOE_AUDIT_ROOT"])
        cache = {}
        for kind in ("records", "rules", "conflicts"):
            for _, r in store.files(kind):
                o = r["origin"]
                path = root / o["repo"] / o["path"]
                if not path.exists():
                    continue
                if path not in cache:
                    cache[path] = path.read_text(encoding="utf-8", errors="replace").splitlines()
                lines = cache[path]
                self.assertTrue(o["line"] is None or 1 <= o["line"] <= len(lines), r["id"])
                if kind == "records" and r["value_text"] and o["line"] and not (r["extra"] or {}).get("origin_note"):
                    window = " ".join(lines[o["line"] - 1:o["line"] + 25]).replace(" ", "")
                    texts = [r["value_text"], (r["extra"] or {}).get("printed")]
                    self.assertTrue(any(t and t.replace(" ", "") in window for t in texts), r["id"])


if __name__ == "__main__":
    unittest.main()
