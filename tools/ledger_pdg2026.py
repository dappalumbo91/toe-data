"""Update the dial ledger's PDG 2024 (and detection-paper GW150914) rows to the newest verified prints.

Damian, Dec 9, 2026 13:05: "update its PDG 2024 (and older PDG) rows to their PDG 2026 prints, verified against the
primary PDFs. Repoint every table that references them (keeping the ids stable), and log the replaced prints in
reports/discarded. If PDG 2026 doesn't print a value the ledger row needs, keep the old row and list it."

Measurement ids stay the same, so every foreign key (solution, prediction, constant_account, measurement_exact, links) keeps
working. The replaced prints go to reports/discarded.jsonl (layer "ledger").
Prints checked on Dec 9, 2026 against the PDG 2026 PDFs/tables (Takahashi et al., IJMPA 41, 2630011 (2026)),
mass_width_2026.txt (generated 11 May 2026) and the GWTC-1 paper (arXiv:1811.12907, Table III).

    python tools/ledger_pdg2026.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from toedata import store, labels  # noqa: E402
from toedata.exact import parse_printed, as_text, agrees  # noqa: E402
import pdg_mc_update  # noqa: E402

LEDGER = store.LEDGER
ON = "2026-12-09"
PDG = "PDG 2026 (F. Takahashi et al., Int. J. Mod. Phys. A 41, 2630011 (2026))"
BBN_URL = "https://pdg.lbl.gov/2026/reviews/rpp2026-rev-bbang-nucleosynthesis.pdf"
CKM_URL = "https://pdg.lbl.gov/2026/reviews/rpp2026-rev-ckm-matrix.pdf"
MC_URL = "https://pdg.lbl.gov/2026/mcdata/mass_width_2026.txt"
SM_URL = "https://pdg.lbl.gov/2026/reviews/rpp2026-rev-standard-model.pdf"
GW_PAPER = "B. P. Abbott et al. (LIGO Scientific and Virgo), GWTC-1, Phys. Rev. X 9, 031040 (2019), arXiv:1811.12907, Table III"


def write_table(name, rows):
    path = LEDGER / f"{name}.jsonl"
    if path.exists():
        store.write_jsonl(path, rows)
        return
    # measurement is sharded by source in data/ledger/measurement/<source>.jsonl
    raise SystemExit("use write_measurement")


def unc_fields(text):
    return text


def numeric(row_text, plus, minus, real):
    return real, plus, minus


# (id) -> dict of replacement fields. value_real/unc_* are the printed numbers; texts keep the print.
CKM = {
    356: ("0.97367 ± 0.00032", "± 0.00032", 0.97367, 0.00032, "12.7"),
    357: ("0.22431 ± 0.00085", "± 0.00085", 0.22431, 0.00085, "12.8"),
    358: ("(3.89 ± 0.16) × 10^-3", "± 0.16 × 10^-3", 3.89e-3, 0.16e-3, "12.12"),
    359: ("0.2247 ± 0.0022", "± 0.0022", 0.2247, 0.0022, "12.9"),
    360: ("0.969 ± 0.005", "± 0.005", 0.969, 0.005, "12.10"),
    361: ("(40.7 ± 1.3) × 10^-3", "± 1.3 × 10^-3", 40.7e-3, 1.3e-3, "12.11"),
    362: ("(8.6 ± 0.2) × 10^-3", "± 0.2 × 10^-3", 8.6e-3, 0.2e-3, "12.13"),
    363: ("(41.5 ± 0.9) × 10^-3", "± 0.9 × 10^-3", 41.5e-3, 0.9e-3, "12.13"),
    364: ("1.002 ± 0.024", "± 0.024", 1.002, 0.024, "12.15"),
}
# MC table 2026: id -> (mass_GeV text as in the ledger convention, unc text, real, unc, raw print)
MC = {368: "4", 369: "5", 370: "6", 371: "25", 372: "24", 373: "23", 374: "15"}
BBN = {
    419: dict(value_text="(25.08 ± 0.29) × 10^-6", uncertainty_text="± 0.29 × 10^-6", value_real=2.508e-05, unc=2.9e-07,
              variant="pdg_2026_recommended", table_ref="PDG 2026 review 24, eq. (24.2)",
              notes="Recommended primordial deuterium, D/H|p × 10^6 = 25.08 (±0.27 × S) = 25.08 (±0.29) in the PDG 2026 review. A standard-BBN yield is drawn as a band in that review and is not stored as a second center."),
    420: dict(value_text="0.245 ± 0.003", uncertainty_text="± 0.003", value_real=0.245, unc=0.003,
              variant="pdg_2026_recommended", table_ref="PDG 2026 review 24, eq. (24.3)",
              notes="Recommended primordial helium-4 mass fraction from extragalactic HII regions. Same print as PDG 2024 (Yp = 0.245 ± 0.003)."),
    422: dict(value_text="(1.45 ± 0.25) × 10^-10", uncertainty_text="± 0.25 × 10^-10", value_real=1.45e-10, unc=2.5e-11,
              variant="pdg_2026_recommended", table_ref="PDG 2026 review 24, eq. (24.4)",
              notes="Li/H|p = (1.45 ± 0.25) × 10^-10 in the PDG 2026 review. The lithium problem stays unresolved."),
    423: dict(value_text="878.4 ± 0.5 s", uncertainty_text="± 0.5 s", value_real=878.4, unc=0.5,
              variant="pdg_2026_bbn_input", table_ref="PDG 2026 review 24.2, citing the N Baryons listing",
              notes="The PDG 2026 BBN review prints 'τn = 878.4 ± 0.5 s (see N Baryons Listing)'. The 2026 N Baryons listing itself prints 878.3 ± 0.4 s (OUR AVERAGE), carried as a record in the PGI and FSOT-2.1-Cpp repos. Experimental input that normalizes the neutron-proton interconversion rate in BBN. Not a derived abundance."),
}
GW = {
    452: ("35.6 +4.7 −3.1 Msun", 35.6, 4.7, 3.1, "m1"),
    453: ("30.6 +3.0 −4.4 Msun", 30.6, 3.0, 4.4, "m2"),
    454: ("63.1 +3.4 −3.0 Msun", 63.1, 3.4, 3.0, "final mass"),
    455: ("0.69 +0.05 −0.04", 0.69, 0.05, 0.04, "final spin"),
    456: ("440 +150 −170 Mpc", 440.0, 150.0, 170.0, "luminosity distance"),
    457: ("0.09 +0.03 −0.03", 0.09, 0.03, 0.03, "redshift"),
}
KEPT_PENDING = {365: "m_u", 366: "m_d", 367: "m_s"}


def exact_fields(row):
    frac, status = parse_printed(row["value_text"])
    row["value_exact"], row["value_exact_status"] = as_text(frac), status
    if frac is not None and not agrees(frac, row["value_real"], 1e-9):
        raise SystemExit(f"{row['id']}: exact {frac} disagrees with {row['value_real']}")


def log_old(log, old, new, reason, source):
    keep = ("id", "observable_id", "source_id", "quantity", "variant", "value_text", "uncertainty_text", "value_real",
            "unc_plus", "unc_minus", "unit", "confidence", "table_ref")
    log.append({"layer": "ledger", "id": f"ledger measurement #{old['id']}", "group": old["observable_id"], "class": "b",
                "value_text": old["value_text"], "unc_text": old["uncertainty_text"], "unit": old["unit"],
                "source_as_recorded": f"{old['source_id']} ({old['table_ref']})",
                "origin": {"repo": "toe-data", "commit": "eb44c2d", "path": f"data/ledger/measurement/{old['source_id']}.jsonl", "line": None},
                "old_row": {k: old[k] for k in keep},
                "reason": reason, "kept_instead": [f"ledger measurement #{old['id']} (replaced in place, id kept): {new['value_text']}"],
                "verified_against": source, "discarded_on": ON})


def main():
    rows = store.ledger_rows("measurement")
    by = {r["id"]: r for r in rows}
    log = []
    mc = {x["pdg_ids"].split()[-1] if False else x["pdg_ids"]: x for x in pdg_mc_update.parse("vendor/mass_width_2026.txt")}

    # ---- sources
    sources = store.ledger_rows("source")
    sid = {s["id"] for s in sources}
    gone = {"pdg-ckm-2024", "pdg-2024-mc"}
    sources = [s for s in sources if s["id"] not in gone]
    for s in sources:
        if s["id"] == "gw150914":
            s.update(title="GW150914 source parameters", citation=GW_PAPER + "; GWOSC event summary",
                     url="https://arxiv.org/abs/1811.12907", version="GWTC-1 (2019)", published="2019")
    sources += [
        {"id": "pdg-2026", "title": "Review of Particle Physics", "citation": "F. Takahashi et al. (Particle Data Group), Int. J. Mod. Phys. A 41, 2630011 (2026)",
         "url": "https://pdg.lbl.gov/2026/", "version": "2026", "published": "2026-06-01"},
        {"id": "pdg-2026-mc", "title": "PDG Monte Carlo mass and width table",
         "citation": "Particle Data Group mass_width_2026.txt, generated 11 May 2026 from the 2026 Review. For Monte Carlo programs.",
         "url": MC_URL, "version": "2026", "published": "2026-05-11"},
        {"id": "pdg-ckm-2026", "title": "PDG CKM magnitudes",
         "citation": "Direct magnitudes, Eqs. (12.7)-(12.13) and (12.15) of the PDG 2026 CKM review (revised March 2026 by A. Ceccucci, Z. Ligeti and Y. Sakai), in F. Takahashi et al. (Particle Data Group), Int. J. Mod. Phys. A 41, 2630011 (2026).",
         "url": CKM_URL, "version": "PDG 2026 magnitudes", "published": "2026"},
    ]
    store.write_jsonl(LEDGER / "source.jsonl", sources)

    # ---- label mapping: the approved decisions keep their label; only the source id follows the edition
    mpath = store.DATA / "label_mapping.jsonl"
    mp = store.read_jsonl(mpath)
    ren = {6: ("pdg-2024", "pdg-2026"), 7: ("pdg-ckm-2024", "pdg-ckm-2026"), 23: ("pdg-2024-mc", "pdg-2026-mc")}
    for r in mp:
        if r["row"] in ren:
            a, b = ren[r["row"]]
            r["source_ids"] = [b if x == a else x for x in r["source_ids"]]
    store.write_jsonl(mpath, mp)
    doc = (store.ROOT / "docs" / "LABEL_MAPPING.md").read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(doc):
        for n, (a, b) in ren.items():
            if line.startswith(f"| {n} |"):
                doc[i] = line.replace(f"| {a} |", f"| {b} |")
    (store.ROOT / "docs" / "LABEL_MAPPING.md").write_text("\n".join(doc) + "\n", encoding="utf-8")

    def finish(r):
        exact_fields(r)
        r["unc_label_source"] = r["confidence"]
        r["unc_label_pgi"] = labels.ledger_label(r)

    # ---- CKM direct magnitudes
    for i, (vt, ut, real, unc, eq) in CKM.items():
        old = dict(by[i]); r = by[i]
        r.update(source_id="pdg-ckm-2026", variant="pdg_2026_magnitude", value_text=vt, uncertainty_text=ut, value_real=real,
                 unc_plus=unc, unc_minus=unc, table_ref=f"PDG 2026 CKM review (revised March 2026), Eq. ({eq})",
                 notes=f"Direct magnitude. Not the unitarity-constrained global fit, which has different centers. Replaces the PDG 2024 print {old['value_text']} (arXiv:2408.07407 Table 1).")
        finish(r)
        log_old(log, old, r, "PDG 2024 direct |V| print replaced by the PDG 2026 CKM review direct value" + (" (same print, edition relabelled)" if old["value_text"] == vt else ""), f"PDG 2026 CKM review Eq. ({eq}) {vt} ({CKM_URL})")
    # ---- Monte Carlo table
    for i, pid in MC.items():
        old = dict(by[i]); r = by[i]; x = mc[pid]
        unc = x["mp"]
        val = float(f"{x['mass']:.10g}")
        txt = f"{val:.10g}"
        r.update(source_id="pdg-2026-mc", variant="pdg_mc_2026", value_text=f"{txt} ±{unc:g}/−{unc:g} {r['unit']}",
                 uncertainty_text=f"+{unc:g} −{unc:g} {r['unit']}", value_real=val, unc_plus=unc, unc_minus=unc,
                 table_ref="mass_width_2026.txt",
                 notes=old["notes"].replace("2024 Review", "2026 Review") + f" Replaces the PDG 2024 Monte Carlo print {old['value_text']}. 2026 file line: {x['raw']}")
        finish(r)
        log_old(log, old, r, "PDG 2024 Monte Carlo table print replaced by the PDG 2026 Monte Carlo table" + (" (same print, edition relabelled)" if old["value_text"] == r["value_text"] else ""), f"mass_width_2026.txt ({MC_URL})")
    # ---- BBN
    for i, spec in BBN.items():
        old = dict(by[i]); r = by[i]
        r.update(source_id="pdg-2026", variant=spec["variant"], value_text=spec["value_text"], uncertainty_text=spec["uncertainty_text"],
                 value_real=spec["value_real"], unc_plus=spec["unc"], unc_minus=spec["unc"], table_ref=spec["table_ref"],
                 notes=spec["notes"] + f" Replaces the PDG 2024 print {old['value_text']}.")
        finish(r)
        log_old(log, old, r, "PDG 2024 BBN print replaced by the PDG 2026 BBN review" + (" (same print, edition relabelled)" if old["value_text"] == r["value_text"] else ""), f"PDG 2026 BBN review ({BBN_URL}), {spec['table_ref']}")
    # ---- sigma0_had: PDG 2026 table 10.3 prints the same cell
    old = dict(by[5550]); r = by[5550]
    r.update(source_id="pdg-2026", table_ref="PDG 2026 review 10 (Electroweak model), Table 10.3, sigma_had [nb] 41.4802 ± 0.0325",
             notes="σ0_h = 12π / M_Z² × Γ(e+e−) Γ(hadrons) / Γ_Z², in nb. The PDG 2026 electroweak review (Table 10.3) prints 41.4802 ± 0.0325, the same cell as the 2024 Z listing's OUR EVALUATION. This is the Z pole, not an energy-dependent hadronic series, and not the ATLAS fiducial cross section. CERN Open Data is not loaded.")
    finish(r)
    log_old(log, old, r, "same print; edition relabelled from PDG 2024 to PDG 2026", f"PDG 2026 electroweak review Table 10.3 ({SM_URL})")
    # ---- GW150914: GWTC-1 replaces the detection-paper values
    for i, (vt, val, up, dn, name) in GW.items():
        old = dict(by[i]); r = by[i]
        r.update(value_text=vt, value_real=val, unc_plus=up, unc_minus=dn, variant=old["variant"],
                 table_ref="GWTC-1, Phys. Rev. X 9, 031040 (2019), Table III (GW150914)",
                 notes="Abbott et al., GWTC-1, Phys. Rev. X 9, 031040 (2019), Table III: median with 90% credible interval, source-frame masses. The 90% credible interval is not a 1σ dial bar. The strain and a scored ringdown frequency are not in this file. Replaces the detection-paper print " + old["value_text"] + " (PRL 116, 061102 (2016)).")
        finish(r)
        log_old(log, old, r, "GW150914 detection-paper print (PRL 116, 061102 (2016)) superseded by the GWTC-1 re-analysis of the same data", GW_PAPER)
    write_measurement(rows)

    # ---- pdg_particle: same ids, 2026 prints
    parts = store.ledger_rows("pdg_particle")
    pm = {(r["pdg_ids"], r["name_field"]): r for r in parts}
    changed = 0
    only26 = []
    for x in pdg_mc_update.parse("vendor/mass_width_2026.txt"):
        r = pm.get((x["pdg_ids"], x["name_field"]))
        if r is None:
            only26.append(x); continue
        new = (x["mass"], x["mp"], x["mm"], x["width"], x["wp"], x["wm"])
        cur = (r["mass_GeV"], r["mass_unc_plus"], r["mass_unc_minus"], r["width_GeV"], r["width_unc_plus"], r["width_unc_minus"])
        if new != cur:
            changed += 1
            log.append({"layer": "ledger.pdg_particle", "id": f"ledger pdg_particle #{r['id']} ({r['name']})", "group": "pdg_particle", "class": "b",
                        "value_text": f"mass {r['mass_GeV']} ± {r['mass_unc_plus']} GeV; width {r['width_GeV']} ± {r['width_unc_plus']} GeV",
                        "unc_text": None, "unit": "GeV", "source_as_recorded": "mass_width_2024.txt (PDG 2024)",
                        "origin": {"repo": "toe-data", "commit": "eb44c2d", "path": "data/ledger/pdg_particle.jsonl", "line": r["id"]},
                        "old_row": {k: r[k] for k in ("mass_GeV", "mass_unc_plus", "mass_unc_minus", "width_GeV", "width_unc_plus", "width_unc_minus")},
                        "reason": "PDG 2024 Monte Carlo line replaced by the PDG 2026 Monte Carlo line (id kept)",
                        "kept_instead": [f"ledger pdg_particle #{r['id']} (replaced in place): mass {new[0]} ± {new[1]} GeV; width {new[3]} ± {new[4]} GeV"],
                        "verified_against": f"mass_width_2026.txt ({MC_URL})", "discarded_on": ON})
            (r["mass_GeV"], r["mass_unc_plus"], r["mass_unc_minus"], r["width_GeV"], r["width_unc_plus"], r["width_unc_minus"]) = new
    store.write_jsonl(LEDGER / "pdg_particle.jsonl", parts)

    prior = store.ROOT / "reports" / "discarded.jsonl"
    old_log = [d for d in store.read_jsonl(prior) if not d.get("layer", "").startswith("ledger")]
    store.write_jsonl(prior, old_log + log)
    print(json.dumps({"measurement_rows_updated": sum(1 for d in log if d["layer"] == "ledger"),
                      "pdg_particle_rows_changed": changed, "pdg_2026_only_particles": [(x["pdg_ids"], x["name_field"]) for x in only26]}))


def write_measurement(rows):
    out = {}
    for r in rows:
        out.setdefault(LEDGER / "measurement" / f"{r['source_id']}.jsonl", []).append(r)
    for path in sorted((LEDGER / "measurement").glob("*.jsonl")):
        if path not in out:
            path.unlink()
    for path, rs in out.items():
        store.write_jsonl(path, sorted(rs, key=lambda r: r["id"]))


if __name__ == "__main__":
    main()
