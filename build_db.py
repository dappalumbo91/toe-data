"""Build toe.sqlite from the JSONL files under data/.

The JSONL files are the source of truth. This script never edits them.

    python build_db.py            rebuild toe.sqlite
    python build_db.py --check    build to a temporary file and fail if it differs from toe.sqlite
    python build_db.py --bulk     build toe_bulk.sqlite (not committed) from the gzip bulk shards (data/**/*.jsonl.gz)

When the pinned FSOT-2.1-Lean hub engine is present at the path named in
lean_anchors.py, rules.verify() re-computes the stored arithmetic as before.
Without it (for example in CI), that replay is skipped and says so.
"""

from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from toedata.build import build, build_bulk  # noqa: E402
from tools.parity import compare, tables  # noqa: E402

DB_PATH = ROOT / "toe.sqlite"


def _verify(conn) -> None:
    try:
        import lean_anchors
    except ImportError as exc:
        print(f"rules.verify skipped: {exc}")
        return
    if not lean_anchors.ENGINE.exists():
        print(f"rules.verify skipped: hub engine not present at {lean_anchors.ENGINE}")
        return
    from rules import verify
    verify(conn)
    print("rules.verify passed")


def summarize(conn) -> None:
    for (name,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
        n = conn.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
        print(f"{name:20s} {n}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--bulk", action="store_true")
    args = ap.parse_args()
    if args.bulk:
        conn = build_bulk(ROOT / "toe_bulk.sqlite")
        print("toe_bulk.sqlite prediction_record", conn.execute("SELECT COUNT(*) FROM prediction_record").fetchone()[0])
        conn.close()
        return 0
    if args.check:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "toe.sqlite"
            conn = build(out)
            conn.close()
            import sqlite3
            names = tables(sqlite3.connect(out))
            diffs, _ = compare(str(out), str(DB_PATH), names)
            diffs += compare(str(DB_PATH), str(out))[0]
        if diffs:
            print("toe.sqlite is out of date with data/:")
            for d in diffs[:20]:
                print("  " + d)
            return 1
        print("toe.sqlite matches data/")
        return 0
    conn = build(DB_PATH)
    try:
        _verify(conn)
        if not args.quiet:
            summarize(conn)
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
