"""Li-7 lower bound (approved) and the correction-light shared-shape test (report-only).

The Li-7 lower-bound row #5555 is a ledger row (approved by Damian, 2026-12-09). Every other
measurement below is a staged transcription: each needs a label-mapping row that Damian has not
approved, so none is in the ledger and none is scored into any total. Values are as printed.
"""
import math
import sqlite3

STATUS = "report-only; staged rows await mapping approval"

# Staged transcriptions: (key, observable, printed text, center, plus, minus, source key, source label, correction class, note)
STAGED = [
    {"key": "tdcosmo2025", "observable": "H0", "printed": "H0 = 71.6+3.9−3.3 km s−1 Mpc−1", "center": 71.6, "plus": 3.9, "minus": 3.3,
     "source": "tdcosmo-2025", "label": "68pct", "where": "abstract; table note: 'Reported values are medians, with errors corresponding to the 16th and 84th percentiles'",
     "route": "lensing time delays (no distance ladder; uses Pantheon+ for Ω_m shape only)", "light": True},
    {"key": "h0licow2020", "observable": "H0", "printed": "H0 = 73.3+1.7−1.8 km s−1 Mpc−1", "center": 73.3, "plus": 1.7, "minus": 1.8,
     "source": "h0licow-xiii-2020", "label": "68pct", "where": "abstract; 'constraints given are medians and 16th and 84th percentiles'",
     "route": "lensing time delays, flat ΛCDM, six lenses (superseded in method by TDCOSMO 2025, which relaxes the mass-profile assumption)", "light": True},
    {"key": "mcp2020", "observable": "H0", "printed": "H0 = 73.9 ± 3.0 km s−1 Mpc−1", "center": 73.9, "plus": 3.0, "minus": 3.0,
     "source": "mcp-2020", "label": "68pct", "where": "abstract and Sec. 3; 'we quote the posterior median and 1σ confidence interval (i.e., 16th to 84th percentile)'",
     "route": "megamaser geometric distances, no peculiar-velocity corrections in the fiducial value (also a node in the H0DN network)", "light": True},
    {"key": "gw170817", "observable": "H0", "printed": "H0 = 70.0+12.0−8.0 km s−1 Mpc−1", "center": 70.0, "plus": 12.0, "minus": 8.0,
     "source": "gw170817-h0-2017", "label": "68.3pct_credible", "where": "main text: 'The maximum a posteriori value and minimal 68.3% credible interval'",
     "route": "bright standard siren (one event)", "light": True},
    {"key": "gwtc3_spectral_plus_170817", "observable": "H0", "printed": "H0 = 68+12−8 km s−1 Mpc−1 (68% credible interval)", "center": 68.0, "plus": 12.0, "minus": 8.0,
     "source": "gwtc3-cosmo-2023", "label": "68pct_credible", "where": "abstract (BBH mass-spectrum sirens combined with GW170817; not independent of the GW170817 row)",
     "route": "spectral + bright sirens", "light": True},
    {"key": "gwtc3_galaxy_catalog", "observable": "H0", "printed": "H0 = 68+8−6 km s−1 Mpc−1", "center": 68.0, "plus": 8.0, "minus": 6.0,
     "source": "gwtc3-cosmo-2023", "label": "68pct_credible", "where": "abstract (GLADE+ dark sirens with GW170817, fixed BBH population; the abstract's 68% credible label is printed with the preceding value)",
     "route": "dark sirens (galaxy catalog)", "light": True},
    {"key": "vud_n_pdg", "observable": "Vud", "printed": "|Vud^n,PDG| = 0.97441(28)τn(82)λ(13)ΔR(88)TOT", "center": 0.97441, "plus": 0.00088, "minus": 0.00088,
     "source": "pdg-2026", "label": "TOT", "where": "PDG 2026 review 67, eq. (67.7); the TOT component as printed, components not combined",
     "route": "neutron decay (no nuclear-structure corrections δ_NS, δ_C)", "light": True},
    {"key": "vud_n_best", "observable": "Vud", "printed": "|Vud^n,best| = 0.97413(20)τn(35)λ(13)ΔR(42)TOT", "center": 0.97413, "plus": 0.00042, "minus": 0.00042,
     "source": "pdg-2026", "label": "TOT", "where": "PDG 2026 review 67, eq. (67.8); single best τn and λ",
     "route": "neutron decay (no nuclear-structure corrections)", "light": True},
    {"key": "howk2012", "observable": "Li7_H", "printed": "(7Li/H)SMC = (4.8 ± 1.8) × 10−10 [A(7Li)SMC = 2.68 ± 0.16]", "center": 4.8e-10, "plus": 1.8e-10, "minus": 1.8e-10,
     "source": "howk-2012", "label": "1sigma", "where": "main text; Fig. 2 caption: '(All uncertainties are 1σ.)'",
     "route": "SMC interstellar gas, no stellar depletion; needs ionization/dust corrections; [Fe/H] ≈ −0.6, so it includes post-BBN Li", "light": True},
    {"key": "molaro2024", "observable": "A_Li7", "printed": "A(7Li)SK143 = 2.16 (±0.12) [abstract: A(7Li) ≈ 2.2]", "center": 2.16, "plus": 0.12, "minus": 0.12,
     "source": "molaro-2024", "label": "unlabeled", "where": "eq. (4); no level printed",
     "route": "same SMC sightline (Sk 143), ESPRESSO, [Zn/H] = −1.28 ± 0.09, Li/K scaling; no stellar depletion", "light": True},
]

