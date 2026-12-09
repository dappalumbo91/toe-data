"""Derived (non-engine) prediction leaves and the one-sided score.

Approved by Damian on Dec 9, 2026 (3:45 PM EST): FSOT's Li-7 prediction is its η leaf run through standard BBN (PRyMordial, PRIMAT
rates) and is scored one-sided against the PDG 2026 lower bound (ledger row 5555). The engine is not touched: the η leaf and the
N_eff leaf come from the pinned engine; PRyMordial's output is read from vendor/bbn-prymordial/results.json (nothing here runs it).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "vendor" / "bbn-prymordial" / "results.json"
EXPRESSION = ("Li7/H = PRyMordial(eta = POOF^11/(pi*gamma), DeltaNeff = (3 + 2*POOF*SUCTION) - N_eff,SM(PRyMordial), tau_n = 878.4 s, "
              "PRIMAT key rates, 63-reaction network)")


def one_sided_z(pred: float, center: float, unc_plus: float | None, unc_minus: float | None, limit_kind: str | None) -> float | None:
    """z against a bar. A lower limit scores 0 at or above the bound and (pred - bound)/unc_minus below it; an upper limit
    scores 0 at or below the bound and (pred - bound)/unc_plus above it. A two-sided row uses the side facing the prediction."""
    if limit_kind == "lower":
        return 0.0 if pred >= center else (pred - center) / unc_minus
    if limit_kind == "upper":
        return 0.0 if pred <= center else (pred - center) / unc_plus
    gap = pred - center
    return gap / (unc_plus if gap >= 0 else unc_minus)


def li7_leaf() -> dict:
    raw = RESULTS.read_bytes()
    d = json.loads(raw)
    base = d["runs"]["primat:engine_eta_leaf"]
    nacre = d["runs"]["nacreii:engine_eta_leaf"]
    return {"value": base["Li7H_e10"] * 1e-10, "value_nacreii": nacre["Li7H_e10"] * 1e-10, "eta": d["fsot_inputs"]["eta_leaf"],
            "eta_run": base["eta0b"], "code": d["code"], "commit": d["commit"], "paper": d["paper"],
            "results_sha256": hashlib.sha256(raw).hexdigest(), "expression": EXPRESSION, "tau_n": d["settings"]["tau_n_s"],
            "environment": d["environment"]}
