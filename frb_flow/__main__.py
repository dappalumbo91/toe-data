"""python -m frb_flow [--check]: engineering flow analogues vs FRB data (HYPOTHESIS TEST / PROPOSAL, report-only)."""
from __future__ import annotations

import argparse
import json
import math
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bh_expansion import __main__ as B  # noqa: E402
from bh_expansion import frb as FRB  # noqa: E402
from bh_expansion import ripples as RP  # noqa: E402
from frb_flow import analysis as A  # noqa: E402
from frb_flow import data as D  # noqa: E402
from frb_flow import fsot_map as FM  # noqa: E402
from frb_flow.sources import SOURCES  # noqa: E402

STATUS = "HYPOTHESIS TEST / PROPOSAL awaiting Damian's review (report-only; nothing stored, engine/freezes/rules untouched)"

ANALOGUES = [
    {"name": "Transient cavitation (single Rayleigh collapse)", "src": ["rayleigh1917", "neppiras1980"],
     "equations": "R R̈ + (3/2)Ṙ² = (p_B − p_∞)/ρ − 4νṘ/R − 2S/(ρR); collapse time t_c = 0.9147 R_0 (ρ/Δp)^(1/2); "
                  "released energy E = (4π/3) R_0³ Δp ⇒ t_c ∝ E^(1/3) at fixed Δp",
     "signature": "one flash, width set by collapse time; width ∝ E^(1/3) at fixed driving pressure",
     "frb_prediction": "non-repeater = one collapse; slope of log width vs log energy = 1/3"},
    {"name": "Stable (driven) cavitation / single-bubble sonoluminescence", "src": ["barber1991", "gompf1997", "brenner2002",
                                                                                    "minnaert1933"],
     "equations": "same Rayleigh–Plesset with p_∞(t) = p_0 − p_a sin ωt; one collapse per drive cycle; Minnaert f_0 = "
                  "(1/2πR_0)(3κp_0/ρ)^(1/2)",
     "signature": "'clock-like' flashes at the drive period for as long as the drive lasts; flash width 60–250 ps rising with "
                  "drive; stops when drive falls below threshold",
     "frb_prediction": "repeater bursts/sub-bursts at a fixed period (small waiting-time scatter); constant widths; abrupt end"},
    {"name": "Choked flow and tank blowdown", "src": ["compressible-flow"],
     "equations": "choked when p_b/p_0 ≤ (2/(γ+1))^(γ/(γ−1)) (0.487 for γ=5/3, 0.528 for 7/5); ṁ ∝ p_0, independent of "
                  "downstream; blowdown p_0(t) = p_0(0) e^(−t/τ)",
     "signature": "choked from a fed reservoir: constant rate, then an abrupt end when the supply falls below the critical ratio; "
                  "unfed blowdown: exponentially decaying rate and energy",
     "frb_prediction": "inside an episode, constant spacing and energy (choked) vs growing waits and falling energies (blowdown)"},
    {"name": "Relief-valve chatter with opening/reseat hysteresis", "src": ["hos2014"],
     "equations": "opens at p_set, reseats at p_reseat = (1 − b) p_set; each opening vents ΔE ≈ b p_set V; refill time "
                  "Δt ≈ b p_set V / (supply power); chatter = rapid re-opening when supply cannot hold the valve open",
     "signature": "characteristic pop energy (threshold), wait after a pop ∝ its vented energy (time-predictable), two "
                  "timescales (chatter inside an opening, refill between openings), stops cleanly when supply < reseat flow",
     "frb_prediction": "bimodal waits; energy distribution peaked above detection limit; wait-after vs energy correlation"},
    {"name": "Hydraulic jump and shock (irreversible transition)", "src": ["chanson2009", "landau-fluids"],
     "equations": "Bélanger h_2/h_1 = ((1+8Fr_1²)^(1/2) − 1)/2, head loss (h_2−h_1)³/(4h_1h_2); Rankine–Hugoniot with "
                  "entropy rise (no rarefaction shocks)",
     "signature": "one-way: energy is dissipated at the front, nothing swings back; no ringing after the event",
     "frb_prediction": "no damped after-ringing (already seen: sub-burst widths and gaps do not decay, 21dfd6f); pulse-shape "
                       "asymmetry test needs profiles (not in catalog)"},
    {"name": "Draining vortex (Burgers/Rankine, bathtub)", "src": ["burgers1948"],
     "equations": "Burgers v_θ = Γ/(2πr)(1 − e^(−r²/r_c²)), r_c = (4ν/α)^(1/2), steady only while inflow strain α is supplied",
     "signature": "lives as long as inflow; core size and rotation set by the surroundings (supply, viscosity)",
     "frb_prediction": "if the 0.94 frequency step is set by the surroundings, it varies with environment proxies (excess DM) "
                       "and between sources"},
    {"name": "Relaxation / stick-slip oscillator (+ critical damping baseline)", "src": ["stick-slip", "critical-damping"],
     "equations": "slow loading, sudden slip at a threshold; time-predictable Δt_after ∝ slip, slip-predictable slip ∝ Δt_before; "
                  "critical damping x = (A + Bt)e^(−ω_0 t)",
     "signature": "stick-slip ensembles give power-law energies; a critically damped system returns once, with no overshoot",
     "frb_prediction": "power-law energies down to the detection limit; wait–energy correlations at the loading scale"},
]


