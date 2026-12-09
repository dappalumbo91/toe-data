"""toedata: stdlib loader for the toe-data ledger.

The JSONL files under data/ are the source of truth. toe.sqlite is built from
them by build_db.py. Values are exact fractions parsed from the printed text.

    import toedata
    rec = toedata.get("pgi.codata2022.delta_nu_cs")
    toedata.value(rec)            # Fraction or None
    toedata.by_observable("H0")   # every record and measurement on H0, side by side
"""

from __future__ import annotations

import sqlite3
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

from . import store
from .exact import parse_printed

__all__ = ["records", "rules", "conflicts", "measurements", "get", "value", "by_observable",
           "by_repo", "connect", "parse_printed", "DB_PATH"]

DB_PATH = store.ROOT / "toe.sqlite"


@lru_cache(maxsize=1)
def records() -> tuple[dict, ...]:
    return tuple(store.records())


@lru_cache(maxsize=1)
def rules() -> tuple[dict, ...]:
    return tuple(store.rules())


@lru_cache(maxsize=1)
def conflicts() -> tuple[dict, ...]:
    return tuple(store.conflicts())


@lru_cache(maxsize=1)
def measurements() -> tuple[dict, ...]:
    return tuple(store.ledger_rows("measurement"))


@lru_cache(maxsize=1)
def _index() -> dict[str, dict]:
    return {r["id"]: r for r in records()}


def get(record_id: str) -> dict:
    return _index()[record_id]


def value(rec: dict) -> Fraction | None:
    """Exact central value, or None when the print has no single value (truncated, empty)."""
    text = rec.get("value_exact")
    return Fraction(text) if text else None


def by_observable(observable: str) -> list[dict]:
    out = [r for r in records() if r.get("observable") == observable]
    out += [m for m in measurements() if m.get("observable_id") == observable]
    return out


def by_repo(repo: str) -> list[dict]:
    return [r for r in records() if r["origin"]["repo"] == repo]


def connect(path: Path | str | None = None) -> sqlite3.Connection:
    conn = sqlite3.connect(f"file:{path or DB_PATH}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn
