"""Trace the toe-data system end to end and report counts and anything broken or stale.

    FSOT_LEAN_HUB=/path/to/FSOT-2.1-Lean python tools/system_trace.py

Stages: sources -> records -> links/cross-reference -> dial ledger -> solutions/residuals (rules.verify) ->
predictions comparison (v_score, predictions store, engine replay) -> UI (dashboard). Writes reports/system_trace.md and
reports/system_trace.json. Reporting only: rules.verify and lean_more are run in memory against a temporary copy of
toe.sqlite, with their stops collected instead of raised; no file other than the two reports is written.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import types
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from toedata import store, labels  # noqa: E402
import xref_report  # noqa: E402


def run_verify(hub: Path | None):
    """rules.verify on a temp copy; every _fail is collected. Returns (ran_to_end, failures, engine_used, error)."""
    import rules
    tmp = Path(tempfile.mkdtemp()) / "v.sqlite"
    shutil.copy(ROOT / "toe.sqlite", tmp)
    conn = sqlite3.connect(tmp)
    conn.row_factory = sqlite3.Row
    conn.execute("DELETE FROM math_rule")
    conn.execute("DELETE FROM math_check")
    fails: list[str] = []
    saved = rules._fail
    rules._fail = lambda m: fails.append(m)
    engine = False
    err = None
    try:
        if hub and (hub / "vendor" / "fsot_compute.py").exists():
            import lean_anchors
            lean_anchors.HUB = hub
            lean_anchors.ENGINE = hub / "vendor" / "fsot_compute.py"
            lean_anchors.LEAF = hub / "scripts" / "apply_codata_measured_leaves.py"
            sys.modules["lean_more"] = engine_module(hub)
            engine = True
        rules.verify(conn)
        ended = True
    except BaseException as exc:  # SystemExit from the hub pin, FileNotFoundError without the engine
        ended = False
        err = f"{type(exc).__name__}: {exc}"
    finally:
        rules._fail = saved
        sys.modules.pop("lean_more", None)
    return ended, fails, engine, err


def engine_module(hub: Path):
    src = (ROOT / "lean_more.py").read_text(encoding="utf-8")
    src = re.sub(r'HUB = Path\(r"[^"]*"\)', f"HUB = Path({str(hub)!r})", src)
    src = re.sub(r'raise SystemExit\((f?"[^\n]*)\)', r"_NOTES.append(\1)", src)
    mod = types.ModuleType("lean_more")
    mod.__dict__["_NOTES"] = []
    exec(compile(src, "lean_more", "exec"), mod.__dict__)
    orig = mod._dials
    alias = {"pdg_2024_magnitude": "pdg_2026_magnitude", "pdg_mc_2024": "pdg_mc_2026", "pdg_2024_recommended": "pdg_2026_recommended"}

    def dials(c):
        d = orig(c)
        for (o, v), r in list(d.items()):
            for a, b in alias.items():
                if v == b:
                    d[(o, a)] = r
        return d
    mod._dials = dials
    return mod


def main():
    hub = Path(os.environ.get("FSOT_LEAN_HUB") or ROOT / "engine" / "FSOT-2.1-Lean")
    T: dict = {"head": subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], text=True).strip()}
    issues: list[dict] = []

    def issue(stage, severity, what, fix):
        issues.append({"stage": stage, "severity": severity, "what": what, "fix": fix})

    # 1 sources
    ledger_sources = store.ledger_rows("source")
    T["sources"] = {"ledger_source_rows": len(ledger_sources), "source_registry": sum(1 for _ in store.files("sources")),
                    "reference_manifests": len(store.references())}
    # 2 records
    recs = store.records()
    rid = {r["id"] for r in recs}
    disc = store.read_jsonl(ROOT / "reports" / "discarded.jsonl")
    disc_rec = {d["id"] for d in disc if "layer" not in d}
    T["records"] = {"active": len(recs), "by_repo": dict(Counter(r["repo"] for r in recs).most_common()),
                    "discarded_records": len(disc_rec), "replaced_ledger_prints": sum(1 for d in disc if d.get("layer") == "ledger"),
                    "replaced_pdg_particle_rows": sum(1 for d in disc if d.get("layer") == "ledger.pdg_particle")}
    back = disc_rec & rid
    if back:
        issue("records", "broken", f"discarded ids still active: {sorted(back)}", "rerun tools/sift_outdated.py")
    # 3 links / xref
    ledger_m = {m["id"]: m for m in store.ledger_rows("measurement")}
    nlinks, bad_links = 0, []
    for p in sorted((store.DATA / "links").glob("*.jsonl")):
        for l in store.read_jsonl(p):
            nlinks += 1
            bad_links += [x for x in l["records"] if x not in rid] + [f"#{x}" for x in l["measurements"] if x not in ledger_m]
    xr = (ROOT / "reports" / "xref.md").read_text(encoding="utf-8")
    cls = dict(re.findall(r"^\| ([a-z ,]+) \| (\d+) \|$", xr, re.M))
    T["links"] = {"link_rows": nlinks, "xref_classes": {k: int(v) for k, v in cls.items()}, "dangling_link_members": bad_links}
    if bad_links:
        issue("links", "broken", f"link members missing: {bad_links[:10]}", "drop or repoint")
    # 4 ledger
    tables = {t: len(store.ledger_rows(t)) for t in store.ledger_tables()}
    meas = list(ledger_m.values())
    T["ledger"] = {"tables": tables, "measurement_by_source": dict(Counter(m["source_id"] for m in meas).most_common()),
                   "dial_bars": sum(1 for m in meas if m["use_for_dial"]),
                   "label_mapping_rows": len(labels.mapping())}
    used = {m["source_id"] for m in meas}
    unused_sources = sorted({s["id"] for s in ledger_sources} - used - {d["source_id"] for d in store.ledger_rows("dataset") if d.get("source_id")}
                            - {p.get("source_id") for p in store.ledger_rows("paper") if p.get("source_id")})
    T["ledger"]["sources_without_rows"] = unused_sources
    # stale text: old prints still quoted outside the replaced rows' own "Replaces ..." notes
    old_prints = sorted({d["value_text"] for d in disc if d.get("layer") == "ledger" and d["value_text"] not in {r["value_text"] for r in meas}}, key=len, reverse=True)
    stale = []
    for t in store.ledger_tables():
        if t in ("measurement", "pdg_particle", "sparc_point", "sparc_baryon", "pantheon_sn", "pantheon_cov", "sparc_galaxy"):
            continue
        for r in store.ledger_rows(t):
            for k, v in r.items():
                if isinstance(v, str):
                    for op in old_prints:
                        if len(op) >= 6 and op in v:
                            stale.append(f"{t}:{r.get('id')}.{k} quotes old print '{op}'")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for op in ["PDG 2024 primordial abundances", "All 231 rows of the PDG 2024 Monte Carlo", "879.4 ± 0.6 s", "(25.47 ± 0.29)"]:
        if op in readme:
            stale.append(f"README.md quotes '{op}'")
    T["ledger"]["stale_text"] = stale
    for s in stale:
        issue("ledger", "stale", s, "update the text to the current print")
    # 5 solutions / residuals / rules.verify
    T["solutions"] = {"solution": tables.get("solution"), "failure": tables.get("failure"), "closure_check": tables.get("closure_check"),
                      "math_check": tables.get("math_check")}
    ended, fails, engine, err = run_verify(hub)
    T["rules_verify"] = {"engine_present": engine, "ran_to_end": ended, "failures": fails, "error": err}
    for f in fails:
        issue("rules.verify", "broken", f, "needs Damian: this is a verification gate in rules.py; not changed here")
    if err:
        issue("rules.verify", "broken" if engine else "info", err, "engine replay needs the pinned hub" if not engine else "see failures")
    # 6 predictions
    con = sqlite3.connect(ROOT / "toe.sqlite")
    con.row_factory = sqlite3.Row
    vs = [dict(r) for r in con.execute("SELECT observable_id, variant, z, bar FROM v_score")]
    T["predictions"] = {"ledger_prediction_rows": len(vs), "v_score_bars": dict(Counter(r["bar"] for r in vs))}
    for r in vs:
        if r["bar"] not in ("inside", "inside_limit"):
            flagged = r["observable_id"].replace("_", "/") in (ROOT / "README.md").read_text(encoding="utf-8").split("stays stored and flagged")[0][-400:]
            issue("predictions", "info" if flagged else "stale", f"v_score {r['observable_id']} ({r['variant']}) z={r['z']:+.3f} is {r['bar']}",
                  "kept stored and flagged outside (Damian, Dec 9, 2026; README says so)" if flagged else "README still says every stored prediction is inside a bar")
    preds = store.predictions()
    bulk = store.bulk_predictions()
    ref_ids = {r["id"] for r in store.references()}
    ct = Counter()
    for p in preds + bulk:
        t = p.get("compares_to")
        if not t:
            ct["no compares_to"] += 1
        elif t in rid:
            ct["record"] += 1
        elif t in disc_rec:
            ct["discarded record (stale)"] += 1
        elif t.startswith("(not a record)"):
            ct["not a record (by design)"] += 1
        elif t in ref_ids:
            ct["reference manifest"] += 1
        else:
            ct["dangling"] += 1
    T["predictions"]["store"] = {"main": len(preds), "bulk": len(bulk), "compares_to": dict(ct)}
    if ct.get("discarded record (stale)") or ct.get("dangling"):
        issue("predictions", "broken", f"compares_to to discarded {ct.get('discarded record (stale)', 0)}, dangling {ct.get('dangling', 0)}", "repoint")
    res = json.loads((ROOT / "reports" / "residuals.json").read_text(encoding="utf-8")) if (ROOT / "reports" / "residuals.json").exists() else {}
    T["engine_replay"] = {"engine_present": bool(res.get("engine")), "leaves": len(res.get("engine") or []),
                          "derived_leaves": len(res.get("derived") or []), "scored_leaves": (res.get("totals") or {}).get("leaves"),
                          "sum_z2": (res.get("totals") or {}).get("sum_z2"),
                          "notes_new": (res.get("engine_notes") or {}).get("new", [])}
    for n in T["engine_replay"]["notes_new"]:
        issue("engine replay (lean_more)", "broken", f"lean_more.bundle would stop: {n}", "needs Damian: EXPECTED_Z/EXPECTED_OUTSIDE are the 2026-12-08 survey values and the 'left the bar' stop is a gate; not changed here")
    lm = (ROOT / "lean_more.py").read_text(encoding="utf-8")
    if re.search(r'"pdg_(2024_magnitude|mc_2024|2024_recommended)"', lm):
        issue("engine replay (lean_more)", "broken", "lean_more.py looks dials up by the old variant names (pdg_2024_magnitude, pdg_mc_2024, pdg_2024_recommended); the ledger now uses pdg_2026_*, so bundle() raises KeyError before any z check", "rename the lookup keys together with the survey update (needs Damian, same edit as above)")
    # 7 UI
    app = (ROOT / "dashboard" / "static" / "app.js").read_text(encoding="utf-8")
    srv = (ROOT / "dashboard" / "server.py").read_text(encoding="utf-8")
    T["ui"] = {"server": "dashboard/server.py (http://127.0.0.1:8765/)", "endpoints": re.findall(r'path == "(/api/[a-z]+)"', srv),
               "audit_page": (ROOT / "dashboard" / "static" / "audit.html").exists()}
    if "pdg_2024_magnitude" in app:
        issue("ui", "stale", "dashboard/static/app.js WALK names Vud/Vcd by variant pdg_2024_magnitude", "rename to pdg_2026_magnitude")
    T["issues"] = issues
    (ROOT / "reports" / "system_trace.json").write_text(json.dumps(T, indent=1, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    write_md(T)


def write_md(T):
    L = ["# System trace", "", f"Generated by `tools/system_trace.py` at toe-data `{T['head']}` (the commit before this report). Data flow, counts per stage, and anything broken or stale after the Dec 9, 2026 sift and PDG 2026 ledger update.", "",
         "```", "sources (ledger source, source registry, reference manifests)",
         "  -> records (data/records, sourced prints)  -- discarded older editions -> reports/discarded.*",
         "  -> links + cross-reference (data/links -> reports/xref.md)",
         "  -> dial ledger (data/ledger: measurement, pdg_particle, observable ...) -> build_db.py -> toe.sqlite",
         "  -> solutions / failure residuals (solution, failure, closure_check) -- checked by rules.verify",
         "  -> predictions comparison (prediction -> v_score; predictions store compares_to; lean_more engine replay)",
         "     -> reports/residuals.md",
         "  -> UI (dashboard/server.py: /api/board, /api/galaxies, /api/shape, /api/galaxy, /api/audit; static/index.html, static/audit.html)",
         "```", ""]
    s = T["sources"]
    L += ["## 1. Sources", "", f"- ledger `source` rows: {s['ledger_source_rows']}", f"- source registry (`data/sources`): {s['source_registry']}", f"- reference manifests (`data/references`): {s['reference_manifests']}", ""]
    r = T["records"]
    L += ["## 2. Records", "", f"- active records: {r['active']} across {len(r['by_repo'])} repos", f"- discarded records (logged, not active): {r['discarded_records']}",
          f"- replaced dial-ledger prints: {r['replaced_ledger_prints']}; replaced pdg_particle rows: {r['replaced_pdg_particle_rows']}",
          "- largest repos: " + ", ".join(f"{k} {v}" for k, v in list(r["by_repo"].items())[:8]), ""]
    k = T["links"]
    L += ["## 3. Links and cross-reference", "", f"- link rows: {k['link_rows']}; dangling members: {len(k['dangling_link_members'])}",
          "- xref classes: " + ", ".join(f"{a} {b}" for a, b in k["xref_classes"].items()), ""]
    g = T["ledger"]
    L += ["## 4. Dial ledger", "", f"- measurement rows: {g['tables']['measurement']}; dial bars (use_for_dial): {g['dial_bars']}; pdg_particle: {g['tables']['pdg_particle']}; label-mapping rows: {g['label_mapping_rows']}",
          "- measurement by source (top): " + ", ".join(f"{a} {b}" for a, b in list(g["measurement_by_source"].items())[:12]),
          f"- PDG sources now: " + ", ".join(f"{a} {b}" for a, b in g["measurement_by_source"].items() if a.startswith("pdg")),
          f"- ledger sources with no measurement, dataset or paper row: {g['sources_without_rows'] or 'none'}",
          f"- text still quoting a replaced print: {len(g['stale_text'])}", ""]
    so = T["solutions"]
    v = T["rules_verify"]
    L += ["## 5. Solutions and residuals", "", f"- solution {so['solution']}, failure {so['failure']}, closure_check {so['closure_check']}, math_check {so['math_check']}",
          f"- rules.verify (run in memory on a copy; engine present: {v['engine_present']}): ran to the end: {v['ran_to_end']}; failures: {len(v['failures'])}" + (f"; stopped: {v['error']}" if v["error"] else ""), ""]
    for f in v["failures"]:
        L.append(f"  - `{f}`")
    p = T["predictions"]
    L += ["", "## 6. Predictions comparison", "", f"- ledger prediction rows (v_score): {p['ledger_prediction_rows']}; bars: " + ", ".join(f"{a} {b}" for a, b in p["v_score_bars"].items()),
          f"- predictions store: {p['store']['main']} main, {p['store']['bulk']} bulk; compares_to: " + ", ".join(f"{a} {b}" for a, b in p["store"]["compares_to"].items()),
          f"- engine replay (lean_more against the pinned engine): {T['engine_replay']['leaves']} engine leaves plus {T['engine_replay'].get('derived_leaves', 0)} derived Li-7 leaves (one-sided against the lower bound #5555 and two-sided against #422; total z² {T['engine_replay'].get('sum_z2') or 0:.4f} over {T['engine_replay'].get('scored_leaves')} leaves); stops it would raise on the new data: {len(T['engine_replay']['notes_new'])}. Old vs new z in `reports/residuals.md`.", ""]
    u = T["ui"]
    L += ["## 7. User interface", "", f"- {u['server']}; endpoints {', '.join(u['endpoints'])}; audit page present: {u['audit_page']}", ""]
    L += ["## Broken or stale after today's changes", "", "| stage | kind | what | what to do |", "|---|---|---|---|"]
    for i in T["issues"]:
        L.append(f"| {i['stage']} | {i['severity']} | {i['what'].replace('|', '/')} | {i['fix']} |")
    if not T["issues"]:
        L.append("| — | — | nothing found | — |")
    L += ["", "## Found on the first pass (Dec 9, 2026) and since resolved", "",
          "| item | resolved by |", "|---|---|",
          "| rules.verify: lithium guard tripped (ledger z 4.29 within 0.2 of the review's 4.4) | 7d4d8dd, guard removed (Damian) |",
          "| rules.verify: D_H outside the bar and stored; prediction count; gap-leaf inside-count 27 vs 28 | 7d4d8dd, D/H kept and flagged; Vcd stored from engine output (Damian) |",
          "| lean_more: dial lookups by pdg_2024_* variant names (KeyError); EXPECTED_Z stops on 10 moved z; Vcd outside-z | 6940516 and 7d4d8dd, re-pinned to PDG 2026 (Damian) |",
          "| dashboard: app.js WALK named Vud/Vcd by pdg_2024_magnitude | the audit-UI commit, renamed to pdg_2026_magnitude |",
          "| dashboard: server would not start when the engine replay stops or the hub is missing | the audit-UI commit, the board starts and /api/health reports the replay error |",
          "| README: PDG 2024 MC table, abundances 25.47 / 1.6 / 879.4, GW150914 citation, 'thirty-one numbers that land inside a dial bar' | the audit-UI commit, PDG 2026 prints, the D/H flag and the V_cd row |", ""]
    (ROOT / "reports" / "system_trace.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
