"""Correct the notes of the NuFIT 6.0 without-Super-Kamiokande ledger rows.

Damian, Dec 9, 2026 2:02 PM EST: "In the NuFIT 6.0 ledger notes, the without-Super-Kamiokande rows wrongly say
'with Super-Kamiokande'. Correct the labels to match the source." Table 1 of arXiv:2410.05380 (and v60.tbl-parameters.pdf)
heads those cells "IC19 without SK atmospheric data". Only the note text changes; no value, uncertainty or label.

    python tools/ledger_nufit_labels.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402

OLD = "ordering, with Super-Kamiokande atmospheric data."
NEW = "ordering, without Super-Kamiokande atmospheric data (the IC19 without-SK block of Table 1)."
rows = store.ledger_rows("measurement")
n = 0
for r in rows:
    if r["source_id"] == "nufit-6.0" and r["variant"].startswith("without_SK") and OLD in r["notes"]:
        r["notes"] = r["notes"].replace(OLD, NEW)
        n += 1
by = {}
for r in rows:
    by.setdefault(r["source_id"], []).append(r)
for sid, rs in by.items():
    store.write_jsonl(store.LEDGER / "measurement" / f"{sid}.jsonl", sorted(rs, key=lambda r: r["id"]))
print(n, "rows corrected")
