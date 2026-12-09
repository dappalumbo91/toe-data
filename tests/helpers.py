from __future__ import annotations

import sqlite3
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from toedata.build import build  # noqa: E402

_TMP = tempfile.TemporaryDirectory()


@lru_cache(maxsize=1)
def built() -> Path:
    out = Path(_TMP.name) / "toe.sqlite"
    build(out).close()
    return out


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(f"file:{built()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn
