"""Pure-Python scoring for the pipeline: the selection criterion (safeguard 2), held-out skill (safeguard 3) and the
null p-value with a Holm correction (safeguard 4). Works on plain lists so CI can test it without numpy."""
from __future__ import annotations

import math


def neg2loglik(kind: str, y, yhat) -> float:
    """-2 ln L up to a model-independent constant.
    chi2      : z already divided by each row's own sigma -> sum (z - f)^2
    log_gauss : Gaussian scatter in ln(y)   -> n ln(SSE/n), SSE = sum (ln yhat - ln y)^2
    poisson   : Poisson counts              -> 2 sum (yhat - y ln yhat + ln y!)"""
    n = len(y)
    if kind == "log_gauss":
        sse = 0.0
        for a, b in zip(y, yhat):
            if not (b > 0 and math.isfinite(b)):
                return math.inf
            sse += (math.log(b) - math.log(a)) ** 2
        return n * math.log(max(sse, 1e-300) / n)
    if kind == "chi2":
        # residuals already in units of each row's own source uncertainty: chi^2 = sum (z - f)^2
        s = 0.0
        for a, b in zip(y, yhat):
            if not math.isfinite(b):
                return math.inf
            s += (a - b) ** 2
        return s
    if kind == "poisson":
        s = 0.0
        for a, b in zip(y, yhat):
            if not (b > 0 and math.isfinite(b)):
                return math.inf
            s += b - a * math.log(b) + math.lgamma(a + 1)
        return 2 * s
    raise ValueError(kind)


def mdl_bic(n2ll: float, n: int, n_const: int, complexity: int, alphabet: int) -> float:
    """Two-part description length on the -2 ln L scale: data misfit + k ln n for the fitted constants (BIC) +
    2 * complexity * ln(alphabet) for writing the formula's structure down (each node is one symbol out of `alphabet`).
    Lower is better; a more complex formula must buy its extra symbols with a better fit."""
    return n2ll + n_const * math.log(n) + 2.0 * complexity * math.log(alphabet)


def select(front: list[dict]) -> dict | None:
    """Pick the Pareto-front entry with the lowest 'score'; ties go to the simpler formula."""
    ok = [e for e in front if e.get("score") is not None and math.isfinite(e["score"])]
    return min(ok, key=lambda e: (e["score"], e["complexity"])) if ok else None


def skill_log(y, yhat, ybase) -> float:
    """1 - SSE_model / SSE_baseline in ln(y). >0 means the formula predicts better than the baseline constant."""
    sm = sb = 0.0
    for a, b, c in zip(y, yhat, ybase):
        if not (b > 0 and math.isfinite(b)):
            return -math.inf
        sm += (math.log(b) - math.log(a)) ** 2
        sb += (math.log(c) - math.log(a)) ** 2
    return 1.0 - sm / sb if sb > 0 else -math.inf


def null_p(real: float, nulls: list[float]) -> float:
    """Fraction of null runs that did at least as well as the real data, with the +1 that keeps p > 0
    (Phipson & Smyth 2010)."""
    nulls = [(-math.inf if (v is None or not math.isfinite(v)) else v) for v in nulls]
    return (1 + sum(1 for v in nulls if v >= real)) / (1 + len(nulls))


def holm(pvals: dict) -> dict:
    """Holm step-down adjusted p-values over the pilot's targets."""
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m, out, run = len(items), {}, 0.0
    for i, (k, p) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p))
        out[k] = run
    return out


def mean(v):
    v = list(v)
    return sum(v) / len(v)


def stdev(v):
    v = list(v)
    m = mean(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1)) if len(v) > 1 else 0.0
