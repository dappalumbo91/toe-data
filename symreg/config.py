"""Locked settings (safeguard 5). A config is locked by recording its sha256 in configs/LOCK.json before it touches real
data; the runner refuses any config whose bytes no longer match. A change means a new version file plus a LOCK entry with
the reason; old versions stay in the repo and in the report."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCK = HERE / "configs" / "LOCK.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def lock_entries() -> dict:
    return json.loads(LOCK.read_text(encoding="utf-8"))["locked"]


def verify_lock(path: Path) -> str:
    path = Path(path)
    ent = lock_entries().get(path.name)
    if ent is None:
        raise SystemExit(f"{path.name} is not locked in {LOCK}")
    h = sha256(path)
    if h != ent["sha256"]:
        raise SystemExit(f"{path.name} changed after locking ({h} != {ent['sha256']}); make a new version instead")
    return h
