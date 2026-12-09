"""Builds the pilot's data tables from the vendored FAST FRB 20201124A table (Xu et al. 2022), the time split, the
day-grouped cross-validation folds, and the null / injection data sets. Pure Python and seeded, so CI can rebuild the
exact tables the search saw and check their hash."""
from __future__ import annotations

import hashlib
import json
import math
import random

from frb_flow import data as D

UNIT = {"fluence": {"F": 1}, "time": {"T": 1}, "none": {}}  # abstract base units: F = Jy ms, T = second


# ---------------------------------------------------------------- tables
def _sequence(bursts):
    """Consecutive bursts on the same MJD day, with the wait in seconds (as frb_flow.analysis.fast_sequence)."""
    seq = []
    for i in range(len(bursts) - 1):
        a, c = bursts[i], bursts[i + 1]
        if int(a["mjd"]) == int(c["mjd"]):
            seq.append((i, a, c, (c["mjd"] - a["mjd"]) * 86400.0))
    return seq


def _ok(*v):
    return all(x is not None and x > 0 and math.isfinite(x) for x in v)


def wait_tables(cfg: dict, bursts=None) -> dict:
    """Rows for the two wait targets. Each row: day, X (dict of named inputs), y (wait in s)."""
    bursts = bursts if bursts is not None else D.load_fast()
    cut = cfg["opening_cut_s"]
    seq = _sequence(bursts)
    # opening membership: index of first burst of the opening each burst belongs to
    start = list(range(len(bursts)))
    for i, a, c, w in seq:
        if w < cut:
            start[i + 1] = start[i]
    inside, between = [], []
    for i, a, c, w in seq:
        if not _ok(w, a["fluence"], c["fluence"], a["width_ms"], c["width_ms"]):
            continue
        X = {"F_prev": a["fluence"], "F_next": c["fluence"], "W_prev": a["width_ms"] / 1e3, "W_next": c["width_ms"] / 1e3}
        if w < cut:
            inside.append({"day": int(a["mjd"]), "X": X, "y": w})
        else:
            members = [b for b in bursts[start[i]: i + 1]]
            X = dict(X, E_open=sum(b["fluence"] for b in members if b["fluence"]), N_open=float(len(members)))
            between.append({"day": int(a["mjd"]), "X": X, "y": w})
    return {"wait_inside": inside, "wait_between": between}


def fluence_sample(cfg: dict, bursts=None) -> list[dict]:
    bursts = bursts if bursts is not None else D.load_fast()
    lo, hi = cfg["fluence_lo_Jyms"], hist_edges(cfg)[-1]
    return [{"day": int(b["mjd"]), "F": b["fluence"]} for b in bursts if b["fluence"] and lo <= b["fluence"] < hi]


def hist_edges(cfg: dict) -> list[float]:
    lo, w, n = cfg["fluence_lo_Jyms"], cfg["bin_width_dex"], cfg["n_bins"]
    return [lo * 10 ** (w * k) for k in range(n + 1)]


def histogram(cfg: dict, fluences) -> tuple[list[float], list[int]]:
    """Counts per log bin; returns (geometric bin centres, counts)."""
    edges = hist_edges(cfg)
    lo, w = cfg["fluence_lo_Jyms"], cfg["bin_width_dex"]
    counts = [0] * cfg["n_bins"]
    for f in fluences:
        k = int(math.floor(math.log10(f / lo) / w + 1e-12))
        if 0 <= k < len(counts):
            counts[k] += 1
    centres = [math.sqrt(a * b) for a, b in zip(edges, edges[1:])]
    return centres, counts


# ---------------------------------------------------------------- splits
def time_split(days, train_frac: float) -> tuple[set, set]:
    """First `train_frac` of the observing days (by date) train; the rest are held out."""
    u = sorted(set(days))
    k = int(round(train_frac * len(u)))
    return set(u[:k]), set(u[k:])


