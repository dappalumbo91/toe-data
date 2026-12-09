"""PDG 2024 stragglers left in the dial ledger after tools/ledger_pdg2026.py.

Damian's discard rule (Dec 9, 2026): a superseded older edition of the same source series is replaced by the newest
verified print and the old print is logged in reports/discarded.*. Checked on Dec 9, 2026 against the PDG 2026 reviews
24 (Big-Bang nucleosynthesis, rpp2026-rev-bbang-nucleosynthesis.pdf, revised August 2025) and 67 (Vud, Vus, the
Cabibbo angle, and CKM unitarity, rpp2026-rev-vud-vus.pdf, revised August 2025), both read from the PDFs:
  * review 67 prints equation (67.21) 0.9983(6)(4), "about an overall 2 sigma deviation", "3 sigma if nuclear structure
    uncertainties are ignored" and section 67.3 "0.9983(7)" exactly as the 2024 edition did -> failure ckm-pdg-2024 is
    relabelled ckm-pdg-2026 (same print).
  * review 24 prints the Planck damping-tail helium "0.239 +0.024 -0.025 ... both at 95% CL [83]" as the 2024 edition
    did -> ledger measurement #421 cites the 2026 edition (same print).
  * review 24 section 24.5 prints "a factor of 3.3, corresponding to a 4.4 sigma discrepancy" against eq. (24.4) =
    (1.45 +- 0.25) x 10^-10, citing Fields et al. as [45]; the 2024 edition printed 3.1, (1.6 +- 0.3) and [44].
    -> failure lithium-review text and its paper claim follow the 2026 print (the quoted 4.4 sigma is unchanged).

    python tools/ledger_pdg2026_stragglers.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402

LEDGER, ON = store.LEDGER, "2026-12-09"
BBN_URL = "https://pdg.lbl.gov/2026/reviews/rpp2026-rev-bbang-nucleosynthesis.pdf"
VUD_URL = "https://pdg.lbl.gov/2026/reviews/rpp2026-rev-vud-vus.pdf"
PDG26 = "F. Takahashi et al. (Particle Data Group), Int. J. Mod. Phys. A 41, 2630011 (2026)"
LOG = []


def log(table, rid, group, old_text, new_text, reason, verified, old_row=None):
    LOG.append({"layer": "ledger.text", "id": f"ledger {table} {rid}", "group": group, "class": "b", "value_text": old_text, "unc_text": None, "unit": None,
                "source_as_recorded": "PDG 2024 review (Phys. Rev. D 110, 030001 (2024))",
                "origin": {"repo": "toe-data", "commit": "278fb69", "path": f"data/ledger/{table}.jsonl", "line": None},
                "old_row": old_row or {}, "reason": reason, "kept_instead": [new_text], "verified_against": verified, "discarded_on": ON})


def rows(t):
    return store.ledger_rows(t)


def save(t, rs):
    store.write_jsonl(LEDGER / f"{t}.jsonl", rs)


def sub(text, pairs):
    for a, b in pairs:
        if a not in text:
            raise SystemExit(f"missing {a!r}")
        text = text.replace(a, b)
    return text


def main():
    # ---- measurement #421 (Planck damping-tail helium): same print, 2026 edition
    ms = store.ledger_rows("measurement")
    r = next(m for m in ms if m["id"] == 421)
    old = r["table_ref"]
    r["table_ref"] = "PDG 2026 review 24 (revised August 2025), section 24.4, quoting Planck TT,TE,EE+lowE+lensing"
    r["notes"] += " The PDG 2026 review 24 prints 'a 4He mass fraction 0.239 +0.024 -0.025 ... both at 95% CL [83]' (the same print as the PDG 2024 edition)."
    log("measurement", "#421", "Y_p", f"0.239 +0.024 −0.025 (95% CL); table_ref: {old}", f"ledger measurement #421 (edition relabelled in place): {r['table_ref']}",
        "PDG 2024 review 24 citation replaced by the PDG 2026 review 24 (same print, edition relabelled)", f"PDG 2026 review 24 section 24.4 ({BBN_URL})",
        {"table_ref": old, "value_text": r["value_text"]})
    by = {}
    for m in ms:
        by.setdefault(m["source_id"], []).append(m)
    for sid, rs in by.items():
        store.write_jsonl(LEDGER / "measurement" / f"{sid}.jsonl", sorted(rs, key=lambda x: x["id"]))

    # ---- papers
    papers = rows("paper")
    for p in papers:
        if p["id"] == "pdg-vud-2024":
            old = dict(p)
            p.update(id="pdg-vud-2026", title="67. Vud, Vus the Cabibbo Angle, and CKM Unitarity", authors="E. Blucher, G. D'Ambrosio, and W. J. Marciano, in the 2026 Review",
                     year=2026, venue="Review of Particle Physics 2026, review 67, revised August 2025",
                     citation=f"{PDG26}, review 67, revised August 2025 by E. Blucher, G. D'Ambrosio, and W. J. Marciano", doi=None, url_read=VUD_URL, read_on=ON)
            log("paper", "pdg-vud-2024", "ckm-pdg", old["citation"], f"paper pdg-vud-2026: {p['citation']}", "PDG 2024 review 67 replaced by the PDG 2026 review 67 (same equation (67.21) and section 67.3 prints)",
                f"PDG 2026 review 67, equation (67.21) and section 67.3 ({VUD_URL})", old)
        elif p["id"] == "pdg-bbn-2024":
            old = dict(p)
            p.update(id="pdg-bbn-2026", authors="Particle Data Group (B. D. Fields, P. Molaro, and S. Sarkar, in the 2026 Review)", year=2026,
                     venue="Review of Particle Physics 2026, review 24, revised August 2025", citation=f"{PDG26}, review 24, revised August 2025 by B. D. Fields, P. Molaro, and S. Sarkar",
                     doi=None, url_read=BBN_URL, read_on=ON, not_read=p["not_read"].replace("Reference [44]", "Reference [45]"))
            log("paper", "pdg-bbn-2024", "bbn", old["citation"], f"paper pdg-bbn-2026: {p['citation']}", "PDG 2024 review 24 replaced by the PDG 2026 review 24 (section 24.5 now prints a factor of 3.3; eq. (24.4) is (1.45 ± 0.25) × 10^-10; Fields et al. is reference [45])",
                f"PDG 2026 review 24, sections 24.4 and 24.5 ({BBN_URL})", old)
        elif p["id"] == "fields-2020" and "[44]" in json.dumps(p, ensure_ascii=False):
            old = dict(p)
            for k, v in p.items():
                if isinstance(v, str) and "[44]" in v:
                    p[k] = v.replace("PDG review 24 reference [44]", "PDG 2026 review 24 reference [45]").replace("[44]", "[45]")
            log("paper", "fields-2020", "bbn", json.dumps({k: old[k] for k in old if isinstance(old[k], str) and "[44]" in old[k]}, ensure_ascii=False),
                "reference number follows the 2026 edition: [45]", "PDG 2024 review 24 numbered the Fields et al. reference [44]; the 2026 edition numbers it [45]", f"PDG 2026 review 24 reference list ({BBN_URL})", old)
    save("paper", papers)

    # ---- failure rows
    fails = rows("failure")
    for f in fails:
        if f["id"] == "ckm-pdg-2024":
            old = dict(f)
            f.update(how=f["how"].replace("Review 67 gives", "Review 67 of the PDG 2026 edition (revised August 2025) gives"),
                     degree_text=f["degree_text"].replace("Review 67:", "PDG 2026 review 67:"),
                     would_pass_if=f["would_pass_if"])
            log("failure", "ckm-pdg-2024", "Vud", old["degree_text"], f"failure ckm-pdg-2024 (id kept, because rules.py names it; print relabelled to PDG 2026): {f['degree_text']}",
                "PDG 2024 review 67 quote replaced by the PDG 2026 review 67 quote (identical equation (67.21), 2 sigma / 3 sigma sentence and section 67.3 sum)",
                f"PDG 2026 review 67 ({VUD_URL}): Eq. (67.21) 0.9983(6)(4); 'about an overall 2 sigma deviation from unitarity. (The deviation increases to 3 sigma if nuclear structure uncertainties are ignored.)'; section 67.3 '0.9983(7)'", old)
        elif f["id"] == "lithium-review":
            old = dict(f)
            f["how"] = sub(f["how"], [("(1.6 ± 0.3) × 10^−10", "(1.45 ± 0.25) × 10^−10"), ("reference [44]", "reference [45]"), ("a factor of 3.1", "a factor of 3.3"), ("Reference [44]", "Reference [45]")])
            f["degree_text"] = sub(f["degree_text"], [("factor 3.1", "factor 3.3")])
            f["formula"] = sub(f["formula"], [("factor 3.1", "factor 3.3")])
            log("failure", "lithium-review", "Li7_H", old["degree_text"], f"failure lithium-review: {f['degree_text']}",
                "PDG 2024 review 24 section 24.5 wording (factor 3.1, observed (1.6 ± 0.3), reference [44]) replaced by the PDG 2026 wording; the quoted 4.4σ is unchanged",
                f"PDG 2026 review 24 section 24.5: 'Li/H|p = (4.72 ± 0.7) × 10^-10 (24.10) exceeds the prediction of eq. 24.4 by a factor of 3.3, corresponding to a 4.4σ discrepancy'; eq. (24.4) = (1.45 ± 0.25) × 10^-10 ({BBN_URL})", {k: old[k] for k in ("how", "degree_text", "formula")})
    save("failure", fails)

    fp = rows("failure_paper")
    for x in fp:
        if x["paper_id"] == "pdg-vud-2024":
            x["paper_id"] = "pdg-vud-2026"
        elif x["paper_id"] == "pdg-bbn-2024":
            x["paper_id"] = "pdg-bbn-2026"
            if x["failure_id"] == "lithium-review":
                old = x["claim"]
                x["claim"] = sub(x["claim"], [("reference [44]", "reference [45]"), ("a factor 3.1", "a factor 3.3"), ("(1.6 ± 0.3) × 10^−10", "(1.45 ± 0.25) × 10^−10")]) if "a factor 3.1" in x["claim"] else sub(x["claim"], [("reference [44]", "reference [45]"), ("factor 3.1", "factor 3.3"), ("(1.6 ± 0.3) × 10^−10", "(1.45 ± 0.25) × 10^−10")])
                log("failure_paper", "lithium-review", "Li7_H", old, x["claim"], "PDG 2024 wording replaced by the PDG 2026 wording", f"PDG 2026 review 24 section 24.5 ({BBN_URL})", {"claim": old})
    save("failure_paper", fp)

    # ---- solution / pathway / dial_target text that named the 2024 edition or the old variants
    sols = rows("solution")
    for s in sols:
        if s["id"] == "ckm-row1":
            old = s["result_text"]
            s["result_text"] = sub(s["result_text"], [("The PDG 2024 review's correlated result", "The PDG 2026 review's correlated result")])
            log("solution", "ckm-row1", "Vud", old, s["result_text"], "PDG 2024 review 67 named; the 2026 edition prints the same 0.9983(7)", f"PDG 2026 review 67 section 67.3 ({VUD_URL})", {"result_text": old})
    save("solution", sols)
    paths = rows("pathway")
    for p in paths:
        if p["id"] == "electroweak-bosons":
            old = p["thought"]
            p["thought"] = sub(p["thought"], [("The PDG 2024 masses are a later average", "The PDG 2026 masses are a later average")])
            log("pathway", "electroweak-bosons", "m_W", old[-160:], p["thought"][-160:], "the stored W, Z, H, t masses are the PDG 2026 Monte Carlo table now", "ledger measurements #368-#374 (pdg-2026-mc)", {"thought": old})
        elif p["id"] == "bbn":
            old = p["thought"]
            p["thought"] = sub(p["thought"], [("The PDG 2024 review says", "The PDG 2026 review says")])
            log("pathway", "bbn", "bbn", old[:300], p["thought"][:300], "PDG 2024 review 24 named; the 2026 edition prints the same agreement statement (section 24.4)", f"PDG 2026 review 24 ({BBN_URL})", {"thought": old})
    save("pathway", paths)
    targets = rows("dial_target")
    for d in targets:
        if d["variant"] in ("pdg_2024_recommended", "pdg_2024_magnitude"):
            old = dict(d)
            d["variant"] = d["variant"].replace("2024", "2026")
            if d["id"] == "face-lithium":
                d["statement"] = d["statement"].replace("(1.6 ± 0.3)×10^−10", "(1.45 ± 0.25)×10^−10")
            log("dial_target", d["id"], d["observable_id"], f"variant {old['variant']}; {old['statement'][:80]}", f"variant {d['variant']}; {d['statement'][:80]}",
                "dial variant renamed with the PDG 2026 ledger update (09b822f) but the face still named the 2024 variant", "ledger measurements of that observable (variant pdg_2026_*)", old)
    save("dial_target", targets)

    prior = store.ROOT / "reports" / "discarded.jsonl"
    old_log = [d for d in store.read_jsonl(prior) if d.get("layer") != "ledger.text"]
    store.write_jsonl(prior, old_log + LOG)
    print(json.dumps({"text_rows_updated": len(LOG)}))


if __name__ == "__main__":
    main()
