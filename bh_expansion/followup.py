"""Write or check reports/bh_expansion_followup.{md,json}: clue, multi-scale Poof variant, FRB repeater test.

HYPOTHESIS TEST / PROPOSAL, report-only: results never fail a run. Engine, freezes, rules, gates, tolerances and stored
predictions are not touched.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from bh_expansion import __main__ as B  # noqa: E402
from bh_expansion import clue as CL  # noqa: E402
from bh_expansion import frb as FRB  # noqa: E402
from bh_expansion import model as M  # noqa: E402
from bh_expansion import multiscale as MS  # noqa: E402
from bh_expansion import probes as P  # noqa: E402
from bh_expansion.sources import SOURCES as S0  # noqa: E402
from fsot_refine.sources import SOURCES as FS  # noqa: E402

STATUS = "HYPOTHESIS TEST / PROPOSAL awaiting Damian's review (report-only; nothing stored, engine/freezes/rules untouched)"

SOURCES = {
    "chime-cat2": {
        "cite": "CHIME/FRB Collaboration, 'The Second CHIME/FRB Catalog of Fast Radio Bursts', arXiv:2601.09399 (2026); data release "
                "20251231, CADC doi:10.11570/25.0066",
        "url": "https://www.chime-frb.ca/catalogs/catalog2",
        "printed": "4,539 bursts · 5,045 rows; Repeating sources 83 (catalog page). Column subset committed at "
                   "vendor/chime-frb/chimefrbcat2_subset.csv.gz, sha256 6917b07b…0b4c; original CSV sha256 5108ada7…7a48.",
    },
    "chime-cat1": {
        "cite": "CHIME/FRB Collaboration, 'The First CHIME/FRB Fast Radio Burst Catalog', ApJS 257, 59 (2021), arXiv:2106.04352",
        "url": "https://arxiv.org/abs/2106.04352",
        "printed": "Catalog 1 bursts are included in Catalog 2 (catalog1_flag).",
    },
    "chime-rep2023": {
        "cite": "CHIME/FRB Collaboration, 'CHIME/FRB Discovery of 25 Repeating Fast Radio Burst Sources', ApJ (2023), "
                "doi:10.3847/1538-4357/acc6c1",
        "url": "https://doi.org/10.3847/1538-4357/acc6c1",
        "printed": "Source-level table only in the machine-readable release: 'Its individual-burst machine-readable values are not "
                   "reproduced in the paper text, so no burst-row JSON is claimed here.'",
    },
    "pleunis2021": {
        "cite": "Z. Pleunis et al., 'Fast Radio Burst Morphology in the First CHIME/FRB Catalog', ApJ 923, 1 (2021), arXiv:2106.04356",
        "url": "https://arxiv.org/abs/2106.04356",
        "printed": "Repeating sources have larger widths and narrower bandwidths than apparent non-repeaters (Catalog 1).",
    },
    "fsot-frb-orifice": {
        "cite": "FSOT-2.1-Lean data/frb_orifice_outgassing_benchmark.json at commit 1864f72 (Damian's FSOT repository)",
        "url": "https://github.com/dappalumbo91/FSOT-2.1-Lean/blob/1864f72c64ef7a54c3bb9e931f397e68d57068f1/data/frb_orifice_outgassing_benchmark.json",
        "printed": "source: 'BH→WH orifice (CONCEPTS C2): POOF outgassing, saloon-door vs paper-rip'; note 'E=width_ms×fluence vs "
                   "e·POOF; saloon-door vs paper-rip'; threshold_e_poof 0.41720791573923177; classifier 37 of 37; policy "
                   "'repeater_is_post_poof', 'oneshot_is_single_rip'; repeater_width_class_ratio computed 5.0 vs Particle D_eff=5.",
    },
    "omni-lock8": {
        "cite": "FSOT-Omni-Solver LOCK8 §8.3 hub dynamics (toe-data data/rules/FSOT-Omni-Solver.jsonl, id "
                "fsot_omni_solver.phase3_locked8_lock8_md.00025)",
        "url": "https://github.com/dappalumbo91/toe-data",
        "printed": "'kappa = (POOF + SUCTION) A_BLEED: inter-scale coupling (bleed) coefficient.'",
    },
    "lacy2024": S0["lacy2024"],
    "planck2018-vi-table2": S0["planck2018-vi-table2"],
}


def _bins_from_ledger_files() -> list[dict]:
    """DESI DR2 BAO bins read from the tracked ledger file data/ledger/measurement/desi-dr2.jsonl (same rows as toe.sqlite,
    keyed by observable_id), so the report does not depend on the state of a rebuilt toe.sqlite."""
    meas = {}
    for ln in (ROOT / "data" / "ledger" / "measurement" / "desi-dr2.jsonl").read_text(encoding="utf-8").splitlines():
        if ln.strip():
            r = json.loads(ln)
            meas.setdefault(r["observable_id"], (r["value_real"], r["unc_plus"]))
    T = B.SOURCES["desi-dr2-table4"]
    out = []
    for key, a, b in B.BAO_BINS:
        if b is None:
            out.append({"z": T["zeff"][key], "kind": "dv", "val": (meas[a][0],), "err": (meas[a][1],)})
        else:
            out.append({"z": T["zeff"][key], "kind": "dmdh", "val": (meas[a][0], meas[b][0]), "err": (meas[a][1], meas[b][1]),
                        "r": T["r_mh"][key]})
    return out


def multiscale(F) -> dict:
    pl = FS["planck2018-vi-table2"]
    early = M.Early(pl["wb"], pl["wc"], pl["t0"], pl["neff"], pl["z_star"])
    dm_target = pl["r_star"] / (pl["theta_star_100"] / 100)
    rd_true = P.r_drag(pl["wb"] + pl["wc"], pl["wb"], early.wnu)
    theta = (dm_target / rd_true, pl["theta_star_100_unc"] / pl["theta_star_100"])
    bins = _bins_from_ledger_files()
    rows = P.pantheon_rows()
    _, pan_hf_z = P.pantheon_local_h0(rows)
    pan_all_z = sorted({float(r["zHD"]) for r in rows if r["IS_CALIBRATOR"] == "0" and float(r["zHD"]) > 0.01})
    poof, suction = float(F.POOF), float(F.SUCTION)
    n_gen = len(F.NEST_GENERATIONS)
    factors = {
        "single scale": 1.0,
        "Poof^n per scale, infinite hierarchy": MS.series(poof),
        f"Poof^n per scale, {n_gen} nest generations": MS.series(poof, n_gen),
        "(Poof+suction)^n per scale, infinite hierarchy": MS.series(poof + suction),
    }
    scen = []
    for sk, f in M.SFRD.items():
        imf = "salpeter" if sk.startswith("MD14") else "kroupa"
        xi0 = M.imf_mass_fraction_above(B.M_BH_CUT, imf)
        xi8 = M.imf_mass_fraction_above(8.0, imf)
        for fname, fac in factors.items():
            for ceil_name, base_xi in (("IMF bound >20 M⊙", xi0), ("ceiling: all stars >8 M⊙", xi8)):
                if fname != "single scale" and ceil_name != "IMF bound >20 M⊙":
                    continue
                xi = base_xi * fac
                c = M.BHCosmo(early, f, xi, dm_target)
                pr = B.predict(c, early, bins, rd_true, theta, pan_hf_z, pan_all_z)
                scen.append({"name": f"{ceil_name}; {fname}; {sk}", "sfrd": sk, "Xi_scale0": base_xi, "scale_factor": fac,
                             "Xi_total": xi, "Xi_over_IMF_bound": xi / xi0, "H0_true": 100 * c.h,
                             "Omega_BH0": c.omega_bh0(), "BH_share_of_DE": c.omega_bh0() / c.omega_de0(),
                             "baryon_survival": c.baryon_survival(), "cpl": B.cpl_fit(c), "predictions": pr})
    # SMBH channel added as its own scale, from measured local SMBH densities (Lacy et al. 2024)
    smbh = {}
    for sk, f in M.SFRD.items():
        idt, ie = M.sfr_moments(early, f)
        boost = ie / idt
        smbh[sk] = {lab: S0["lacy2024"][key] * boost / M.RHO_C100 / 0.6736 ** 2
                    for lab, key in (("local", "rho_smbh_local"), ("GWB", "rho_smbh_gwb"))}
    spread = []
    for s in scen:
        p = s["predictions"]
        spread.append({"name": s["name"], "local_minus_cmb": p["local_ladder"] - p["cmb"],
                       "ordering": " > ".join(k for k, _ in sorted(((k, p[k]) for k in ("cmb", "bao_bbn", "bao_cmb", "local_ladder", "lensing")),
                                                                   key=lambda kv: -kv[1]))})
    return {"poof": poof, "suction": suction, "nest_generations": n_gen, "scale_factors": factors,
            "scale_weights_Poof": MS.scale_table(1.0, poof), "scenarios": scen, "spread": spread,
            "smbh_channel_Omega_DE": smbh,
            "observed_local_minus_cmb": 73.50 - 67.36}


def frb(F) -> dict:
    import math
    e_poof = math.e * float(F.POOF)
    events = FRB.load_events()
    sources = FRB.source_table(events)
    pop = FRB.population_tests(sources)
    width = next(r for r in pop if r["quantity"].startswith("boxcar"))
    return {
        "data": {"file": "vendor/chime-frb/chimefrbcat2_subset.csv.gz", "sha256": FRB.sha256(FRB.DATA),
                 "n_events": len(events), "n_repeater_events": sum(e["repeater"] for e in events),
                 "n_sources": len(sources), "n_repeater_sources": sum(s["repeater"] for s in sources),
                 "selection": "excluded_flag = 1 and sidelobe_flag = 1 rows dropped; one record per event_id"},
        "concept_to_signatures": [
            "Non-repeater = single tear ('a rock ripping through paper'): one event, no later bursts from the source.",
            "Repeater = damped oscillation ('saloon doors flapping until they come to rest'): a sequence of bursts whose energy "
            "falls by a roughly constant ratio from one burst to the next, possibly set by Poof (0.1535) or 1 − Poof (0.8465).",
            "Testable differences between the classes: width, bandwidth, fluence, number of sub-bursts, DM excess.",
        ],
        "population_source_level": pop,
        "n_tests_population": len(pop),
        "width_ratio_vs_fsot_claim": {"catalog2_source_median_ratio_rep_over_nonrep": width["median_ratio_rep_over_nonrep"],
                                      "fsot_panel_repeater_width_class_ratio": 5.0},
        "fsot_puncture_classifier": FRB.puncture_classifier(events, sources, e_poof),
        "sequences": FRB.sequences(events),
        "subbursts": FRB.subbursts(events),
        "poof_ratios": {"Poof": float(F.POOF), "1-Poof": 1 - float(F.POOF)},
    }


def build() -> dict:
    F = B._engine()
    return {"title": "Black-hole expansion follow-up: the Ω_m clue, multi-scale Poof variant, FRB repeater test (hypothesis test)",
            "status": STATUS, "clue": CL.clue(F), "multiscale": multiscale(F), "frb": frb(F), "sources": SOURCES}


# ------------------------------------------------------------------ markdown
def _n(x, nd=3):
    if x is None:
        return "—"
    if isinstance(x, float):
        if x != 0 and (abs(x) < 1e-3 or abs(x) >= 1e6):
            return f"{x:.{nd}e}"
        return f"{x:.{nd}f}"
    return str(x)


def _p(x):
    if x is None:
        return "—"
    return f"{x:.1e}" if x < 1e-3 else f"{x:.3f}"


def render_md(d) -> str:
    c, m, f = d["clue"], d["multiscale"], d["frb"]
    L = [f"# {d['title']}", "", f"**Status:** {d['status']}.", ""]
    L += ["## 1. The clue: |S_cosm|·A_bleed/A_in vs Ω_m", "", "| term | value | engine definition |", "|---|---|---|"]
    for k, v in c["definitions"].items():
        L.append(f"| {k} | {v['value']:.10g} | {v['definition']} |")
    L += ["",
          f"- Product |S_cosm|·A_bleed/A_in = **{c['product_|S_cosm|·A_bleed/A_in']:.7f}**; engine Ω_m = C_eff·C_factor·ln π = "
          f"**{c['Omega_m_engine']:.7f}**; difference {c['difference']:.2e} ({100 * c['relative_difference']:.3f}%), "
          f"{c['difference_in_planck_sigma']:.3f} of Planck's ±0.0073.",
          f"- Rewrite: {c['H0_rewrite']['form']} = {c['H0_rewrite']['H0']:.4f}. {c['H0_rewrite']['note']}",
          f"- Poof in S_cosm: removing Poof from C_eff and B_in moves S_cosm from {c['poof_in_S_cosm']['S_cosm']:.6f} to "
          f"{c['poof_in_S_cosm']['S_cosm_with_Poof_removed_from_C_eff_and_B_in']:.6f} ({100 * c['poof_in_S_cosm']['fractional_change']:.2f}%); "
          f"the product becomes {c['poof_in_S_cosm']['product_without_Poof']:.5f}. The T3 valve term that holds Poof directly is "
          f"∝ β ≈ {c['poof_in_S_cosm']['T3_valve_scale_beta_times_poof_factor']:.1e}.",
          "", "Rung scan (same product with each domain's scalar):", "", "| gen | domain | D_eff | bulk medium | S | \\|S\\|·A_bleed/A_in | rel. to Ω_m |",
          "|---|---|---|---|---|---|---|"]
    for r in c["nest_scan"]:
        L.append(f"| {r['generation']} | {r['domain']} | {r['D_eff']} | {'yes' if r['bulk_medium'] else 'no'} | {r['S']:.5f} | "
                 f"{r['|S|·A_bleed/A_in']:.5f} | {100 * r['rel_to_Omega_m']:+.2f}% |")
    L += ["", "Bulk-look D scan: " + ", ".join(f"D{r['D']}: {r['|S|·A_bleed/A_in']:.4f}" for r in c["D_scan_bulk_look"]), ""]
    L += ["**Verdict on the clue.** " + CLUE_VERDICT, ""]

    L += ["## 2. Multi-scale variant (per-scale weights from Poof)", "",
          f"Poof = {m['poof']:.6f}; suction = {m['suction']:.6f}; nest generations = {m['nest_generations']}. Scale factors "
          "(total coupling ÷ scale-0 coupling):", ""]
    for k, v in m["scale_factors"].items():
        L.append(f"- {k}: ×{v:.5f}")
    L += ["", "Per-scale weights (Poof^n, relative to scale 0): " + ", ".join(
        f"n={r['scale_n']}: {r['weight_q^n']:.5f}" for r in m["scale_weights_Poof"]), ""]
    L += ["| scenario | Ξ total | Ξ/IMF bound | H0 true | Ω_BH0 | BH share of DE | baryons left | CMB | BAO+BBN | BAO+CMB | lensing | local | w0 | wa |",
          "|" + "---|" * 14]
    for s in m["scenarios"]:
        p = s["predictions"]
        L.append(f"| {s['name']} | {s['Xi_total']:.4f} | {s['Xi_over_IMF_bound']:.3f} | {s['H0_true']:.3f} | {s['Omega_BH0']:.5f} | "
                 f"{s['BH_share_of_DE']:.4f} | {s['baryon_survival']:.4f} | {p['cmb']:.3f} | {p['bao_bbn']:.3f} | {p['bao_cmb']:.3f} | "
                 f"{p['lensing']:.3f} | {p['local_ladder']:.3f} | {s['cpl']['w0']:.4f} | {s['cpl']['wa']:.4f} |")
    L += ["", "Spread and ordering:", ""]
    for s in m["spread"]:
        L.append(f"- {s['name']}: local − CMB = {s['local_minus_cmb']:+.3f}; order {s['ordering']}")
    L.append(f"- observed: local − CMB = {m['observed_local_minus_cmb']:.2f}")
    L += ["", "SMBH channel as a separate scale (Ω_DE from measured local SMBH mass density, Lacy et al. 2024, times the "
          "(1+z)³ weight): " + "; ".join(f"{k}: local {v['local']:.2e}, GWB {v['GWB']:.2e}" for k, v in m["smbh_channel_Omega_DE"].items()), ""]
    L += ["**Verdict on the multi-scale variant.** " + MULTI_VERDICT, ""]

    L += ["## 3. FRB test: saloon doors (repeaters) vs paper rip (non-repeaters)", "",
          f"Data: {f['data']['file']} (sha256 {f['data']['sha256']}); {f['data']['n_events']} events, {f['data']['n_repeater_events']} "
          f"from repeating sources; {f['data']['n_sources']} sources, {f['data']['n_repeater_sources']} repeaters. {f['data']['selection']}.",
          "", "Concept turned into signatures:", ""]
    L += [f"- {x}" for x in f["concept_to_signatures"]]
    L += ["", f"Source-level comparison (each source's median over its events; last row: share of sources with a multi-sub-burst "
          f"event); {f['n_tests_population']} tests, no multiplicity correction:", "",
          "| quantity | repeater sources | non-repeater sources | rep (median, or share) | non-rep (median, or share) | ratio | MW z | p (two-sided) | P(rep > non-rep) |",
          "|" + "---|" * 9]
    for r in f["population_source_level"]:
        binary = r["quantity"].startswith("source has")
        mr = "—" if binary or not r["nonrepeater_median"] else _n(r["median_ratio_rep_over_nonrep"], 3)
        L.append(f"| {r['quantity']} | {r['n_a']} | {r['n_b']} | {_n(r['repeater_median'], 4)} | {_n(r['nonrepeater_median'], 4)} | "
                 f"{mr} | {r['z']:.2f} | {_p(r['p_two_sided'])} | {r['prob_a_gt_b']:.3f} |")
    wr = f["width_ratio_vs_fsot_claim"]
    pc = f["fsot_puncture_classifier"]
    L += ["", f"- Width ratio repeater/non-repeater (source medians): {wr['catalog2_source_median_ratio_rep_over_nonrep']:.2f}; "
          f"FSOT panel 'repeater_width_class_ratio' = {wr['fsot_panel_repeater_width_class_ratio']}.",
          f"- FSOT puncture classifier (E = width_ms × fluence vs e·Poof = {pc['threshold_e_poof']:.4f}), event level: "
          f"repeater recall {pc['event_level']['repeater_recall']:.3f}, non-repeater recall {pc['event_level']['nonrepeater_recall']:.3f}, "
          f"balanced accuracy {pc['event_level']['balanced_accuracy']:.3f}; source level: repeater recall "
          f"{pc['source_level']['repeater_recall']:.3f}, non-repeater recall {pc['source_level']['nonrepeater_recall']:.3f}. {pc['caveat']}", ""]
    sq = f["sequences"]
    fr = sq["fluence_ratio_consecutive"]
    cr = sq["consecutive_ratio_correlation"]
    L += ["Burst sequences within repeating sources (events in time order):", "",
          f"- Consecutive fluence ratio F_(i+1)/F_i: {fr['n_pairs']} pairs; fraction decreasing {fr['frac_decreasing']:.3f} "
          f"(sign test p = {_p(fr['sign_test_p'])}); median ratio {fr['median_ratio']:.3f}.",
          f"- Correlation of consecutive log-ratios: {cr['corr']:.3f} over {cr['n_triples']} triples; cluster-bootstrap 95% CI "
          f"[{cr['vs_iid_null']['ci95_cluster_bootstrap'][0]:.3f}, {cr['vs_iid_null']['ci95_cluster_bootstrap'][1]:.3f}]; "
          f"independent-burst null −1/2, p vs that null = {_p(cr['vs_iid_null']['p_two_sided_vs_target'])}. {cr['note']}",
          f"- Waiting times: corr of consecutive log waiting times {sq['waiting_time_correlation_all']['corr']:.3f} (all gaps, "
          f"permutation p = {_p(sq['waiting_time_correlation_all']['perm_p'])}); intra-session "
          f"{_n(sq['waiting_time_correlation_intra_session']['corr'])} (permutation p = "
          f"{_p(sq['waiting_time_correlation_intra_session']['perm_p'])}).",
          f"- Reference ratios: Poof = {f['poof_ratios']['Poof']:.4f}, 1 − Poof = {f['poof_ratios']['1-Poof']:.4f}.", "",
          "| source | events | ratios | frac. decreasing | sign p | median ratio | longest decreasing run |", "|---|---|---|---|---|---|---|"]
    for r in sq["per_source"]:
        L.append(f"| {r['source']} | {r['n_events']} | {r['n_ratios']} | {r['frac_decreasing']:.3f} | {_p(r['sign_test_p'])} | "
                 f"{r['median_ratio']:.3f} | {r['longest_decreasing_run']} |")
    sb = f["subbursts"]
    L += ["", "Sub-bursts within one event:", ""]
    for k in ("repeater", "nonrepeater"):
        x = sb[k]
        L.append(f"- {k}: {x['n_multi_sub_events']} multi-sub-burst events; median sub-burst separation "
                 f"{_n(x['median_sub_separation_ms'], 2)} ms; peak frequency steps down in {x['peak_freq_down_pairs']} of "
                 f"{x['peak_freq_down_pairs'] + x['peak_freq_up_pairs']} pairs ({x['frac_down']:.3f}, sign p = {_p(x['sign_test_p'])}).")
    L.append(f"- Fisher exact, downward fraction differs between classes: p = {_p(sb['fisher_two_sided_down_fraction_differs'])}.")
    L += ["", "**Verdict on the FRB test.** " + FRB_VERDICT, ""]
    L += ["## Sources", ""]
    for k, s in d["sources"].items():
        L.append(f"- **{k}**: {s['cite']}. {s['url']}" + (f" — {s['printed']}" if s.get("printed") else ""))
    return "\n".join(L) + "\n"


CLUE_VERDICT = ("The match is numerical, not structural. The two sides are different seed combinations: the product is built from "
                "S_cosm (the scalar engine at the Cosmology rung) and φ/(φ + cos θ_S); Ω_m is C_eff·C_factor·ln π. They differ by "
                "0.07%, far inside Planck's uncertainty. Across the nest the same product runs from about 0.33 to 0.60, and in the "
                "bulk-look D scan it falls smoothly toward D = 25, where it is still above Ω_m; nothing forces equality. The H0 "
                "formula does rewrite exactly as 100·(1 − X) with X = 0.31555 ≈ Ω_m, which reads as 'a reference rate of 100 reduced "
                "by a matter-like fraction', but no engine definition ties X to energy released by black holes. It is listed as a "
                "coincidence to watch, not used.")
MULTI_VERDICT = ("Letting the release repeat across a Poof-weighted hierarchy multiplies the coupling by at most 1/(1 − Poof) = 1.181 "
                 "(×1.43 with Poof + suction). Starting from the IMF bound this stays a few percent above the single-scale run and "
                 "closes only a small part of the 6.1 km/s/Mpc local-minus-CMB gap. Even starting from the extreme ceiling (all stars "
                 "above 8 M⊙) the boost is the same 18%. The supermassive-black-hole scale adds Ω of order 10⁻⁴–10⁻³. A hierarchy "
                 "helps only if the per-scale weight is close to 1 (many comparable scales), which Poof (0.1535) does not give.")
FRB_VERDICT = ("Class differences are real and large in Catalog 2: repeaters are wider, narrower in band, more often multi-component, "
               "and have lower DM excess, matching Pleunis et al. 2021 for width and bandwidth. The damped-oscillation signature is "
               "not seen in burst fluences: consecutive fluence ratios decrease in 50% of pairs, the median ratio is about 1, and the "
               "correlation of consecutive ratios equals the −1/2 expected for independent bursts. The one sequential pattern that is "
               "strong is spectral: sub-burst peak frequency steps downward in 85% of repeater pairs (65% for non-repeaters). That is "
               "the known downward drift; it is a frequency slide, not an amplitude decay. FSOT's e·Poof puncture threshold separates "
               "its 37 curated rows but not Catalog 2, where nearly every event of either class lies above it. Not tested: FAST burst "
               "lists for FRB 20121102A and FRB 20201124A (VizieR/CDS and figshare were not reachable from the box).")


def _round(o):
    if isinstance(o, float):
        return float(f"{o:.10g}")
    if isinstance(o, dict):
        return {str(k): _round(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_round(v) for v in o]
    return o


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    d = _round(build())
    js = json.dumps(d, ensure_ascii=False, indent=1) + "\n"
    md = render_md(d)
    jp, mp_ = ROOT / "reports" / "bh_expansion_followup.json", ROOT / "reports" / "bh_expansion_followup.md"
    if a.check:
        ok = jp.exists() and mp_.exists() and jp.read_text(encoding="utf-8") == js and mp_.read_text(encoding="utf-8") == md
        print("bh_expansion follow-up report current" if ok else "bh_expansion follow-up report stale: run python -m bh_expansion.followup")
        return 0 if ok else 1
    jp.write_text(js, encoding="utf-8")
    mp_.write_text(md, encoding="utf-8")
    print(f"wrote {jp} and {mp_}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
