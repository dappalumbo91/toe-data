"""The NuFIT 6.1 ledger rows are the cells of the committed official table, and nothing active still prints NuFIT 6.0."""
import csv
import hashlib
import re
import unittest
from pathlib import Path

from toedata import store

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "vendor" / "nufit-6.1"
ORDER = ["sin2_12", "sin2_23", "sin2_13", "delta_cp", "dm2_21", "dm2_3l"]
VARIANTS = [("with_SK_NO", "IC24 with SK", "NO"), ("with_SK_IO", "IC24 with SK", "IO"), ("without_SK_NO", "IC23 without SK", "NO"), ("without_SK_IO", "IC23 without SK", "IO")]


class NuFit61(unittest.TestCase):
    def test_pdf_checksum(self):
        self.assertEqual(hashlib.sha256((V / "v61.tbl-parameters.pdf").read_bytes()).hexdigest(), "a22a4538894dd911f0988831c8a857fc3d3b405806e0ccaa25a4b5d3458bcc61")

    def test_transcription_numbers_are_in_the_extracted_table(self):
        text = (V / "v61.tbl-parameters.txt").read_text(encoding="utf-8")
        tok = set(re.findall(r"[+−]?\d+\.?\d*", text))
        tok |= {t.lstrip("+−") for t in tok}
        for row in csv.DictReader((V / "v61_table_transcription.tsv").open(encoding="utf-8"), delimiter="\t"):
            for k in ("bfp", "plus_1sigma", "minus_1sigma", "range_3sigma_low", "range_3sigma_high"):
                self.assertIn(row[k].lstrip("+−"), tok, (row["block"], row["ordering"], row["quantity"], k))

    def test_ledger_rows_are_the_table_cells(self):
        tsv = {(r["block"], r["ordering"], r["quantity"]): r for r in csv.DictReader((V / "v61_table_transcription.tsv").open(encoding="utf-8"), delimiter="\t")}
        by = {m["id"]: m for m in store.ledger_rows("measurement")}
        for qi, q in enumerate(ORDER):
            for vi, (variant, block, ordering) in enumerate(VARIANTS):
                m = by[375 + 4 * qi + vi]
                t = tsv[(block, ordering, q)]
                self.assertEqual((m["observable_id"], m["variant"], m["source_id"]), (q, variant, "nufit-6.1"))
                for k in ("bfp", "plus_1sigma", "minus_1sigma"):
                    self.assertIn(t[k].lstrip("+−"), m["value_text"], (m["id"], k))
                self.assertEqual(m["use_for_dial"], 1 if variant == "with_SK_NO" else 0)
        self.assertEqual(sum(1 for m in by.values() if m["source_id"].startswith("nufit")), 24)

    def test_no_active_nufit_60_print(self):
        self.assertFalse([m["id"] for m in store.ledger_rows("measurement") if m["source_id"] == "nufit-6.0"])
        self.assertFalse([r["id"] for r in store.records() if r["id"].startswith("pgi.nufit60.") and r["id"] != "pgi.nufit60.jcp_max"])
        self.assertFalse([s for s in store.ledger_rows("source") if s["id"] == "nufit-6.0"])


if __name__ == "__main__":
    unittest.main()
