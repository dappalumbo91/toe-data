"""Runs the locked pilot search with PySR (free, Apache-2.0; needs Julia). Not imported by the tests.

    source <venv with pysr>; python -m symreg.run_pysr --config symreg/configs/pilot_fast_v1.json --work <scratch dir> --workers 4

Every run (the real data, every null, every injection) goes through exactly the same function with the same locked
settings; only the data differ. Per-run results are cached in --work so an interrupted run resumes. The merged results
go to symreg/results/<config name>.json, from which `python -m symreg` writes the report."""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import multiprocessing as mp
from pathlib import Path

from symreg import config as C
from symreg import design as DS
from symreg import expr as E
from symreg import stats as S

ROOT = Path(__file__).resolve().parent.parent

LOSS_JL = {
    "log_gauss": "symreg_loss(p, t) = p > 0 ? (log(p) - log(t))^2 : typeof(p)(1e6)",
    "poisson": "symreg_loss(p, t) = p > 0 ? p - t * log(p) : typeof(p)(1e6)",
}


# ---------------------------------------------------------------- data for one run
def build_run_data(cfg, target, kind, idx):
    """Returns dict with names, units, train/test rows (regression) or fluence lists (shape)."""
    T = cfg["targets"][target]
    sp = cfg["split"]
    seed = cfg["nulls"]["seed_base"] + 1000 * list(cfg["targets"]).index(target) + idx
    if T["kind"] == "regression":
        rows = DS.wait_tables(cfg["data"])[target]
        train_days, test_days = DS.time_split([r["day"] for r in rows], sp["train_frac_days"])
        if kind == "perm":
            rows = DS.permute_within_day(rows, seed)
        elif kind == "synth":
            rows = DS.lognormal_null(rows, train_days, seed + 500000)
        elif kind == "inj":
            inj = cfg["injection"][target]
            rows = DS.inject(rows, train_days, inj["var"], inj["shares"][idx], cfg["injection"]["seed"] + idx)
        return {"rows": rows, "train_days": train_days, "test_days": test_days}
    sample = DS.fluence_sample(cfg["data"])
    train_days, test_days = DS.time_split([r["day"] for r in sample], sp["train_frac_days"])
    if kind == "synth":
        lo, hi = cfg["data"]["fluence_lo_Jyms"], DS.hist_edges(cfg["data"])[-1]
        a = DS.powerlaw_fit([r["F"] for r in sample if r["day"] in train_days], lo, hi)
        rng = random.Random(seed + 700000)
        draws = DS.powerlaw_sample(a, lo, hi, len(sample), rng)
        sample = [dict(r, F=f) for r, f in zip(sample, draws)]
    return {"sample": sample, "train_days": train_days, "test_days": test_days}


# ---------------------------------------------------------------- PySR
_MODEL = None


def _pysr_model(cfg, target, seed):
    from pysr import PySRRegressor
    s = cfg["search"]
    return PySRRegressor(
        binary_operators=s["binary_operators"], unary_operators=s["unary_operators"], maxsize=s["maxsize"],
        maxdepth=s["maxdepth"], niterations=s["niterations"], populations=s["populations"],
        population_size=s["population_size"], parsimony=s["parsimony"],
        nested_constraints=s["nested_constraints"], elementwise_loss=LOSS_JL[cfg["targets"][target]["loss"]],
        dimensional_constraint_penalty=s["dimensional_constraint_penalty"],
        dimensionless_constants_only=s["dimensionless_constants_only"], precision=s["precision"],
        deterministic=True, parallelism="serial", random_state=seed, progress=False, verbosity=0,
        temp_equation_file=True, batching=False)


def _np():
    import numpy as np
    return np


def predict(node, names, Xcols, params=None):
    np = _np()
    env = {n: Xcols[n] for n in names}
    with np.errstate(all="ignore"):
        v = E.evaluate(node, env, params, lib=np)
    return np.broadcast_to(np.asarray(v, dtype=float), Xcols[names[0]].shape).copy()


def _density_logl(node, params, cfg, f_eval, f_fit=None):
    """Mean ln density in u = log10 F of the formula read as dN/dlog10F, normalised on the locked range."""
    np = _np()
    lo, hi = cfg["data"]["fluence_lo_Jyms"], DS.hist_edges(cfg["data"])[-1]
    u = np.linspace(math.log10(lo), math.log10(hi), cfg["targets"]["fluence_shape"]["norm_grid"])
    g = predict(node, ["F"], {"F": 10 ** u}, params)
    if not np.all(np.isfinite(g)) or np.any(g <= 0):
        return -math.inf
    z = np.trapezoid(g, u)
    v = predict(node, ["F"], {"F": np.asarray(f_eval, float)}, params)
    if not np.all(np.isfinite(v)) or np.any(v <= 0) or not z > 0:
        return -math.inf
    return float(np.mean(np.log(v / z)))


