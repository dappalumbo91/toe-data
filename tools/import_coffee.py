"""Import fsot-coffee ALL_MEASUREMENTS.csv (private repo; Damian approved including its data).

Every row is a record with its printed value, uncertainty and uncertainty type
kept verbatim. Only a cell that is one plain number gets an exact fraction
(toedata.exact.parse_single). Rows with an empty value cell are listed in
reports/skipped_fsot-coffee.md.

    python tools/import_coffee.py /workspace/toe-audit/fsot-coffee
"""

from __future__ import annotations

import csv
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import labels, store  # noqa: E402
from toedata.exact import as_text, parse_single  # noqa: E402

REPO = "fsot-coffee"
REL = "ALL_MEASUREMENTS.csv"


def main(root_arg: str) -> None:
    root = Path(root_arg)
    commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    recs, skipped = [], []
    with open(root / REL, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        start = 2
        for row in reader:
            line, start = start, reader.line_num + 1
            if not row["value"].strip():
                skipped.append(f"{REL}:{line} {row['id']} {row['quantity']}: value cell is empty")
                continue
            if not row["citation"].strip():
                skipped.append(f"{REL}:{line} {row['id']} {row['quantity']}: no citation")
                continue
            value, status = parse_single(row["value"])
            r = {k: None for k in store.RECORD_KEYS}
            r.update(id=f"coffee.{row['id']}", repo=REPO, name=row["quantity"], value_text=row["value"],
                     value_exact=as_text(value), value_exact_status=status, unc_text=row["uncertainty"] or None,
                     unc_label_source=row["uncertainty_type"], unit=row["unit"] or None, role="measured",
                     source=row["citation"], locator=row["page_table_figure"] or None, redistribution="committed",
                     notes=[row["notes"]] if row["notes"] else [],
                     origin={"repo": REPO, "commit": commit, "path": REL, "line": line},
                     extra={k: row[k] for k in ("stage", "n", "species_cultivar", "conditions", "measurement_method", "source_file") if row[k]})
            r["unc_label_pgi"] = labels.record_label(r)
            recs.append({k: r[k] for k in store.RECORD_KEYS})
    assert len({r["id"] for r in recs}) == len(recs)
    store.write_jsonl(store.RECORDS / REPO / "all_measurements.jsonl", recs)
    (store.ROOT / "reports" / f"skipped_{REPO}.md").write_text(
        f"# Rows not imported from {REPO}@{commit[:7]}:{REL}\n\n" + "\n".join(f"- {s}" for s in skipped) + "\n", encoding="utf-8")
    print(len(recs), "records,", len(skipped), "skipped")
    print(Counter(r["value_exact_status"] for r in recs))
    print(Counter((r["unc_label_source"], r["unc_label_pgi"]) for r in recs))


if __name__ == "__main__":
    main(sys.argv[1])