def build() -> dict:
    F = B._engine()
    bursts, seq = A.fast_sequence()
    chains = A.fast_chains(seq)
    events = A.chime()
    rows = A.drift_steps(events)
    by = defaultdict(list)
    for x in rows:
        if x["repeater"]:
            by[x["source"]].append(math.log(x["step"]))
    lo, hi = RP._cluster_ci_median(list(by.values()))
    drift_events_ci = (math.exp(lo), math.exp(hi))
    drift_pairs_ci = (0.932, 0.952)  # reports/bh_expansion_ripples.json, repeater peak-frequency pair ratio CI
    tests = {
        "fast_wait_energy": A.t_wait_energy(seq),
        "fast_wait_energy_edge_gap_control": _edge_gap_control(seq),
        "fast_wait_regularity": A.t_wait_regularity(seq),
        "fast_chain_trends": A.t_chain_trends(chains),
        "fast_width_energy": A.t_width_energy_fast(bursts),
        "fast_energy_shape": A.t_energy_shape(bursts),
        "chime_drift_environment": A.t_drift_environment(rows),
        "chime_drift_step_repeater_events": {"median": math.exp(st.median([v for vs in by.values() for v in vs])),
                                             "ci95_source_bootstrap": list(drift_events_ci),
                                             "note": "edge-trimmed (peaks inside 410–790 MHz), one mean step per event"},
        "chime_episode_end": A.t_episode_end_chime(events),
        "chime_wait_energy": A.t_wait_energy_chime(events),
        "chime_width_energy": A.t_width_energy_chime(events),
    }
    return {"title": "FRB flow analogues: cavitation, choked flow, relief valves, jumps, vortices, stick-slip (hypothesis test)",
            "status": STATUS,
            "data": {"chime": {"file": "vendor/chime-frb/chimefrbcat2_subset.csv.gz", "sha256": FRB.sha256(FRB.DATA)},
                     "fast": {"file": "vendor/fast-frb20201124a/FRB20201124A_2021AprMay_FAST_BurstInfo.txt.gz",
                              "sha256": D.sha256(D.FAST_BURSTS), "n_bursts": len(bursts), "n_days": len({int(b['mjd']) for b in bursts})}},
            "analogues": ANALOGUES, "tests": tests, "n_p_values": 22,
            "fsot": FM.mappings(F, drift_events_ci, drift_pairs_ci),
            "blocked": BLOCKED, "sources": SOURCES}


def _edge_gap_control(seq):
    """Short waits measured edge to edge (wait − mean of the two widths), so a wide bright burst cannot force a long wait."""
    P = []
    for a, c, w in seq:
        if w < A.SHORT_WAIT_S:
            g = w * 1e3 - (a["width_ms"] + c["width_ms"]) / 2
            if g > 0:
                P.append((a, c, g))
    day = [int(a["mjd"]) for a, _, _ in P]
    r1, p1 = A.perm_within_blocks([math.log(a["fluence"]) for a, _, _ in P], [math.log(g) for *_, g in P], day, A.spearman)
    r2, p2 = A.perm_within_blocks([math.log(g) for *_, g in P], [math.log(c["fluence"]) for _, c, _ in P], day, A.spearman)
    return {"n_pairs": len(P), "spearman_time_predictable": r1, "p_time_predictable": p1,
            "spearman_slip_predictable": r2, "p_slip_predictable": p2}