PROPOSED_MAPPING = [
    {"row": 34, "scope": "measurement", "source_ids": ["tdcosmo-2025"], "label": "68pct", "when": {}, "pgi_label": "68% interval",
     "decision": "PROPOSED: medians with 16th and 84th percentiles as printed"},
    {"row": 35, "scope": "measurement", "source_ids": ["h0licow-xiii-2020"], "label": "68pct", "when": {}, "pgi_label": "68% interval",
     "decision": "PROPOSED: medians with 16th and 84th percentiles as printed"},
    {"row": 36, "scope": "measurement", "source_ids": ["mcp-2020"], "label": "68pct", "when": {}, "pgi_label": "68% interval",
     "decision": "PROPOSED: posterior median and 1σ confidence interval (16th to 84th percentile) as printed"},
    {"row": 37, "scope": "measurement", "source_ids": ["gw170817-h0-2017"], "label": "68.3pct_credible", "when": {}, "pgi_label": "68.3% credible interval",
     "decision": "PROPOSED: maximum a posteriori and minimal 68.3% credible interval as printed"},
    {"row": 38, "scope": "measurement", "source_ids": ["gwtc3-cosmo-2023"], "label": "68pct_credible", "when": {}, "pgi_label": "68% interval",
     "decision": "PROPOSED: '68% credible interval' as printed"},
    {"row": 39, "scope": "measurement", "source_ids": ["howk-2012"], "label": "1sigma", "when": {}, "pgi_label": "standard uncertainty",
     "decision": "PROPOSED: '(All uncertainties are 1σ.)' as printed"},
    {"row": 40, "scope": "measurement", "source_ids": ["molaro-2024"], "label": "unlabeled", "when": {}, "pgi_label": "uncertainty as printed, level not stated",
     "decision": "PROPOSED: eq. (4) prints (±0.12) with no level"},
    {"row": 41, "scope": "measurement", "source_ids": ["pdg-2026"], "label": "TOT", "when": {}, "pgi_label": "standard uncertainty",
     "decision": "PROPOSED: PDG review 67 labels the total 'TOT'; PDG errors are standard (1σ) uncertainties"},
]

NEW_SOURCE_ROWS = ["tdcosmo-2025", "h0licow-xiii-2020", "mcp-2020", "gw170817-h0-2017", "gwtc3-cosmo-2023", "howk-2012", "molaro-2024"]

# Correction-dependent comparison rows already in the ledger (dial rows).
DEPENDENT = {"H0": [("H0", "h0dn_2026_local", "Cepheid/TRGB/SN-Ia ladder network (H0DN)")],
             "Vud": [("Vud", "pdg_2026_magnitude", "superallowed 0+→0+ average (needs δ_NS, δ_C)")],
             "Li7_H": [("Li7_H", "pdg_2026_recommended", "Spite-plateau stars (stellar atmosphere models; depletion unknown)")]}


def side_z(pred, c, plus, minus):
    return (pred - c) / (plus if pred >= c else minus)


def lower_bound_z(pred, value, minus):
    """One-sided: at or above the bound is consistent (z = 0); below scores against the printed uncertainty."""
    return 0.0 if pred >= value else (pred - value) / minus


