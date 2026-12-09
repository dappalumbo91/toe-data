"""Reporting-only residual table: FSOT predictions against the kept measurements, before vs after the Dec 9, 2026 sift.

Nothing here scores, gates or stores. z uses the ledger's existing side rule (rules.py rule 4, "score-side"):
z = (predicted - center) / unc_plus above the center, / unc_minus below. |z| <= 1 is "inside".

Three tables:
  A. engine leaves: lean_more.bundle() replayed against the pinned FSOT-2.1-Lean engine, on the old database
     (toe-data 3da930e, before the sift and the PDG 2026 ledger update) and on the current toe.sqlite. Needs the hub engine;
     set FSOT_LEAN_HUB to a checkout whose vendor/fsot_compute.py has the pinned SHA-256. lean_more's own
     "z moved"/"left the bar" stops are collected as notes here instead of stopping the replay; lean_more.py is not changed.
  B. the ledger prediction table (v_score) on the old and the new database.
  C. the predictions store: every prediction with a numeric value and a compares_to record that has a value and an
     uncertainty, against the record it compared to before (the discarded one, if it moved) and the one it compares to now.

    FSOT_LEAN_HUB=/path/to/FSOT-2.1-Lean python tools/residuals.py [--old-ref 3da930e]
writes reports/residuals.md and reports/residuals.json.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from toedata import store  # noqa: E402
from toedata.exact import parse_printed  # noqa: E402

ALIAS = {"pdg_2024_magnitude": "pdg_2026_magnitude", "pdg_mc_2024": "pdg_mc_2026", "pdg_2024_recommended": "pdg_2026_recommended"}


def side_z(pred, center, up, dn):
    if pred is None or center is None or not up or not dn:
        return None
    gap = pred - center
    return gap / (up if gap >= 0 else dn)


def bar(z):
    return None if z is None else ("inside" if abs(z) <= 1 else "outside")


def _num(text):
    if text is None or not str(text).strip():
        return None
    t = str(text).strip().lstrip("+±").strip()
    v, status = parse_printed(t)
    return float(v) if v is not None else None


def engine_module(hub: Path):
    src = (ROOT / "lean_more.py").read_text(encoding="utf-8")
    src = re.sub(r'HUB = Path\(r"[^"]*"\)', f"HUB = Path({str(hub)!r})", src)
    src = re.sub(r'raise SystemExit\((f?"[^\n]*)\)', r"_NOTES.append(\1)", src)
    mod = types.ModuleType("lean_more_replay")
    mod.__dict__["_NOTES"] = []
    exec(compile(src, "lean_more_replay", "exec"), mod.__dict__)
    return mod


def replay(mod, db: Path, alias: bool):
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    orig = mod._dials

    def dials(c):
        d = orig(c)
        if alias:
            for (o, v), r in list(d.items()):
                for a, b in list(ALIAS.items()) + [(b, a) for a, b in ALIAS.items()]:
                    if v == b and (o, a) not in d:
                        d[(o, a)] = r
        return d
    mod._dials = dials
    mod._NOTES.clear()
    try:
        b = mod.bundle(conn)
    finally:
        mod._dials = orig
    meas = {}
    for r in conn.execute("SELECT observable_id, variant, value_text, value_real, unc_plus, unc_minus, source_id FROM measurement WHERE use_for_dial = 1 AND limit_kind IS NULL"):
        meas[(r["observable_id"], r["variant"])] = dict(r)
        for a, bb in list(ALIAS.items()) + [(bb, a) for a, bb in ALIAS.items()]:
            if alias and r["variant"] == bb:
                meas[(r["observable_id"], a)] = dict(r)
    rows = []
    for kind in ("predictions", "gaps"):
        for it in b[kind]:
            m = meas.get((it["observable_id"], it["variant"]), {})
            rows.append({"observable_id": it["observable_id"], "variant": it["variant"], "predicted": it["value"], "z": it["z"],
                         "measured_text": m.get("value_text"), "source_id": m.get("source_id"), "expression": it["expression"]})
    return rows, list(mod._NOTES)


def score_table(db: Path):
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    out = {}
    for r in conn.execute("SELECT s.prediction_id, s.observable_id, s.measurement_id, s.variant, s.measured, s.predicted, s.z, s.bar, m.value_text, m.source_id FROM v_score s JOIN measurement m ON m.id = s.measurement_id"):
        out[r["prediction_id"]] = dict(r)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--old-ref", default="3da930e")
    args = ap.parse_args()
    tmp = Path(tempfile.mkdtemp())
    old_db = tmp / "old.sqlite"
    old_db.write_bytes(subprocess.check_output(["git", "-C", str(ROOT), "show", f"{args.old_ref}:toe.sqlite"]))
    new_db = ROOT / "toe.sqlite"
    result = {"old_ref": args.old_ref, "engine": None, "engine_notes": [], "ledger_predictions": [], "store_predictions": []}

    # A. engine leaves
    hub = os.environ.get("FSOT_LEAN_HUB") or str(ROOT / "engine" / "FSOT-2.1-Lean")
    if hub and (Path(hub) / "vendor" / "fsot_compute.py").exists():
        mod = engine_module(Path(hub))
        old_rows, old_notes = replay(mod, old_db, alias=True)
        new_rows, new_notes = replay(mod, new_db, alias=True)
        om = {(r["observable_id"], r["variant"]): r for r in old_rows}
        eng = []
        for r in new_rows:
            o = om.get((r["observable_id"], r["variant"]), {})
            eng.append({"observable_id": r["observable_id"], "variant": r["variant"], "predicted": r["predicted"],
                        "measured_old": o.get("measured_text"), "measured_new": r["measured_text"],
                        "z_old": o.get("z"), "z_new": r["z"], "bar_old": bar(o.get("z")), "bar_new": bar(r["z"]),
                        "expression": r["expression"]})
        result["engine"] = eng
        result["engine_notes"] = {"old": old_notes, "new": new_notes}
    else:
        result["engine_skipped"] = "FSOT_LEAN_HUB not set or engine missing; engine replay skipped"

    # B. ledger prediction table
    so, sn = score_table(old_db), score_table(new_db)
    for pid in sorted(set(so) | set(sn)):
        o, n = so.get(pid, {}), sn.get(pid, {})
        result["ledger_predictions"].append({"prediction_id": pid, "observable_id": (n or o).get("observable_id"), "measurement_id": (n or o).get("measurement_id"),
                                             "predicted": (n or o).get("predicted"), "measured_old": o.get("value_text"), "measured_new": n.get("value_text"),
                                             "z_old": o.get("z"), "z_new": n.get("z"), "bar_old": o.get("bar"), "bar_new": n.get("bar")})

    # C. predictions store
    recs = {r["id"]: r for r in store.records()}
    disc = {d["id"]: d for d in store.read_jsonl(ROOT / "reports" / "discarded.jsonl") if "layer" not in d}
    moved_re = re.compile(r"compares_to moved from (\S+) ")

    def rec_vals(r):
        c = _num(r.get("value_text"))
        up = _num(r.get("unc_text"))
        dn = _num(r.get("unc_lower_text")) or up
        return c, up, dn

    n_checked = 0
    for p in list(store.predictions()) + list(store.bulk_predictions()):
        t = p.get("compares_to")
        if not t or p.get("value_text") is None:
            continue
        old_t = t
        for note in p.get("notes") or []:
            m = moved_re.search(note)
            if m:
                old_t = m.group(1)
        new_r = recs.get(t)
        old_r = disc.get(old_t) if old_t != t else new_r
        if new_r is None and old_r is None:
            continue
        pred = _num(p["value_text"])
        if pred is None:
            continue
        scale = float((p.get("extra") or {}).get("scale") or 1)
        pred = pred * scale
        n_checked += 1
        cn, un, dn_ = rec_vals(new_r) if new_r else (None, None, None)
        if old_r is not None and old_t != t:
            co, uo, do = _num(old_r["value_text"]), _num(old_r.get("unc_text")), _num(old_r.get("unc_text"))
        else:
            co, uo, do = cn, un, dn_
        zo, zn = side_z(pred, co, uo, do), side_z(pred, cn, un, dn_)
        if zo is None and zn is None and old_t == t:
            continue
        result["store_predictions"].append({"prediction_id": p["id"], "predicted": pred, "compares_to_old": old_t, "compares_to_new": t,
                                            "measured_old": old_r["value_text"] if old_r else None, "measured_new": new_r["value_text"] if new_r else None,
                                            "z_old": zo, "z_new": zn, "bar_old": bar(zo), "bar_new": bar(zn), "moved_target": old_t != t})
    result["store_checked"] = n_checked

    # E. derived (non-engine) leaves stored in the ledger, scored one-sided (Li-7; Damian, Dec 9, 2026, 3:45 PM EST)
    from toedata import derived as DV
    c2 = sqlite3.connect(new_db)
    c2.row_factory = sqlite3.Row
    der = []
    for d_ in c2.execute("SELECT p.id, p.observable_id, p.value_real, p.expression, m.id AS mid, m.variant, m.value_text, m.value_real AS bound, m.unc_plus, m.unc_minus, m.limit_kind "
                         "FROM prediction p JOIN measurement m ON m.id = p.measurement_id WHERE p.run_id != 1 ORDER BY p.id"):
        z_d = DV.one_sided_z(d_["value_real"], d_["bound"], d_["unc_plus"], d_["unc_minus"], d_["limit_kind"])
        der.append({"prediction_id": d_["id"], "observable_id": d_["observable_id"], "variant": d_["variant"], "measurement_id": d_["mid"],
                    "measured": d_["value_text"], "limit_kind": d_["limit_kind"], "predicted": d_["value_real"], "z": z_d, "bar": "inside_limit" if z_d == 0 else "outside",
                    "expression": d_["expression"]})
    c2.close()
    result["derived"] = der
    eng_z = [e["z_new"] for e in (result["engine"] or []) if e["z_new"] is not None]
    result["totals"] = {"engine_leaves": len(eng_z), "derived_leaves": len(der), "leaves": len(eng_z) + len(der),
                        "sum_z2_engine": sum(z * z for z in eng_z), "sum_z2": sum(z * z for z in eng_z) + sum(d_["z"] ** 2 for d_ in der)}

    # D. ledger failure residuals (stored degree values, as rebuilt from the ledger)
    def fails(db):
        c = sqlite3.connect(db)
        c.row_factory = sqlite3.Row
        return {r["id"]: dict(r) for r in c.execute("SELECT id, observable_id, kind, degree_value, degree_unit, degree_text FROM failure")}
    fo, fn = fails(old_db), fails(new_db)
    result["failures"] = [{"id": k, "observable_id": v["observable_id"], "kind": v["kind"], "unit": v["degree_unit"],
                           "old": (fo.get(k) or {}).get("degree_value"), "new": v["degree_value"],
                           "text_old": (fo.get(k) or {}).get("degree_text"), "text_new": v["degree_text"]}
                          for k, v in sorted(fn.items()) if (fo.get(k) or {}).get("degree_value") != v["degree_value"]]
    (ROOT / "reports" / "residuals.json").write_text(json.dumps(result, indent=1, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    write_md(result)


def f(x, d=3):
    return "—" if x is None else f"{x:+.{d}f}"


def write_md(r):
    L = ["# Residuals before and after the Dec 9, 2026 sift and PDG 2026 ledger update", "",
         f"Generated by `tools/residuals.py`. Old = toe-data `{r['old_ref']}` (before the sift); new = current `toe.sqlite`. Reporting only: no scoring, tolerance or gate rule is added or changed, and no FSOT prediction is changed. z uses the ledger's existing side rule (rules.py rule 4): (predicted − center) / σ on the side of the prediction; |z| ≤ 1 is inside.", ""]
    if r.get("engine") is not None:
        movers = [e for e in r["engine"] if e["z_old"] is None or abs((e["z_new"] or 0) - (e["z_old"] or 0)) > 5e-4]
        L += ["## A. Engine leaves (lean_more.bundle replayed on the pinned FSOT-2.1-Lean engine, SHA-256 aeb2adad…)", "",
              f"{len(r['engine'])} leaves; {len(movers)} moved by more than lean_more's own 5e-4 survey tolerance. Any stop `lean_more.py` raises (\"z moved\", \"left the bar\") is collected here instead; stops against the new database: " + ("; ".join(r["engine_notes"]["new"]) or "none (EXPECTED_Z is pinned to the PDG 2026 values)"), "",
              "| observable | variant | predicted | measured old → new | z old | z new | bar old → new |", "|---|---|---|---|---|---|---|"]
        for e in sorted(r["engine"], key=lambda e: -abs((e["z_new"] or 0) - (e["z_old"] or 0))):
            mark = " **moved**" if e in movers else ""
            flip = " **flip**" if e["bar_old"] != e["bar_new"] else ""
            L.append(f"| {e['observable_id']} | {e['variant']} | {e['predicted']:.6g} | {e['measured_old']} → {e['measured_new']} | {f(e['z_old'])} | {f(e['z_new'])}{mark} | {e['bar_old']} → {e['bar_new']}{flip} |")
        L.append("")
    else:
        L += ["## A. Engine leaves", "", r.get("engine_skipped", ""), ""]
    L += ["## B. Ledger prediction table (v_score)", "", "| prediction | observable | predicted | measured old → new | z old | z new | bar old → new |", "|---|---|---|---|---|---|---|"]
    for e in sorted(r["ledger_predictions"], key=lambda e: -abs((e["z_new"] or 0) - (e["z_old"] or 0))):
        flip = " **flip**" if e["bar_old"] != e["bar_new"] else ""
        L.append(f"| {e['prediction_id']} | {e['observable_id']} | {e['predicted']:.6g} | {e['measured_old']} → {e['measured_new']} | {f(e['z_old'])} | {f(e['z_new'])} | {e['bar_old']} → {e['bar_new']}{flip} |")
    sp = r["store_predictions"]
    moved = [e for e in sp if e["moved_target"]]
    L += ["", "## C. Predictions store (records)", "",
          f"{r['store_checked']} predictions have a numeric value and a compares_to record. Listed: the {len(sp)} whose target moved with the sift or that can be given a z ({len(moved)} moved target). The old targets printed no uncertainty, so they have no old z.", "",
          "| prediction | predicted | compared to (old → new) | value old → new | z old | z new | bar old → new |", "|---|---|---|---|---|---|---|"]
    for e in sorted(sp, key=lambda e: (not e["moved_target"], e["prediction_id"])):
        tgt = e["compares_to_new"] if not e["moved_target"] else f"{e['compares_to_old']} → {e['compares_to_new']}"
        flip = " **flip**" if e["bar_old"] != e["bar_new"] and e["bar_old"] and e["bar_new"] else ""
        L.append(f"| {e['prediction_id']} | {e['predicted']:.6g} | {tgt} | {e['measured_old']} → {e['measured_new']} | {f(e['z_old'])} | {f(e['z_new'])} | {e['bar_old']} → {e['bar_new']}{flip} |")
    L += ["", "## D. Ledger failure residuals that changed", "", "Stored `failure.degree_value`, rebuilt from the ledger (e.g. the Fields lithium and deuterium tensions).", "",
          "| failure | observable | kind | old | new | text new |", "|---|---|---|---|---|---|"]
    for e in r.get("failures", []):
        L.append(f"| {e['id']} | {e['observable_id']} | {e['kind']} | {e['old']} | {e['new']} | {e['text_new']} |")
    if r.get("derived"):
        t = r["totals"]
        L += ["", "## E. Derived leaves (not engine leaves) and the total", "",
              "Approved by Damian on Dec 9, 2026 (3:45 PM EST). Li-7 is FSOT's η leaf through PRyMordial (PRIMAT rates), scored as two leaves: one-sided against the PDG 2026 lower bound (ledger row 5555) and two-sided against row 422 (Damian, 4:05 PM EST: both lithium rows count): "
              "z = 0 at or above the bound, (predicted − bound) / unc_minus below it.", "",
              "| prediction | observable | predicted | bar | z | bar state |", "|---|---|---|---|---|---|"]
        for d_ in r["derived"]:
            L.append(f"| {d_['prediction_id']} | {d_['observable_id']} | {d_['predicted']:.6g} | #{d_['measurement_id']} {d_['measured']} ({d_['limit_kind']} limit) | {f(d_['z'])} | {d_['bar']} |")
        L += ["", f"Total z²: {t['sum_z2']:.4f} over {t['leaves']} leaves ({t['engine_leaves']} engine leaves, {t['sum_z2_engine']:.4f}; {t['derived_leaves']} derived Li-7 leaves, {sum(d_['z'] ** 2 for d_ in r['derived']):.4f}).", ""]
    (ROOT / "reports" / "residuals.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
