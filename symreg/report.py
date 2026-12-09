"""Turns symreg/results/<config>.json into reports/symreg_pilot.{md,json}. Pure Python: CI regenerates and compares."""
from __future__ import annotations

import json
import math
from pathlib import Path

from symreg import config as C
from symreg import design as DS
from symreg import expr as E
from symreg import stats as S

ROOT = Path(__file__).resolve().parent.parent
CONFIGS = ROOT / "symreg" / "configs"
RESULTS = ROOT / "symreg" / "results"
OUT_MD = ROOT / "reports" / "symreg_pilot.md"
OUT_JSON = ROOT / "reports" / "symreg_pilot.json"
PILOT = "pilot_fast_v1"

PLAIN = {"F_prev": "fluence of the burst before the wait", "F_next": "fluence of the burst after the wait",
         "W_prev": "width of the burst before", "W_next": "width of the burst after",
         "E_open": "total fluence of the opening that just ended", "N_open": "number of bursts in that opening",
         "F": "burst fluence"}


def _fin(v):
    return v is not None and isinstance(v, (int, float)) and math.isfinite(v)


def _r(v, n=4):
    return round(v, n) if _fin(v) else None


def median(v):
    v = sorted(v)
    m = len(v) // 2
    return v[m] if len(v) % 2 else 0.5 * (v[m - 1] + v[m])


def elasticities(eq: str, names: list[str], rows: list[dict]) -> dict:
    """d ln y / d ln x for each input the formula uses, at the median of the training inputs (how strongly, and in which
    direction, the formula's output follows each input)."""
    node = E.parse(eq)
    used = E.variables(node)
    env = {n: median([r["X"][n] for r in rows]) for n in names}
    out = {}
    y0 = E.evaluate(node, env)
    for n in sorted(used):
        h = 1e-4
        up, dn = dict(env), dict(env)
        up[n] *= math.exp(h)
        dn[n] *= math.exp(-h)
        try:
            out[n] = (math.log(E.evaluate(node, up)) - math.log(E.evaluate(node, dn))) / (2 * h) if y0 > 0 else None
        except (ValueError, ZeroDivisionError):
            out[n] = None
    return out


def shape_peak(eq: str, cfg: dict):
    """Where the fluence-shape formula peaks (in Jy ms) on the locked range, and whether that is inside the range."""
    node = E.parse(eq)
    lo, hi = cfg["data"]["fluence_lo_Jyms"], DS.hist_edges(cfg["data"])[-1]
    best, arg = -math.inf, None
    k = 2000
    for i in range(k + 1):
        f = lo * (hi / lo) ** (i / k)
        try:
            v = E.evaluate(node, {"F": f})
        except (ValueError, ZeroDivisionError, OverflowError):
            continue
        if _fin(v) and v > best:
            best, arg = v, f
    interior = arg is not None and lo * 10 ** 0.15 < arg < hi / 10 ** 0.15
    return arg, interior


def shape_half(eq: str, cfg: dict):
    """Smallest fluence (Jy ms) at which the formula's count per bin has fallen to half its value at the completeness
    limit: the size scale where bursts start to run out."""
    node = E.parse(eq)
    lo, hi = cfg["data"]["fluence_lo_Jyms"], DS.hist_edges(cfg["data"])[-1]
    y0 = E.evaluate(node, {"F": lo})
    k = 4000
    for i in range(1, k + 1):
        f = lo * (hi / lo) ** (i / k)
        try:
            if E.evaluate(node, {"F": f}) <= 0.5 * y0:
                return f
        except (ValueError, ZeroDivisionError, OverflowError):
            return None
    return None