def refit(node, kind, names, Xcols, y):
    """Refit the formula's constants on new rows (used by the day cross-validation)."""
    np = _np()
    from scipy.optimize import least_squares, minimize
    p0 = np.array(E.constants(node), float)
    if len(p0) == 0:
        return p0
    y = np.asarray(y, float)
    if kind == "log_gauss":
        def res(p):
            v = predict(node, names, Xcols, p)
            out = np.where((v > 0) & np.isfinite(v), np.log(np.where(v > 0, v, 1)) - np.log(y), 1e3)
            return out
        try:
            return least_squares(res, p0, method="trf", max_nfev=2000).x
        except Exception:
            return p0
    def dev(p):
        v = predict(node, names, Xcols, p)
        if not np.all((v > 0) & np.isfinite(v)):
            return 1e30
        return float(np.sum(v - y * np.log(v)))
    try:
        return minimize(dev, p0, method="Nelder-Mead", options={"maxiter": 4000, "xatol": 1e-8, "fatol": 1e-8}).x
    except Exception:
        return p0


def score_front(eqs, cfg, target, names, Xtr, ytr):
    T = cfg["targets"][target]
    s = cfg["search"]
    alphabet = len(s["binary_operators"]) + len(s["unary_operators"]) + len(names) + 1
    var_dims = {n: DS.UNIT[u] for n, u in T["inputs"].items()}
    out = []
    for _, r in eqs.iterrows():
        e = {"complexity": int(r["complexity"]), "equation": str(r["equation"]), "pysr_loss": float(r["loss"])}
        try:
            node = E.parse(e["equation"])
        except ValueError as ex:
            e.update(units_ok=False, score=None, note=f"parse: {ex}")
            out.append(e)
            continue
        e["units_ok"] = E.units_ok(node, var_dims, DS.UNIT[T["y_unit"]])
        e["n_const"] = len(E.constants(node))
        e["variables"] = sorted(E.variables(node))
        if not e["units_ok"]:
            e["score"] = None
        else:
            yhat = predict(node, names, Xtr)
            n2 = S.neg2loglik(T["loss"], list(ytr), list(yhat))
            e["train_neg2loglik"] = n2
            e["score"] = S.mdl_bic(n2, len(ytr), e["n_const"], e["complexity"], alphabet)
        out.append(e)
    return out


def run_one(cfg, target, kind, idx, want_cv):
    np = _np()
    T = cfg["targets"][target]
    names = list(T["inputs"])
    d = build_run_data(cfg, target, kind, idx)
    seed = cfg["search"]["seed"] + idx + {"real": 0, "perm": 10000, "synth": 20000, "inj": 30000}[kind]
    model = _pysr_model(cfg, target, seed)
    units = cfg["units"]["pysr"]
    t0 = time.time()
    if T["kind"] == "regression":
        tr = [r for r in d["rows"] if r["day"] in d["train_days"]]
        te = [r for r in d["rows"] if r["day"] in d["test_days"]]
        Xtr = {n: np.array([r["X"][n] for r in tr]) for n in names}
        Xte = {n: np.array([r["X"][n] for r in te]) for n in names}
        ytr, yte = np.array([r["y"] for r in tr]), np.array([r["y"] for r in te])
    else:
        ftr = [r["F"] for r in d["sample"] if r["day"] in d["train_days"]]
        fte = [r["F"] for r in d["sample"] if r["day"] in d["test_days"]]
        centres, counts = DS.histogram(cfg["data"], ftr)
        Xtr, ytr = {"F": np.array(centres)}, np.array(counts, float)
    model.fit(np.column_stack([Xtr[n] for n in names]), ytr, variable_names=names,
              X_units=[units[T["inputs"][n]] for n in names], y_units=units[T["y_unit"]])
    front = score_front(model.equations_, cfg, target, names, Xtr, ytr)
    sel = S.select(front)
    res = {"target": target, "kind": kind, "idx": idx, "pysr_seed": seed, "seconds": round(time.time() - t0, 1),
           "n_train": int(len(ytr)), "selected": None, "test_skill": -math.inf}
    lo, hi = cfg["data"]["fluence_lo_Jyms"], DS.hist_edges(cfg["data"])[-1]

    def held_out(node, params=None):
        if T["kind"] == "regression":
            base = math.exp(float(np.mean(np.log(ytr))))
            yhat = predict(node, names, Xte, params)
            return S.skill_log(list(yte), list(yhat), [base] * len(yte))
        a = DS.powerlaw_fit(ftr, lo, hi)
        pl = float(np.mean([DS.powerlaw_logdens_u(a, f, lo, hi) for f in fte]))
        return _density_logl(node, params, cfg, fte) - pl

    for e in front:
        if e.get("score") is not None and (kind in ("real", "inj") or e is sel):
            if T["kind"] == "regression" and not e["variables"]:
                e["test_skill"] = 0.0  # constant_rule: a bare constant is 'no law found'
            else:
                e["test_skill"] = held_out(E.parse(e["equation"]))
    if sel:
        res["selected"] = sel
        res["test_skill"] = sel["test_skill"]
        if T["kind"] == "regression":
            res["n_test"] = int(len(yte))
        else:
            res["n_test"] = len(fte)
            res["powerlaw_index_train"] = DS.powerlaw_fit(ftr, lo, hi)
    if kind in ("real", "inj"):
        res["front"] = front
    if want_cv and sel and (T["kind"] == "shape" or sel["variables"]):
        node = E.parse(sel["equation"])
        folds = DS.day_folds([r["day"] for r in (d["rows"] if T["kind"] == "regression" else d["sample"])],
                             cfg["split"]["cv_folds_by_day"])
        cv = []
        for fd in folds:
            if T["kind"] == "regression":
                fit = [r for r in d["rows"] if r["day"] not in fd]
                ev = [r for r in d["rows"] if r["day"] in fd]
                Xf = {n: np.array([r["X"][n] for r in fit]) for n in names}
                Xe = {n: np.array([r["X"][n] for r in ev]) for n in names}
                yf, ye = np.array([r["y"] for r in fit]), np.array([r["y"] for r in ev])
                p = refit(node, T["loss"], names, Xf, yf)
                base = math.exp(float(np.mean(np.log(yf))))
                cv.append(S.skill_log(list(ye), list(predict(node, names, Xe, p)), [base] * len(ye)))
            else:
                ff = [r["F"] for r in d["sample"] if r["day"] not in fd]
                fe = [r["F"] for r in d["sample"] if r["day"] in fd]
                c2, n2 = DS.histogram(cfg["data"], ff)
                p = refit(node, "poisson", ["F"], {"F": np.array(c2)}, n2)
                a = DS.powerlaw_fit(ff, lo, hi)
                pl = float(np.mean([DS.powerlaw_logdens_u(a, f, lo, hi) for f in fe]))
                cv.append(_density_logl(node, p, cfg, fe) - pl)
        res["cv_by_day"] = cv
    return res


