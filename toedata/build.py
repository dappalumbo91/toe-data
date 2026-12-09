"""Build toe.sqlite from the JSONL source of truth."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from . import store
from .exact import STATUSES

EXTRA_MEASUREMENT_KEYS = ("value_exact", "value_exact_status", "unc_label_source", "unc_label_pgi")


def _insert(conn: sqlite3.Connection, table: str, rows: list[dict]) -> None:
    if not rows:
        return
    cols = list(rows[0].keys())
    sql = f'INSERT INTO "{table}" ({", ".join(chr(34) + c + chr(34) for c in cols)}) VALUES ({", ".join("?" for _ in cols)})'
    data = []
    for r in rows:
        if list(r.keys()) != cols:
            raise SystemExit(f"{table}: column order differs in row {r.get('id')!r}")
        data.append([r[c] for c in cols])
    conn.executemany(sql, data)


def _j(value) -> str | None:
    if value is None or value == [] or value == {}:
        return None
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def _plain(rows: list[dict]) -> list[dict]:
    out = []
    for r in rows:
        o = r["origin"]
        row = {k: (_j(v) if isinstance(v, (list, dict)) else v) for k, v in r.items() if k != "origin"}
        row.update(origin_repo=o["repo"], origin_commit=o["commit"], origin_path=o["path"], origin_line=o["line"])
        out.append(row)
    out.sort(key=lambda x: x["id"])
    return out


def build_bulk(db_path: Path) -> sqlite3.Connection:
    """toe_bulk.sqlite: the bulk prediction shards in the same prediction_record table layout. Not committed."""
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    conn.executescript((store.ROOT / "schema_records.sql").read_text(encoding="utf-8"))
    _insert(conn, "prediction_record", _plain(store.bulk_predictions()))
    conn.commit()
    return conn


def build(db_path: Path) -> sqlite3.Connection:
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = OFF")
    schema = (store.ROOT / "schema.sql").read_text(encoding="utf-8")
    conn.executescript(schema.replace("PRAGMA foreign_keys = ON;", ""))
    conn.executescript((store.ROOT / "schema_records.sql").read_text(encoding="utf-8"))
    exact_rows = []
    for table in store.ledger_tables():
        rows = store.ledger_rows(table)
        if table == "measurement":
            plain = []
            for r in rows:
                if r["value_exact_status"] not in STATUSES:
                    raise SystemExit(f"measurement {r['id']}: status {r['value_exact_status']}")
                exact_rows.append({"measurement_id": r["id"], **{k: r[k] for k in EXTRA_MEASUREMENT_KEYS}})
                plain.append({k: v for k, v in r.items() if k not in EXTRA_MEASUREMENT_KEYS})
            rows = plain
        _insert(conn, table, rows)
    _insert(conn, "measurement_exact", exact_rows)
    recs = []
    for r in store.records():
        o = r["origin"]
        row = {k: r[k] for k in store.RECORD_KEYS if k not in ("origin", "notes", "extra")}
        row.update(notes=_j(r["notes"]), extra=_j(r["extra"]), origin_repo=o["repo"], origin_commit=o["commit"],
                   origin_path=o["path"], origin_line=o["line"])
        recs.append(row)
    recs.sort(key=lambda x: x["id"])
    _insert(conn, "record", recs)
    for table, rows in (("rule_record", store.rules()), ("conflict_record", store.conflicts())):
        out = []
        for r in rows:
            o = r["origin"]
            row = {k: (_j(r[k]) if k == "involves" else r[k]) for k in r if k != "origin"}
            row.update(origin_repo=o["repo"], origin_commit=o["commit"], origin_path=o["path"], origin_line=o["line"])
            out.append(row)
        out.sort(key=lambda x: x["id"])
        _insert(conn, table, out)
    for table, rows in (("reference_manifest", store.references()), ("prediction_record", store.predictions()),
                        ("source_registry", store.sources())):
        out = []
        for r in rows:
            o = r["origin"]
            row = {k: (_j(v) if isinstance(v, (list, dict)) else v) for k, v in r.items() if k != "origin"}
            row.update(origin_repo=o["repo"], origin_commit=o["commit"], origin_path=o["path"], origin_line=o["line"])
            out.append(row)
        out.sort(key=lambda x: x["id"])
        _insert(conn, table, out)
    ext = _plain(store.external_theories())
    _insert(conn, "external_theory", ext)
    _insert(conn, "external_theory_match", [
        {"theory_row": r["id"], "ord": i, "ref": ref,
         "measurement_id": int(ref.split(":", 1)[1]) if ref.startswith("measurement:") else None,
         "record_id": ref.split(":", 1)[1] if ref.startswith("record:") else None}
        for r in sorted(store.external_theories(), key=lambda x: x["id"]) for i, ref in enumerate(r["compares_to"])])
    from . import labels
    _insert(conn, "table_label", labels.table_labels())
    bad = conn.execute("PRAGMA foreign_key_check").fetchall()
    if bad:
        raise SystemExit(f"foreign key check failed: {[tuple(b) for b in bad[:5]]}")
    conn.commit()
    return conn