def day_folds(days, k: int) -> list[set]:
    """k contiguous blocks of observing days, in time order."""
    u = sorted(set(days))
    return [set(u[i * len(u) // k:(i + 1) * len(u) // k]) for i in range(k)]


# ---------------------------------------------------------------- nulls and injections
def permute_within_day(rows, seed: int) -> list[dict]:
    """Shuffle y among rows of the same day (breaks any X -> y link, keeps each day's wait mix)."""
    rng = random.Random(seed)
    by = {}
    for i, r in enumerate(rows):
        by.setdefault(r["day"], []).append(i)
    ys = [r["y"] for r in rows]
    out = [dict(r) for r in rows]
    for d in sorted(by):
        idx = by[d]
        perm = [ys[i] for i in idx]
        rng.shuffle(perm)
        for i, v in zip(idx, perm):
            out[i]["y"] = v
    return out


def lognormal_null(rows, train_days, seed: int) -> list[dict]:
    """y replaced by independent log-normal draws with the training set's mean and spread of ln y."""
    rng = random.Random(seed)
    ly = [math.log(r["y"]) for r in rows if r["day"] in train_days]
    mu = sum(ly) / len(ly)
    sd = math.sqrt(sum((v - mu) ** 2 for v in ly) / (len(ly) - 1))
    return [dict(r, y=math.exp(rng.gauss(mu, sd))) for r in rows]


def inject(rows, train_days, var: str, share: float, seed: int) -> list[dict]:
    """Planted law y = c * var * exp(s * eps): the law carries `share` of the ln-variance of y."""
    rng = random.Random(seed)
    lx = [math.log(r["X"][var]) for r in rows if r["day"] in train_days]
    ly = [math.log(r["y"]) for r in rows if r["day"] in train_days]
    mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
    vx = sum((v - mx) ** 2 for v in lx) / (len(lx) - 1)
    s = math.sqrt(vx * (1 - share) / share)
    c = math.exp(my - mx)
    return [dict(r, y=c * r["X"][var] * math.exp(s * rng.gauss(0, 1))) for r in rows]


# ---------------------------------------------------------------- truncated power law (the scale-free null for the fluence shape)
def _pl_norm(a: float, lo: float, hi: float) -> float:
    if abs(a - 1) < 1e-9:
        return math.log(hi / lo)
    return (hi ** (1 - a) - lo ** (1 - a)) / (1 - a)


def powerlaw_loglik(a: float, fl, lo: float, hi: float) -> float:
    """Sum ln p(F) for dN/dF ∝ F^-a on [lo, hi)."""
    z = _pl_norm(a, lo, hi)
    return sum(-a * math.log(f) - math.log(z) for f in fl)


def powerlaw_fit(fl, lo: float, hi: float) -> float:
    """MLE index a by golden-section search on [-3, 6]."""
    g = (math.sqrt(5) - 1) / 2
    x0, x1 = -3.0, 6.0
    c, d = x1 - g * (x1 - x0), x0 + g * (x1 - x0)
    for _ in range(200):
        if powerlaw_loglik(c, fl, lo, hi) > powerlaw_loglik(d, fl, lo, hi):
            x1 = d
        else:
            x0 = c
        c, d = x1 - g * (x1 - x0), x0 + g * (x1 - x0)
    return (x0 + x1) / 2


def powerlaw_sample(a: float, lo: float, hi: float, n: int, rng: random.Random) -> list[float]:
    out = []
    for _ in range(n):
        u = rng.random()
        if abs(a - 1) < 1e-9:
            out.append(lo * (hi / lo) ** u)
        else:
            out.append((lo ** (1 - a) + u * (hi ** (1 - a) - lo ** (1 - a))) ** (1 / (1 - a)))
    return out


def powerlaw_logdens_u(a: float, f: float, lo: float, hi: float) -> float:
    """ln density in u = log10 F (so it can be compared with the formula density in the same variable)."""
    return -a * math.log(f) - math.log(_pl_norm(a, lo, hi)) + math.log(f * math.log(10))


# ---------------------------------------------------------------- hash
def table_hash(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=repr).encode()).hexdigest()
