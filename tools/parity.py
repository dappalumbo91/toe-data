"""Compare two SQLite ledgers table by table and row by row (values and storage types).

    python tools/parity.py A.sqlite B.sqlite [--tables-from A] [--report out.md]
"""

from __future__ import annotations

import argparse
import sqlite3
import sys


def tables(conn: sqlite3.Connection) -> list[str]:
    return [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY rowid")]


def views(conn: sqlite3.Connection) -> dict[str, str]:
    return {r[0]: r[1] for r in conn.execute("SELECT name, sql FROM sqlite_master WHERE type IN ('view','index') AND sql IS NOT NULL")}


def rows(conn: sqlite3.Connection, table: str, cols: list[str]) -> list[tuple]:
    sel = ", ".join(f'"{c}", typeof("{c}")' for c in cols)
    return conn.execute(f'SELECT {sel} FROM "{table}" ORDER BY rowid').fetchall()


def compare(a_path: str, b_path: str, only: list[str] | None = None) -> tuple[list[str], list[tuple[str, int, int]]]:
    a = sqlite3.connect(f"file:{a_path}?mode=ro", uri=True)
    b = sqlite3.connect(f"file:{b_path}?mode=ro", uri=True)
    diffs: list[str] = []
    counts: list[tuple[str, int, int]] = []
    names = only or tables(a)
    b_tables = set(tables(b))
    for t in names:
        if t not in b_tables:
            diffs.append(f"{t}: missing in B")
            continue
        ca = [r[1] for r in a.execute(f'PRAGMA table_info("{t}")')]
        cb = [r[1] for r in b.execute(f'PRAGMA table_info("{t}")')]
        if ca != cb:
            diffs.append(f"{t}: columns differ {ca} vs {cb}")
            continue
        ra, rb = rows(a, t, ca), rows(b, t, cb)
        counts.append((t, len(ra), len(rb)))
        if len(ra) != len(rb):
            diffs.append(f"{t}: {len(ra)} rows vs {len(rb)}")
        for i, (x, y) in enumerate(zip(ra, rb)):
            if x != y:
                diffs.append(f"{t}: row {i + 1} differs: {x[:6]} vs {y[:6]}")
                if len(diffs) > 50:
                    return diffs, counts
    va, vb = views(a), views(b)
    for name, sql in va.items():
        if vb.get(name) != sql:
            diffs.append(f"view/index {name}: SQL differs or missing")
            continue
        if not sql.upper().startswith("CREATE VIEW"):
            continue
        xa = a.execute(f'SELECT * FROM "{name}"').fetchall()
        xb = b.execute(f'SELECT * FROM "{name}"').fetchall()
        counts.append((f"view {name}", len(xa), len(xb)))
        if sorted(map(repr, xa)) != sorted(map(repr, xb)):
            diffs.append(f"view {name}: output differs")
    return diffs, counts


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--report")
    args = ap.parse_args()
    diffs, counts = compare(args.a, args.b)
    lines = ["| table | rows A | rows B |", "|---|---:|---:|"] + [f"| {t} | {x} | {y} |" for t, x, y in counts]
    lines += ["", f"Row-by-row value and storage-type differences: {len(diffs)}"] + [f"- {d}" for d in diffs]
    text = "\n".join(lines)
    if args.report:
        open(args.report, "w", encoding="utf-8").write(text + "\n")
    print(text)
    return 1 if diffs else 0


if __name__ == "__main__":
    sys.exit(main())
