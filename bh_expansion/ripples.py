"""Gravitational-wave 'ripples' of FRB tears and flaps + sub-burst damping test (HYPOTHESIS TEST / PROPOSAL, report-only).

Damian (9 Dec 2026): in FSOT the medium is gravity, so a tear (non-repeater) or a flap (repeater, damped oscillation)
should leave ripples in it. This module
  1. collects the published GW limits for FRBs (LVK O3a CHIME/FRB search, LVK O3 magnetar bursts, O4a all-sky burst
     sensitivity, the GW190425-FRB 20190425A claim and its critiques), with printed values;
  2. writes the tear/flap GW signature as far as FSOT's engine fixes it (it fixes no GW energy fraction; the timescales come
     from CHIME Catalog 2), and puts every free quantity on an axis;
  3. tests whether consecutive sub-bursts inside one CHIME Catalog 2 event change by a fixed ratio, and whether that ratio is
     Poof or 1 - Poof.
Nothing here writes to the engine, ledger, freezes, rules or stored predictions.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bh_expansion import __main__ as B  # noqa: E402
from bh_expansion import frb as FRB  # noqa: E402

STATUS = "HYPOTHESIS TEST / PROPOSAL awaiting Damian's review (report-only; nothing stored, engine/freezes/rules untouched)"

# ------------------------------------------------------------------ physical constants (CODATA 2018 / IAU, cgs)
G_CGS = 6.67430e-8
C_CGS = 2.99792458e10
MPC_CM = 3.0856775814913673e24
M_P_G = 1.67262192369e-24
MSUN_C2_ERG = 1.98847e33 * C_CGS ** 2
JY_MS = 1e-23 * 1e-3  # erg cm^-2 Hz^-1

# ------------------------------------------------------------------ sources (printed values quoted)
SOURCES = {
    "lvk-o3a-frb": {
        "cite": "LIGO, Virgo and KAGRA Collaborations (R. Abbott et al.), 'Search for Gravitational Waves Associated with Fast Radio "
                "Bursts Detected by CHIME/FRB During the LIGO-Virgo Observing Run O3a', ApJ 955, 155 (2023), arXiv:2203.12038",
        "url": "https://arxiv.org/abs/2203.12038",
        "printed": "Abstract: 'Triggers from 22 FRBs were analyzed with a search that targets compact binary coalescences ... A targeted "
                   "search for generic gravitational-wave transients was conducted on 40 FRBs. We find no significant evidence ... "
                   "values of order 10^51-10^57 erg ... central gravitational wave frequencies in the range 70-3560 Hz.' Sec. 5.5: "
                   "'For SG models, the most constraining estimate was 2.5 × 10^50 erg for the 70 Hz SG-A model and for the highest "
                   "frequency model considered, SG-H at 1995 Hz, the upper limit was 7.9 × 10^54 erg. These values were obtained for "
                   "the closest inferred burst in the sample, FRB 20190425A. The same burst yielded upper limit values in the range "
                   "4.8 − 470 × 10^50 erg for the WNB model. The DS2P model gave the best constraints, 5.8 − 6.4 × 10^54 erg, for FRB "
                   "20190531B.' Repeaters: 'A subset of 11 of the FRBs ... have been' repeaters (FRB 20180916B 7 events, FRB 20180814A "
                   "2, FRB 20190303A 2); 'The SG injection centered at 1600 Hz ... recovered 90% of the time at hrss = 2.62 × 10^−22. "
                   "The distance to this event is 148.1 Mpc to 149.9 Mpc. This corresponds to an energy upper limit range of 5.83 × "
                   "10^55 erg to 5.98 × 10^55 erg' (FRB 20190825A). Eq. (5): E_GW = (2π²c³/5G) D_L² f0² h_rss² (Sutton 2013). "
                   "FRB 20190425A distance: 'median distance of 133 Mpc and a range [13–386] Mpc at 90% confidence'; Table 4 lower "
                   "bound 12.6 Mpc. FRB 20200120E (M81, 3.6 Mpc): only H1 data, RAVEN coincidence search only, no significant "
                   "coincidence. 'No event can be fully excluded from any of the models we have considered'.",
    },
    "lvk-o3-magnetar": {
        "cite": "LIGO, Virgo and KAGRA Collaborations (R. Abbott et al.), 'Search for gravitational-wave transients associated with "
                "magnetar bursts in Advanced LIGO and Advanced Virgo data from the third observing run', arXiv:2210.10931 (ApJ 2024)",
        "url": "https://arxiv.org/abs/2210.10931",
        "printed": "'We place upper limits on the rms of the integrated incident gravitational-wave strain that reach 3.6 × 10^-23 /√Hz at 100 "
                   "Hz for the short-duration search ... we derive upper limits on the emitted gravitational-wave energy of 1.5 × 10^44 erg ... for "
                   "SGR 1935+2154 ... The lowest of these ratios [E_GW/E_EM] is 4.5 × 10^3.' (Published ApJ 966, 137 (2024) abstract, "
                   "doi:10.3847/1538-4357/ad27d3, LIGO-P2100387-v12; supersedes the arXiv v1 abstract, see reports/discarded.jsonl. X-ray/gamma bursts of the FRB 200428 "
                   "magnetar during O3; FRB 200428 itself, 28 Apr 2020, is after O3 ended.)",
    },
    "lvk-o4a-allsky-burst": {
        "cite": "LIGO, Virgo and KAGRA Collaborations, 'All-sky search for short gravitational-wave bursts in the first part of the "
                "fourth LIGO-Virgo-KAGRA observing run', LIGO-P2400601 (submitted to PRD Aug 2025); data files LIGO-P2500636",
        "url": "https://dcc.ligo.org/LIGO-P2400601/public",
        "data_url": "https://dcc.ligo.org/public/0203/P2500636/001/Table1_all_waveforms.csv",
        "data_sha256": "c5aaed59eef736c5244e713bbd0ca57cc043e7bcabcb4a015ad10f6178b644c4",
        "printed": "'we find improvements over previous searches by factors of 2 to 10 in terms of sensitivity to strain amplitude'. "
                   "Table I h_rss50 (best pipeline, false-alarm rate 1/100 yr): SG f0=70 Hz Q=3 1.4e-22; SG 235 Hz Q=9 6e-23; SG 235 Hz "
                   "Q=100 9e-23; SG 554 Hz Q=9 9e-23; SG 849 Hz Q=3 1.4e-22; SG 1304 Hz Q=9 1.7e-22; WNB 100 Hz 6e-23; WNB 250 Hz "
                   "6e-23; WNB 750 Hz 8e-23. All-sky (untriggered) values; an FRB-triggered search would be more sensitive.",
    },
    "moroianu2023": {
        "cite": "A. Moroianu et al., 'An assessment of the association between a fast radio burst and binary neutron star merger', "
                "Nature Astronomy 7, 579-589 (2023), doi:10.1038/s41550-023-01917-x",
        "url": "https://www.nature.com/articles/s41550-023-01917-x",
        "printed": "'The FRB is located within the gravitational wave sky localization area, occurred 2.5 h after the gravitational wave "
                   "event ... The chance probability ... is estimated to be 0.0052 (2.8σ).'",
    },
    "bhardwaj2023-bns": {
        "cite": "M. Bhardwaj, A. Palmese, I. Magaña Hernandez, V. D'Emilio et al., 'Challenges for Fast Radio Bursts as Multi-Messenger "
                "Sources from Binary Neutron Star Mergers', arXiv:2306.00948",
        "url": "https://arxiv.org/abs/2306.00948",
        "printed": "'the GW data strongly support a highly off-axis configuration, with a probability ... p(θv > 30°) to be ≈99.99% ... "
                   "Hence, we conclude that GW190425 is not related to FRB20190425A.'",
    },
    "maganahernandez2024": {
        "cite": "I. Magaña Hernandez, V. D'Emilio, S. Morisaki, M. Bhardwaj et al., 'On the association of GW190425 with its potential "
                "electromagnetic counterpart FRB 20190425A', arXiv:2404.02496 (LIGO-P2100449)",
        "url": "https://arxiv.org/abs/2404.02496",
        "printed": "'the odds for a coincident association are O(5) ... m_total = 3.42 (+0.34 −0.11) M⊙, leading to an increase on the "
                   "probability of prompt collapse ... the association between GW190425 and FRB 20190425A is disfavoured'.",
    },
    "smartt2023": {
        "cite": "S. J. Smartt et al., 'GW190425: Pan-STARRS and ATLAS coverage of the skymap and limits on optical emission associated "
                "with FRB190425', arXiv:2309.11340",
        "url": "https://arxiv.org/abs/2309.11340",
        "printed": "'UGC 10667 at a distance of 141 +/- 10 Mpc ... magnetar enhanced kilonova emission is ruled out by optical upper "
                   "limits. The lack of detected optical emission ... disfavours, but does not disprove, the FRB-GW link'.",
    },
    "macquart2020": {
        "cite": "J.-P. Macquart et al., 'A census of baryons in the Universe from localized fast radio bursts', Nature 581, 391 (2020), "
                "arXiv:2005.13161",
        "url": "https://arxiv.org/abs/2005.13161",
        "printed": "Mean cosmic DM-redshift relation <DM_cosmic>(z) used for distances (form only; the adopted f_d, halo and host "
                   "values below are this module's stated assumptions).",
    },
    "chime-r3-period": {
        "cite": "CHIME/FRB Collaboration, 'Periodic activity from a fast radio burst source', Nature 582, 351 (2020), arXiv:2001.10275",
        "url": "https://arxiv.org/abs/2001.10275",
        "printed": "FRB 20180916B activity period '16.35 ± 0.18 day'.",
    },
    "lisa-l3": {
        "cite": "P. Amaro-Seoane et al., 'Laser Interferometer Space Antenna' (LISA L3 mission proposal), arXiv:1702.00786",
        "url": "https://arxiv.org/abs/1702.00786",
        "printed": "LISA measurement band 0.1 mHz to 1 Hz.",
    },
    "nanograv15": {
        "cite": "G. Agazie et al. (NANOGrav), 'The NANOGrav 15 yr Data Set: Evidence for a Gravitational-wave Background', ApJL 951, "
                "L8 (2023), arXiv:2306.16213",
        "url": "https://arxiv.org/abs/2306.16213",
        "printed": "PTA band is nanohertz (lowest frequency 1/T for T ≈ 15 yr ≈ 2 nHz).",
    },
}

# O4a Table I (best pipeline per row), copied from the data file above; (type, f0_Hz, Q or None, hrss50)
O4A_HRSS50 = [("SG", 70.0, 3, 1.4e-22), ("SG", 235.0, 9, 6e-23), ("SG", 235.0, 100, 9e-23), ("SG", 554.0, 9, 9e-23),
              ("SG", 849.0, 3, 1.4e-22), ("SG", 849.0, 9, 1.1e-22), ("SG", 1304.0, 9, 1.7e-22), ("WNB", 100.0, None, 6e-23),
              ("WNB", 250.0, None, 6e-23), ("WNB", 750.0, None, 8e-23)]

# O3a printed limits used for comparison (erg)
O3A_BEST = {"FRB 20190425A SG-A 70 Hz (D_L ≥ 12.6 Mpc)": 2.5e50, "FRB 20190425A SG-H 1995 Hz": 7.9e54,
            "FRB 20190425A WNB (low end)": 4.8e50, "FRB 20190531B DS2P (low end)": 5.8e54,
            "repeater FRB 20190825A SG 1600 Hz (148.1 Mpc)": 5.83e55}


# ------------------------------------------------------------------ GW energy <-> strain (O3a eq. 5)
def egw_from_hrss(d_mpc: float, f0: float, hrss: float) -> float:
    d = d_mpc * MPC_CM
    return 2 * math.pi ** 2 * C_CGS ** 3 / (5 * G_CGS) * d ** 2 * f0 ** 2 * hrss ** 2


def hrss_from_egw(d_mpc: float, f0: float, egw: float) -> float:
    d = d_mpc * MPC_CM
    return math.sqrt(egw * 5 * G_CGS / (2 * math.pi ** 2 * C_CGS ** 3)) / (d * f0)


# ------------------------------------------------------------------ distances from DM excess
H0_P18, OM_P18, OBH2_P18 = 67.4, 0.315, 0.0224  # Planck 2018 VI Table 2 (TT,TE,EE+lowE+lensing) central values
F_D, CHI_E = 0.844, 0.875  # assumed diffuse-gas fraction and electrons per baryon (H + He fully ionized, Y = 0.25)
DM_HALO, DM_HOST0 = 50.0, 50.0  # assumed Milky-Way halo and rest-frame host DM, pc cm^-3


def _ez(z):
    return math.sqrt(OM_P18 * (1 + z) ** 3 + 1 - OM_P18)


def _simpson(f, a, b, n=200):
    h = (b - a) / n
    s = f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, n))
    return s * h / 3


def dm_cosmic(z: float) -> float:
    h0 = H0_P18 * 1e5 / MPC_CM  # s^-1
    ob = OBH2_P18 / (H0_P18 / 100) ** 2
    k = 3 * C_CGS * h0 * ob * F_D * CHI_E / (8 * math.pi * G_CGS * M_P_G)  # cm^-2
    val = k * _simpson(lambda x: (1 + x) / _ez(x), 0.0, z)
    return val / 3.0856775814913673e18  # pc cm^-3


def lum_dist_mpc(z: float) -> float:
    dh = 299792.458 / H0_P18
    return (1 + z) * dh * _simpson(lambda x: 1 / _ez(x), 0.0, z)


def z_from_dm_excess(dm_ex: float, host0: float = DM_HOST0, halo: float = DM_HALO) -> float | None:
    if dm_ex is None:
        return None

    def g(z):
        return dm_cosmic(z) + host0 / (1 + z) + halo - dm_ex
    if g(1e-4) > 0:
        return None  # DM excess below halo+host: no positive distance
    lo, hi = 1e-4, 6.0
    if g(hi) < 0:
        return None
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if g(mid) > 0:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def radio_energy_erg(fluence_jyms: float, bw_mhz: float, z: float) -> float:
    d = lum_dist_mpc(z) * MPC_CM
    return 4 * math.pi * d ** 2 * fluence_jyms * JY_MS * bw_mhz * 1e6 / (1 + z)


# ------------------------------------------------------------------ sub-burst damping test
def _logratios(seq):
    out = []
    for a, b in zip(seq, seq[1:]):
        if a is not None and b is not None and a > 0 and b > 0:
            out.append(math.log(b / a))
    return out


def _cluster_ci_median(groups, n_boot=2000, seed=5):
    rng = random.Random(seed)
    meds = []
    for _ in range(n_boot):
        samp = [x for _ in groups for x in rng.choice(groups)]
        meds.append(st.median(samp))
    meds.sort()
    return meds[int(0.025 * n_boot)], meds[int(0.975 * n_boot) - 1]


def _within_between(groups, n_perm=2000, seed=9):
    """Fixed-ratio-per-event test: pooled within-event variance of log ratios vs the same after shuffling ratios across events.
    A fixed ratio per event (different between events) gives a small observed within-variance; returns the one-sided p."""
    groups = [g for g in groups if len(g) >= 2]
    if len(groups) < 3:
        return None

    def wv(gs):
        num = sum(sum((x - st.mean(g)) ** 2 for x in g) for g in gs)
        den = sum(len(g) - 1 for g in gs)
        return num / den
    obs = wv(groups)
    flat = [x for g in groups for x in g]
    sizes = [len(g) for g in groups]
    rng = random.Random(seed)
    le = 0
    for _ in range(n_perm):
        rng.shuffle(flat)
        it = iter(flat)
        if wv([[next(it) for _ in range(s)] for s in sizes]) <= obs:
            le += 1
    total_var = st.pvariance([x for g in groups for x in g]) * len(flat) / (len(flat) - 1)
    return {"n_events_with_2plus_ratios": len(groups), "within_event_var": obs, "total_var": total_var,
            "within_over_total": obs / total_var, "p_one_sided_fixed_ratio": (le + 1) / (n_perm + 1)}


def damping_test(events, poof: float) -> dict:
    out = {}
    targets = {"Poof": poof, "1-Poof": 1 - poof, "1 (no change)": 1.0}
    for cls in (True, False):
        rows = {}
        for q, key in (("width_fitb (intrinsic sub-burst width)", "sub_width_s"), ("peak frequency", "sub_peak_freq"),
                       ("gap between sub-bursts", "gaps")):
            groups = []
            for e in events:
                if e["repeater"] is not cls or e["n_sub"] < (3 if key == "gaps" else 2):
                    continue
                if key == "gaps":
                    t = e["sub_mjd"]
                    seq = [(b - a) * 86400e3 if a is not None and b is not None else None for a, b in zip(t, t[1:])]
                else:
                    seq = e[key]
                lr = _logratios(seq)
                if lr:
                    groups.append(lr)
            flat = [x for g in groups for x in g]
            if len(flat) < 5:
                rows[q] = {"n_pairs": len(flat)}
                continue
            lo, hi = _cluster_ci_median(groups)
            dec = sum(1 for x in flat if x < 0)
            inc = sum(1 for x in flat if x > 0)
            rows[q] = {
                "n_events": len(groups), "n_pairs": len(flat), "median_ratio": math.exp(st.median(flat)),
                "ratio_95ci_cluster_bootstrap": [math.exp(lo), math.exp(hi)],
                "iqr_ratio": [math.exp(sorted(flat)[len(flat) // 4]), math.exp(sorted(flat)[(3 * len(flat)) // 4])],
                "frac_decreasing": dec / (dec + inc) if dec + inc else None,
                "sign_test_p": FRB.binom_two_sided(dec, dec + inc) if dec + inc else None,
                "targets_inside_ci": [k for k, v in targets.items() if math.exp(lo) <= v <= math.exp(hi)],
                "fixed_ratio_test": _within_between(groups),
            }
        out["repeater" if cls else "nonrepeater"] = rows
    return out


def energy_column_check(path=FRB.DATA) -> dict:
    """Do fluence or any energy column vary across sub-burst rows of one event? (If not, per-sub-burst energy is unavailable.)"""
    import csv
    import gzip
    from collections import defaultdict
    with gzip.open(path, "rt", newline="") as fh:
        rows = list(csv.DictReader(fh))
    g = defaultdict(list)
    for r in rows:
        g[r["event_id"]].append(r)
    multi = [v for v in g.values() if len(v) > 1]
    vary = sum(1 for v in multi if len({r["fluence"] for r in v}) > 1)
    return {"multi_component_events_all_rows": len(multi), "events_where_fluence_differs_between_sub_rows": vary}


# ------------------------------------------------------------------ GW predictions
def gw_predictions(events, poof: float) -> dict:
    per_class = {}
    for cls in (True, False):
        es = [e for e in events if e["repeater"] is cls and e["fluence"] and e["bandwidth_mhz"]]
        recs = []
        for e in es:
            z = z_from_dm_excess(e["dm_excess_ne2001"])
            if z is None:
                continue
            recs.append({"z": z, "dl": lum_dist_mpc(z), "er": radio_energy_erg(e["fluence"], e["bandwidth_mhz"], z),
                         "w": e["bc_width_s"], "seps": [((b - a) * 86400e3) for a, b in zip(e["sub_mjd"], e["sub_mjd"][1:])
                                                         if a is not None and b is not None and b > a]})
        seps = [s for r in recs for s in r["seps"]]
        dl = sorted(r["dl"] for r in recs)
        er = sorted(r["er"] for r in recs)
        ws = sorted(r["w"] for r in recs if r["w"])
        # nearest 10% of the class: the best-case targets
        near = sorted(recs, key=lambda r: r["dl"])[: max(1, len(recs) // 10)]
        per_class["repeater" if cls else "nonrepeater"] = {
            "n_events_with_distance": len(recs), "n_dropped_no_positive_distance": len(es) - len(recs),
            "median_DL_Mpc": st.median(dl), "p10_DL_Mpc": dl[len(dl) // 10],
            "median_E_radio_erg": st.median(er), "median_E_radio_nearest10pct_erg": st.median([r["er"] for r in near]),
            "median_DL_nearest10pct_Mpc": st.median([r["dl"] for r in near]),
            "median_boxcar_width_ms": 1e3 * st.median(ws),
            "f_tear_Hz_1_over_width": 1 / st.median(ws),
            "median_sub_separation_ms": st.median(seps) if seps else None,
            "f_flap_Hz_1_over_separation": 1e3 / st.median(seps) if seps else None,
        }
    # Damping readings for a flap: per-cycle amplitude ratio r -> Q = pi / ln(1/r)
    flap_q = {k: math.pi / math.log(1 / r) for k, r in (("r = Poof", poof), ("r = 1 - Poof", 1 - poof))}
    # Required GW-to-radio energy ratio for O4a-level detection at the class median and at the nearest-10% median
    def need(cls, f0, hrss, which):
        c = per_class[cls]
        d = c["median_DL_Mpc"] if which == "median" else c["median_DL_nearest10pct_Mpc"]
        er = c["median_E_radio_erg"] if which == "median" else c["median_E_radio_nearest10pct_erg"]
        e = egw_from_hrss(d, f0, hrss)
        return {"D_L_Mpc": d, "E_GW_needed_erg": e, "E_GW_needed_Msun_c2": e / MSUN_C2_ERG, "E_radio_erg": er,
                "epsilon_needed_E_GW_over_E_radio": e / er}
    tear = per_class["nonrepeater"]
    flap = per_class["repeater"]
    # pick the nearest O4a waveform row by frequency
    def nearest_row(f, q=None):
        rows = [r for r in O4A_HRSS50 if r[0] == "SG" and (q is None or r[2] == q)]
        return min(rows, key=lambda r: abs(math.log(r[1] / f)))
    tear_row = nearest_row(tear["f_tear_Hz_1_over_width"])
    flap_rows = {k: nearest_row(flap["f_flap_Hz_1_over_separation"], 3 if v < 6 else 9) for k, v in flap_q.items()}
    detect = {
        "tear (non-repeater)": {"o4a_row": tear_row, "class_median": need("nonrepeater", tear_row[1], tear_row[3], "median"),
                                "nearest_10pct": need("nonrepeater", tear_row[1], tear_row[3], "near")},
    }
    for k, row in flap_rows.items():
        detect[f"flap (repeater), {k}"] = {"o4a_row": row, "class_median": need("repeater", row[1], row[3], "median"),
                                           "nearest_10pct": need("repeater", row[1], row[3], "near")}
    # M81 repeater FRB 20200120E at 3.6 Mpc (O3a text) with a 1e35-erg-class burst is not computed: its fluences are not in
    # the Catalog 2 subset; we give the energy needed at 3.6 Mpc instead.
    m81 = {"D_L_Mpc": 3.6, "f0_Hz": 235.0, "hrss50_O4a": 6e-23, "E_GW_needed_erg": egw_from_hrss(3.6, 235.0, 6e-23)}
    # what the printed O3a limits mean as GW/radio ratios, for FRB 20190425A at its O3a lower-bound distance
    e_r_0425 = None
    for e in events:
        if e["name"] == "FRB20190425A":
            z = z_from_dm_excess(e["dm_excess_ne2001"])
            e_r_0425 = {"z_from_DM": z, "D_L_Mpc_from_DM": lum_dist_mpc(z) if z else None,
                        "E_radio_at_DM_distance_erg": radio_energy_erg(e["fluence"], e["bandwidth_mhz"], z) if z else None,
                        "E_radio_at_12.6Mpc_erg": radio_energy_erg(e["fluence"], e["bandwidth_mhz"], 12.6 * 67.4 / 299792.458),
                        "fluence_Jyms": e["fluence"], "bandwidth_MHz": e["bandwidth_mhz"]}
    if e_r_0425 and e_r_0425["E_radio_at_12.6Mpc_erg"]:
        e_r_0425["O3a_70Hz_limit_over_E_radio"] = O3A_BEST["FRB 20190425A SG-A 70 Hz (D_L ≥ 12.6 Mpc)"] / e_r_0425["E_radio_at_12.6Mpc_erg"]
    # Sensitivity of distances to the host assumption
    sens = {}
    for host in (0.0, 150.0):
        zs = [z_from_dm_excess(e["dm_excess_ne2001"], host0=host) for e in events if not e["repeater"]]
        zs = [z for z in zs if z]
        sens[f"host0={host:g}"] = {"median_DL_nonrepeater_Mpc": st.median([lum_dist_mpc(z) for z in zs])}
    return {"per_class": per_class, "flap_Q_readings": flap_q, "detectability_O4a_allsky": detect,
            "m81_repeater_energy_needed": m81, "frb20190425a": e_r_0425, "distance_host_sensitivity": sens,
            "o3a_printed_limits_erg": O3A_BEST,
            "assumptions": {"cosmology": "flat ΛCDM, Planck 2018 H0 67.4, Ω_m 0.315, Ω_b h² 0.0224",
                            "f_d": F_D, "electrons_per_baryon": CHI_E, "DM_halo": DM_HALO, "DM_host_rest_frame": DM_HOST0,
                            "radio_energy": "E = 4π D_L² F Δν / (1+z), Δν = event bandwidth, no k-correction, isotropic",
                            "tear_frequency": "f ≈ 1/(boxcar width): order-of-magnitude band, not derived from FSOT",
                            "flap_frequency": "f ≈ 1/(sub-burst separation): period = spacing of the flaps, not derived from FSOT"}}


def build() -> dict:
    F = B._engine()
    poof = float(F.POOF)
    events = FRB.load_events()
    return {
        "title": "FRB tears and flaps as gravitational-wave ripples, and the sub-burst damping test (hypothesis test)",
        "status": STATUS,
        "engine_terms": {"Poof": poof, "1-Poof": 1 - poof, "Suction": float(F.SUCTION), "A_bleed": float(F.A_BLEED),
                         "engine_has_gw_term": False,
                         "note": "fsot_compute.py defines no gravitational-wave quantity, no FRB energy fraction and no "
                                 "radiation efficiency; its FRB content is the orifice/outgassing panel (e·Poof threshold on "
                                 "width_ms × fluence). So the GW energy fraction ε = E_GW/E_radio is FREE."},
        "data": {"file": "vendor/chime-frb/chimefrbcat2_subset.csv.gz", "sha256": FRB.sha256(FRB.DATA)},
        "energy_column_check": energy_column_check(),
        "damping": damping_test(events, poof),
        "gw": gw_predictions(events, poof),
        "sources": SOURCES,
    }


# ------------------------------------------------------------------ markdown
def _e(x, nd=2):
    return "—" if x is None else f"{x:.{nd}e}"


def _f3(x):
    return "—" if x is None else f"{x:.3f}"


def _n0(x):
    return "—" if x is None else f"{x:.0f}"


def _p(x):
    return "—" if x is None else (f"{x:.1e}" if x < 1e-3 else f"{x:.3f}")


def render_md(d) -> str:
    g, dm = d["gw"], d["damping"]
    L = [f"# {d['title']}", "", f"**Status:** {d['status']}.", "",
         f"Data: `{d['data']['file']}` (sha256 `{d['data']['sha256']}`), CHIME/FRB Catalog 2, arXiv:2601.09399; selection as in "
         "reports/bh_expansion_followup.md.", ""]
    L += ["## 1. Published GW limits for FRBs", "",
          "| search | FRBs | printed result |", "|---|---|---|",
          "| LVK O3a × CHIME/FRB (ApJ 955, 155; arXiv:2203.12038) | 22 modelled (BNS/NSBH), 40 generic incl. 11 repeater bursts | "
          "no significant association; E_GW limits 10^51–10^57 erg over 70–3560 Hz; best 2.5×10^50 erg (FRB 20190425A, SG 70 Hz, "
          "D_L ≥ 12.6 Mpc); WNB 4.8–470×10^50 erg (same FRB); DS2P 5.8–6.4×10^54 erg (FRB 20190531B); repeater best "
          "5.83–5.98×10^55 erg (FRB 20190825A, SG 1600 Hz, 148 Mpc); 'No event can be fully excluded' |",
          "| same, FRB 20200120E (M81, 3.6 Mpc, repeater) | 1 | H1 only → RAVEN coincidence only, nothing significant, no energy limit |",
          "| LVK O3 magnetar bursts (ApJ 966, 137, 2024; arXiv:2210.10931) | SGR 1935+2154 X-ray bursts (not FRB 200428 itself) | h_rss ≤ 3.6×10^-23 at "
          "100 Hz; E_GW ≤ 1.5×10^44 erg; lowest E_GW/E_EM ratio 4.5×10^3 (published ApJ values) |",
          "| LVK O4a all-sky bursts (LIGO-P2400601) | untriggered | strain sensitivity 2–10× better than O3; h_rss50 6×10^-23 "
          "(235 Hz Q=9, WNB 100–250 Hz) to 1.7×10^-22 (1304 Hz) |",
          "| O3b, O4 FRB-triggered searches | — | none published that I could find (searched 9 Dec 2026); O3a remains the only "
          "LVK FRB-targeted paper |",
          "| GW190425 ↔ FRB 20190425A (Moroianu+ 2023, Nat. Astron. 7, 579) | 1 | 2.8σ chance-coincidence claim, 2.5 h delay |",
          "| critiques: Bhardwaj+ arXiv:2306.00948; Magaña Hernandez+ arXiv:2404.02496; Smartt+ arXiv:2309.11340 | | viewing angle "
          "p(θv>30°)≈99.99% vs on-axis needed for the FRB; odds O(5); prompt collapse favoured; no kilonova in UGC 10667 (141 Mpc) → "
          "association disfavoured |", "",
          "Repeaters vs non-repeaters: O3a gives per-FRB limits for both; its repeater limits are weaker because the analysed "
          "repeaters were farther (≈148 Mpc) and the targeted model was a 1600 Hz f-mode.", ""]
    L += ["## 2. What FSOT fixes for a tear and a flap", "",
          f"- {d['engine_terms']['note']}",
          "- What the data fix (not FSOT): the timescales. A tear lasts one burst width; a flap repeats at the sub-burst spacing.",
          "", "| class | events with D_L | median D_L (Mpc) | nearest-10% median D_L | median E_radio (erg) | median width (ms) | f_tear = 1/w (Hz) | median sub-burst gap (ms) | f_flap = 1/gap (Hz) |",
          "|---|---|---|---|---|---|---|---|---|"]
    for k, c in g["per_class"].items():
        L.append(f"| {k} | {c['n_events_with_distance']} | {c['median_DL_Mpc']:.0f} | {c['median_DL_nearest10pct_Mpc']:.0f} | "
                 f"{_e(c['median_E_radio_erg'])} | {c['median_boxcar_width_ms']:.2f} | {c['f_tear_Hz_1_over_width']:.0f} | "
                 f"{_f3(c['median_sub_separation_ms'])} | {_n0(c['f_flap_Hz_1_over_separation'])} |")
    L += ["",
          "- Waveform readings. Tear: one pulse, h(t) ∝ exp(−t²/2w²), band ≈ 1/w. Flap: ringdown h(t) = h₀ e^(−t/τ) sin(2πf t), "
          "f = 1/gap, τ = gap/ln(1/r), Q = πfτ = π/ln(1/r), where r is the amplitude ratio from one flap to the next.",
          f"- If r = Poof: Q = {g['flap_Q_readings']['r = Poof']:.2f} (dies in about two cycles). If r = 1 − Poof: Q = "
          f"{g['flap_Q_readings']['r = 1 - Poof']:.1f}. Neither is fixed by the engine; Section 4 tests r against the data.",
          "- Distances come from DM excess (NE2001) through the mean Macquart relation with stated assumptions "
          f"(f_d {g['assumptions']['f_d']}, halo {g['assumptions']['DM_halo']:g}, host {g['assumptions']['DM_host_rest_frame']:g} "
          f"pc cm⁻³). Host 0 → median non-repeater D_L {g['distance_host_sensitivity']['host0=0']['median_DL_nonrepeater_Mpc']:.0f} Mpc; "
          f"host 150 → {g['distance_host_sensitivity']['host0=150']['median_DL_nonrepeater_Mpc']:.0f} Mpc.", ""]
    L += ["## 3. Excluded or testable? (ε = E_GW/E_radio is free)", "",
          "| signal | O4a row used (type, f0, Q, h_rss50) | sample | D_L (Mpc) | E_GW needed (erg) | E_GW (M⊙c²) | ε needed |",
          "|---|---|---|---|---|---|---|"]
    for k, v in g["detectability_O4a_allsky"].items():
        r = v["o4a_row"]
        for which in ("class_median", "nearest_10pct"):
            x = v[which]
            L.append(f"| {k} | {r[0]} {r[1]:g} Hz Q={r[2]} {r[3]:.1e} | {which.replace('_', ' ')} | {x['D_L_Mpc']:.0f} | "
                     f"{_e(x['E_GW_needed_erg'])} | {_e(x['E_GW_needed_Msun_c2'])} | {_e(x['epsilon_needed_E_GW_over_E_radio'])} |")
    f0425 = g["frb20190425a"] or {}
    L += ["",
          f"- FRB 20190425A: Catalog 2 fluence {_f3(f0425.get('fluence_Jyms'))} Jy ms over {f0425.get('bandwidth_MHz', 0):.0f} MHz → "
          f"E_radio {_e(f0425.get('E_radio_at_12.6Mpc_erg'))} erg at O3a's 12.6 Mpc lower bound; the O3a 70 Hz limit 2.5×10^50 erg "
          f"therefore only excludes ε > {_e(f0425.get('O3a_70Hz_limit_over_E_radio'))} for that event.",
          f"- M81 repeater FRB 20200120E (3.6 Mpc): an O4a-class search at 235 Hz would need E_GW ≈ "
          f"{_e(g['m81_repeater_energy_needed']['E_GW_needed_erg'])} erg.",
          "- LISA (0.1 mHz–1 Hz) and pulsar timing arrays (nHz) cannot see millisecond tears or flaps: those sit at 10²–10³ Hz. The "
          "only slow 'flap' clock in FRBs is repeater activity, e.g. FRB 20180916B's 16.35 d period ↔ 7.1×10⁻⁷ Hz, which falls "
          "in the gap between PTA and LISA bands.", ""]
    L += ["## 4. Sub-burst damping inside one event", "",
          f"- Energy per sub-burst is not in Catalog 2: in all {d['energy_column_check']['multi_component_events_all_rows']} "
          f"multi-component events, fluence differs between sub-burst rows in "
          f"{d['energy_column_check']['events_where_fluence_differs_between_sub_rows']}. So the energy-ratio test cannot be run on "
          "free, small CHIME data. FAST/Arecibo per-component tables were not reachable (VizieR/CDS and figshare fetches failed "
          "from the box). The test is run on what Catalog 2 does give per sub-burst: intrinsic width, peak frequency and arrival "
          "time (gaps).", "",
          "| class | quantity | events | pairs | median ratio next/previous | 95% CI (event bootstrap) | IQR | frac decreasing | sign p | Poof / 1−Poof / 1 inside CI | within/total var (fixed-ratio p) |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for cls, rows in dm.items():
        for q, r in rows.items():
            if "median_ratio" not in r:
                L.append(f"| {cls} | {q} | — | {r['n_pairs']} | too few | | | | | | |")
                continue
            ft = r["fixed_ratio_test"]
            fts = "—" if not ft else f"{ft['within_over_total']:.2f} (p {_p(ft['p_one_sided_fixed_ratio'])})"
            L.append(f"| {cls} | {q} | {r['n_events']} | {r['n_pairs']} | {r['median_ratio']:.3f} | "
                     f"{r['ratio_95ci_cluster_bootstrap'][0]:.3f}–{r['ratio_95ci_cluster_bootstrap'][1]:.3f} | "
                     f"{r['iqr_ratio'][0]:.2f}–{r['iqr_ratio'][1]:.2f} | {_f3(r['frac_decreasing'])} | {_p(r['sign_test_p'])} | "
                     f"{', '.join(r['targets_inside_ci']) or 'none'} | {fts} |")
    L += ["", "## Verdict", "", VERDICT, "", "## Sources", ""]
    for k, s in d["sources"].items():
        L.append(f"- **{k}**: {s['cite']}. <{s['url']}>. Printed: {s['printed']}")
    return "\n".join(L) + "\n"


VERDICT = (
    "Published limits: one FRB-targeted LVK search exists (O3a, 40 CHIME FRBs, 11 of them repeater bursts). It found nothing; "
    "its best limit is 2.5×10^50 erg (FRB 20190425A, 70 Hz), repeater limits are near 6×10^55 erg, and it excludes no model. "
    "I found no published O3b or O4 FRB-triggered search. O4a's all-sky search is 2–10× more sensitive in strain than O3. The "
    "GW190425–FRB 20190425A pairing (2.8σ) is disfavoured by three later analyses. "
    "FSOT's ripple: the engine fixes no GW energy fraction, so ε = E_GW/E_radio is free. The data fix the band: tears near "
    "1/width ≈ 250 Hz (non-repeaters) and flaps near 1/gap ≈ 120 Hz (repeaters), both in the LIGO band and far outside LISA and "
    "PTA bands. A Poof damping reading gives Q ≈ 1.7 (r = Poof) or Q ≈ 19 (r = 1 − Poof). Because radio energy and GW reach both "
    "scale as distance², the ε an O4a-class search needs is almost the same for near and far events: about 3–6×10^15 times the "
    "isotropic radio energy (about 1–14 M⊙c² at the class-median distances). O3a already excludes only ε ≳ 10^14 for FRB 20190425A at its "
    "lower-bound distance. Any ε below ~10^14 is untested, and below ~10^15 is out of reach of O4. In plain terms: a ripple that "
    "carries energy comparable to the radio burst, or even a billion times more, is invisible to LIGO, so the idea is neither "
    "excluded nor testable unless FSOT supplies a much larger ε or a total burst energy (radio efficiency) that is far above the "
    "radio energy. "
    "Sub-burst damping: the energy test cannot be run, because Catalog 2 gives one fluence per event (0 of 340 multi-component "
    "events have per-sub-burst fluence). On the per-sub-burst quantities it does give: widths and gaps in repeaters show no "
    "consistent shrink (median next/previous 0.99 and 0.98, CIs include 1, sign tests p ≈ 0.85), and there is no fixed ratio "
    "per event (within-event spread is no smaller than shuffled). Peak frequency does step down by a steady-looking 0.942 "
    "(95% CI 0.932–0.952) in repeaters, 85% of pairs downward; that excludes both Poof (0.1535) and 1 − Poof (0.8465) and is the "
    "known sad-trombone drift. Null on damping, null on Poof.")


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
    jp, mp_ = ROOT / "reports" / "bh_expansion_ripples.json", ROOT / "reports" / "bh_expansion_ripples.md"
    if a.check:
        ok = jp.exists() and mp_.exists() and jp.read_text(encoding="utf-8") == js and mp_.read_text(encoding="utf-8") == md
        print("bh_expansion ripples report current" if ok else "bh_expansion ripples report stale: run python -m bh_expansion.ripples")
        return 0 if ok else 1
    jp.write_text(js, encoding="utf-8")
    mp_.write_text(md, encoding="utf-8")
    print(f"wrote {jp} and {mp_}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
