"""Read and write the JSONL source of truth."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterator

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LEDGER = DATA / "ledger"
RECORDS = DATA / "records"
RULES = DATA / "rules"
CONFLICTS = DATA / "conflicts"

RECORD_KEYS = (
    "id", "repo", "observable", "name", "symbol", "value_text", "value_exact", "value_exact_status",
    "unc_text", "unc_lower_text", "systematic_text", "systematic_lower_text",
    "unc_label_source", "unc_label_pgi", "unit", "limit_kind", "lower_text", "upper_text",
    "role", "source", "edition", "locator", "url", "retrieved_from", "retrieved", "redistribution",
    "notes", "origin", "extra",
)
RULE_KEYS = ("id", "repo", "category", "title", "text", "status", "origin")
CONFLICT_KEYS = ("id", "title", "text", "status", "involves", "origin")
ORIGIN_KEYS = ("repo", "commit", "path", "line")


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            line = line.rstrip("\n")
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{n}: {exc}") from exc
    return rows


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")


def ledger_tables() -> list[str]:
    return json.loads((LEDGER / "TABLES.json").read_text(encoding="utf-8"))


def ledger_rows(table: str) -> list[dict]:
    single = LEDGER / f"{table}.jsonl"
    if single.exists():
        return read_jsonl(single)
    rows: list[dict] = []
    for part in sorted((LEDGER / table).glob("*.jsonl")):
        rows.extend(read_jsonl(part))
    rows.sort(key=lambda r: r["id"])
    return rows


def _walk(base: Path) -> Iterator[tuple[Path, dict]]:
    if not base.exists():
        return
    for path in sorted(base.rglob("*.jsonl")):
        for row in read_jsonl(path):
            yield path, row


def records() -> list[dict]:
    return [r for _, r in _walk(RECORDS)]


def rules() -> list[dict]:
    return [r for _, r in _walk(RULES)]


def conflicts() -> list[dict]:
    return [r for _, r in _walk(CONFLICTS)]


def files(kind: str) -> list[tuple[Path, dict]]:
    return list(_walk({"records": RECORDS, "rules": RULES, "conflicts": CONFLICTS}[kind]))
