"""Write the approved mapped label (unc_label_pgi) into the ledger measurements and records.

    python tools/apply_labels.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import labels, store  # noqa: E402


def main() -> None:
    n = 0
    for path in sorted((store.DATA / "ledger" / "measurement").glob("*.jsonl")):
        rows = store.read_jsonl(path)
        for m in rows:
            m["unc_label_pgi"] = labels.ledger_label(m)
            n += m["unc_label_pgi"] is not None
        store.write_jsonl(path, rows)
    k = 0
    for path in sorted(store.RECORDS.glob("*/*.jsonl")):
        rows = store.read_jsonl(path)
        for r in rows:
            r["unc_label_pgi"] = labels.record_label(r)
            k += r["unc_label_pgi"] is not None
        store.write_jsonl(path, rows)
    print(n, "ledger measurements and", k, "records carry a mapped label")


if __name__ == "__main__":
    main()
