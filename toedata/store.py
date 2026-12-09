"""Read and write the JSONL source of truth."""

from __future__ import annotations

import gzip
import json
from pathlib import Path
from typing import Iterator

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
LEDGER = DATA / "ledger"
RECORDS = DATA / "records"
RULES = DATA / "rules"
CONFLICTS = DATA / "conflicts"
REFERENCES = DATA / "references"
PREDICTIONS = DATA / "predictions"
SOURCES = DATA / "sources"
EXTERNAL = DATA / "external_theories"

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
# Third-party data that is not committed: where it is and how to get the same bytes again.
REFERENCE_KEYS = ("id", "repo", "title", "kind", "source", "doi", "url", "download", "sha256", "size_bytes", "hash_check",
                  "access", "license", "local_path", "used_by", "notes", "origin")
# FSOT engine outputs. Never measurements; compares_to names the record or ledger row it is scored against.
PREDICTION_KEYS = ("id", "repo", "name", "value_text", "value_exact", "value_exact_status", "unit", "engine_pin", "route",
                   "compares_to", "notes", "origin", "extra")
# Where measured values come from (datasets, APIs, literature) as a repo's citation registry lists them.
SOURCE_KEYS = ("id", "repo", "kind", "title", "url", "publisher", "family", "auth", "used_by", "notes", "origin")

# Predictions stated by outside theories (public repos, papers), one row per stated number.
# Printed text, a short quote and a pinned permalink only: no code, no z, no classification.
# toedata.external scores them live against the current measurements (approved by Damian, 2026-12-09).
EXTERNAL_KEYS = ("id", "theory", "candidate", "url", "license", "author_as_shown", "paper", "quantity", "value_text",
                 "value_reading", "value_reading_basis", "value_exact", "value_exact_status", "unit_conversion", "quote",
                 "permalink", "genuineness", "genuineness_basis", "flags", "compares_to", "redistribution", "retrieved",
                 "origin")
GENUINENESS = ("output_claimed", "conditional", "selected_relation", "fit", "input")


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    opener = (lambda: gzip.open(path, "rt", encoding="utf-8")) if path.suffix == ".gz" else (lambda: path.open(encoding="utf-8"))
    with opener() as fh:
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
    text = "".join(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n" for row in rows)
    if path.suffix == ".gz":
        # Compressed shard for bulk tables; mtime=0 and no file name keep the bytes reproducible.
        with path.open("wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=9) as fh:
            fh.write(text.encode("utf-8"))
        return
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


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


def _walk(base: Path, bulk: bool = False) -> Iterator[tuple[Path, dict]]:
    """Plain .jsonl files feed toe.sqlite. Bulk tables live in gzip shards (.jsonl.gz) and feed toe_bulk.sqlite."""
    if not base.exists():
        return
    for path in sorted(base.rglob("*.jsonl.gz" if bulk else "*.jsonl")):
        for row in read_jsonl(path):
            yield path, row


def records() -> list[dict]:
    return [r for _, r in _walk(RECORDS)]


def rules() -> list[dict]:
    return [r for _, r in _walk(RULES)]


def conflicts() -> list[dict]:
    return [r for _, r in _walk(CONFLICTS)]


def references() -> list[dict]:
    return [r for _, r in _walk(REFERENCES)]


def predictions() -> list[dict]:
    return [r for _, r in _walk(PREDICTIONS)]


def bulk_predictions() -> list[dict]:
    """Bulk FSOT computed values (gzip shards). Too large for the committed toe.sqlite; build_db.py --bulk loads them."""
    return [r for _, r in _walk(PREDICTIONS, bulk=True)]


def bulk_files(kind: str = "predictions") -> list[tuple[Path, dict]]:
    return list(_walk({"predictions": PREDICTIONS}[kind], bulk=True))


def external_theories() -> list[dict]:
    return [r for _, r in _walk(EXTERNAL)]


def sources() -> list[dict]:
    return [r for _, r in _walk(SOURCES)]


def files(kind: str) -> list[tuple[Path, dict]]:
    return list(_walk({"records": RECORDS, "rules": RULES, "conflicts": CONFLICTS, "references": REFERENCES,
                       "predictions": PREDICTIONS, "sources": SOURCES, "external_theories": EXTERNAL}[kind]))
