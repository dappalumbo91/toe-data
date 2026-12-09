"""Lithium as a puzzle piece (Damian, Dec 9, 2026, 3:18 PM EST: "when things miss in the same way ... that's normally a
puzzle piece"). Report-only: characterises the shared Li-7 miss with PRyMordial runs (vendor/bbn-prymordial/li_grid.json),
lines it up with the other shared misses in toe-data, reviews the published explanations (citations from PDG 2026
review 24 and the papers it cites), and states FSOT's gap predictions. Nothing here is a stored prediction.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

LIT = [
    {"class": "nuclear rates", "examples": "7Be(n,p)7Li, 7Be(d,p)2α and other 7Be-destroying channels; missed resonances",
     "status": "PDG 2026 §24.5: experimental searches have closed off the resonance possibilities, 'making a nuclear fix increasingly unlikely'.",
     "cites": "PDG 2026 rev. 24 §24.5 and its refs. [30, 95-100]: Cyburt et al. JCAP 1305 014 (2013); Chakraborty, Fields, Olive PRD 83 063006 (2011); "
              "Broggini et al. JCAP 1206 030 (2012); O'Malley et al. PRC 84 042801 (2011); Hammache et al. PRC 88 062802 (2013); Paris et al. NDS 120 184 (2014)",
     "fsot": "FSOT has no nuclear cross-section structure; nothing to derive. The grid below shows each key rate moved by its own 1σ changes Li-7 by 0.1-2.3%."},
    {"class": "stellar depletion (Spite plateau stars)", "examples": "atomic diffusion, rotational mixing, pre-main-sequence burning; plateau 'meltdown' at low [Fe/H]",
     "status": "PDG 2026: Li/H_p 'should be regarded as a lower bound rather than a direct measurement'; Li-6 non-detections now imply substantial depletion, "
               "'the leading resolution to the lithium problem'.",
     "cites": "Spite & Spite, Nature 297, 483 (1982); Korn et al., Nature 442, 657 (2006); Sbordone et al., A&A 522, A26 (2010); "
              "Fields & Olive, JCAP 10 (2022) 078 (arXiv:2204.03167); Borisov et al., A&A 690, A245 (2024); PDG 2026 rev. 24 eq. (24.4) and §24.5",
     "fsot": "Stellar astrophysics, outside FSOT. Compatible with FSOT's η; requires depletion by the factor in the table below."},
    {"class": "Li-6", "examples": "the 'second lithium problem'",
     "status": "Gone: ESPRESSO finds no Li-6 in three plateau stars, 2σ limits Li-6/Li-7 < 0.7%, 0.6%, 1.7%; SMC interstellar Li-6/Li-7 < 0.1.",
     "cites": "Wang et al., MNRAS 509, 1521 (2021) (arXiv:2110.03822); Molaro et al., A&A 690, A38 (2024) (arXiv:2407.10818); PDG 2026 §24.5",
     "fsot": "Standard BBN at FSOT's η gives Li-6/Li-7 ≈ 2×10⁻⁵ (table below), far under every limit."},
    {"class": "interstellar lithium (depletion-free probe)", "examples": "Li I 670.7 nm absorption in low-metallicity gas",
     "status": "Mixed: Howk et al. find SMC gas 'nearly equal to the BBN predictions'; Molaro et al. 2024 find A(7Li) ≈ 2.2 on the Sk 143 sightline "
               "([Zn/H] = −1.28), which 'differs from the expectation from big bang nucleosynthesis'.",
     "cites": "Howk et al., Nature 489, 121 (2012) (arXiv:1207.3081); Molaro et al., A&A 690, A38 (2024) (arXiv:2407.10818)",
     "fsot": "This is where FSOT's gap prediction can be tested (below)."},
    {"class": "late decays / non-thermal particles", "examples": "decaying relics injecting hadrons or photons during or after BBN",
     "status": "PDG 2026: D/H precision 'now forces particle injection scenarios to make very small 7Li perturbations — far short of the level needed', "
               "except an MeV-scale deuteron-dissociation model.",
     "cites": "Jedamzik, PRD 70 063524 (2004); Kawasaki, Kohri, Moroi, PRD 71 083502 (2005); Goudelis, Pospelov, Pradler, PRL 116 211303 (2016); "
              "Jedamzik & Pospelov, NJP 11 105028 (2009)",
     "fsot": "FSOT has no unstable relic with a mass and lifetime; adding one would be a new free parameter. Not derivable."},
    {"class": "varying fundamental constants", "examples": "weaker deuteron binding at BBN",
     "status": "Model-dependent; raises D/H while lowering Li (PDG 2026 §24.5).",
     "cites": "Coc et al., PRD 76 023511 (2007); Berengut et al., PRD 87 085018 (2013); Martins, A&A 646 A47 (2021)",
     "fsot": "FSOT's constants (α, mass ratios) are fixed closed forms with no time dependence, so FSOT predicts no variation: this class is excluded "
             "within FSOT, not derived."},
    {"class": "entropy change between BBN and CMB (e.g. photon cooling)", "examples": "η_BBN ≠ η_CMB",
     "status": "PDG 2026: no CMB spectral distortions allows no significant energy injection up to z ~ 10⁷; and Li needs η_BBN ≈ 3.2×10⁻¹⁰ (grid), where D/H is ~7×10⁻⁵.",
     "cites": "Fixsen et al., ApJ 473, 576 (1996); PDG 2026 §24.5",
     "fsot": "FSOT's own two η values (η leaf 6.14 vs the D/H route 5.98) differ by 2.6%, far too little and lowering Li by only 5%."},
]


def _z(v, m):
    return (v - m["value_real"]) / (m["unc_plus"] if v >= m["value_real"] else m["unc_minus"])


def build(meas, seeds):
    g = json.loads((ROOT / "vendor" / "bbn-prymordial" / "li_grid.json").read_text(encoding="utf-8"))
    r = g["runs"]
    mli, mdh, myp = meas[("Li7_H", "pdg_2026_recommended")], meas[("D_H", "pdg_2026_recommended")], meas[("Y_p", "pdg_2026_recommended")]
    rows = []
    for k, x in r.items():
        rows.append({"config": k, "eta10": x["cfg"]["eta"] * 1e10, "N_eff": x["Neff"], "tau_n": x["cfg"]["tau"], "nacreii": x["cfg"].get("nacre", False),
                     "rate_shift": x["cfg"].get("p", {}), "D_H": x["DH"], "z_D_H": _z(x["DH"], mdh), "Y_p": x["YP_BBN"], "z_Y_p": _z(x["YP_BBN"], myp),
                     "He3_H": x["He3H"], "Li7_H": x["Li7H"], "z_Li7_H": _z(x["Li7H"], mli), "Li7_over_measured": x["Li7H"] / mli["value_real"],
                     "Be7_share": x["Be7_share"], "Li6_H": x["Li6H"], "Li6_over_Li7": x["Li6H"] / x["Li7H"]})
    b = r["base"]
    L = lambda k: math.log(r[k]["Li7H"])
    sens = {
        "dlnLi_dlneta": (L("eta_6.8") - L("eta_5.5")) / math.log(6.8 / 5.5),
        "dlnDH_dlneta": (math.log(r["eta_6.8"]["DH"]) - math.log(r["eta_5.5"]["DH"])) / math.log(6.8 / 5.5),
        "dlnLi_dNeff": (L("neff_p0.3") - L("neff_m0.3")) / (r["neff_p0.3"]["Neff"] - r["neff_m0.3"]["Neff"]),
        "dYp_dNeff": (r["neff_p0.3"]["YP_BBN"] - r["neff_m0.3"]["YP_BBN"]) / (r["neff_p0.3"]["Neff"] - r["neff_m0.3"]["Neff"]),
        "dlnLi_dtau_per_s": (L("tau_879.4") - L("tau_877.75")) / 1.65,
        "nacreii_vs_primat": r["nacreii"]["Li7H"] / b["Li7H"] - 1,
    }
    per_rate = {}
    for rx in ("He3aBe7g", "Be7nLi7p", "Be7daap", "Li7paa", "dpHe3g", "Be7naa"):
        per_rate[rx] = r[f"p_{rx}_+1"]["Li7H"] / b["Li7H"] - 1
    per_rate["He3aBe7g"] = 0.5 * (r["p_He3aBe7g_+1"]["Li7H"] - r["p_He3aBe7g_-1"]["Li7H"]) / b["Li7H"]
    rate_sigma = math.sqrt(sum(v * v for v in per_rate.values()))
    factor = b["Li7H"] / mli["value_real"]
    # what each single knob would need (log-linear, flagged as extrapolation)
    need = {
        "eta10_for_measured_Li": None,
        "DeltaNeff_for_measured_Li": math.log(1 / factor) / sens["dlnLi_dNeff"],
        "rate_sigmas_for_measured_Li": math.log(factor) / rate_sigma,
    }
    need["Y_p_at_that_DeltaNeff"] = b["YP_BBN"] + sens["dYp_dNeff"] * need["DeltaNeff_for_measured_Li"]
    need["z_Y_p_at_that_DeltaNeff"] = _z(need["Y_p_at_that_DeltaNeff"], myp)
    lo, hi = r["eta_3.0"], r["eta_5.5"]
    s = (math.log(hi["Li7H"]) - math.log(lo["Li7H"])) / math.log(5.5 / 3.0)
    eta_need = 3.0 * (mli["value_real"] / lo["Li7H"]) ** (1 / s)
    sd = (math.log(hi["DH"]) - math.log(lo["DH"])) / math.log(5.5 / 3.0)
    need["eta10_for_measured_Li"] = eta_need
    need["D_H_at_that_eta"] = lo["DH"] * (eta_need / 3.0) ** sd
    need["z_D_H_at_that_eta"] = _z(need["D_H_at_that_eta"], mdh)

    # shared misses: FSOT vs the mainstream reference, same measured row
    h0l = meas[("H0", "h0dn_2026_local")]
    pl = meas[("H0", "planck_2018_lcdm")]["value_real"]
    vud = meas[("Vud", "pdg_2026_magnitude")]
    shared = [
        {"miss": "Li-7/H (#%d)" % mli["id"], "fsot": _z(b["Li7H"], mli), "mainstream": _z(r["planck_eta"]["Li7H"], mli),
         "mainstream_ref": "standard BBN at Planck's ω_b (PRyMordial, PRIMAT)", "same_way": True,
         "environment_dependent_step": "stellar-atmosphere Li in old halo stars (depletion model)",
         "correction_light_route": "interstellar Li in low-metallicity gas: Howk 2012 near BBN; Molaro 2024 low (mixed)"},
        {"miss": "H0 local ladder (#%d)" % h0l["id"], "fsot": _z(seeds["H0"], h0l), "mainstream": _z(pl, h0l),
         "mainstream_ref": "Planck 2018 base-ΛCDM H0 67.36 (#408)", "same_way": True,
         "environment_dependent_step": "Cepheid/SN Ia distance-ladder calibration",
         "correction_light_route": "no ladder-independent late-time H0 row in toe-data (cannot test here)"},
        {"miss": "CKM first row (V_ud #%d)" % vud["id"], "fsot": _z(seeds["Vud"], vud),
         "mainstream": (1 - 0.9983) / 0.0007, "mainstream_ref": "SM unitarity 1 vs PDG 2026 eq. (67.21) row-1 sum of squared moduli = 0.9983(7) (z of the SM value)",
         "same_way": True, "environment_dependent_step": "superallowed nuclear β decay with the nuclear-structure correction δ_NS",
         "correction_light_route": "neutron decay, PDG 2026 eqs. (67.7)/(67.8): FSOT −0.10σ / +0.46σ"},
        {"miss": "sin²θ23 (NuFIT 6.1 NO)", "fsot": None, "mainstream": None, "mainstream_ref": "the SM does not predict θ23 (it is an input)",
         "same_way": False, "environment_dependent_step": "octant/ordering choice of the global fit",
         "correction_light_route": "IO column: FSOT −0.19σ"},
        {"miss": "S8 (weak lensing)", "fsot": None, "mainstream": None, "mainstream_ref": "no weak-lensing S8 row in toe-data; Planck σ8 (#406) only, FSOT −0.45σ",
         "same_way": None, "environment_dependent_step": "", "correction_light_route": "cannot test with toe-data rows"},
        {"miss": "D/H (#%d)" % mdh["id"], "fsot": seeds["z_DH_leaf"], "mainstream": _z(r["planck_eta"]["DH"], mdh),
         "mainstream_ref": "standard BBN at Planck's ω_b (PRIMAT); NACRE II gives −0.26σ", "same_way": False,
         "environment_dependent_step": "nuclear rate set", "correction_light_route": "opposite signs: not a shared miss"},
    ]
    # gap predictions from FSOT's own η through standard BBN
    li_lo = min(r["dh_route_eta"]["Li7H"], r["nacreii"]["Li7H"]); li_hi = b["Li7H"]
    A = lambda x: 12 + math.log10(x)
    pred = {
        "Li7_H_primordial": b["Li7H"], "Li7_H_rate_sigma_frac": rate_sigma, "Li7_H_range_fsot_eta_routes_and_rate_sets": [li_lo, li_hi],
        "A_Li_central": A(b["Li7H"]), "A_Li_range": [A(li_lo * (1 - rate_sigma)), A(li_hi * (1 + rate_sigma))],
        "Li6_H": b["Li6H"], "Li6_over_Li7": b["Li6H"] / b["Li7H"], "Be7_share": b["Be7_share"],
        "He3_H": b["He3H"], "He3_H_nacreii": r["nacreii"]["He3H"],
        "depletion_factor_needed_vs_PDG": factor, "depletion_dex": math.log10(factor),
        "statements": [
            "Primordial Li-7/H from FSOT's η through standard BBN: %.2f×10⁻¹⁰ (PRIMAT) with a ±%.1f%% rate uncertainty; across FSOT's two η routes and both "
            "rate sets 5.0-5.7×10⁻¹⁰, i.e. A(Li) = 2.70-2.76." % (b["Li7H"] * 1e10, 100 * rate_sigma),
            "Depletion-free test: interstellar Li in gas too metal-poor for Galactic Li production must sit near A(Li) ≈ 2.7. If several such "
            "sightlines settle at A(Li) ≈ 2.2 (as Molaro et al. 2024 report for one SMC sightline), stellar depletion cannot be the answer and FSOT "
            "plus standard BBN is falsified for lithium.",
            "Plateau envelope: no unevolved halo dwarf below [Fe/H] ≈ −1.5 should show A(Li) above about 2.76; a robust star above it falsifies FSOT's η.",
            "Li-6: primordial Li-6/H = %.1e (Li-6/Li-7 = %.1e); any detected Li-6 is post-BBN (cosmic rays)." % (b["Li6H"], b["Li6H"] / b["Li7H"]),
            "He-3: primordial ³He/H = %.2f×10⁻⁵ (PRIMAT), %.2f×10⁻⁵ (NACRE II); toe-data has no ³He row to score it against." % (b["He3H"] * 1e5, r["nacreii"]["He3H"] * 1e5),
            "%.1f%% of primordial mass-7 is made as ⁷Be (decays to ⁷Li by electron capture), so the Li problem is a ⁷Be-production problem." % (100 * b["Be7_share"]),
        ],
    }
    bh = ("Damian's black-hole/expansion hypothesis acts when black holes exist, long after BBN (t ≈ 1-1000 s). It cannot change η, the BBN expansion "
          "rate or the nuclear rates, so it does not reach lithium. If any extra energy did speed up expansion during BBN, Li-7 falls only %.1f%% per unit "
          "of N_eff; matching the measured Li would need ΔN_eff ≈ %+.0f, which drives Y_p to about %.2f (z ≈ %+.0f, linear extrapolation). The connection "
          "is structural only: Li-7, H0 and V_ud are each a theory-clean early value against a late measurement that leans on an environment-dependent "
          "correction. That shared shape is a lead, not evidence; it is not forced into a mechanism here."
          % (-100 * sens["dlnLi_dNeff"], need["DeltaNeff_for_measured_Li"], need["Y_p_at_that_DeltaNeff"], need["z_Y_p_at_that_DeltaNeff"]))
    return {"status": "report-only; no candidate mechanism emerged from FSOT's structure without a new parameter, so nothing is scored into the total",
            "grid_meta": {k: g[k] for k in ("code", "commit", "paper", "local_patch", "base", "rate_shift_convention")},
            "measured": {"Li7_H": mli["value_text"], "D_H": mdh["value_text"], "Y_p": myp["value_text"],
                         "pdg_note": "PDG 2026 eq. (24.4) text: 'Strictly speaking, the inferred primordial 7Li abundance should be regarded as a lower bound "
                                     "rather than a direct measurement.' toe-data stores it two-sided (#%d) and, approved by Damian on Dec 9, 2026, also as a lower bound (#5555; see the lower-bound section)." % mli["id"]},
            "rows": rows, "sensitivities": sens, "per_rate_1sigma": per_rate, "rate_sigma_frac": rate_sigma, "single_knob_needs": need,
            "shared_misses": shared, "literature": LIT, "gap_predictions": pred, "black_hole_link": bh}