def build(db, meas, seeds, li_rows, base, total0):
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    lb = dict(conn.execute("SELECT * FROM measurement WHERE observable_id='Li7_H' AND variant='pdg_2026_lower_bound'").fetchone())
    conn.close()
    import json
    from pathlib import Path
    led = Path(db).parent / "data" / "ledger" / "measurement" / "pdg-2026.jsonl"
    lb["unc_label_pgi"] = next(json.loads(l) for l in led.read_text(encoding="utf-8").splitlines() if l.strip() and json.loads(l)["id"] == lb["id"])["unc_label_pgi"]
    two = meas[("Li7_H", "pdg_2026_recommended")]
    runs = {r["config"]: r["Li7_H"] for r in li_rows}
    li_rows_out = []
    for cfg, lab in (("base", "FSOT η, PRIMAT rates"), ("nacreii", "FSOT η, NACRE II rates"), ("planck_eta", "Planck η (mainstream reference)")):
        p = runs[cfg]
        z2 = side_z(p, two["value_real"], two["unc_plus"], two["unc_minus"])
        zl = lower_bound_z(p, lb["value_real"], lb["unc_minus"])
        li_rows_out.append({"config": cfg, "label": lab, "Li7_H": p, "z_two_sided": z2, "z_lower_bound": zl,
                            "total_if_added_two_sided": total0 + z2 * z2, "total_if_added_lower_bound": total0 + zl * zl})
    li_bound = {
        "row_two_sided": {"id": two["id"], "printed": two["value_text"], "limit_kind": None, "use_for_dial": two["use_for_dial"]},
        "row_lower_bound": {"id": lb["id"], "printed": lb["value_text"], "limit_kind": lb["limit_kind"], "use_for_dial": lb["use_for_dial"],
                            "label_pgi": lb["unc_label_pgi"], "quote": "Strictly speaking, the inferred primordial 7Li abundance should be regarded as a lower bound rather than a direct measurement.",
                            "mapping": "label-mapping row 6 (pdg-2026, 1sigma, no condition) already maps it to 'standard uncertainty'; no new mapping row needed"},
        "rows": li_rows_out,
        "total_z2_baseline": total0,
        "total_definition_note": ("The engine's total z² (34 scored leaves) has no Li-7 leaf: FSOT stores no Li prediction (its Li-7 comes from the η leaf run "
                                  "through standard BBN), and the residual replay selects only rows with limit_kind IS NULL. The total is therefore 77.3907 "
                                  "under either treatment. The 'if added' columns show what each row would contribute if a Li-7 leaf were scored; whether "
                                  "to add one, and with which row, is Damian's decision and is not made here."),
    }
    fs = {"H0": seeds["H0"], "Vud": seeds["Vud"], "Li7_H": runs["base"], "A_Li7": 12 + math.log10(runs["base"])}
    staged = []
    for s in STAGED:
        p = fs[s["observable"]]
        staged.append(dict(s, fsot=p, z=side_z(p, s["center"], s["plus"], s["minus"]), abs_delta=abs(p - s["center"])))
    dep = []
    for obs, lst in DEPENDENT.items():
        for k in lst:
            m = meas[k[:2]]
            p = fs[obs]
            dep.append({"observable": obs, "variant": k[1], "id": m["id"], "printed": m["value_text"], "route": k[2], "fsot": p,
                        "z": side_z(p, m["value_real"], m["unc_plus"], m["unc_minus"]), "abs_delta": abs(p - m["value_real"]),
                        "center": m["value_real"]})
    # Molaro's A(Li) on the Li/H scale, for the center-distance comparison only (A = 12 + log10 Li/H, a definition, not a correction)
    molaro_li = 10 ** (2.16 - 12)

    def verdict(obs):
        d = next(x for x in dep if x["observable"] == obs)
        light = [x for x in staged if x["observable"] == obs or (obs == "Li7_H" and x["observable"] == "A_Li7")]
        out = []
        for x in light:
            c = molaro_li if x["observable"] == "A_Li7" else x["center"]
            out.append({"key": x["key"], "z": x["z"], "closer_by_z": abs(x["z"]) < abs(d["z"]),
                        "closer_by_center": abs(fs[obs] - c) < d["abs_delta"]})
        return {"dependent_z": d["z"], "light": out,
                "all_closer_by_z": all(o["closer_by_z"] for o in out), "all_closer_by_center": all(o["closer_by_center"] for o in out)}

    test = {o: verdict(o) for o in ("H0", "Vud", "Li7_H")}
    test["reading"] = [
        "H0: every correction-light route has a smaller |z| than the H0DN ladder row (z −6.24), but mostly because its error bars are 4–15× wider. "
        "By central value, H0LiCOW (73.3) and the masers (73.9) sit as far from FSOT's 68.445 as the ladder's 73.50 or farther; TDCOSMO 2025 (71.6) "
        "is closer (3.2 vs 5.1 km/s/Mpc) but still above FSOT; only the siren results (70.0, 68, 68) sit near FSOT, and they are ±6–12 wide. "
        "So the H0 part of the pattern is not established.",
        "V_ud: both neutron-decay values (0.97441, 0.97413) sit closer to FSOT's 0.974324 than the superallowed average (0.97367) by central value "
        "and by z (−0.10 and +0.46 against +2.04). This is the one case that fits the pattern; the neutron values carry 1.3–2.8× the superallowed row's printed uncertainty.",
        "Li: the two correction-light interstellar values disagree with each other. Howk 2012 (2.68 ± 0.16) sits on FSOT's 2.74 (z +0.39); Molaro 2024, "
        "on the same SMC sightline with ESPRESSO and a lower metallicity, finds 2.16 (±0.12), equal to the stellar plateau and 4.8σ below FSOT. Molaro's "
        "own conclusion is that stellar depletion is probably not the solution. Split result.",
        "Overall: FSOT does not consistently sit closer to correction-light measurements across H0, V_ud and Li. One of three fits (V_ud); H0 fits only by "
        "precision, not by central value; Li is split by the two correction-light measurements themselves.",
    ]
    return {"status": STATUS, "li_bound": li_bound, "staged": staged, "dependent": dep, "shared_shape_test": test,
            "proposed_mapping_rows": PROPOSED_MAPPING, "new_source_rows_needed": NEW_SOURCE_ROWS, "fsot_values": fs}