def _worker(args):
    cfg_path, target, kind, idx, out = args
    cfg = C.load(Path(cfg_path))
    r = run_one(cfg, target, kind, idx, want_cv=kind in ("real", "inj"))
    Path(out).write_text(json.dumps(r, default=lambda x: None if isinstance(x, float) and not math.isfinite(x) else str(x)))
    return out


def design_hash(cfg):
    return DS.table_hash({"waits": DS.wait_tables(cfg["data"]), "fluence": DS.fluence_sample(cfg["data"])})


def tasks(cfg):
    out = []
    for t, T in cfg["targets"].items():
        out.append((t, "real", 0))
        nn = cfg["nulls"][T["kind"]]
        for i in range(nn.get("within_day_permutation", 0)):
            out.append((t, "perm", i))
        for i in range(nn.get("synthetic", 0)):
            out.append((t, "synth", i))
        if t in cfg["injection"] and isinstance(cfg["injection"][t], dict):
            for i in range(len(cfg["injection"][t]["shares"])):
                out.append((t, "inj", i))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--only", default=None, help="comma list of kinds to run (testing)")
    a = ap.parse_args(argv)
    cfg_path = Path(a.config)
    C.verify_lock(cfg_path)  # refuses to run a config whose hash is not the locked one
    cfg = C.load(cfg_path)
    work = Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    todo = []
    for t, k, i in tasks(cfg):
        if a.only and k not in a.only.split(","):
            continue
        out = work / f"{t}__{k}__{i:04d}.json"
        if not out.exists():
            todo.append((str(cfg_path), t, k, i, str(out)))
    print(f"{len(todo)} runs to do", flush=True)
    with ProcessPoolExecutor(max_workers=a.workers, mp_context=mp.get_context("spawn")) as ex:
        futs = [ex.submit(_worker, x) for x in todo]
        for n, f in enumerate(as_completed(futs), 1):
            try:
                print(n, f.result(), flush=True)
            except Exception as e:  # report and continue; a failed run is re-tried on the next invocation
                print(n, "FAILED", repr(e), flush=True)
    merged = {"config": cfg_path.name, "config_sha256": C.sha256(cfg_path), "runs": []}
    for t, k, i in tasks(cfg):
        p = work / f"{t}__{k}__{i:04d}.json"
        if p.exists():
            merged["runs"].append(json.loads(p.read_text()))
    merged["design_sha256"] = design_hash(cfg)
    import pysr
    merged["software"] = {"pysr": pysr.__version__, "python": sys.version.split()[0]}
    try:
        from juliacall import Main as jl
        merged["software"]["julia"] = str(jl.seval("string(VERSION)"))
        merged["software"]["SymbolicRegression.jl"] = str(jl.seval("string(pkgversion(SymbolicRegression))"))
    except Exception as e:
        merged["software"]["julia"] = f"unknown ({e!r})"
    dest = ROOT / "symreg" / "results" / (cfg_path.stem + ".json")
    if not a.only:
        dest.write_text(json.dumps(merged, indent=1, sort_keys=True) + "\n")
        print("wrote", dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
