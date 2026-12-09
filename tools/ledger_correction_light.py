"""Add the correction-light measurements (H0, V_ud neutron decay, interstellar Li) and their sources to the ledger.

Approved by Damian on Dec 9, 2026 (3:45 PM EST): "Map all the new sources' labels ... the standard way as 1σ intervals, and add them
to the ledger." Values and uncertainty text are as printed; the source's own label is kept in confidence / unc_label_source; the
mapped label comes from the approved rows 34-41 of data/label_mapping.jsonl. use_for_dial = 0 for all rows: none is a dial bar.
Run once: python tools/ledger_correction_light.py [--write]   (then python tools/apply_labels.py is not needed: labels are filled here)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from toedata import labels, store  # noqa: E402
from toedata.exact import as_text, parse_printed  # noqa: E402

LED = store.LEDGER
APPROVED = "Approved by Damian on 2026-12-09 (3:45 PM EST): standard mapping, added to the ledger."
SHA = {
    "tdcosmo-2025": "e94a728864f3afe9cc7672b97918ff366863a55df183ba116c3ceff526a7f5c7",
    "h0licow-xiii-2020": "879f65dc8d29b1dd11b46ed7f15f8fbffb498d4d8695826876a64396660f4623",
    "mcp-2020": "c9f2d2b626fee60d77928856d217a2cbe546f06c69cd9e7ac804f4ab652e731a",
    "gw170817-h0-2017": "092484465d79492675bdc69e7dbcc9ea1511cfb8b1e4eddf18dc78f9b31c92ed",
    "gwtc3-cosmo-2023": "0ec97718466f7de040acbafc7796528a536597f20de3474c6dc787db92df1f86",
    "howk-2012": "c8c9ac6a497eadab3393fd081a1c9ad01024b142937d37b5a797c5c2fae68762",
    "molaro-2024": "c0dc4257f0d8265ea06be63cbd90221004513eaf7c416aff55f4d02aa54ae017",
}
PDG67_SHA = "a0d717b9e0695dd6b8768a430e8b7c971c3cb8fc237e9cb7e677c4619590cd0e"
PDG67_URL = "https://pdg.lbl.gov/2026/reviews/rpp2026-rev-vud-vus.pdf"

SOURCES = [
    {"id": "tdcosmo-2025", "title": "TDCOSMO 2025: Cosmological constraints from strong lensing time delays",
     "citation": "TDCOSMO Collaboration (S. Birrer et al.), arXiv:2506.03023 (Astronomy & Astrophysics, 2025)",
     "url": "https://arxiv.org/pdf/2506.03023", "version": "arXiv PDF sha256 " + SHA["tdcosmo-2025"], "published": "2025"},
    {"id": "h0licow-xiii-2020", "title": "H0LiCOW XIII. A 2.4% measurement of H0 from lensed quasars",
     "citation": "K. C. Wong et al., Mon. Not. R. Astron. Soc. 498, 1420 (2020), arXiv:1907.04869",
     "url": "https://arxiv.org/pdf/1907.04869", "version": "arXiv PDF sha256 " + SHA["h0licow-xiii-2020"], "published": "2020"},
    {"id": "mcp-2020", "title": "The Megamaser Cosmology Project. XIII. Combined Hubble Constant Constraints",
     "citation": "D. W. Pesce et al., Astrophys. J. Lett. 891, L1 (2020), arXiv:2001.09213",
     "url": "https://arxiv.org/pdf/2001.09213", "version": "arXiv PDF sha256 " + SHA["mcp-2020"], "published": "2020"},
    {"id": "gw170817-h0-2017", "title": "A gravitational-wave standard siren measurement of the Hubble constant",
     "citation": "B. P. Abbott et al. (LIGO Scientific Collaboration and Virgo Collaboration, 1M2H, DES, DLT40, Las Cumbres, VINROUGE, MASTER), Nature 551, 85 (2017), arXiv:1710.05835",
     "url": "https://arxiv.org/pdf/1710.05835", "version": "arXiv PDF sha256 " + SHA["gw170817-h0-2017"], "published": "2017"},
    {"id": "gwtc3-cosmo-2023", "title": "Constraints on the cosmic expansion history from GWTC-3",
     "citation": "R. Abbott et al. (LIGO Scientific, Virgo and KAGRA Collaborations), Astrophys. J. 949, 76 (2023), arXiv:2111.03604",
     "url": "https://arxiv.org/pdf/2111.03604", "version": "arXiv PDF sha256 " + SHA["gwtc3-cosmo-2023"], "published": "2023"},
    {"id": "howk-2012", "title": "Observation of interstellar lithium in the low-metallicity Small Magellanic Cloud",
     "citation": "J. C. Howk, N. Lehner, B. D. Fields, G. J. Mathews, Nature 489, 121 (2012), arXiv:1207.3081",
     "url": "https://arxiv.org/pdf/1207.3081", "version": "arXiv PDF sha256 " + SHA["howk-2012"], "published": "2012"},
    {"id": "molaro-2024", "title": "Extragalactic 85Rb/87Rb and 6Li/7Li ratios in the Small Magellanic Cloud",
     "citation": "P. Molaro, P. Bonifacio, G. Cupani, Astronomy & Astrophysics (2024), arXiv:2407.10818",
     "url": "https://arxiv.org/pdf/2407.10818", "version": "arXiv PDF sha256 " + SHA["molaro-2024"], "published": "2024"},
]

OBSERVABLE = {"id": "A_Li7", "domain_id": "early", "name": "Primordial lithium, A(7Li) scale", "symbol": "A(⁷Li)", "quantity_kind": "abundance",
              "dimensionless": 1, "unit": "dex", "why": "A(7Li) = log10(N(7Li)/N(H)) + 12 as printed by interstellar-gas papers. Not a dial bar.",
              "required": 0, "sort_order": 143}

H0U = "km s^-1 Mpc^-1"


def _row(i, obs, src, quantity, variant, vtext, utext, c, up, dn, unit, conf, table_ref, notes, limit=None):
    return {"id": i, "observable_id": obs, "source_id": src, "quantity": quantity, "variant": variant, "value_text": vtext,
            "uncertainty_text": utext, "value_real": c, "unc_plus": up, "unc_minus": dn, "range_low": None, "range_high": None, "unit": unit,
            "exact": 0, "truncated": 0, "limit_kind": limit, "confidence": conf, "bar_role": "experiment", "use_for_dial": 0,
            "table_ref": table_ref, "notes": notes}


def link(src):
    return f" Paper {SOURCES_BY_ID[src]['url']} sha256 {SHA[src]}."


SOURCES_BY_ID = {s["id"]: s for s in SOURCES}


def rows(first: int) -> list[dict]:
    out = []
    spec = [
        ("H0", "tdcosmo-2025", "H0", "tdcosmo_2025_flat_lcdm", "71.6 +3.9 −3.3 " + H0U, "+3.9 −3.3", 71.6, 3.9, 3.3, H0U, "68pct",
         "TDCOSMO 2025 abstract, flat ΛCDM",
         "TDCOSMO-2025 time-delay lens sample with Ω_m from Pantheon+, flat ΛCDM; analysis blinded; mass-sheet degeneracy included. Table note: 'Reported values are medians, with errors corresponding to the 16th and 84th percentiles'. No distance ladder."),
        ("H0", "h0licow-xiii-2020", "H0", "h0licow_xiii_2020_flat_lcdm", "73.3 +1.7 −1.8 " + H0U, "+1.7 −1.8", 73.3, 1.7, 1.8, H0U, "68pct",
         "H0LiCOW XIII abstract, flat ΛCDM",
         "Six lensed quasars with time delays, flat ΛCDM, power-law and composite mass models. Medians with 16th and 84th percentiles as printed. Superseded in method by TDCOSMO 2025, which relaxes the mass-profile assumption. No distance ladder."),
        ("H0", "mcp-2020", "H0", "mcp_2020_fiducial", "73.9 ± 3.0 " + H0U, "± 3.0", 73.9, 3.0, 3.0, H0U, "68pct",
         "MCP XIII abstract and Sec. 3",
         "Megamaser geometric distances (UGC 3789, NGC 6264, NGC 6323, NGC 5765b, CGCG 074-064, NGC 4258), fixed 250 km/s peculiar-velocity uncertainty, no peculiar-velocity corrections. 'we quote the posterior median and 1σ confidence interval (i.e., 16th to 84th percentile)'. Independent of distance ladders and the CMB."),
        ("H0", "gw170817-h0-2017", "H0", "gw170817_bright_siren", "70.0 +12.0 −8.0 " + H0U, "+12.0 −8.0", 70.0, 12.0, 8.0, H0U, "68.3pct_credible",
         "GW170817 siren paper, main text",
         "One bright standard siren (GW170817 with its optical counterpart NGC 4993). 'The maximum a posteriori value and minimal 68.3% credible interval from this PDF is H0 = 70.0+12.0−8.0 km s−1 Mpc−1'."),
        ("H0", "gwtc3-cosmo-2023", "H0", "gwtc3_spectral_with_gw170817", "68 +12 −8 " + H0U, "+12 −8", 68.0, 12.0, 8.0, H0U, "68pct_credible",
         "GWTC-3 cosmology abstract",
         "BBH redshifted-mass (spectral) sirens combined with GW170817 and its counterpart; abstract: 'H0 = 68+12−8 km s−1 Mpc−1 (68% credible interval)'. Not independent of the GW170817 row."),
        ("H0", "gwtc3-cosmo-2023", "H0", "gwtc3_galaxy_catalog_gladeplus", "68 +8 −6 " + H0U, "+8 −6", 68.0, 8.0, 6.0, H0U, "68pct_credible",
         "GWTC-3 cosmology abstract",
         "Dark sirens with the GLADE+ galaxy catalog, fixed BBH population, with GW170817 included. Abstract: 'H0 = 68+8−6 km s−1 Mpc−1 with the galaxy catalog method'. The abstract prints the 68% credible-interval label with the preceding spectral value, and the paper's intervals are 68% throughout; the label is applied to this row on that reading."),
    ]
    for k, (obs, src, q, var, vt, ut, c, up, dn, unit, conf, tref, note) in enumerate(spec):
        out.append(_row(first + k, obs, src, q, var, vt, ut, c, up, dn, unit, conf, tref, note + link(src)))
    k = len(spec)
    pdgn = ("PDG 2026 review 67 (Vud, Vus, the Cabibbo Angle, and CKM Unitarity), neutron decay. The printed line gives the components τn, λ, ΔR and the total; "
            "the total 'TOT' is the stored uncertainty and the components are not combined here. Paper " + PDG67_URL + " sha256 " + PDG67_SHA + ".")
    out.append(_row(first + k, "Vud", "pdg-2026", "|Vud|", "pdg_2026_neutron_average", "0.97441(28)τn(82)λ(13)ΔR(88)TOT",
                    "(88)TOT = 0.00088 in the last digits", 0.97441, 0.00088, 0.00088, "1", "TOT", "PDG 2026 review 67, eq. (67.7)",
                    "|Vud^n,PDG| = 0.97441(28)τn(82)λ(13)ΔR(88)TOT, PDG-average τn and λ. No nuclear-structure corrections. " + pdgn))
    out.append(_row(first + k + 1, "Vud", "pdg-2026", "|Vud|", "pdg_2026_neutron_best", "0.97413(20)τn(35)λ(13)ΔR(42)TOT",
                    "(42)TOT = 0.00042 in the last digits", 0.97413, 0.00042, 0.00042, "1", "TOT", "PDG 2026 review 67, eq. (67.8)",
                    "|Vud^n,best| = 0.97413(20)τn(35)λ(13)ΔR(42)TOT, best τn and λ values. No nuclear-structure corrections. " + pdgn))
    out.append(_row(first + k + 2, "Li7_H", "howk-2012", "7Li/H", "howk_2012_smc_interstellar", "(4.8 ± 1.8) × 10^-10", "± 1.8 × 10^-10", 4.8e-10, 1.8e-10, 1.8e-10, "1",
                    "1sigma", "Howk et al. 2012, Nature 489, 121, main text",
                    "'(7Li/H)SMC = (4.8 ± 1.8) × 10−10', from 7Li/K, SMC interstellar gas toward Sk 143 (AzV 456), present-day SMC [Fe/H] = −0.59 ± 0.06 (so it includes post-BBN Li; the paper notes the estimate leaves little room for chemical evolution). Ionization and dust corrections needed. Figure caption: '(All uncertainties are 1σ.)'." + link("howk-2012")))
    out.append(_row(first + k + 3, "A_Li7", "howk-2012", "A(7Li)", "howk_2012_smc_interstellar", "2.68 ± 0.16", "± 0.16", 2.68, 0.16, 0.16, "dex",
                    "1sigma", "Howk et al. 2012, Nature 489, 121, main text",
                    "'A(7Li)SMC = 2.68 ± 0.16' (the same measurement as the 7Li/H row, on the log scale; not a second measurement). Figure caption: '(All uncertainties are 1σ.)'." + link("howk-2012")))
    out.append(_row(first + k + 4, "A_Li7", "molaro-2024", "A(7Li)", "molaro_2024_smc_sk143", "2.16 (±0.12)", "(±0.12)", 2.16, 0.12, 0.12, "dex",
                    "unlabeled", "Molaro et al. 2024, eq. (4)",
                    "'A(7Li)SK143 = 2.16 (±0.12)' (eq. 4), abstract 'A(7Li) ≈ 2.2', SMC sightline Sk 143 with ESPRESSO, [Zn/H] = −1.28 ± 0.09, Li/K scaling. The paper prints no level for the error. Paper: 'the burning of Li inside the halo stars is probably not the solution for the cosmological 7Li problem'." + link("molaro-2024")))
    return out


def finish(r: dict) -> dict:
    v, st = parse_printed(r["value_text"])
    r["value_exact"], r["value_exact_status"] = as_text(v), st
    r["unc_label_source"] = r["confidence"]
    hits = labels.match("measurement", r["source_id"], r["confidence"], {"value_exact_status": st, "limit": r["limit_kind"] is not None})
    if len(hits) != 1:
        raise SystemExit(f"{r['id']}: {len(hits)} mapping rows apply to {r['source_id']} {r['confidence']}")
    r["unc_label_pgi"] = hits[0]["pgi_label"]
    return r


def main(argv):
    ids = [r["id"] for p in (LED / "measurement").glob("*.jsonl") for r in store.read_jsonl(p)]
    first = max(ids) + 1
    new = [finish(r) for r in rows(first)]
    print(f"{len(new)} rows, ids {new[0]['id']}..{new[-1]['id']}")
    if "--write" not in argv:
        for r in new:
            print(r["id"], r["observable_id"], r["variant"], r["value_text"], "->", r["unc_label_pgi"])
        return 0
    for src in SOURCES:
        path = LED / "source.jsonl"
        have = store.read_jsonl(path)
        if not any(s["id"] == src["id"] for s in have):
            store.write_jsonl(path, have + [src])
    op = LED / "observable.jsonl"
    obs = store.read_jsonl(op)
    if not any(o["id"] == OBSERVABLE["id"] for o in obs):
        store.write_jsonl(op, obs + [OBSERVABLE])
    by = {}
    for r in new:
        by.setdefault("pdg-2026" if r["source_id"] == "pdg-2026" else ("howk-molaro" if False else r["source_id"]), []).append(r)
    for src, rs in by.items():
        path = LED / "measurement" / f"{src}.jsonl"
        have = store.read_jsonl(path) if path.exists() else []
        store.write_jsonl(path, have + rs)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