BLOCKED = [
    "FAST FRB 20121102A burst list (Li et al. 2021, Nature 598, 267; Science Data Bank doi:10.11922/sciencedb.01092): the scidb "
    "page is script-rendered and its file API returned 404/500 from the box. Needs a browser download.",
    "Arecibo FRB 20121102A burst storm (Hewitt et al. 2022, zenodo 7181266): only a 2.0 GB spectra archive and a pandas pickle "
    "of burst IDs; the property table is the paper's Table B1. The pickle was not loaded (unpickling untrusted files can run "
    "code).",
    "Per-sub-burst energies inside one event: CHIME Catalog 2 gives one fluence per event (0 of 340 multi-component events "
    "differ between sub-burst rows).",
    "Episode start/end rates: the FAST table has no per-day exposure (session lengths), so a decaying vs abrupt end of the "
    "April–May 2021 episode cannot be measured from it; the source's activity after 2021 May 29 is outside the table.",
    "Pulse-shape asymmetry (jump/shock 'one-way' fronts) needs burst profiles or waterfalls, which are too large for the box.",
]


# ------------------------------------------------------------------ markdown
def _p(x):
    return "—" if x is None else (f"{x:.1e}" if x < 1e-3 else f"{x:.3f}")


def _g(x, nd=3):
    return "—" if x is None else f"{x:.{nd}f}"


