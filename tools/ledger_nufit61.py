"""Move the NuFIT dial ledger rows and active neutrino records from NuFIT 6.0 to NuFIT 6.1.

Damian, Dec 9, 2026 2:02 PM EST: superseded older editions of the same source series are discarded from the active records
and logged in reports/discarded.{md,jsonl}; every 6.1 value is verified against the official NuFIT 6.1 table.
Source: http://www.nu-fit.org/sites/default/files/v61.tbl-parameters.pdf ("NuFIT 6.1 (2025)", IC23 without SK atmospheric
data and IC24 with SK atmospheric data; release notes v61.release-notes.pdf, "NuFIT 6.1: Three-neutrino fit based on data
available in November 2025"). The table is committed in vendor/nufit-6.1/ with its sha256 (vendor/nufit-6.1/SOURCES.md).
Read on Dec 9, 2026 from the PDF (pdftotext -layout) and, independently, from the web text of the same URL; both agree.

Measurement ids 375-398 stay (every referencing table keeps working); the 24 rows get the 6.1 print, source nufit-6.1.
The 6.0 prints go to reports/discarded.jsonl (layer "ledger"). The 14 pgi.nufit60.* PMNS records (IC24/IC19 blocks) and the
cpp NuFIT 6.0 dm2_21 record are discarded. Kept: pgi.nufit60.jcp_max (6.1 does not print J_CP), pgi.nufit50.* (NuFIT 5.0
matrix elements, not printed in the 6.1 parameter table), cpp.nufit61.* and cpp.published.sin2_23_nufit (already 6.1 prints).

    python tools/ledger_nufit61.py
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store, labels  # noqa: E402
from toedata.exact import parse_printed, as_text, agrees  # noqa: E402

ROOT = store.ROOT
LEDGER = store.LEDGER
ON = "2026-12-09"
URL = "http://www.nu-fit.org/sites/default/files/v61.tbl-parameters.pdf"
REL = "https://www.nu-fit.org/sites/default/files/v61.release-notes.pdf"
SHA_TBL = "a22a4538894dd911f0988831c8a857fc3d3b405806e0ccaa25a4b5d3458bcc61"
SHA_REL = "b809159c6b03360a2c7d7e06ada3516ebb62356d718682b0c1b901dd67397aa6"
VERIFIED = f"NuFIT 6.1 parameter table v61.tbl-parameters.pdf ({URL}), sha256 {SHA_TBL[:16]}…, vendor/nufit-6.1/"
ORDER = ["sin2_12", "sin2_23", "sin2_13", "delta_cp", "dm2_21", "dm2_3l"]
VARIANTS = [("with_SK_NO", "IC24 with SK", "NO"), ("with_SK_IO", "IC24 with SK", "IO"), ("without_SK_NO", "IC23 without SK", "NO"), ("without_SK_IO", "IC23 without SK", "IO")]
SCALE = {"dm2_21": ("e-5", "× 10^-5 eV^2", "eV^2"), "dm2_3l": ("e-3", "× 10^-3 eV^2", "eV^2")}
IO_DX = {"IC24 with SK": "5.9", "IC23 without SK": "1.5"}


def load_table():
    rows = list(csv.DictReader((ROOT / "vendor" / "nufit-6.1" / "v61_table_transcription.tsv").open(encoding="utf-8"), delimiter="\t"))
    return {(r["block"], r["ordering"], r["quantity"]): r for r in rows}


def num(s, scale=""):
    return float(s.replace("−", "-").replace("+", "") + scale)


def new_fields(q, variant, block, ordering, t):
    sc, unit_txt, unit = SCALE.get(q, ("", "", "1" if q != "delta_cp" else "deg"))
    c, p, m = t["bfp"], t["plus_1sigma"], t["minus_1sigma"]
    sym = p == m
    if q == "delta_cp":
        vt = f"{c} ± {p} deg" if sym else f"{c} +{p} −{m} deg"
        ut = f"+{float(p)} −{float(m)}"
        unit = "deg"
    elif unit_txt:
        vt = f"{c} ± {p} {unit_txt}" if sym else f"{c} +{p} −{m} {unit_txt}"
        ut = f"+{num(p, sc)!r} −{num(m, sc)!r}"
    else:
        vt = f"{c} ± {p}" if sym else f"{c} +{p} −{m}"
        ut = f"+{p} −{m}"
    return dict(value_text=vt, uncertainty_text=ut, value_real=num(c, sc), unc_plus=num(p, sc), unc_minus=num(m, sc),
                range_low=num(t["range_3sigma_low"], sc), range_high=num(t["range_3sigma_high"], sc), unit=unit)


def main():
    table = load_table()
    # label mapping row 4 follows the source id (same label, same decision)
    mp = store.read_jsonl(store.DATA / "label_mapping.jsonl")
    for r in mp:
        if r["row"] == 4:
            r["source_ids"] = ["nufit-6.1" if x == "nufit-6.0" else x for x in r["source_ids"]]
    store.write_jsonl(store.DATA / "label_mapping.jsonl", mp)
    doc = (ROOT / "docs" / "LABEL_MAPPING.md").read_text(encoding="utf-8").splitlines()
    doc = [l.replace("| nufit-6.0 |", "| nufit-6.1 |") if l.startswith("| 4 |") else l for l in doc]
    (ROOT / "docs" / "LABEL_MAPPING.md").write_text("\n".join(doc) + "\n", encoding="utf-8")

    ms = store.ledger_rows("measurement")
    by = {m["id"]: m for m in ms}
    log, kept_ids = [], {}
    n = 0
    for qi, q in enumerate(ORDER):
        for vi, (variant, block, ordering) in enumerate(VARIANTS):
            mid = 375 + 4 * qi + vi
            r = by[mid]
            assert r["observable_id"] == q and r["variant"] == variant, (mid, r["observable_id"], r["variant"])
            old = dict(r)
            t = table[(block, ordering, q)]
            nf = new_fields(q, variant, block, ordering, t)
            ordtxt = "normal ordering" if ordering == "NO" else "inverted ordering"
            sk = "with Super-Kamiokande atmospheric data (IC24 block)" if block.startswith("IC24") else "without Super-Kamiokande atmospheric data (IC23 block)"
            if ordering == "NO":
                extra = " Best fit of this block (normal ordering)."
            else:
                extra = f" Inverted ordering is Δχ² = {IO_DX[block]} relative to the normal-ordering best fit."
            if variant == "with_SK_NO":
                extra = f" Global best fit of this release (inverted ordering is Δχ² = {IO_DX[block]})."
            r.update(nf)
            r.update(source_id="nufit-6.1", table_ref=f"NuFIT 6.1 parameter table (v61.tbl-parameters.pdf), {block} atmospheric data block",
                     notes=f"{ordtxt}, {sk}. 3σ range is stored in range_low and range_high.{extra} Read from v61.tbl-parameters.pdf (NuFIT 6.1 (2025), data available in November 2025)."
                           f" Replaces the NuFIT 6.0 print {old['value_text']} (IC19 without SK / IC24 with SK, arXiv:2410.05380 Table 1).")
            r["exact"] = 0
            frac, status = parse_printed(r["value_text"])
            r["value_exact"], r["value_exact_status"] = as_text(frac), status
            if frac is not None and not agrees(frac, r["value_real"], 1e-9):
                raise SystemExit(f"{mid}: exact {frac} disagrees with {r['value_real']}")
            r["unc_label_source"] = r["confidence"]
            r["unc_label_pgi"] = labels.ledger_label(r)
            assert r["unc_label_pgi"] == "68% interval", (mid, r["unc_label_pgi"])
            keep = ("id", "observable_id", "source_id", "quantity", "variant", "value_text", "uncertainty_text", "value_real", "unc_plus", "unc_minus", "range_low", "range_high", "unit", "confidence", "table_ref", "notes")
            same = old["value_text"] == r["value_text"]
            log.append({"layer": "ledger", "id": f"ledger measurement #{mid}", "group": q, "class": "b", "value_text": old["value_text"], "unc_text": old["uncertainty_text"], "unit": old["unit"],
                        "source_as_recorded": f"{old['source_id']} ({old['table_ref']})",
                        "origin": {"repo": "toe-data", "commit": "c66483b", "path": "data/ledger/measurement/nufit-6.0.jsonl", "line": None},
                        "old_row": {k: old[k] for k in keep},
                        "reason": "NuFIT 6.0 print replaced by the NuFIT 6.1 print of the same cell (" + ("same print, edition relabelled" if same else f"6.0 {old['value_text']} → 6.1 {r['value_text']}") + ")",
                        "kept_instead": [f"ledger measurement #{mid} (replaced in place, id kept): {r['value_text']}"], "verified_against": VERIFIED, "discarded_on": ON})
            kept_ids[(q, variant)] = mid
            n += 1
    by_src = {}
    for m in ms:
        by_src.setdefault(m["source_id"], []).append(m)
    for p in sorted((LEDGER / "measurement").glob("*.jsonl")):
        if p.stem not in by_src:
            p.unlink()
    for sid, rs in by_src.items():
        store.write_jsonl(LEDGER / "measurement" / f"{sid}.jsonl", sorted(rs, key=lambda x: x["id"]))

    # source: 6.0 is superseded
    sources = [s for s in store.ledger_rows("source") if s["id"] != "nufit-6.0"]
    sources.append({"id": "nufit-6.1", "title": "NuFIT 6.1",
                    "citation": "I. Esteban, M. C. Gonzalez-Garcia, M. Maltoni, I. Martinez-Soler, J. P. Pinheiro and T. Schwetz, NuFIT 6.1 (2025), http://www.nu-fit.org; release notes \"NuFIT 6.1: Three-neutrino fit based on data available in November 2025\" (v61.release-notes.pdf), which ask users to cite this release and the NuFIT 6.0 paper, JHEP 12 (2024) 216, arXiv:2410.05380. Parameter table v61.tbl-parameters.pdf.",
                    "url": URL, "version": "6.1", "published": "2025-11"})
    store.write_jsonl(LEDGER / "source.jsonl", sources)

    # papers / text rows
    textlog = []

    def tlog(table, rid, group, old, new, reason):
        textlog.append({"layer": "ledger.text", "id": f"ledger {table} {rid}", "group": group, "class": "b", "value_text": old[:600], "unc_text": None, "unit": None,
                        "source_as_recorded": "NuFIT 6.0 (2024) text in the ledger", "origin": {"repo": "toe-data", "commit": "c66483b", "path": f"data/ledger/{table}.jsonl", "line": None},
                        "old_row": {"text": old}, "reason": reason, "kept_instead": [new[:600]], "verified_against": VERIFIED, "discarded_on": ON})

    papers = store.ledger_rows("paper")
    for p in papers:
        if p["id"] == "nufit-2024":
            old = p["not_read"]
            p["not_read"] = "This is the NuFIT 6.0 paper. The NuFIT 6.1 release notes ask users to cite it together with the 6.1 release; the dial rows are the NuFIT 6.1 table (paper row nufit-6.1). θ13 in degrees was read and was not given its own observable. The Jarlskog invariant was not loaded as a dial."
            tlog("paper", "nufit-2024", "nufit", old, p["not_read"], "'NuFIT 6.1 was not ingested' no longer true")
    papers.append({"id": "nufit-6.1", "title": "NuFIT 6.1: Three-neutrino fit based on data available in November 2025", "authors": "Ivan Esteban, M. C. Gonzalez-Garcia, Michele Maltoni, Ivan Martinez-Soler, João Paulo Pinheiro, and Thomas Schwetz",
                   "year": 2025, "venue": "NuFIT 6.1 (2025), release notes and parameter table, nu-fit.org", "citation": "I. Esteban et al., NuFIT 6.1 (2025), http://www.nu-fit.org (release notes v61.release-notes.pdf; table v61.tbl-parameters.pdf)",
                   "doi": None, "arxiv": None, "url_read": URL, "read_extent": "parameter table (both blocks); release-notes header and data list",
                   "read_locator": "v61.tbl-parameters.pdf, IC24 with SK atmospheric data block and IC23 without SK atmospheric data block, normal and inverted ordering", "read_on": ON,
                   "not_read": f"The χ² tables (xz files) were not downloaded. θ12, θ23, θ13 in degrees were read and were not given observables. The release notes pdf (sha256 {SHA_REL}) was opened for the header only. J_CP is not printed in the table, so the NuFIT 6.0 J_CP record stays."})
    store.write_jsonl(LEDGER / "paper.jsonl", papers)
    fps = store.ledger_rows("failure_paper")
    for x in fps:
        if x["failure_id"] == "flavor-angles" and x["paper_id"] == "nufit-2024":
            old = x["claim"]
            x["paper_id"] = "nufit-6.1"
            x["claim"] = ("The NuFIT 6.1 table gives the with-SK (IC24) normal-ordering dial: sin²θ13 = 0.02248 +0.00055 −0.00059 and δ_CP = 212 +26 −36 degrees. "
                          "Inverted ordering is Δχ² = 5.9 above the normal-ordering best fit with the Super-Kamiokande table, and 1.5 without it (NuFIT 6.0 printed 6.1 and 0.6 for the same statements).")
            tlog("failure_paper", "flavor-angles", "nufit", old, x["claim"], "NuFIT 6.0 claim replaced by the NuFIT 6.1 table print")
    store.write_jsonl(LEDGER / "failure_paper.jsonl", fps)

    def swap(table, fields_by_id, pairs):
        rows = store.ledger_rows(table)
        for r in rows:
            rid = r.get("id")
            if rid in fields_by_id:
                for k in fields_by_id[rid]:
                    old = r[k]
                    new = old
                    for a, b in pairs:
                        new = new.replace(a, b)
                    if new != old:
                        r[k] = new
                        tlog(table, rid, "nufit", old, new, "NuFIT 6.0 text updated to the NuFIT 6.1 print")
        store.write_jsonl(LEDGER / f"{table}.jsonl", rows)

    pairs = [("NuFIT 6.0 fit result", "NuFIT 6.1 fit result"), ("NuFIT 6.0 with-SK normal ordering", "NuFIT 6.1 with-SK (IC24) normal ordering"),
             ("sin²θ13 = 0.02215 +0.00056/−0.00058", "sin²θ13 = 0.02248 +0.00055/−0.00059"), ("δCP = 212 +26/−41 degrees", "δCP = 212 +26/−36 degrees"),
             ("δ_CP is 212 +26/−41 degrees", "δ_CP is 212 +26/−36 degrees"), ("sin²θ13 is 0.02215 +0.00056/−0.00058", "sin²θ13 is 0.02248 +0.00055/−0.00059"),
             ("row of NuFIT 6.0.", "row of NuFIT 6.1."), (" NuFIT 6.1 was not loaded.", ""), ("Δχ² = 6.1", "Δχ² = 5.9"), ("NuFIT 6.0 with Super-Kamiokande", "NuFIT 6.1 with Super-Kamiokande (IC24)")]
    swap("solution", {s: ["result_text", "thought"] for s in ("sin2_12", "sin2_23", "sin2_13", "delta_cp", "dm2_21", "dm2_3l")}, pairs)
    swap("pathway", {"pmns": ["steps", "thought"]}, pairs)
    swap("checklist", {"pmns": ["detail"]}, pairs)
    swap("observable", {"sin2_13": ["why"], "delta_cp": ["why"]}, pairs)
    swap("failure", {"flavor-angles": ["how"]}, pairs)

    # records
    prior = ROOT / "reports" / "discarded.jsonl"
    recs = {r["id"]: (p, r) for p, r in store.files("records")}
    disc = {}
    ic = {"ic24.no": "with_SK_NO", "ic24.io": "with_SK_IO", "ic19.no": "without_SK_NO"}
    qmap = {"sin2_theta12": "sin2_12", "sin2_theta23": "sin2_23", "sin2_theta13": "sin2_13", "delta_cp": "delta_cp", "dm2_21": "dm2_21", "dm2_3l": "dm2_3l"}
    for rid in sorted(recs):
        if rid.startswith("pgi.nufit60.") and rid != "pgi.nufit60.jcp_max":
            parts = rid.split(".")
            blk, o, q = parts[2], parts[3], parts[4]
            variant = ic[f"{blk}.{o}"]
            mid = kept_ids[(qmap[q], variant)]
            why = ("NuFIT 6.0 IC19 without-SK block (6.0), superseded by the NuFIT 6.1 IC23 without-SK block" if blk == "ic19" else "NuFIT 6.0 IC24 with-SK block, superseded by the NuFIT 6.1 IC24 with-SK block")
            disc[rid] = (qmap[q], "NuFIT 6.0 print " + recs[rid][1]["value_text"] + " (" + why + ")", [f"ledger measurement #{mid} (NuFIT 6.1, {variant})"])
    rid = "cpp.scoring_criteria_ironout1.43_5pp_dm2_21_solar"
    disc[rid] = ("dm2_21", "NuFIT 6.0 Δm²21 7.49e-5 ± 0.19e-5; superseded by NuFIT 6.1 (7.537 +0.094 −0.10) × 10^-5 eV²", ["ledger measurement #391 (NuFIT 6.1, with_SK_NO)"])
    out = [d for d in store.read_jsonl(prior)]
    already = {d["id"] for d in out}
    for rid, (group, reason, kept) in disc.items():
        if rid in already:
            continue
        r = recs[rid][1]
        out.append({"id": rid, "group": group, "class": "b", "value_text": r["value_text"], "unc_text": r.get("unc_text"), "unit": r.get("unit"), "role": r.get("role"),
                    "source_as_recorded": r.get("source"), "origin": r["origin"], "reason": reason, "kept_instead": kept, "verified_against": VERIFIED, "discarded_on": ON})
    final = out + textlog + log
    store.write_jsonl(prior, final)
    gone = set(disc)
    for path in sorted({p for p, _ in recs.values()}):
        rows = store.read_jsonl(path)
        new = [r for r in rows if r["id"] not in gone]
        if len(new) != len(rows):
            store.write_jsonl(path, new)
    for path in sorted((store.DATA / "links").glob("*.jsonl")):
        links = store.read_jsonl(path)
        new = []
        for l in links:
            l = dict(l)
            l["records"] = [x for x in l["records"] if x not in gone]
            if l["records"] or l["measurements"]:
                new.append(l)
        for l in new:
            if l["basis"].startswith("NuFIT 6.0 (with/without SK"):
                l["basis"] = l["basis"].replace("NuFIT 6.0", "NuFIT 6.1")
        if new != links:
            store.write_jsonl(path, new)
    print(json.dumps({"measurement_rows": n, "records_discarded": len(disc), "text_rows": len(textlog)}))


if __name__ == "__main__":
    main()
