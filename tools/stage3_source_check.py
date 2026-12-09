"""Stage 3 correction (Dec 9, 2026).

Stage 3 assigned the citation-ledger source to 80 Lean rows (20 Neutrino_Physics_Panel, 60 Actuarial_Science_Panel).
Checking those rows against the printed sources showed that only two are printed by the assigned source:
sin²θ12 and Δm²21 in the PDG 2024 leptons summary table (https://pdg.lbl.gov/2024/tables/rpp2024-sum-leptons.pdf).
Those two stay as records, with the PDG print text recorded. The other 18 neutrino rows and all 60 SSA rows leave the
records and become one reference manifest each, noting "ledger-assigned source does not print this value; see conflict ...".
Bulk predictions that pointed at a removed record now point at the panel manifest. The conflict records are kept.

    python tools/stage3_source_check.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402

REPO = "FSOT-2.1-Lean"
PDG2024 = "Particle Data Group Review of Particle Physics 2024 , leptons summary table, 'Neutrino Mixing' (https://pdg.lbl.gov/2024/tables/rpp2024-sum-leptons.pdf)"
KEPT = {
    "lean.neutrino_physics_panel_benchmark.sin2_theta12": "sin2(θ12) = 0.307 ± 0.013",
    "lean.neutrino_physics_panel_benchmark.delta_m21_sq_ev2": "Δm2_21 = (7.53 ± 0.18) × 10^-5 eV2",
}
CONFLICT = {
    "data/neutrino_physics_panel_benchmark.json": "migration.lean.neutrino_panel_rows_vs_pdg",
    "data/actuarial_science_panel_benchmark.json": "migration.lean.actuarial_panel_vs_ssa_2020",
}
CHECKED = {
    "data/neutrino_physics_panel_benchmark.json": "checked against the PDG 2024 leptons summary table, 'Neutrino Mixing' (https://pdg.lbl.gov/2024/tables/rpp2024-sum-leptons.pdf)",
    "data/actuarial_science_panel_benchmark.json": "checked against the SSA OACT 2020 period life table, 2023 Trustees Report (https://www.ssa.gov/oact/STATS/table4c6_2020_TR2023.html)",
}
MOVED_REFS = store.REFERENCES / f"{REPO}.stage3_moved.jsonl"


def main() -> None:
    rec_path = store.RECORDS / REPO / "benchmarks_ledger_sourced.jsonl"
    rows = store.read_jsonl(rec_path)
    keep, moved = [], []
    for r in rows:
        if r["id"] in KEPT:
            r["source"] = PDG2024
            r["url"] = "https://pdg.lbl.gov/2024/tables/rpp2024-sum-leptons.pdf"
            r["edition"] = "PDG 2024"
            r["locator"] = "leptons summary table, 'Neutrino Mixing'"
            note = f"PDG 2024 prints: {KEPT[r['id']]}; the panel value {r['value_text']} is the printed central value"
            if note not in r["notes"]:
                r["notes"].append(note)
            keep.append(r)
        else:
            moved.append(r)
    manifests = {r["local_path"]: r for r in store.references() if r["repo"] == REPO and r.get("local_path")}
    old_moved = store.read_jsonl(MOVED_REFS) if MOVED_REFS.exists() else []
    known = {m["id"] for m in old_moved}
    refs = list(old_moved)
    for r in moved:
        mid = r["id"] + ".manifest"
        if mid in known:
            continue
        panel = manifests[r["origin"]["path"]]
        cid = CONFLICT[r["origin"]["path"]]
        prop = f"{r['symbol']}: " if r["symbol"] and r["symbol"] != r["name"] else ""
        refs.append({
            "id": mid, "repo": REPO,
            "title": f"{r['origin']['path']} row {prop}{r['name']}",
            "kind": "benchmark panel row (measured side), referenced row by row; not a record",
            "source": r["source"], "doi": None, "url": panel["url"], "download": panel["download"],
            "sha256": panel["sha256"], "size_bytes": panel["size_bytes"], "hash_check": "exact (panel file)",
            "access": panel["access"], "license": panel["license"], "local_path": r["origin"]["path"],
            "used_by": [panel["id"]],
            "notes": [f"ledger-assigned source does not print this value; see conflict {cid}",
                      f"measured as printed in the panel: {r['value_text']}",
                      CHECKED[r["origin"]["path"]],
                      *r["notes"]],
            "origin": r["origin"]})
    keep_by_line = {}
    for r in keep:
        if r["id"] in KEPT:
            keep_by_line[r["id"] + ".computed"] = r["id"]
    moved_ids = {r["id"] for r in moved} | {m["id"].removesuffix(".manifest") for m in refs}
    # bulk predictions: point at the panel manifest instead of a removed record
    repointed = 0
    for path in sorted((store.PREDICTIONS / REPO / "panels").glob("*.jsonl.gz")):
        preds = store.read_jsonl(path)
        changed = False
        for p in preds:
            if p.get("compares_to") in moved_ids:
                p["compares_to"] = (p["extra"] or {}).get("panel_manifest") or "lean.panel." + Path(p["origin"]["path"]).stem
                repointed += 1
                changed = True
        for p in preds:
            if p["id"] in keep_by_line and p.get("compares_to") != keep_by_line[p["id"]]:
                p["compares_to"] = keep_by_line[p["id"]]
                repointed += 1
                changed = True
        if changed:
            store.write_jsonl(path, preds)
    store.write_jsonl(rec_path, keep)
    store.write_jsonl(MOVED_REFS, refs)
    print(f"kept records: {len(keep)}; moved rows: {len(moved)}; moved-row manifests in file: {len(refs)}; "
          f"bulk predictions repointed: {repointed}")


if __name__ == "__main__":
    main()
