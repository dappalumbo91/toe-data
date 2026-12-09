"""Second half of the dial-ledger PDG 2026 update: narrative and derived text that quotes the replaced prints,
the ledger prediction notes whose bar status changed, and the predictions' compares_to links.

    python tools/ledger_pdg2026_text.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402

LEDGER = store.LEDGER


def table(name):
    return store.ledger_rows(name)


def save(name, rows):
    store.write_jsonl(LEDGER / f"{name}.jsonl", rows)


def edit(rows, rid, **kw):
    for r in rows:
        if r["id"] == rid:
            for k, v in kw.items():
                assert k in r, (rid, k)
                r[k] = v
            return
    raise KeyError(rid)


def sub(rows, rid, key, old, new):
    for r in rows:
        if r["id"] == rid:
            assert old in r[key], (rid, key, old, r[key])
            r[key] = r[key].replace(old, new)
            return
    raise KeyError(rid)


def main():
    meas = {r["id"]: r for r in table("measurement")}
    # --- solution
    sol = table("solution")
    onshell = 1 - (80.362 / 91.1879) ** 2
    edit(sol, "m-H", result_text="PDG Monte Carlo mass 125.13 ± 0.11 GeV. With v = 246.22 GeV this fixes λ and does not explain it.", result_real=125.13)
    edit(sol, "m-W", result_text=f"PDG Monte Carlo M_W = 80.362 GeV. With the PDG Z mass the on-shell angle is {onshell:.6f}. The CODATA 2022 on-shell angle is 0.22305 ± 0.00023.", result_real=80.362)
    edit(sol, "m-Z", result_text="PDG Monte Carlo M_Z = 91.1879 GeV. The ratio to the W mass defines the on-shell weak angle.", result_real=91.1879)
    vud, vus, vub = 0.97367, 0.22431, 0.00389
    sud, sus, sub_ = 0.00032, 0.00085, 0.00016
    ssum = vud ** 2 + vus ** 2 + vub ** 2
    sig = math.sqrt((2 * vud * sud) ** 2 + (2 * vus * sus) ** 2 + (2 * vub * sub_) ** 2)
    zck = (ssum - 1) / sig
    edit(sol, "ckm-row1", result_text=f"The three stored magnitudes, summed without correlations, give {ssum:.5f}. A rough uncorrelated uncertainty is {sig:.4f}, so the deficit is z ≈ {zck:.2f}. The PDG 2024 review's correlated result is 0.9983(7).",
         result_real=ssum)
    sub(sol, "Y_p", "result_text", "PDG 2024", "PDG 2026")
    edit(sol, "D_H", result_text="The PDG 2026 recommended primordial deuterium abundance is (25.08 ± 0.29) × 10^-6.", result_real=2.508e-05)
    edit(sol, "Li7_H", result_text="The PDG 2026 recommended primordial lithium abundance is (1.45 ± 0.25) × 10^-10.", result_real=1.45e-10)
    edit(sol, "tau-n", result_text="The PDG 2026 BBN review uses τ_n = 878.4 ± 0.5 s from the baryon listings.", result_real=878.4)
    edit(sol, "gw150914", result_text="The GWTC-1 catalog (Table III) reports a source-frame final mass of 63.1 +3.4 −3.0 solar masses at 90% credibility, with final spin 0.69 +0.05 −0.04.", result_real=63.1)
    save("solution", sol)
    # --- failure rows that store a residual against a changed dial
    fl = table("failure")
    z_li = (4.72e-10 - 1.45e-10) / math.sqrt(0.72e-10 ** 2 + 0.25e-10 ** 2)
    edit(fl, "fields-lithium", degree_value=z_li, degree_text=f"Ledger residual of equation (25) against the lithium dial: z = {z_li:.2f}. The review's 4.4σ stays on lithium-review.",
         formula="(4.72×10^−10 − 1.45×10^−10) / sqrt((0.72×10^−10)^2 + (0.25×10^−10)^2), from the quote and the dial.")
    sub(fl, "fields-lithium", "how", "The dial bar is the observed (1.6 ± 0.3)×10^−10.", "The dial bar is the observed (1.45 ± 0.25)×10^−10 (PDG 2026).")
    z_d = (2.57e-5 - 2.508e-5) / math.sqrt(0.13e-5 ** 2 + 0.029e-5 ** 2)
    edit(fl, "fields-deuterium", degree_value=z_d, degree_text=f"Ledger residual of equation (23) against the deuterium dial: z = {z_d:.2f}.")
    sub(fl, "fields-deuterium", "how", "(25.47 ± 0.29)×10^−6", "(25.08 ± 0.29)×10^−6")
    edit(fl, "ckm-uncorrelated", degree_value=zck, degree_text=f"Uncorrelated reading z = {zck:.2f}, sum = {ssum:.5f}. Not a replacement for the PDG fit.")
    save("failure", fl)
    # --- observable / dataset / checklist / pathway text
    ob = table("observable")
    for oid in ("Y_p", "D_H", "Li7_H"):
        sub(ob, oid, "why", "PDG 2024", "PDG 2026")
    save("observable", ob)
    ds = table("dataset")
    edit(ds, "bbn", source_id="pdg-2026", url="https://pdg.lbl.gov/2026/reviews/rpp2026-rev-bbang-nucleosynthesis.pdf",
         notes="PDG 2026 recommended Y_p, D/H, and 7Li/H are loaded. A single standard-BBN yield center is not quoted in that review.")
    edit(ds, "pdg-cross-sections", source_id="pdg-2026", url="https://pdg.lbl.gov/2026/listings/rpp2026-list-z-boson.pdf")
    edit(ds, "pdg-mc-file", name="PDG 2026 Monte Carlo masses and widths", source_id="pdg-2026-mc", url="https://pdg.lbl.gov/2026/mcdata/mass_width_2026.txt",
         local_path="vendor/mass_width_2026.txt",
         notes="Imported into pdg_particle (the 2024 file vendor/mass_width_2024.txt is kept for traceability; the 231 particles it shares with the 2026 file carry the 2026 prints, f(2)(2150) is 2026-only and not imported). Named particles used on the dial are also copied into measurement.")
    sub(ds, "gwosc-events", "notes", "GW150914 source parameters are loaded.", "GW150914 source parameters (GWTC-1, Table III) are loaded.")
    save("dataset", ds)
    ck = table("checklist")
    sub(ck, "ckm", "detail", "Nine direct PDG 2024 magnitudes.", "Nine direct PDG 2026 magnitudes.")
    sub(ck, "bbn", "detail", "PDG 2024 recommended", "PDG 2026 recommended")
    save("checklist", ck)
    pw = table("pathway")
    sub(pw, "bbn", "steps", "The PDG 2024 recommended abundances", "The PDG 2026 recommended abundances")
    save("pathway", pw)
    # --- ledger prediction notes whose bar status flipped
    flipped = []
    preds = table("prediction")
    for p in preds:
        m = meas.get(p["measurement_id"])
        if not m or m["unc_plus"] in (None, 0) or "Inside the dial bar" not in (p["notes"] or ""):
            continue
        d = p["value_real"] - m["value_real"]
        z = d / (m["unc_plus"] if d >= 0 else m["unc_minus"])
        if abs(z) > 1:
            flipped.append((p["id"], m["id"], m["observable_id"], round(z, 2)))
            p["notes"] = p["notes"].replace("Inside the dial bar on the pinned engine.", "Was inside the PDG 2024 / detection-paper dial bar on the pinned engine; the dial bar was updated to the newer print on Dec 9, 2026 and this value is now outside it (see v_tension).")
    save("prediction", preds)
    # --- predictions: compares_to follows the kept record
    disc = [d for d in store.read_jsonl(store.ROOT / "reports" / "discarded.jsonl") if "layer" not in d]
    target = {d["id"]: d["kept_instead"][0] for d in disc}
    moved = {"main": 0, "bulk": 0}
    for path, row in list(store._walk(store.PREDICTIONS)):
        pass
    for kind, walker in (("main", False), ("bulk", True)):
        paths = {}
        for path, row in store._walk(store.PREDICTIONS, bulk=walker):
            paths.setdefault(path, []).append(row)
        for path, rows in paths.items():
            ch = False
            for r in rows:
                t = r.get("compares_to")
                if t in target:
                    k = target[t]
                    if k.startswith("ledger measurement"):
                        continue
                    r["compares_to"] = k
                    r.setdefault("notes", [])
                    if isinstance(r["notes"], list):
                        r["notes"] = list(r["notes"]) + [f"compares_to moved from {t} (older edition, discarded Dec 9, 2026) to {k}"]
                    moved[kind] += 1
                    ch = True
            if ch:
                store.write_jsonl(path, rows)
    print(json.dumps({"flipped_prediction_notes": flipped, "compares_to_moved": moved, "ckm_row1": [ssum, sig, zck],
                      "z_li": z_li, "z_d": z_d}))


if __name__ == "__main__":
    main()