def render_md(d) -> str:
    t, f = d["tests"], d["fsot"]
    L = [f"# {d['title']}", "", f"**Status:** {d['status']}.", "",
         f"Data: CHIME/FRB Catalog 2 subset `{d['data']['chime']['file']}` (sha256 `{d['data']['chime']['sha256']}`); FAST FRB "
         f"20201124A burst table (Xu et al. 2022) `{d['data']['fast']['file']}` (sha256 `{d['data']['fast']['sha256']}`; "
         f"{d['data']['fast']['n_bursts']} bursts on {d['data']['fast']['n_days']} days; original zip sha256 "
         f"`{SOURCES['xu2022']['data_sha256']}`).", ""]
    L += ["## 1. Analogues: equations, closed forms, signatures, FRB predictions", "",
          "| analogue | governing equations / closed forms | observable signature | FRB prediction | sources |", "|---|---|---|---|---|"]
    for a in d["analogues"]:
        L.append(f"| {a['name']} | {a['equations']} | {a['signature']} | {a['frb_prediction']} | {', '.join(a['src'])} |")
    an = f["analogue_numbers"]
    L += ["", f"Computed closed forms: Rayleigh coefficient √(3/2)·B(5/6,1/2)/3 = {an['rayleigh_collapse_coefficient']:.5f}; choked "
          f"critical ratio {an['choked_critical_pressure_ratio']['γ=5/3']:.4f} (γ=5/3), {an['choked_critical_pressure_ratio']['γ=7/5']:.4f} "
          f"(γ=7/5), {an['choked_critical_pressure_ratio']['γ=4/3']:.4f} (γ=4/3); hydraulic-jump head-loss fraction at Fr = 2: "
          f"{an['hydraulic_jump_loss_fraction_at_Fr2']:.4f}; critical damping ζ = 1 (Q = 1/2).", ""]
    we, wc = t["fast_wait_energy"], t["fast_wait_energy_edge_gap_control"]
    lw = we["long waits (≥ 1 s, between openings)"]
    sw = we["short waits (< 1 s, inside an opening)"]
    rg, ch, wE, es = t["fast_wait_regularity"], t["fast_chain_trends"], t["fast_width_energy"], t["fast_energy_shape"]
    de, dr, ee, cw, cwe = t["chime_drift_environment"], t["chime_drift_step_repeater_events"], t["chime_episode_end"], \
        t["chime_wait_energy"], t["chime_width_energy"]
    L += ["## 2. Tests", "", "| # | test (analogue it separates) | data | result | p |", "|---|---|---|---|---|",
          f"| 1 | wait after vs energy before, long waits ≥ 1 s (relief-valve refill, time-predictable) | FAST | ρ = "
          f"{lw['spearman_energy_before_vs_wait_after (time-predictable)']:+.3f}, n = {lw['n_pairs']} | {_p(lw['p_time_predictable'])} |",
          f"| 2 | energy after vs wait before, long waits (stick-slip slip-predictable) | FAST | ρ = "
          f"{lw['spearman_wait_before_vs_energy_after (slip-predictable)']:+.3f} | {_p(lw['p_slip_predictable'])} |",
          f"| 3 | same two inside openings (< 1 s) | FAST | ρ = {sw['spearman_energy_before_vs_wait_after (time-predictable)']:+.3f} / "
          f"{sw['spearman_wait_before_vs_energy_after (slip-predictable)']:+.3f}, n = {sw['n_pairs']} | {_p(sw['p_time_predictable'])} / "
          f"{_p(sw['p_slip_predictable'])} |",
          f"| 4 | same, edge-to-edge gaps (control for wide bursts) | FAST | ρ = {wc['spearman_time_predictable']:+.3f} / "
          f"{wc['spearman_slip_predictable']:+.3f}, n = {wc['n_pairs']} | {_p(wc['p_time_predictable'])} / {_p(wc['p_slip_predictable'])} |",
          f"| 5 | two timescales (relief-valve chatter + refill) | FAST | log-wait BIC 1 comp {rg['log10_wait_bic_1comp']:.0f} vs 2 comp "
          f"{rg['log10_wait_bic_2comp']:.0f} (ΔBIC {rg['log10_wait_bic_1comp'] - rg['log10_wait_bic_2comp']:.0f}); component centres "
          f"{1e3 * rg['two_component_means_s'][0]:.0f} ms and {rg['two_component_means_s'][1]:.0f} s; Zhang+ 2022 printed 51.22 ms and "
          f"10.05 s (Sept 2021 episode) | — |",
          f"| 6 | clock-like period (driven SBSL) | FAST | short-wait CV {rg['cv_short']:.2f}, long-wait CV {rg['cv_long']:.2f} "
          "(clock-like needs CV ≪ 1) | — |",
          f"| 7 | waits inside an opening grow (blowdown) or stay (choked) | FAST, {ch['n_chains_ge3']} chains of 3 | median next/prev "
          f"{ch['wait_ratio_next_over_previous']['median_ratio']:.2f} (95% CI {ch['wait_ratio_next_over_previous']['ci95_chain_bootstrap'][0]:.2f}–"
          f"{ch['wait_ratio_next_over_previous']['ci95_chain_bootstrap'][1]:.2f}) | {_p(ch['wait_ratio_next_over_previous']['sign_p'])} |",
          f"| 8 | energies inside an opening fall (blowdown/ringing) | FAST, {ch['n_chains']} openings | median next/prev fluence "
          f"{ch['fluence_ratio_next_over_previous']['median_ratio']:.2f} (95% CI {ch['fluence_ratio_next_over_previous']['ci95_chain_bootstrap'][0]:.2f}–"
          f"{ch['fluence_ratio_next_over_previous']['ci95_chain_bootstrap'][1]:.2f}); {100 * ch['fluence_ratio_next_over_previous']['frac_decreasing']:.0f}% fall | "
          f"{_p(ch['fluence_ratio_next_over_previous']['sign_p'])} |",
          f"| 9 | last burst of an opening weaker (decay) or not (abrupt stop) | FAST | last/earlier "
          f"{ch['last_burst_fluence_over_median_of_earlier']['median_ratio']:.2f}, n = {ch['last_burst_fluence_over_median_of_earlier']['n']} | "
          f"{_p(ch['last_burst_fluence_over_median_of_earlier']['sign_p'])} |",
          f"| 10 | last sub-burst narrower (decay) | CHIME repeaters / non-rep. | last width ratio {ee['repeater']['median_last_width_ratio']:.2f} vs "
          f"earlier {ee['repeater']['median_earlier_width_ratio']:.2f} (n = {ee['repeater']['n_events']}); non-rep. "
          f"{ee['nonrepeater']['median_last_width_ratio']:.2f} vs {ee['nonrepeater']['median_earlier_width_ratio']:.2f} | "
          f"{_p(ee['repeater']['mann_whitney_p'])} / {_p(ee['nonrepeater']['mann_whitney_p'])} |",
          f"| 11 | width ∝ E^(1/3) (Rayleigh collapse) | FAST (one source) | slope vs fluence {wE['slope_logwidth_vs_logfluence']:.3f} "
          f"({wE['ci95'][0]:.3f}–{wE['ci95'][1]:.3f}); vs peak flux {wE['slope_logwidth_vs_logpeakflux']:.3f} "
          f"({wE['ci95_peak'][0]:.3f}–{wE['ci95_peak'][1]:.3f}); 1/3 outside both | — |",
          f"| 12 | same, population | CHIME | non-rep. slope {cwe['nonrepeater']['slope_logwidth_vs_logE']:.3f} "
          f"({cwe['nonrepeater']['ci95_source_bootstrap'][0]:.3f}–{cwe['nonrepeater']['ci95_source_bootstrap'][1]:.3f}); rep. "
          f"{cwe['repeater']['slope_logwidth_vs_logE']:.3f} ({cwe['repeater']['ci95_source_bootstrap'][0]:.3f}–"
          f"{cwe['repeater']['ci95_source_bootstrap'][1]:.3f}) | — |",
          f"| 13 | characteristic energy vs power law (valve vs stick-slip) | FAST | fluence mode {es['mode_fluence_Jyms']:.3f} Jy ms = "
          f"{es['mode_over_completeness']:.1f}× the 95% completeness limit (53 mJy ms); Zhang+ 2022 printed a bimodal energy "
          "distribution for the Sept 2021 episode | — |",
          f"| 14 | drift step vs excess DM (environment / vortex) | CHIME repeaters (source means) | ρ = "
          f"{de['repeater']['spearman_step_vs_excess DM']:+.3f}, {de['repeater']['n_sources']} sources | {_p(de['repeater']['p_excess DM'])} |",
          f"| 15 | drift step vs excess DM | CHIME non-repeaters | ρ = {de['nonrepeater']['spearman_step_vs_excess DM']:+.3f}, n = "
          f"{de['nonrepeater']['n_events']} | {_p(de['nonrepeater']['p_excess DM'])} |",
          f"| 16 | drift step vs bandwidth / width | CHIME repeaters | ρ = {de['repeater']['spearman_step_vs_bandwidth']:+.3f} / "
          f"{de['repeater']['spearman_step_vs_boxcar width']:+.3f} | {_p(de['repeater']['p_bandwidth'])} / {_p(de['repeater']['p_boxcar width'])} |",
          f"| 17 | drift step vs bandwidth / width | CHIME non-repeaters | ρ = {de['nonrepeater']['spearman_step_vs_bandwidth']:+.3f} / "
          f"{de['nonrepeater']['spearman_step_vs_boxcar width']:+.3f} | {_p(de['nonrepeater']['p_bandwidth'])} / {_p(de['nonrepeater']['p_boxcar width'])} |",
          f"| 18 | drift step differs between sources (local vs universal) | CHIME repeaters, "
          f"{de['repeater']['between_source_heterogeneity']['n_sources_ge3_events']} sources ≥ 3 events | per-source medians "
          f"{de['repeater']['between_source_heterogeneity']['per_source_median_step_range'][0]:.3f}–"
          f"{de['repeater']['between_source_heterogeneity']['per_source_median_step_range'][1]:.3f} | "
          f"{_p(de['repeater']['between_source_heterogeneity']['p_one_sided_steps_differ_between_sources'])} |",
          f"| 19 | CHIME wait vs energy (exposure-limited) | CHIME repeaters | ρ = {cw['spearman_time_predictable']:+.3f} / "
          f"{cw['spearman_slip_predictable']:+.3f}, n = {cw['n_pairs']} | {_p(cw['p_time_predictable'])} / {_p(cw['p_slip_predictable'])} |",
          "", f"Repeater drift step (edge-trimmed, one mean per event): {dr['median']:.4f}, 95% CI {dr['ci95_source_bootstrap'][0]:.4f}–"
          f"{dr['ci95_source_bootstrap'][1]:.4f} (source bootstrap). Non-repeaters: {de['nonrepeater']['median_step']:.4f}. 22 p-values "
          "are reported with no multiplicity correction; treat p ≈ 0.01–0.05 as weak.", ""]
    L += ["## 3. Which analogue the data favour", "", VERDICT_ANALOGUE, "", "## 4. What this says about the source and the medium", "",
          VERDICT_MEDIUM, ""]
    L += ["## 5. FSOT mappings (derived vs numerology)", "", f"- {f['engine_flow_terms_note']}", "",
          "| analogue number | FSOT term | value | status |", "|---|---|---|---|"]
    for r in f["rows"]:
        L.append(f"| {r['analogue number']} | {r['fsot term']} | {r['value']:.5f} | {r['status']} |")
    for k, lab in (("look_elsewhere_drift_events", "event-level step CI"), ("look_elsewhere_drift_pairs", "pair-level step CI")):
        le = f[k]
        L.append(f"- Look-elsewhere, {lab} {le['window'][0]:.4f}–{le['window'][1]:.4f}: {len(le['hits'])} of {le['n_candidates']} "
                 f"simple engine expressions land inside ({', '.join(f'{n} = {v:.4f}' for n, v in le['hits'])}). Random constants "
                 f"in the same range, same transforms: P(at least one hit) = {le['random_constants_P_at_least_one_hit']:.3f}, mean "
                 f"{le['random_constants_mean_hits']:.1f} hits. A hit carries no evidential weight.")
    L += ["", "## 6. Blocked tests", ""] + [f"- {b}" for b in d["blocked"]]
    L += ["", "## Sources", ""]
    for k, s in d["sources"].items():
        L.append(f"- **{k}**: {s['cite']}. <{s['url']}>. Printed{'' if s['fetched'] else ' (standard statement, not re-fetched)'}: "
                 f"{s['printed']}")
    return "\n".join(L) + "\n"