def analyse(cfg: dict, res: dict) -> dict:
    runs = res["runs"]
    out = {"config": res["config"], "config_sha256": res["config_sha256"], "design_sha256": res.get("design_sha256"),
           "software": res.get("software"), "targets": {}}
    tables = DS.wait_tables(cfg["data"])
    raw_p = {}
    for t, T in cfg["targets"].items():
        real = next((r for r in runs if r["target"] == t and r["kind"] == "real"), None)
        nulls = [r for r in runs if r["target"] == t and r["kind"] in ("perm", "synth")]
        inj = sorted([r for r in runs if r["target"] == t and r["kind"] == "inj"], key=lambda r: r["idx"])
        if real is None:
            continue
        sk = real["test_skill"]
        sk = sk if _fin(sk) else -math.inf
        null_sk = [r["test_skill"] for r in nulls]
        by_kind = {k: [r["test_skill"] for r in nulls if r["kind"] == k] for k in ("perm", "synth")}
        p = S.null_p(sk, null_sk) if null_sk else None
        raw_p[t] = p
        sel = real.get("selected") or {}
        fin_null = sorted(v for v in null_sk if _fin(v))
        d = {"question": T["question"], "n_train": real["n_train"], "n_test": real.get("n_test"),
             "selected": sel.get("equation"), "selected_complexity": sel.get("complexity"),
             "selected_variables": sel.get("variables", []), "units_ok": sel.get("units_ok"),
             "held_out_skill": _r(sk, 5), "cv_by_day": [_r(v, 5) for v in real.get("cv_by_day", [])],
             "cv_mean": _r(S.mean(real["cv_by_day"]), 5) if real.get("cv_by_day") and all(_fin(v) for v in real["cv_by_day"]) else None,
             "n_null": len(null_sk), "n_null_by_kind": {k: len(v) for k, v in by_kind.items() if v},
             "null_p": _r(p, 5),
             "null_p_by_kind": {k: _r(S.null_p(sk, v), 5) for k, v in by_kind.items() if v},
             "null_skill_median": _r(median(fin_null), 5) if fin_null else None,
             "null_skill_95pct": _r(fin_null[int(0.95 * len(fin_null)) - 1], 5) if fin_null else None,
             "null_selected_constant_frac": _r(sum(1 for r in nulls if r.get("selected") and not r["selected"].get("variables")) / len(nulls), 3) if nulls else None,
             "front": [{"complexity": e["complexity"], "equation": e["equation"], "units_ok": e["units_ok"],
                        "mdl_bic": _r(e.get("score"), 2), "held_out_skill": _r(e.get("test_skill"), 5)}
                       for e in real.get("front", [])],
             "injection": [{"planted": f"wait = c * {cfg['injection'][t]['var']} * scatter",
                            "share": cfg["injection"][t]["shares"][r["idx"]], "found": (r.get("selected") or {}).get("equation"),
                            "found_variables": (r.get("selected") or {}).get("variables"),
                            "held_out_skill": _r(r["test_skill"], 5),
                            "beats_real_nulls_p": _r(S.null_p(r["test_skill"] if _fin(r["test_skill"]) else -math.inf, null_sk), 5)}
                           for r in inj]}
        if T["kind"] == "regression" and sel.get("variables"):
            train_days, _ = DS.time_split([r["day"] for r in tables[t]], cfg["split"]["train_frac_days"])
            d["elasticity_at_median"] = {k: _r(v, 3) for k, v in
                                        elasticities(sel["equation"], list(T["inputs"]), [r for r in tables[t] if r["day"] in train_days]).items()}
        if T["kind"] == "shape" and sel.get("equation"):
            pk, interior = shape_peak(sel["equation"], cfg)
            d["peak_Jyms"], d["peak_inside_range"] = _r(pk, 4), interior
            d["peak_over_completeness"] = _r(pk / cfg["data"]["fluence_lo_Jyms"], 2) if pk else None
            d["half_count_fluence_Jyms"] = _r(shape_half(sel["equation"], cfg), 3)
            d["powerlaw_index_train"] = _r(real.get("powerlaw_index_train"), 3)
        out["targets"][t] = d
    adj = S.holm({k: v for k, v in raw_p.items() if v is not None})
    for t, d in out["targets"].items():
        d["null_p_holm"] = _r(adj.get(t), 5)
        T = cfg["targets"][t]
        has_law = T["kind"] == "shape" or bool(d["selected_variables"])
        d["passes_held_out"] = bool(has_law and _fin(d["held_out_skill"]) and d["held_out_skill"] > 0)
        d["passes_cv"] = bool(has_law and d["cv_mean"] is not None and d["cv_mean"] > 0)
        d["beats_null"] = bool(d["null_p_holm"] is not None and d["null_p_holm"] < cfg["nulls"]["alpha"])
        d["survives"] = d["passes_held_out"] and d["passes_cv"] and d["beats_null"]
        d["analogues"] = analogue_reading(t, d)
    return out


def analogue_reading(t: str, d: dict) -> dict:
    """Which pre-registered analogue signatures (config 'analogue_signatures') the result agrees or disagrees with."""
    agree, disagree = [], []
    if t == "wait_inside":
        el = d.get("elasticity_at_median") or {}
        if not d["survives"]:
            agree.append("choked_flow (no surviving dependence of the wait on burst size)")
            disagree += ["relief_valve (wait ~ F)", "stick_slip_time_predictable", "stick_slip_slip_predictable"]
        else:
            fp, fn = el.get("F_prev") or 0, el.get("F_next") or 0
            (agree if fp > 0 else disagree).append("stick_slip_time_predictable / relief valve paying after (wait grows with F_prev)")
            (agree if fn > 0 else disagree).append("stick_slip_slip_predictable / relief valve paying before (wait grows with F_next)")
            disagree.append("choked_flow (constant wait)")
            disagree.append("stable_cavitation_bubble (clock-like wait)")
    elif t == "wait_between":
        if not d["survives"]:
            agree.append("memoryless_trigger (quiet time does not depend on what came before)")
            disagree.append("relief_valve refilling one reservoir (quiet time would grow with E_open)")
        else:
            disagree.append("memoryless_trigger")
            if (d.get("elasticity_at_median") or {}).get("E_open", 0) > 0:
                agree.append("relief_valve refilling one reservoir (quiet time grows with E_open)")
    elif t == "fluence_shape":
        if d["survives"] and d.get("peak_inside_range"):
            agree.append("relief_valve (characteristic burst size: the distribution peaks inside the range)")
            disagree.append("self_organised_criticality (power law down to the completeness limit)")
        elif d["survives"]:
            agree.append("a size limit: roughly flat per decade of fluence, then a fall-off above a few Jy ms. That rules out a "
                         "pure power law (self_organised_criticality with no size limit) and fits a release with a capped "
                         "capacity (relief valve with a finite reservoir); a finite-size stick-slip system (tapered "
                         "Gutenberg-Richter law) gives the same shape, so the two are not told apart here")
            disagree.append("self_organised_criticality without a size limit (pure power law)")
            disagree.append("relief_valve with a single fixed threshold, as far as it predicts a peak inside the range "
                            "(the selected formula has none)")
        else:
            agree.append("self_organised_criticality cannot be rejected (no shape beat the power-law null)")
    return {"agrees_with": agree, "disagrees_with": disagree}


def load_results(name=PILOT):
    p = RESULTS / f"{name}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
