"""Tests of the flow analogues' FRB predictions on CHIME/FRB Catalog 2 (vendored subset) and the FAST FRB 20201124A table.

Pure Python. p-values are two-sided permutation/bootstrap values unless stated. No multiplicity correction; the number of
tests is reported. Nothing here is fitted to FSOT.
"""
from __future__ import annotations

import math
import random
import statistics as st
from collections import defaultdict

from bh_expansion import frb as FRB
from bh_expansion import ripples as RP
from frb_flow import data as D

SHORT_WAIT_S = 1.0  # FAST waits below this are inside one 'opening' (Zhang+ 2022 short peak 51.22 ms; long peak 10.05 s)


# ------------------------------------------------------------------ helpers
def ranks(x):
    o = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x)
    i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and x[o[j + 1]] == x[o[i]]:
            j += 1
        for k in range(i, j + 1):
            r[o[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    return FRB.corr(ranks(x), ranks(y))


def perm_within_blocks(x, y, blocks, stat, n=2000, seed=3):
    """Two-sided p for stat(x, y) by permuting y within blocks (keeps each block's own distribution)."""
    obs = stat(x, y)
    idx = defaultdict(list)
    for i, b in enumerate(blocks):
        idx[b].append(i)
    rng = random.Random(seed)
    hits = 0
    for _ in range(n):
        yy = list(y)
        for ii in idx.values():
            vals = [y[i] for i in ii]
            rng.shuffle(vals)
            for i, v in zip(ii, vals):
                yy[i] = v
        if abs(stat(x, yy)) >= abs(obs) - 1e-12:
            hits += 1
    return obs, (hits + 1) / (n + 1)


def ols_slope(x, y):
    mx, my = st.mean(x), st.mean(y)
    sxx = sum((a - mx) ** 2 for a in x)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / sxx


def boot_slope(x, y, groups=None, n=1000, seed=4):
    rng = random.Random(seed)
    if groups is None:
        groups = list(range(len(x)))
    by = defaultdict(list)
    for i, g in enumerate(groups):
        by[g].append(i)
    keys = list(by)
    vals = []
    for _ in range(n):
        ii = [i for _ in keys for i in by[rng.choice(keys)]]
        xs, ys = [x[i] for i in ii], [y[i] for i in ii]
        if len(set(xs)) > 1:
            vals.append(ols_slope(xs, ys))
    vals.sort()
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


# ------------------------------------------------------------------ FAST FRB 20201124A
def fast_sequence():
    b = D.load_fast()
    seq = []
    for a, c in zip(b, b[1:]):
        if int(a["mjd"]) == int(c["mjd"]):
            seq.append((a, c, (c["mjd"] - a["mjd"]) * 86400.0))
    return b, seq


def t_wait_energy(seq):
    """Driven release / relief valve: wait after a burst tracks its energy (time-predictable); stick-slip slip-predictable:
    energy tracks the wait before it. Same-day pairs only; fluence permuted within day."""
    out = {}
    for label, cond in (("long waits (≥ 1 s, between openings)", lambda w: w >= SHORT_WAIT_S),
                        ("short waits (< 1 s, inside an opening)", lambda w: w < SHORT_WAIT_S)):
        pairs = [(a, c, w) for a, c, w in seq if cond(w)]
        lw = [math.log(w) for _, _, w in pairs]
        day = [int(a["mjd"]) for a, _, _ in pairs]
        lf_prev = [math.log(a["fluence"]) for a, _, _ in pairs]
        lf_next = [math.log(c["fluence"]) for _, c, _ in pairs]
        r1, p1 = perm_within_blocks(lf_prev, lw, day, spearman)
        r2, p2 = perm_within_blocks(lw, lf_next, day, spearman)
        out[label] = {"n_pairs": len(pairs),
                      "spearman_energy_before_vs_wait_after (time-predictable)": r1, "p_time_predictable": p1,
                      "spearman_wait_before_vs_energy_after (slip-predictable)": r2, "p_slip_predictable": p2}
    return out


def t_wait_regularity(seq):
    """Driven stable cavitation (SBSL): clock-like flashes. Measure spread of waits."""
    ws = [w for _, _, w in seq]
    short = [w for w in ws if w < SHORT_WAIT_S]
    lng = [w for w in ws if w >= SHORT_WAIT_S]
    def cv(v):
        return st.pstdev(v) / st.mean(v)
    # bimodality: 1 vs 2 Gaussian components in log wait, EM, BIC
    lx = [math.log10(w) for w in ws]
    bic1, bic2, comp = _gmm_bic(lx)
    return {"n_waits": len(ws), "median_short_ms": 1e3 * st.median(short), "cv_short": cv(short),
            "median_long_s": st.median(lng), "cv_long": cv(lng), "frac_short": len(short) / len(ws),
            "log10_wait_bic_1comp": bic1, "log10_wait_bic_2comp": bic2, "two_component_means_s": comp,
            "sbsl_reference_cv": "clock-like: jitter ≪ period (Barber & Putterman 1991: 'precise clock-like emissions')"}


def _gmm_bic(x, iters=300):
    n = len(x)
    m, s = st.mean(x), st.pstdev(x)
    ll1 = sum(-0.5 * ((v - m) / s) ** 2 - math.log(s * math.sqrt(2 * math.pi)) for v in x)
    bic1 = -2 * ll1 + 2 * math.log(n)
    xs = sorted(x)
    mu = [xs[n // 5], xs[4 * n // 5]]
    sd = [s / 2, s / 2]
    w = [0.5, 0.5]
    for _ in range(iters):
        resp = []
        for v in x:
            p = [w[k] * math.exp(-0.5 * ((v - mu[k]) / sd[k]) ** 2) / sd[k] for k in range(2)]
            t = sum(p) or 1e-300
            resp.append([q / t for q in p])
        for k in range(2):
            nk = sum(r[k] for r in resp)
            w[k] = nk / n
            mu[k] = sum(r[k] * v for r, v in zip(resp, x)) / nk
            sd[k] = max(1e-3, math.sqrt(sum(r[k] * (v - mu[k]) ** 2 for r, v in zip(resp, x)) / nk))
    ll2 = sum(math.log(sum(w[k] * math.exp(-0.5 * ((v - mu[k]) / sd[k]) ** 2) / (sd[k] * math.sqrt(2 * math.pi))
                           for k in range(2)) or 1e-300) for v in x)
    bic2 = -2 * ll2 + 5 * math.log(n)
    return bic1, bic2, sorted(10 ** u for u in mu)


def fast_chains(seq):
    """Openings = runs of bursts separated by < 1 s on the same day."""
    chains, cur = [], []
    for a, c, w in seq:
        if w < SHORT_WAIT_S:
            if not cur:
                cur = [a]
            cur.append(c)
        else:
            if len(cur) >= 2:
                chains.append(cur)
            cur = []
    if len(cur) >= 2:
        chains.append(cur)
    return chains


def t_chain_trends(chains):
    """Choked flow: constant rate and energy inside an opening, abrupt end. Tank blowdown: waits grow and energies fall.
    Critical damping/ringing: amplitudes fall. Measured on chains of ≥ 3 bursts (≥ 2 waits)."""
    wr, fr, groups_w, groups_f, last_vs_rest = [], [], [], [], []
    for k, ch in enumerate(chains):
        waits = [(b["mjd"] - a["mjd"]) * 86400 for a, b in zip(ch, ch[1:])]
        for i in range(len(waits) - 1):
            if waits[i] > 0 and waits[i + 1] > 0:
                wr.append(math.log(waits[i + 1] / waits[i]))
                groups_w.append(k)
        for a, b in zip(ch, ch[1:]):
            fr.append(math.log(b["fluence"] / a["fluence"]))
            groups_f.append(k)
        if len(ch) >= 3:
            last_vs_rest.append(math.log(ch[-1]["fluence"] / st.median(x["fluence"] for x in ch[:-1])))
    def summ(v, g):
        by = defaultdict(list)
        for x, gg in zip(v, g):
            by[gg].append(x)
        lo, hi = RP._cluster_ci_median(list(by.values()))
        dec = sum(1 for x in v if x < 0)
        inc = sum(1 for x in v if x > 0)
        return {"n": len(v), "n_chains": len(by), "median_ratio": math.exp(st.median(v)),
                "ci95_chain_bootstrap": [math.exp(lo), math.exp(hi)], "frac_decreasing": dec / (dec + inc),
                "sign_p": FRB.binom_two_sided(dec, dec + inc)}
    dec = sum(1 for x in last_vs_rest if x < 0)
    return {"n_chains": len(chains), "n_chains_ge3": sum(1 for c in chains if len(c) >= 3),
            "max_chain_len": max(len(c) for c in chains),
            "wait_ratio_next_over_previous": summ(wr, groups_w),
            "fluence_ratio_next_over_previous": summ(fr, groups_f),
            "last_burst_fluence_over_median_of_earlier": {"n": len(last_vs_rest), "median_ratio": math.exp(st.median(last_vs_rest)),
                                                           "frac_last_weaker": dec / len(last_vs_rest),
                                                           "sign_p": FRB.binom_two_sided(dec, len(last_vs_rest))}}


def t_width_energy_fast(bursts):
    """Rayleigh collapse at fixed driving pressure: width ∝ R0 ∝ E^(1/3). One source, so fluence ∝ energy."""
    x = [math.log(b["fluence"]) for b in bursts if b["fluence"] and b["width_ms"]]
    y = [math.log(b["width_ms"]) for b in bursts if b["fluence"] and b["width_ms"]]
    s = ols_slope(x, y)
    lo, hi = boot_slope(x, y)
    # peak flux route avoids the fluence = peak × width identity that biases the slope toward +1 for noise in width
    xp = [math.log(b["peak_jy"]) for b in bursts if b["peak_jy"] and b["width_ms"] and b["peak_jy"] > 0]
    yp = [math.log(b["width_ms"]) for b in bursts if b["peak_jy"] and b["width_ms"] and b["peak_jy"] > 0]
    sp = ols_slope(xp, yp)
    lop, hip = boot_slope(xp, yp)
    return {"n": len(x), "slope_logwidth_vs_logfluence": s, "ci95": [lo, hi],
            "slope_logwidth_vs_logpeakflux": sp, "ci95_peak": [lop, hip],
            "rayleigh_prediction_vs_energy": 1 / 3,
            "note": "fluence = peak × width, so the fluence slope is biased toward +1 by width scatter; the peak-flux slope "
                    "is biased the other way. The Rayleigh 1/3 must lie between them to survive."}


def t_energy_shape(bursts, completeness=0.053):
    """Relief valve with fixed hysteresis: a characteristic energy (peaked distribution above completeness). Stick-slip /
    self-organised criticality: a power law down to the completeness limit."""
    f = sorted(b["fluence"] for b in bursts)
    lf = [math.log10(x) for x in f]
    # histogram mode in 0.1 dex bins
    bins = defaultdict(int)
    for v in lf:
        bins[math.floor(v * 10)] += 1
    mode_bin = max(bins, key=bins.get)
    mode = 10 ** ((mode_bin + 0.5) / 10)
    above = [x for x in f if x >= completeness]
    return {"n": len(f), "completeness_95pct_Jyms": completeness, "mode_fluence_Jyms": mode,
            "mode_over_completeness": mode / completeness, "median_fluence_Jyms": st.median(f),
            "frac_below_completeness": 1 - len(above) / len(f),
            "reading": "a mode well above the completeness limit means the distribution turns over on its own: a "
                       "characteristic energy, not a pure power law"}


# ------------------------------------------------------------------ CHIME Catalog 2
def chime():
    events = FRB.load_events()
    return events


def drift_steps(events):
    rows = []
    for e in events:
        if e["n_sub"] < 2:
            continue
        lr = RP._logratios(e["sub_peak_freq"])
        # drop pairs touching the 400/800 MHz band edges (peak pinned at the edge)
        pf = e["sub_peak_freq"]
        lr = [math.log(b / a) for a, b in zip(pf, pf[1:]) if a and b and 410 < a < 790 and 410 < b < 790]
        if lr:
            rows.append({"source": e["source"], "repeater": e["repeater"], "step": math.exp(st.mean(lr)),
                         "dm": e["dm_excess_ne2001"], "width": e["bc_width_s"], "bw": e["bandwidth_mhz"], "n": e["n_sub"]})
    return rows


def t_drift_environment(rows):
    """Vortex / stratified medium: the drift step is set by the surroundings, so it should vary with excess DM, width, band.
    A universal FSOT constant would not vary between sources."""
    out = {}
    for cls in (True, False):
        r = [x for x in rows if x["repeater"] is cls and x["dm"] and x["dm"] > 0]
        y = [math.log(x["step"]) for x in r]
        g = [x["source"] for x in r]
        res = {"n_events": len(r), "n_sources": len(set(g)), "median_step": math.exp(st.median(y))}
        for name, key in (("excess DM", "dm"), ("boxcar width", "width"), ("bandwidth", "bw")):
            xs = [math.log(x[key]) for x in r if x[key] and x[key] > 0]
            ys = [math.log(x["step"]) for x in r if x[key] and x[key] > 0]
            gs = [x["source"] for x in r if x[key] and x[key] > 0]
            rho, p = perm_within_blocks(xs, ys, ["all"] * len(xs), spearman) if not cls else _cluster_perm(xs, ys, gs)
            res[f"spearman_step_vs_{name}"] = rho
            res[f"p_{name}"] = p
        if cls:
            res["between_source_heterogeneity"] = _heterogeneity(y, g)
        out["repeater" if cls else "nonrepeater"] = res
    return out


def _cluster_perm(x, y, g, n=2000, seed=6):
    """Source-level test: correlate per-source mean x with per-source mean y, permuting source labels."""
    bx, by = defaultdict(list), defaultdict(list)
    for a, b, s in zip(x, y, g):
        bx[s].append(a)
        by[s].append(b)
    xs = [st.mean(bx[s]) for s in bx]
    ys = [st.mean(by[s]) for s in bx]
    return perm_within_blocks(xs, ys, ["all"] * len(xs), spearman, n=n, seed=seed)


def _heterogeneity(y, g, n=2000, seed=8):
    """Between-source variance of per-event log steps (sources with ≥ 3 events) vs label permutation."""
    by = defaultdict(list)
    for v, s in zip(y, g):
        by[s].append(v)
    keep = {s: v for s, v in by.items() if len(v) >= 3}
    vals = [v for vs in keep.values() for v in vs]
    labs = [s for s, vs in keep.items() for _ in vs]

    def stat(lab):
        d = defaultdict(list)
        for v, s in zip(vals, lab):
            d[s].append(v)
        gm = st.mean(vals)
        return sum(len(v) * (st.mean(v) - gm) ** 2 for v in d.values())
    obs = stat(labs)
    rng = random.Random(seed)
    hits = 0
    for _ in range(n):
        lab = list(labs)
        rng.shuffle(lab)
        if stat(lab) >= obs:
            hits += 1
    meds = {s: math.exp(st.median(v)) for s, v in keep.items()}
    return {"n_sources_ge3_events": len(keep), "n_events": len(vals), "p_one_sided_steps_differ_between_sources": (hits + 1) / (n + 1),
            "per_source_median_step_range": [min(meds.values()), max(meds.values())]}


def t_episode_end_chime(events):
    """How does a multi-component event end? Ringing/blowdown: last component narrower; choked/relief: no change."""
    out = {}
    for cls in (True, False):
        last, rest = [], []
        for e in events:
            if e["repeater"] is not cls or e["n_sub"] < 3:
                continue
            lr = RP._logratios(e["sub_width_s"])
            if len(lr) >= 2:
                last.append(lr[-1])
                rest.extend(lr[:-1])
        if len(last) < 5:
            out["repeater" if cls else "nonrepeater"] = {"n_events": len(last)}
            continue
        mw = FRB.mann_whitney(last, rest)
        out["repeater" if cls else "nonrepeater"] = {
            "n_events": len(last), "median_last_width_ratio": math.exp(st.median(last)),
            "median_earlier_width_ratio": math.exp(st.median(rest)), "mann_whitney_p": mw["p_two_sided"]}
    return out


def t_wait_energy_chime(events):
    """CHIME repeaters, same test as FAST but across transits (exposure-dominated; reported for completeness)."""
    by = defaultdict(list)
    for e in events:
        if e["repeater"] and e["mjd"] and e["fluence"]:
            by[e["source"]].append(e)
    x, y, x2, y2, g, g2 = [], [], [], [], [], []
    for s, v in by.items():
        v.sort(key=lambda e: e["mjd"])
        for a, b in zip(v, v[1:]):
            w = (b["mjd"] - a["mjd"]) * 86400
            if w <= 0:
                continue
            x.append(math.log(a["fluence"])); y.append(math.log(w)); g.append(s)
            x2.append(math.log(w)); y2.append(math.log(b["fluence"])); g2.append(s)
    r1, p1 = perm_within_blocks(x, y, g, spearman)
    r2, p2 = perm_within_blocks(x2, y2, g2, spearman)
    return {"n_pairs": len(x), "n_sources": len(set(g)), "spearman_time_predictable": r1, "p_time_predictable": p1,
            "spearman_slip_predictable": r2, "p_slip_predictable": p2,
            "caveat": "CHIME sees each source for minutes per sidereal day, so waits are mostly multiples of a day"}


def t_width_energy_chime(events):
    """Rayleigh collapse, population version: width vs isotropic radio energy (DM distance, ripples assumptions)."""
    out = {}
    for cls in (True, False):
        xs, ys, gs = [], [], []
        for e in events:
            if e["repeater"] is not cls or not (e["fluence"] and e["bandwidth_mhz"] and e["bc_width_s"]):
                continue
            z = RP.z_from_dm_excess(e["dm_excess_ne2001"])
            if z is None:
                continue
            xs.append(math.log(RP.radio_energy_erg(e["fluence"], e["bandwidth_mhz"], z)))
            ys.append(math.log(e["bc_width_s"]))
            gs.append(e["source"])
        s = ols_slope(xs, ys)
        lo, hi = boot_slope(xs, ys, gs, n=500)
        out["repeater" if cls else "nonrepeater"] = {"n": len(xs), "slope_logwidth_vs_logE": s, "ci95_source_bootstrap": [lo, hi]}
    return out
