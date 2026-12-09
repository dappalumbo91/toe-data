"""Store the Delta m^2_3l leaf under the Delta m^2_32 reading (approved by Damian Dec 9, 2026, 2:42 PM EST).

The pinned engine's atmospheric splitting (engine name dm2_31_abs) is read as Delta m^2_32, so the leaf compared
with NuFIT's Delta m^2_3l (= Delta m^2_31 for normal ordering, NuFIT 6.0 Table 1 caption) is
Delta m^2_32 + the engine's own Delta m^2_21. lean_more.py carries the leaf on the inside list. This tool:
  * adds the stored prediction (id 33) from a fresh replay of the pinned engine,
  * refreshes hypothesis 9 (flavor) assumption/notes text from the same replay,
  * rewrites math_rule.jsonl and math_check.jsonl from a fresh rules.verify run.
The engine and the FSOT-2.1-Lean repo are not touched. Idempotent.
"""
from __future__ import annotations

import sqlite3
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

from toedata import store  # noqa: E402

PIN = "aeb2adad6e80f487772c5df90a2e3dda71624ab831a6a83b94ab471ac9aac170"


def main() -> None:
    import lean_more
    conn = sqlite3.connect(ROOT / "toe.sqlite")
    conn.row_factory = sqlite3.Row
    packed = lean_more.bundle(conn)
    conn.close()
    leaf = next(p for p in packed["predictions"] if p["observable_id"] == "dm2_3l")
    flavor = next(h for h in packed["hypotheses"] if h["key"] == "flavor")

    pp = store.LEDGER / "prediction.jsonl"
    preds = store.read_jsonl(pp)
    row = {
        "id": 33, "run_id": 1, "observable_id": "dm2_3l", "measurement_id": 395, "value_real": leaf["value"],
        "expression": leaf["expression"],
        "notes": ("Engine output of the pinned FSOT-2.1-Lean engine (AEB2AD, sha256 " + PIN + ", engine/FSOT-2.1-Lean). "
                  "The engine's atmospheric splitting (engine name dm2_31_abs, (G_Catalan*SUCTION)^3*(1+(POOF*SUCTION)^2)) "
                  "is read as Delta m^2_32 and the engine's Delta m^2_21 ((POOF*G_Catalan*P_new)^3) is added, giving "
                  "Delta m^2_31, which NuFIT defines as Delta m^2_3l for normal ordering (NuFIT 6.0, JHEP 12 (2024) 216, "
                  f"Table 1 caption). z = {leaf['z']:+.4f} against NuFIT 6.1 +2.511 +0.021 -0.020 x 10^-3 eV^2 (IC24 with SK, NO). "
                  "Approved by Damian Dec 9, 2026 (2:42 PM EST). Look-elsewhere caveat: the Delta m^2_32 reading was chosen "
                  "after the data were seen; the engine name dm2_31_abs is left as is."),
        "hypothesis_id": 9,
    }
    keys = list(preds[0].keys())
    row = {k: row[k] for k in keys}
    preds = [p for p in preds if p["id"] != 33] + [row]
    store.write_jsonl(pp, preds)

    hp = store.LEDGER / "hypothesis.jsonl"
    hyps = store.read_jsonl(hp)
    for h in hyps:
        if h["name"] == flavor["name"]:
            h["assumption_used"] = flavor["assumption_used"]
            h["notes"] = flavor["notes"]
    store.write_jsonl(hp, hyps)

    from toedata.build import build
    import rules
    with tempfile.TemporaryDirectory() as tmp:
        c = build(Path(tmp) / "toe.sqlite")
        c.row_factory = sqlite3.Row
        c.execute("DELETE FROM math_check")
        c.execute("DELETE FROM math_rule")
        rules.verify(c)
        for table in ("math_rule", "math_check"):
            old = store.read_jsonl(store.LEDGER / f"{table}.jsonl")
            okeys = list(old[0].keys())
            fresh = {r["id"]: {k: r[k] for k in okeys} for r in (dict(x) for x in c.execute(f"SELECT * FROM {table}"))}
            ordered = [fresh.pop(o["id"]) for o in old if o["id"] in fresh] + sorted(fresh.values(), key=lambda r: r["id"])
            store.write_jsonl(store.LEDGER / f"{table}.jsonl", ordered)
        c.close()
    print(f"stored prediction 33 dm2_3l = {leaf['value']!r} (z {leaf['z']:+.4f}); hypothesis 9 text, math_rule, math_check refreshed")


if __name__ == "__main__":
    main()
