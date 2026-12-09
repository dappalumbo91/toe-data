"""The JSONL tree builds a database whose content matches the committed toe.sqlite."""

import sqlite3
import unittest

from tests.helpers import ROOT, built, connect
from tools.parity import compare, tables
from toedata import labels, store


class Ledger(unittest.TestCase):
    def test_committed_db_matches_jsonl(self):
        out = built()
        diffs, _ = compare(str(out), str(ROOT / "toe.sqlite"), tables(sqlite3.connect(out)))
        diffs += compare(str(ROOT / "toe.sqlite"), str(out))[0]
        self.assertEqual(diffs, [], "run python build_db.py")

    def test_foreign_keys(self):
        self.assertEqual(connect().execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_ids_unique_and_tables_listed(self):
        listed = store.ledger_tables()
        for t in listed:
            rows = store.ledger_rows(t)
            if rows and "id" in rows[0]:
                ids = [r["id"] for r in rows]
                self.assertEqual(len(ids), len(set(ids)), t)
        files = {p.stem for p in store.LEDGER.glob("*.jsonl")} | {p.name for p in store.LEDGER.iterdir() if p.is_dir()}
        self.assertEqual(files, set(listed))

    def test_measurement_labels_kept_and_mapping_not_applied(self):
        for r in store.ledger_rows("measurement"):
            self.assertEqual(r["unc_label_source"], r["confidence"])
            self.assertEqual(r["unc_label_pgi"], labels.ledger_label(r), r["id"])

    def test_disagreements_stay_side_by_side(self):
        conn = connect()
        h0 = conn.execute("SELECT COUNT(*) FROM measurement WHERE quantity = 'H0'").fetchone()[0]
        self.assertGreaterEqual(h0, 5)


if __name__ == "__main__":
    unittest.main()