VERDICT_ANALOGUE = (
    "Best match: a relief valve chattering on a steady supply, with choked-like constancy inside each opening and a one-way "
    "(dissipative) shut-off. Evidence for it: (i) two separate timescales in FRB 20201124A, bursts about 42 ms apart inside an "
    "opening and about 92 s between openings (two log-normals beat one by ΔBIC ≈ 1300; Zhang+ 2022 printed the same two-peak "
    "shape, 51 ms and 10 s, for the September 2021 episode); (ii) a characteristic burst energy, with the fluence mode 4.2× above "
    "the 95% completeness limit, not a power law running down to the limit; (iii) inside an opening, a bigger burst sits in a "
    "longer gap on both sides (ρ ≈ +0.24/+0.27, p ≈ 0.001, still +0.22/+0.23, p ≤ 0.002, measured edge to edge), which is what "
    "a constant feed rate does: energy released = supply × time since the last pop; (iv) no run-down inside openings (wait ratio "
    "1.14, CI 0.52–1.81; fluence ratio 1.45, CI 1.03–2.03, the later burst brighter if anything) and an abrupt stop (last burst "
    "not weaker, p = 0.82; last CHIME sub-burst not narrower, p = 0.50). What does not fit a simple valve: across the long "
    "waits there is no memory (energy vs following wait ρ = +0.02, p = 0.36; previous wait vs energy ρ = +0.02, p = 0.33), so "
    "the openings are triggered roughly independently, not by a reservoir refilling to a fixed set point. Disfavoured: driven "
    "sonoluminescence as a clock (wait scatter CV 1.45 and 2.05, a clock needs ≪ 1); single Rayleigh collapse (width ∝ E^(1/3) "
    "predicts slope 0.333; FAST gives 0.045–0.136, CHIME non-repeaters 0.119 (0.102–0.134)); tank blowdown and under-damped "
    "ringing (no growth of waits or fall of energy); a vortex or other environment-set step (the drift step does not follow "
    "excess DM: p = 0.30 repeaters, 0.73 non-repeaters, and does not differ between repeater sources: p = 0.65). Stick-slip "
    "power laws are disfavoured by the energy turnover, with the caveat that completeness near the limit is not perfect.")
