"""Audit payload for the dashboard's Audit page (read-only).

Everything shown is read from toe.sqlite, data/ and the generated reports; nothing is recomputed or scored here.
    python dashboard/audit.py --export DIR   write DIR/audit.html, audit.js, audit.css and audit.json (static copy)
"""
from __future__ import annotations

import json
import shutil
import sqlite3
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
STATIC = Path(__file__).resolve().parent / "static"
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))


def _json(path: Path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def _jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def table_counts() -> dict[str, int]:
    uri = "file:///" + quote((ROOT / "toe.sqlite").resolve().as_posix(), safe="/:") + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        names = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
        return {n: conn.execute(f'SELECT COUNT(*) FROM "{n}"').fetchone()[0] for n in names}
    finally:
        conn.close()


def side_by_side() -> list[dict]:
    """Cross-reference keys whose linked prints differ, every member side by side (as in reports/xref.md)."""
    from toedata import store
    import xref_report as xr
    ledger = {m["id"]: m for m in store.ledger_rows("measurement")}
    recs = {r["id"]: r for r in store.records()}
    merged: dict[str, dict] = {}
    for path in sorted((store.DATA / "links").glob("*.jsonl")):
        for l in store.read_jsonl(path):
            m = merged.setdefault(l["key"], {"measurements": [], "records": [], "basis": []})
            m["measurements"] += [x for x in l["measurements"] if x not in m["measurements"]]
            m["records"] += [x for x in l["records"] if x not in m["records"]]
            if l["basis"] not in m["basis"]:
                m["basis"].append(l["basis"])
    out = []
    for key, link in sorted(merged.items()):
        rows = xr.members(link, ledger, recs)
        if xr.classify(rows) == "values differ":
            out.append({"key": key, "basis": "; ".join(link["basis"]),
                        "members": [{k: r[k] for k in ("who", "value_text", "unc", "unit", "label", "where")} for r in rows]})
    return out


def payload() -> dict:
    trace = _json(ROOT / "reports" / "system_trace.json") or {}
    conflicts = []
    for path in sorted((ROOT / "data" / "conflicts").glob("*.jsonl")):
        for c in _jsonl(path):
            conflicts.append({"id": c["id"], "title": c.get("title"), "file": path.name, "text": (c.get("text") or "")[:600]})
    discards = []
    for d in _jsonl(ROOT / "reports" / "discarded.jsonl"):
        o = d.get("origin") or {}
        discards.append({"id": d["id"], "layer": d.get("layer", "record"), "group": d.get("group"), "value_text": d.get("value_text"),
                         "unc_text": d.get("unc_text"), "unit": d.get("unit"), "source": d.get("source_as_recorded"),
                         "where": f"{o.get('repo')}@{str(o.get('commit') or '')[:7]}:{o.get('path')}", "reason": d.get("reason"),
                         "kept_instead": d.get("kept_instead"), "discarded_on": d.get("discarded_on")})
    return {
        "head": trace.get("head"),
        "counts": {"tables": table_counts(), "records_by_repo": (trace.get("records") or {}).get("by_repo", {}),
                   "stages": {k: trace.get(k) for k in ("sources", "records", "links", "ledger", "solutions", "predictions", "engine_replay")}},
        "label_mapping": _jsonl(ROOT / "data" / "label_mapping.jsonl"),
        "side_by_side": side_by_side(),
        "conflicts": conflicts,
        "discards": discards,
        "residuals": _json(ROOT / "reports" / "residuals.json"),
        "trace": {"issues": trace.get("issues", []), "rules_verify": trace.get("rules_verify"),
                  "markdown": (ROOT / "reports" / "system_trace.md").read_text(encoding="utf-8") if (ROOT / "reports" / "system_trace.md").exists() else ""},
    }


def export(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for name in ("audit.html", "audit.js", "audit.css"):
        shutil.copy(STATIC / name, out / name)
    (out / "audit.json").write_text(json.dumps(payload(), ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--export":
        export(Path(sys.argv[2]))
    else:
        print(json.dumps(payload(), ensure_ascii=False, indent=1)[:2000])
