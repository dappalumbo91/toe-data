"""Ledger #365-367 (MS-bar m_u, m_d, m_s at 2 GeV) to the PDG 2026 quark summary table prints.

Damian, Dec 9, 2026 13:17: add mapping row 33 (source pdg-2026, printed "CL = 90%" -> "uncertainty at CL = 90%") and update
u, d, s to PDG 2026. Ids are kept. The replaced PDG 2024 prints are logged in reports/discarded.jsonl (layer "ledger").
Prints checked on Dec 9, 2026 in https://pdg.lbl.gov/2026/tables/rpp2026-sum-quarks.pdf (created 6/1/2026):
  m u = 2.16 ± 0.07 MeV, CL = 90% ; m d = 4.70 ± 0.07 MeV, CL = 90% ; m s = 92.9 ± 0.7 MeV, CL = 90%
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store, labels  # noqa: E402
from toedata.exact import parse_printed, as_text, agrees  # noqa: E402

LEDGER = store.LEDGER
URL = "https://pdg.lbl.gov/2026/tables/rpp2026-sum-quarks.pdf"
NEW = {365: ("2.16 ± 0.07 MeV, CL = 90%", 2.16, 0.07, "m u = 2.16 ± 0.07 MeV, CL = 90%"),
       366: ("4.70 ± 0.07 MeV, CL = 90%", 4.70, 0.07, "m d = 4.70 ± 0.07 MeV, CL = 90%"),
       367: ("92.9 ± 0.7 MeV, CL = 90%", 92.9, 0.7, "m s = 92.9 ± 0.7 MeV, CL = 90%")}


def main():
    shards = sorted((LEDGER / "measurement").glob("*.jsonl"))
    log = []
    for path in shards:
        rows = store.read_jsonl(path)
        changed = False
        for r in rows:
            if r["id"] not in NEW:
                continue
            old = dict(r)
            vt, val, unc, quote = NEW[r["id"]]
            r.update(source_id="pdg-2026", value_text=vt, uncertainty_text="± 0.07 MeV, CL = 90%" if r["id"] != 367 else "± 0.7 MeV, CL = 90%",
                     value_real=val, unc_plus=unc, unc_minus=unc, confidence="90pct",
                     table_ref="PDG 2026 quark summary table (MS-bar at 2 GeV)",
                     notes=f"Running MS-bar mass at 2 GeV, printed as '{quote}' in the PDG 2026 quark summary table. Not rescaled. The Monte Carlo table uses a much smaller symmetric error and is not the bar. Replaces the PDG 2024 print {old['value_text']}.")
            frac, status = parse_printed(r["value_text"])
            r["value_exact"], r["value_exact_status"] = as_text(frac), status
            assert frac is not None and agrees(frac, r["value_real"], 1e-9)
            r["unc_label_source"] = r["confidence"]
            r["unc_label_pgi"] = labels.ledger_label(r)
            keep = ("id", "observable_id", "source_id", "quantity", "variant", "value_text", "uncertainty_text", "value_real",
                    "unc_plus", "unc_minus", "unit", "confidence", "table_ref")
            log.append({"layer": "ledger", "id": f"ledger measurement #{old['id']}", "group": old["observable_id"], "class": "b",
                        "value_text": old["value_text"], "unc_text": old["uncertainty_text"], "unit": old["unit"],
                        "source_as_recorded": f"{old['source_id']} ({old['table_ref']})",
                        "origin": {"repo": "toe-data", "commit": "09b822f", "path": str(path.relative_to(store.ROOT)), "line": None},
                        "old_row": {k: old[k] for k in keep},
                        "reason": "PDG 2024 MS-bar print (asymmetric, 'as_published') replaced by the PDG 2026 quark summary table print, which is symmetric at CL = 90% (label mapping row 33)",
                        "kept_instead": [f"ledger measurement #{old['id']} (replaced in place, id kept): {r['value_text']}"],
                        "verified_against": f"PDG 2026 quark summary table ({URL})", "discarded_on": "2026-12-09"})
            changed = True
        if changed:
            store.write_jsonl(path, rows)
    # shards: move rows that now belong to pdg-2026 into the pdg-2026 shard, drop the empty pdg-2024 shard
    allrows = []
    for path in sorted((LEDGER / "measurement").glob("*.jsonl")):
        allrows += store.read_jsonl(path)
    out = {}
    for r in allrows:
        out.setdefault(LEDGER / "measurement" / f"{r['source_id']}.jsonl", []).append(r)
    for path in sorted((LEDGER / "measurement").glob("*.jsonl")):
        if path not in out:
            path.unlink()
    for path, rs in out.items():
        store.write_jsonl(path, sorted(rs, key=lambda r: r["id"]))
    prior = store.ROOT / "reports" / "discarded.jsonl"
    D = store.read_jsonl(prior)
    assert not any(d["id"] in {x["id"] for x in log} for d in D if d.get("layer") == "ledger")
    store.write_jsonl(prior, D + log)
    print(len(log), "logged")


if __name__ == "__main__":
    main()