VERDICT_MEDIUM = (
    "Read as fluid behaviour: the repeater is a gate on a steady supply. It stays shut for minutes, opens, chatters out a few "
    "pops each paid for by the inflow since the last one, then shuts with no ring-down. That is a dissipative, one-way medium "
    "at the source (overdamped, like a hydraulic jump), not an elastic one that swings back, which matches Damian's 'it can't "
    "go back'. The supply is steady inside an opening, but what opens the gate is not a simple fill-to-threshold clock, since "
    "long waits carry no memory. The frequency step (0.936 per sub-burst, CI 0.927–0.945) is the same from source to source "
    "and does not follow the plasma along the line of sight, so it is set inside the emission region (for example, the "
    "emitting site moving through a fixed internal gradient during an opening), not by each source's surroundings. That "
    "reverses the earlier suggestion that the step comes from the environment. Its link with bandwidth (ρ = −0.62, p = 5e−4, "
    "source level) is partly instrumental: a peak can only move within the burst's band.")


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
    jp, mp_ = ROOT / "reports" / "frb_flow.json", ROOT / "reports" / "frb_flow.md"
    if a.check:
        ok = jp.exists() and mp_.exists() and jp.read_text(encoding="utf-8") == js and mp_.read_text(encoding="utf-8") == md
        print("frb_flow report current" if ok else "frb_flow report stale: run python -m frb_flow")
        return 0 if ok else 1
    jp.write_text(js, encoding="utf-8")
    mp_.write_text(md, encoding="utf-8")
    print(f"wrote {jp} and {mp_}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
