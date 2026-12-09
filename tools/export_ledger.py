"""One-time export of the module-built toe.sqlite (commit c348c89) to JSONL.

    python tools/export_ledger.py path/to/legacy.sqlite

Every table in schema.sql is written row by row in rowid order. measurement is
split by source_id. Each measurement also gets four fields that the old build
did not have: value_exact (parsed from value_text), value_exact_status,
unc_label_source (the ledger's own label, copied from confidence) and
unc_label_pgi (left empty here; tools/apply_labels.py fills it from the approved mapping).
"""

from __future__ import annotations

import json
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402
from toedata.exact import agrees, as_text, parse_printed  # noqa: E402


def main(src: str) -> None:
    conn = sqlite3.connect(f"file:{src}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    names = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY rowid")]
    store.LEDGER.mkdir(parents=True, exist_ok=True)
    (store.LEDGER / "TABLES.json").write_text(json.dumps(names, indent=1) + "\n", encoding="utf-8")
    stats = defaultdict(int)
    for t in names:
        rows = [dict(r) for r in conn.execute(f'SELECT * FROM "{t}" ORDER BY rowid')]
        if t != "measurement":
            store.write_jsonl(store.LEDGER / f"{t}.jsonl", rows)
            continue
        parts = defaultdict(list)
        for r in rows:
            value, status = parse_printed(r["value_text"])
            if value is not None and r["value_real"] is not None and not agrees(value, r["value_real"]):
                value, status = None, "parse_mismatch"
            stats[status] += 1
            r.update(value_exact=as_text(value), value_exact_status=status,
                     unc_label_source=r["confidence"], unc_label_pgi=None)
            parts[r["source_id"]].append(r)
        for source_id, part in parts.items():
            store.write_jsonl(store.LEDGER / "measurement" / f"{source_id}.jsonl", part)
    print(dict(stats))


if __name__ == "__main__":
    main(sys.argv[1])
