"""FRB repeater vs non-repeater tests of Damian's 'saloon doors vs paper rip' concept (hypothesis test, report-only).

Data: CHIME/FRB Catalog 2 (arXiv:2601.09399), column subset in vendor/chime-frb (see SOURCES.md there).
Pure Python (+ mpmath-free). p-values are two-sided unless stated; no multiplicity correction is applied, the number of
tests is reported instead.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import math
import random
import statistics as st
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "vendor" / "chime-frb" / "chimefrbcat2_subset.csv.gz"
SIDEREAL_DAY_S = 86164.0905


def _f(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_events(path: Path = DATA) -> list[dict]:
    """One record per event (event_id); sub-burst rows kept in time order."""
    with gzip.open(path, "rt", newline="") as fh:
        rows = list(csv.DictReader(fh))
    groups = defaultdict(list)
    for r in rows:
        if r["excluded_flag"] == "1" or r["sidelobe_flag"] == "1":
            continue
        groups[r["event_id"]].append(r)
    events = []
    for eid, v in groups.items():
        v = sorted(v, key=lambda r: int(r["sub_num"]))
        r0 = v[0]
        rn = r0["repeater_name"].strip()
        rn = rn if rn not in ("", "-9999") else None
        highs = [x for x in (_f(r["high_freq"]) for r in v) if x is not None]
        lows = [x for x in (_f(r["low_freq"]) for r in v) if x is not None]
        events.append({
            "event_id": eid, "name": r0["tns_name"], "source": rn or r0["tns_name"], "repeater": rn is not None,
            "mjd": _f(r0["mjd_400"]), "fluence": _f(r0["fluence"]), "bc_width_s": _f(r0["bc_width"]),
            "bandwidth_mhz": (max(highs) - min(lows)) if highs and lows else None,
            "dm_excess_ne2001": _f(r0["dm_exc_ne2001"]), "dm_excess_ymw16": _f(r0["dm_exc_ymw16"]),
            "n_sub": len(v),
            "sub_mjd": [_f(r["mjd_400"]) for r in v], "sub_peak_freq": [_f(r["peak_freq"]) for r in v],
            "sub_width_s": [_f(r["width_fitb"]) for r in v],
        })
    return events


# ---------------------------------------------------------------- statistics (pure Python)
def _norm_sf(z: float) -> float:
    return 0.5 * math.erfc(z / math.sqrt(2))


def mann_whitney(a: list[float], b: list[float]) -> dict:
    """Two-sided Mann-Whitney U with tie-corrected normal approximation; also the probability that a > b."""
    n1, n2 = len(a), len(b)
    allv = sorted([(x, 0) for x in a] + [(x, 1) for x in b])
    ranks = [0.0] * len(allv)
    tie_term = 0.0
    i = 0
    while i < len(allv):
        j = i
        while j + 1 < len(allv) and allv[j + 1][0] == allv[i][0]:
            j += 1
        r = (i + j) / 2 + 1
        for k in range(i, j + 1):
            ranks[k] = r
        t = j - i + 1
        tie_term += t ** 3 - t
        i = j + 1
    r1 = sum(rk for rk, (_, g) in zip(ranks, allv) if g == 0)
    u1 = r1 - n1 * (n1 + 1) / 2
    n = n1 + n2
    mu = n1 * n2 / 2
    var = n1 * n2 / 12 * ((n + 1) - tie_term / (n * (n - 1)))
    z = (u1 - mu) / math.sqrt(var) if var > 0 else 0.0
    return {"n_a": n1, "n_b": n2, "U_a": u1, "z": z, "p_two_sided": 2 * _norm_sf(abs(z)), "prob_a_gt_b": u1 / (n1 * n2)}


def binom_two_sided(k: int, n: int, p: float = 0.5) -> float:
    if n == 0:
        return float("nan")
    probs = [math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(n + 1)]
    pk = probs[k]
    return min(1.0, sum(x for x in probs if x <= pk * (1 + 1e-9)))


def corr(x: list[float], y: list[float]) -> float:
    mx, my = st.mean(x), st.mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return sxy / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))


def perm_corr_p(x, y, groups, n_perm=2000, seed=7) -> float:
    """Permutation p for corr(x, y): shuffle y within each group (source), keeping x fixed."""
    obs = corr(x, y)
    rng = random.Random(seed)
    idx_by = defaultdict(list)
    for i, g in enumerate(groups):
        idx_by[g].append(i)
    hits = 0
    for _ in range(n_perm):
        yp = list(y)
        for ids in idx_by.values():
            vals = [y[i] for i in ids]
            rng.shuffle(vals)
            for i, v in zip(ids, vals):
                yp[i] = v
        if abs(corr(x, yp)) >= abs(obs) - 1e-15:
            hits += 1
    return (hits + 1) / (n_perm + 1)


# ---------------------------------------------------------------- analyses
def source_table(events: list[dict]) -> list[dict]:
    by = defaultdict(list)
    for e in events:
        by[e["source"]].append(e)
    out = []
    for s, es in by.items():
        row = {"source": s, "repeater": es[0]["repeater"], "n_events": len(es)}
        for k in ("fluence", "bc_width_s", "bandwidth_mhz", "dm_excess_ne2001", "dm_excess_ymw16"):
            xs = [e[k] for e in es if e[k] is not None]
            row[k] = st.median(xs) if xs else None
        row["multi_sub_fraction"] = sum(e["n_sub"] > 1 for e in es) / len(es)
        row["has_multi_sub_event"] = 1.0 if any(e["n_sub"] > 1 for e in es) else 0.0
        out.append(row)
    return out


def population_tests(sources: list[dict]) -> list[dict]:
    res = []
    for k, label in (("bc_width_s", "boxcar width (s)"), ("bandwidth_mhz", "bandwidth (MHz)"), ("fluence", "fluence (Jy ms)"),
                     ("dm_excess_ne2001", "DM excess, NE2001 (pc cm^-3)"), ("dm_excess_ymw16", "DM excess, YMW16 (pc cm^-3)"),
                     ("has_multi_sub_event", "source has ≥1 multi-sub-burst event (0/1)")):
        a = [s[k] for s in sources if s["repeater"] and s[k] is not None]
        b = [s[k] for s in sources if not s["repeater"] and s[k] is not None]
        t = mann_whitney(a, b)
        if label.startswith("source has"):
            t.update({"quantity": label, "repeater_median": sum(a) / len(a), "nonrepeater_median": sum(b) / len(b),
                      "repeater_count": int(sum(a)), "nonrepeater_count": int(sum(b)), "statistic": "share of sources"})
        else:
            t.update({"quantity": label, "repeater_median": st.median(a), "nonrepeater_median": st.median(b), "statistic": "median"})
        t.update({
                  "median_ratio_rep_over_nonrep": st.median(a) / st.median(b) if st.median(b) else None})
        res.append(t)
    return res


def puncture_classifier(events: list[dict], sources: list[dict], e_poof: float) -> dict:
    """FSOT orifice classifier: 'puncture energy' E = width_ms × fluence (Jy ms) vs threshold e·Poof; E > threshold → repeater."""
    def cls(width_s, flu):
        return (width_s * 1000.0 * flu) > e_poof
    ev = [e for e in events if e["bc_width_s"] is not None and e["fluence"] is not None]
    tp = sum(1 for e in ev if e["repeater"] and cls(e["bc_width_s"], e["fluence"]))
    fn = sum(1 for e in ev if e["repeater"] and not cls(e["bc_width_s"], e["fluence"]))
    fp = sum(1 for e in ev if not e["repeater"] and cls(e["bc_width_s"], e["fluence"]))
    tn = sum(1 for e in ev if not e["repeater"] and not cls(e["bc_width_s"], e["fluence"]))
    src = [s for s in sources if s["bc_width_s"] is not None and s["fluence"] is not None]
    stp = sum(1 for s in src if s["repeater"] and cls(s["bc_width_s"], s["fluence"]))
    sfn = sum(1 for s in src if s["repeater"] and not cls(s["bc_width_s"], s["fluence"]))
    sfp = sum(1 for s in src if not s["repeater"] and cls(s["bc_width_s"], s["fluence"]))
    stn = sum(1 for s in src if not s["repeater"] and not cls(s["bc_width_s"], s["fluence"]))

    def bal(tp, fn, fp, tn):
        sens = tp / (tp + fn) if tp + fn else float("nan")
        spec = tn / (tn + fp) if tn + fp else float("nan")
        return {"repeater_recall": sens, "nonrepeater_recall": spec, "balanced_accuracy": 0.5 * (sens + spec),
                "accuracy": (tp + tn) / (tp + fn + fp + tn)}
    base_ev = max(sum(e["repeater"] for e in ev), sum(not e["repeater"] for e in ev)) / len(ev)
    return {
        "threshold_e_poof": e_poof,
        "event_level": {"tp": tp, "fn": fn, "fp": fp, "tn": tn, **bal(tp, fn, fp, tn), "majority_baseline_accuracy": base_ev},
        "source_level": {"tp": stp, "fn": sfn, "fp": sfp, "tn": stn, **bal(stp, sfn, sfp, stn)},
        "caveat": "A source labelled non-repeater in Catalog 2 may be a repeater not yet seen to repeat; repeater labels are "
                  "lower bounds on the repeating population.",
    }


def sequences(events: list[dict]) -> dict:
    by = defaultdict(list)
    for e in events:
        if e["repeater"] and e["mjd"] is not None:
            by[e["source"]].append(e)
    lr, lr_src, waits = [], [], []
    tx1, ty1, tg1 = [], [], []   # consecutive log fluence ratios (triples)
    wx1, wy1, wg1 = [], [], []   # consecutive log waiting times
    iw_x, iw_y, iw_g = [], [], []
    per_source = []
    for s, es in by.items():
        es = sorted(es, key=lambda e: e["mjd"])
        ratios = []
        for i in range(len(es) - 1):
            a, b = es[i], es[i + 1]
            if a["fluence"] and b["fluence"] and a["fluence"] > 0 and b["fluence"] > 0:
                r = math.log(b["fluence"] / a["fluence"])
                lr.append(r); lr_src.append(s); ratios.append(r)
        for i in range(len(es) - 1):
            g = (es[i + 1]["mjd"] - es[i]["mjd"]) * 86400.0
            if g > 0:
                waits.append(g)
        for i in range(len(es) - 2):
            a, b, c = es[i], es[i + 1], es[i + 2]
            if all(x["fluence"] and x["fluence"] > 0 for x in (a, b, c)):
                tx1.append(math.log(b["fluence"] / a["fluence"])); ty1.append(math.log(c["fluence"] / b["fluence"])); tg1.append(s)
            g1 = (b["mjd"] - a["mjd"]) * 86400.0
            g2 = (c["mjd"] - b["mjd"]) * 86400.0
            if g1 > 0 and g2 > 0:
                wx1.append(math.log(g1)); wy1.append(math.log(g2)); wg1.append(s)
                if g1 < 0.5 * SIDEREAL_DAY_S and g2 < 0.5 * SIDEREAL_DAY_S:
                    iw_x.append(math.log(g1)); iw_y.append(math.log(g2)); iw_g.append(s)
        if len(ratios) >= 5:
            dec = sum(r < 0 for r in ratios)
            # runs of consecutive decreases
            longest = cur = 0
            for r in ratios:
                cur = cur + 1 if r < 0 else 0
                longest = max(longest, cur)
            per_source.append({"source": s, "n_events": len(es), "n_ratios": len(ratios), "frac_decreasing": dec / len(ratios),
                               "sign_test_p": binom_two_sided(dec, len(ratios)), "median_ratio": math.exp(st.median(ratios)),
                               "longest_decreasing_run": longest})
    dec = sum(r < 0 for r in lr)
    # null for corr of consecutive log-ratios: for iid log-fluences, corr = −1/2 exactly (shared middle term with opposite sign)
    out = {
        "n_repeater_sources": len(by),
        "fluence_ratio_consecutive": {"n_pairs": len(lr), "frac_decreasing": dec / len(lr),
                                      "sign_test_p": binom_two_sided(dec, len(lr)),
                                      "median_ratio": math.exp(st.median(lr)), "mean_ln_ratio": st.mean(lr),
                                      "sd_ln_ratio": st.pstdev(lr)},
        "consecutive_ratio_correlation": {
            "n_triples": len(tx1), "corr": corr(tx1, ty1), "vs_iid_null": cluster_corr_test(tx1, ty1, tg1, -0.5),
            "iid_null": -0.5,
            "note": "For independent bursts, log(F2/F1) and log(F3/F2) share −log F2, so their correlation is −1/2 for any "
                    "fluence distribution. A damped oscillator with ratio q would instead give positive correlation."},
        "waiting_time_correlation_all": {"n_triples": len(wx1), "corr": corr(wx1, wy1), "perm_p": perm_corr_p(wx1, wy1, wg1)},
        "waiting_time_correlation_intra_session": {"definition": "both gaps < 0.5 sidereal day (same transit)",
                                                   "n_triples": len(iw_x), "corr": corr(iw_x, iw_y) if len(iw_x) > 3 else None,
                                                   "perm_p": perm_corr_p(iw_x, iw_y, iw_g) if len(iw_x) > 10 else None},
        "per_source": sorted(per_source, key=lambda r: -r["n_events"]),
    }
    return out


def cluster_corr_test(x, y, groups, target: float, n_boot: int = 2000, seed: int = 11) -> dict:
    """Cluster bootstrap (resample sources) CI for corr(x, y) and two-sided p against a target value."""
    by = defaultdict(list)
    for i, g in enumerate(groups):
        by[g].append(i)
    keys = list(by)
    rng = random.Random(seed)
    cs = []
    for _ in range(n_boot):
        xs, ys = [], []
        for _ in keys:
            for i in by[rng.choice(keys)]:
                xs.append(x[i]); ys.append(y[i])
        try:
            cs.append(corr(xs, ys))
        except ZeroDivisionError:
            pass
    cs.sort()
    lo, hi = cs[int(0.025 * len(cs))], cs[int(0.975 * len(cs))]
    obs = corr(x, y)
    frac = sum(c <= target for c in cs) / len(cs) if obs >= target else sum(c >= target for c in cs) / len(cs)
    return {"corr": obs, "ci95_cluster_bootstrap": [lo, hi], "target": target, "p_two_sided_vs_target": min(1.0, 2 * frac),
            "n_sources": len(keys)}


def subbursts(events: list[dict]) -> dict:
    out = {}
    for rep in (True, False):
        gaps, down, up, wr = [], 0, 0, []
        n_multi = 0
        for e in events:
            if e["repeater"] != rep or e["n_sub"] < 2:
                continue
            n_multi += 1
            for i in range(e["n_sub"] - 1):
                t1, t2 = e["sub_mjd"][i], e["sub_mjd"][i + 1]
                if t1 is not None and t2 is not None and t2 > t1:
                    gaps.append((t2 - t1) * 86400e3)
                p1, p2 = e["sub_peak_freq"][i], e["sub_peak_freq"][i + 1]
                if p1 is not None and p2 is not None and p1 != p2:
                    if p2 < p1:
                        down += 1
                    else:
                        up += 1
        out["repeater" if rep else "nonrepeater"] = {
            "n_multi_sub_events": n_multi, "median_sub_separation_ms": st.median(gaps) if gaps else None,
            "peak_freq_down_pairs": down, "peak_freq_up_pairs": up,
            "frac_down": down / (down + up) if down + up else None,
            "sign_test_p": binom_two_sided(down, down + up)}
    a = out["repeater"]; b = out["nonrepeater"]
    # 2x2 Fisher exact (two-sided) for down vs up by class
    t = [[a["peak_freq_down_pairs"], a["peak_freq_up_pairs"]], [b["peak_freq_down_pairs"], b["peak_freq_up_pairs"]]]
    out["fisher_two_sided_down_fraction_differs"] = fisher(t)
    return out


def fisher(t) -> float:
    (a, b), (c, d) = t
    r1, r2, c1 = a + b, c + d, a + c
    n = r1 + r2

    def p(x):
        return math.comb(r1, x) * math.comb(r2, c1 - x) / math.comb(n, c1)
    pobs = p(a)
    return min(1.0, sum(p(x) for x in range(max(0, c1 - r2), min(c1, r1) + 1) if p(x) <= pobs * (1 + 1e-9)))
