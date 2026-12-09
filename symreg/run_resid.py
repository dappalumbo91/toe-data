"""Runs a locked v2 residual config with PySR (not imported by the tests).

    python -m symreg.run_resid --config symreg/configs/resid_v2.json --work <scratch> --workers 4

For every run (real data, each null, each injection) and every held-out fold, the same locked search runs on the rows
outside the held-out groups, the lowest-MDL-BIC formula is chosen on those rows only, and it predicts the held-out rows.
The statistic is the pooled held-out chi-square gain over 'no correction' (z as scored)."""
from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from symreg import config as C
from symreg import expr as E
from symreg import residuals as RS
from symreg import stats as S

ROOT = Path(__file__).resolve().parent.parent


def load_tables(cfg):
    return json.loads((ROOT / cfg["tables_snapshot"]).read_text(encoding="utf-8"))


def run_rows(cfg, tables, target, kind, idx):
    T = cfg["targets"][target]
    rows = RS.complete(tables[T["table"]], list(T["inputs"]))
    seed = cfg["nulls"]["seed_base"] + 1000 * list(cfg["targets"]).index(target) + idx
    if kind == "shuffle":
        rows = RS.shuffle_z(rows, seed)
    elif kind == "gauss":
        rows = RS.gaussian_z(rows, seed + 500000)
    elif kind == "inj":
        inj = cfg["injection"][target]
        rows = RS.inject(rows, inj["var"], inj["amps"][idx], cfg["injection"]["seed"] + idx)
    return rows


def _model(cfg, seed):
    from pysr import PySRRegressor
    s = cfg["search"]
    return PySRRegressor(
        binary_operators=s["binary_operators"], unary_operators=s["unary_operators"], maxsize=s["maxsize"],
        maxdepth=s["maxdepth"], niterations=s["niterations"], populations=s["populations"],
        population_size=s["population_size"], parsimony=s["parsimony"], nested_constraints=s["nested_constraints"],
        elementwise_loss="L2DistLoss()", precision=s["precision"], deterministic=True, parallelism="serial",
        random_state=seed, progress=False, verbosity=0, temp_equation_file=True, batching=False)


def search(cfg, target, rows, seed):
    import numpy as np
    T = cfg["targets"][target]
    names = list(T["inputs"])
    X = np.array([[r["inputs"][n] for n in names] for r in rows], float)
    y = np.array([r["z"] for r in rows], float)
    m = _model(cfg, seed)
    m.fit(X, y, variable_names=names)
    s = cfg["search"]
    alphabet = len(s["binary_operators"]) + len(s["unary_operators"]) + len(names) + 1
    front = []
    for _, r in m.equations_.iterrows():
        e = {"complexity": int(r["complexity"]), "equation": str(r["equation"])}
        try:
            node = E.parse(e["equation"])
        except ValueError as ex:
            e.update(units_ok=False, score=None, note=str(ex))
            front.append(e)
            continue
        e["units_ok"] = E.units_ok(node, {n: {} for n in names}, {})
        e["variables"] = sorted(E.variables(node))
        e["n_const"] = len(E.constants(node))
        yhat = [_ev(node, r_["inputs"]) for r_ in rows]
        n2 = S.neg2loglik("chi2", list(y), yhat)
        e["train_chi2"] = n2
        e["score"] = S.mdl_bic(n2, len(rows), e["n_const"], e["complexity"], alphabet) if e["units_ok"] else None
        front.append(e)
    return front, S.select(front)


def _ev(node, inputs):
    try:
        v = E.evaluate(node, inputs)
        return v if isinstance(v, float) and math.isfinite(v) else (float(v) if isinstance(v, int) else math.inf)
    except (ValueError, ZeroDivisionError, OverflowError):
        return math.inf


