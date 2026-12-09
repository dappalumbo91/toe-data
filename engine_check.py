"""Run rules.verify on a fresh build, against the pinned FSOT engine.

    python engine_check.py            strict: exit 1 if rules.verify fails
    FSOT_LEAN_HUB=<checkout> ...      use a FSOT-2.1-Lean checkout instead of engine/

The ledger already stores math_rule and math_check rows, so they are set aside
before verify() recomputes them. verify() is not changed. It stops at its first
failure. On a failure this script prints a second, diagnostic pass that records
each failed check and keeps going, so the whole list is visible. That pass
changes no tolerance. A tolerance or expected value is never edited here.
"""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import lean_anchors  # noqa: E402
import rules  # noqa: E402
from toedata.build import build  # noqa: E402


def _fresh(tmp: Path):
    conn = build(tmp / "toe.sqlite")
    stored_rules = [tuple(r) for r in conn.execute("SELECT * FROM math_rule ORDER BY id")]
    stored_checks = [tuple(r) for r in conn.execute("SELECT * FROM math_check ORDER BY id")]
    conn.execute("DELETE FROM math_check")
    conn.execute("DELETE FROM math_rule")
    return conn, stored_rules, stored_checks


def engine_report() -> None:
    hub = lean_anchors.HUB
    print(f"engine tree: {hub}")
    print(f"engine file: {lean_anchors.ENGINE} sha256 {hashlib.sha256(lean_anchors.ENGINE.read_bytes()).hexdigest()}")
    print(f"engine pin : {lean_anchors.ENGINE_SHA256}")
    prov = hub / "PROVENANCE.json"
    if prov.exists():
        p = json.loads(prov.read_text(encoding="utf-8"))
        print(f"origin     : {p['origin_repo']}@{p['origin_commit']}")


def main() -> int:
    engine_report()
    with tempfile.TemporaryDirectory() as tmp:
        conn, stored_rules, stored_checks = _fresh(Path(tmp))
        try:
            rules.verify(conn)
        except (SystemExit, Exception) as exc:  # verify() raises SystemExit through rules._fail
            print(f"rules.verify FAILED: {exc!r}")
            conn.close()
            return _diagnose(Path(tmp))
        new_rules = [tuple(r) for r in conn.execute("SELECT * FROM math_rule ORDER BY id")]
        new_checks = [tuple(r) for r in conn.execute("SELECT * FROM math_check ORDER BY id")]
        conn.close()
    print(f"rules.verify passed: {len(new_checks)} checks hold")
    bad = 0
    if new_rules != stored_rules:
        print("math_rule differs from data/ledger/math_rule.jsonl")
        bad = 1
    if new_checks != stored_checks:
        print("math_check recomputed here differs from data/ledger/math_check.jsonl:")
        old = {r[0]: r for r in stored_checks}
        for r in new_checks:
            if old.get(r[0]) != r:
                print(f"  {r[0]}: ledger {old.get(r[0])} fresh {r}")
        for k in old.keys() - {r[0] for r in new_checks}:
            print(f"  {k}: in ledger, not recomputed")
        bad = 1
    else:
        print("math_check recomputed here equals data/ledger/math_check.jsonl")
    return bad


def _diagnose(tmp: Path) -> int:
    print("--- diagnostic pass: every failing check, nothing adjusted ---")
    failures: list[str] = []
    real_fail = rules._fail
    rules._fail = failures.append
    (tmp / "diag").mkdir()
    conn, _, _ = _fresh(tmp / "diag")
    stop = None
    try:
        rules.verify(conn)
    except (SystemExit, Exception) as exc:
        stop = repr(exc)
    finally:
        rules._fail = real_fail
        conn.close()
    for i, f in enumerate(failures, 1):
        print(f"  {i}. {f}")
    if stop:
        print(f"  stopped by: {stop}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