def run_one(cfg, tables, target, kind, idx):
    T = cfg["targets"][target]
    rows = run_rows(cfg, tables, target, kind, idx)
    folds = RS.group_folds(rows, T["holdout"]["mode"], T["holdout"].get("k", 0))
    base_seed = cfg["search"]["seed"] + {"real": 0, "shuffle": 10000, "gauss": 20000, "inj": 30000}[kind] + 50 * idx
    t0 = time.time()
    sse_m = sse_0 = 0.0
    per_fold = []
    for fi, fg in enumerate(folds):
        tr = [r for r in rows if r["group"] not in fg]
        te = [r for r in rows if r["group"] in fg]
        _, sel = search(cfg, target, tr, base_seed + fi)
        node = E.parse(sel["equation"])
        pm = [_ev(node, r["inputs"]) for r in te]
        a = sum((r["z"] - p) ** 2 for r, p in zip(te, pm))
        b = sum(r["z"] ** 2 for r in te)
        sse_m += a
        sse_0 += b
        per_fold.append({"held_out_groups": sorted(map(str, fg)), "n_train": len(tr), "n_test": len(te),
                         "selected": sel["equation"], "variables": sel.get("variables"),
                         "chi2_model": a, "chi2_no_correction": b})
    skill = 1.0 - sse_m / sse_0 if sse_0 > 0 and math.isfinite(sse_m) else -math.inf
    res = {"target": target, "kind": kind, "idx": idx, "n_rows": len(rows), "n_folds": len(folds),
           "heldout_skill": skill, "heldout_chi2_model": sse_m, "heldout_chi2_no_correction": sse_0}
    if kind in ("real", "inj"):
        front, sel = search(cfg, target, rows, base_seed + 999)
        res["front"] = front
        res["selected"] = sel
        res["folds"] = per_fold
        res["total_chi2_no_correction"] = sum(r["z"] ** 2 for r in rows)
    res["seconds"] = round(time.time() - t0, 1)
    return res


def _worker(args):
    cfg_path, target, kind, idx, out = args
    cfg = C.load(Path(cfg_path))
    r = run_one(cfg, load_tables(cfg), target, kind, idx)
    Path(out).write_text(json.dumps(r, default=lambda x: None if isinstance(x, float) and not math.isfinite(x) else str(x)))
    return out


def tasks(cfg):
    out = []
    for t in cfg["targets"]:
        out.append((t, "real", 0))
        for i in range(cfg["nulls"]["shuffle"]):
            out.append((t, "shuffle", i))
        for i in range(cfg["nulls"]["gauss"]):
            out.append((t, "gauss", i))
        for i in range(len(cfg["injection"][t]["amps"])):
            out.append((t, "inj", i))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args(argv)
    cfg_path = Path(a.config)
    C.verify_lock(cfg_path)
    cfg = C.load(cfg_path)
    snap = ROOT / cfg["tables_snapshot"]
    if C.sha256(snap) != C.lock_entries()[cfg_path.name]["tables_sha256"]:
        raise SystemExit("table snapshot changed after locking")
    work = Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    todo = [(str(cfg_path), t, k, i, str(work / f"{t}__{k}__{i:04d}.json")) for t, k, i in tasks(cfg)
            if not (work / f"{t}__{k}__{i:04d}.json").exists()]
    print(f"{len(todo)} runs to do", flush=True)
    with ProcessPoolExecutor(max_workers=a.workers, mp_context=mp.get_context("spawn")) as ex:
        futs = [ex.submit(_worker, x) for x in todo]
        for n, f in enumerate(as_completed(futs), 1):
            try:
                print(n, f.result(), flush=True)
            except Exception as e:
                print(n, "FAILED", repr(e), flush=True)
    merged = {"config": cfg_path.name, "config_sha256": C.sha256(cfg_path), "tables_sha256": C.sha256(snap), "runs": []}
    for t, k, i in tasks(cfg):
        p = work / f"{t}__{k}__{i:04d}.json"
        if p.exists():
            merged["runs"].append(json.loads(p.read_text()))
    import pysr
    merged["software"] = {"pysr": pysr.__version__, "python": sys.version.split()[0]}
    (ROOT / "symreg" / "results" / (cfg_path.stem + ".json")).write_text(json.dumps(merged, indent=1, sort_keys=True) + "\n")
    print("wrote results", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
