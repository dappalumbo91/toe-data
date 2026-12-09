"""Numbers for the FSOT data map: scorecard, term ablation, linked leaves, look-elsewhere counts, external repeat misses."""
from __future__ import annotations

import bisect
import json
import math
import random
import re
import sqlite3
from fractions import Fraction

from . import engine_variant as V

ROOT = V.ROOT
MATH_CONSTANTS = ("PI", "E", "PHI", "GAMMA", "G_CAT")
TOKEN = {"theta_S": "THETA_S", "C_factor": "C_FACTOR", "gamma": "GAMMA", "e": "E", "pi": "PI", "phi": "PHI", "POOF": "POOF",
         "SUCTION": "SUCTION", "K": "K", "C_eff": "C_EFF", "S_cosm": "S_COSM", "S_quant": "S_QUANT", "S_chem": "S_CHEM",
         "Chaos": "CHAOS", "A_bleed": "A_BLEED", "A_in": "A_IN", "eta_eff": "ETA_EFF", "G_Catalan": "G_CAT", "P_new": "P_NEW",
         "P_base": "P_BASE", "psi_con": "PSI_CON", "omega": "OMEGA"}
# CKM leaves are written in the Wolfenstein seeds; lean_more's assumption_used names what each seed is.
SEED = {"lambda": ["POOF", "ETA_EFF"], "A": ["E", "PI", "A_BLEED"], "rho_bar": ["GAMMA", "E", "PI"], "eta_bar": ["G_CAT", "K"],
        "rho": ["GAMMA", "E", "PI", "POOF", "ETA_EFF"], "eta": ["G_CAT", "K", "POOF", "ETA_EFF"],
        # lean_more: "alpha in the exponent is the catalog leaf" = 1/(e^3*phi^4 - psi_con - (POOF*SUCTION)^2*(C_factor^2/P_base))
        "alpha": ["E", "PHI", "PSI_CON", "POOF", "SUCTION", "C_FACTOR", "P_BASE"]}
LEAF_REF = {"m_e": "m_e", "m_H": "m_H"}
LI_EXPR = "PRyMordial(eta = POOF^11/(pi*gamma), N_eff = 3+2*POOF*SUCTION), PRIMAT rates (toedata/derived.py)"
LI_TERMS = ["POOF", "PI", "GAMMA", "SUCTION"]
EPS = 1e-9


def key(obs, var):
    return f"{obs}|{var}"


def direct_terms(expr: str, exprs: dict) -> list[str]:
    out = []
    for t in re.findall(r"[A-Za-z_][A-Za-z_0-9]*", expr):
        names = [TOKEN[t]] if t in TOKEN else SEED.get(t, [])
        if t in LEAF_REF and t in exprs and exprs[t] != expr:
            names = direct_terms(exprs[t], exprs)
        for n in names:
            if n not in out:
                out.append(n)
    return out


def blocks(expr: str) -> int:
    """Building blocks a leaf's closed form uses: named quantities plus integer literals (exponents, prefactors)."""
    body = re.sub(r" in (MeV|GeV)$", "", expr)
    names = [t for t in re.findall(r"[A-Za-z_][A-Za-z_0-9]*", body) if t in TOKEN or t in SEED or t in ("ln2", "m_e", "m_H")]
    nums = re.findall(r"(?<![A-Za-z_])\d+(?:\.\d+)?", body)
    return len(names) + len(nums)


def measurements(conn):
    conn.row_factory = sqlite3.Row
    out = {}
    for r in conn.execute("SELECT id, observable_id, variant, value_text, value_real, unc_plus, unc_minus, limit_kind, source_id, use_for_dial "
                          "FROM measurement"):
        out.setdefault((r["observable_id"], r["variant"]), []).append(dict(r))
    return out


def scorecard(runner, base, bundle_items):
    meas = measurements(runner.conn)
    exprs = {it["observable_id"]: it["expression"] for it in bundle_items}
    rows = []
    for it in bundle_items:
        k = (it["observable_id"], it["variant"])
        m = [x for x in meas[k] if x["limit_kind"] is None][0]
        rows.append({"leaf": key(*k), "observable_id": k[0], "variant": k[1], "measurement_id": m["id"], "measured": m["value_text"],
                     "source_id": m["source_id"], "predicted": base[k][0], "z": base[k][1], "expression": it["expression"],
                     "blocks": blocks(it["expression"]), "direct_terms": direct_terms(it["expression"], exprs)})
    for mid, var in ((5555, "pdg_2026_lower_bound"), (422, "pdg_2026_recommended")):
        k = ("Li7_H", var)
        m = [x for x in meas[k] if x["id"] == mid][0]
        rows.append({"leaf": key(*k), "observable_id": "Li7_H", "variant": var, "measurement_id": mid, "measured": m["value_text"],
                     "source_id": m["source_id"], "predicted": base[k][0], "z": base[k][1], "expression": LI_EXPR, "blocks": 0,
                     "direct_terms": LI_TERMS, "limit_kind": m["limit_kind"]})
    for r in rows:
        r["bar"] = "inside" if abs(r["z"]) <= 1 else "outside"
    return rows


def ablation(runner, base, card):
    obs_of = {r["leaf"]: r["observable_id"] for r in card}
    direct = {r["leaf"]: set(r["direct_terms"]) for r in card}
    s0 = sum(z * z for _, z in base.values())
    out = []
    for name in V.names():
        runs = {m: runner.run(name, m) for m in ("plus1", "minus1", "one", "zero")}
        deriv = {}
        for k in base:
            zp, zm = runs["plus1"][k][1], runs["minus1"][k][1]
            d = (zp - zm) / (math.log(1.01) - math.log(0.99))
            if abs(zp - base[k][1]) > EPS or abs(zm - base[k][1]) > EPS:
                deriv[key(*k)] = d
        moved = sorted({obs_of[l] for l in deriv})
        def summ(r):
            if "error" in r:
                return {"error": r["error"]}
            zs = [z for _, z in r.values()]
            ok = all(isinstance(z, float) and math.isfinite(z) for z in zs)
            return {"sum_z2": sum(z * z for z in zs) if ok else None, "inside": sum(1 for z in zs if ok and abs(z) <= 1),
                    "outside": sum(1 for z in zs if not ok or abs(z) > 1)}
        maxd = max((abs(d) for d in deriv.values()), default=0.0)
        constrained = sorted({obs_of[l] for l, d in deriv.items() if abs(d) * 0.01 >= 1})
        introduced = sorted({obs_of[l] for l in deriv if name in direct[l]})
        cls = "inert" if not moved else ("single-use" if len(moved) == 1 else "load-bearing")
        out.append({"term": name, "definition": V.definition(name), "math_constant": name in MATH_CONSTANTS,
                    "class": cls, "observables_moved": moved, "n_observables_moved": len(moved),
                    "observables_named_directly": introduced, "observables_pinned_at_1pct": constrained,
                    "dz_dln": {l: round(d, 6) for l, d in sorted(deriv.items(), key=lambda kv: -abs(kv[1]))},
                    "one_sigma_step_frac": (1 / maxd) if maxd else None,
                    "plus1": summ(runs["plus1"]), "minus1": summ(runs["minus1"]), "set_to_1": summ(runs["one"]), "set_to_0": summ(runs["zero"]),
                    "sum_z2_baseline": s0})
    return out


# ---------- look-elsewhere: how many simple engine expressions land in a window by chance ----------
VOCAB = ["POOF", "SUCTION", "CHAOS", "A_BLEED", "A_IN", "C_EFF", "B_IN", "P_VAR", "THETA_S", "ETA_EFF", "PSI_CON", "GAMMA_C",
         "OMEGA", "P_BASE", "P_NEW", "C_FACTOR", "K", "C_COSM", "S_COSM", "S_QUANT", "S_CHEM", "PI", "E", "PHI", "GAMMA", "G_CAT"]
POWERS = (-3, -2, -1, 1, 2, 3)
PREF = (1, 2, 3, 0.5, 1 / 3)


def family(F) -> list[float]:
    """Every a·X^p and a·X^p·Y^q with X, Y engine terms (|value|), p, q in ±1..±3 and a in {1, 2, 3, 1/2, 1/3}."""
    vals = [abs(float(getattr(F, n))) for n in VOCAB]
    out = []
    for i, x in enumerate(vals):
        for p in POWERS:
            xp = x ** p
            for a in PREF:
                out.append(a * xp)
            for j in range(i + 1, len(vals)):
                for q in POWERS:
                    v = xp * vals[j] ** q
                    for a in PREF:
                        out.append(a * v)
    return sorted(v for v in out if v > 0 and math.isfinite(v))


def look_elsewhere(fam, lo, hi, n_mc=2000, seed=7):
    def count(a, b):
        return bisect.bisect_right(fam, b) - bisect.bisect_left(fam, a)
    hits = count(lo, hi)
    c, w = math.sqrt(lo * hi), math.log(hi / lo)
    rng = random.Random(seed)
    ks = []
    for _ in range(n_mc):
        t = c * math.exp(rng.uniform(-math.log(2), math.log(2)))
        ks.append(count(t * math.exp(-w / 2), t * math.exp(w / 2)))
    return {"window": [lo, hi], "family_size": len(fam), "hits": hits, "mean_hits_random_target": sum(ks) / n_mc,
            "P_at_least_one_random_target": sum(1 for k in ks if k) / n_mc}


def le_targets(card):
    """Dimensionless leaves with a single closed form, window = the measured 1σ bar (printed uncertainties)."""
    want = {"Omega_m": None, "Omega_L": None, "omega_c": None, "sigma8": None, "tau_re": None, "Y_p": None, "sin2_12": None,
            "sin2_13": None, "sin2_23": None, "Vus": None, "Vcb": None, "D_H": None}  # N_eff omitted: its window for 2·POOF·SUCTION straddles 0
    meas = {}
    conn = sqlite3.connect(ROOT / "toe.sqlite")
    for r in card:
        if r["observable_id"] in want:
            v, up, dn = conn.execute("SELECT value_real, unc_plus, unc_minus FROM measurement WHERE id=?", (r["measurement_id"],)).fetchone()
            lo, hi = v - dn, v + up
            if want[r["observable_id"]] == "minus3_half":
                lo, hi = (lo - 3) / 2, (hi - 3) / 2
            meas[r["observable_id"]] = (lo, hi, r["expression"])
    return meas


# ---------- external theories: quantities several theories miss ----------
def external_repeats():
    from toedata import external as X
    by = {}
    for r in X.score():
        for c in r["comparisons"]:
            if c.get("missing") or c.get("z") is None:
                continue
            z = float(Fraction(c["z"])) if not isinstance(c["z"], float) else c["z"]
            e = by.setdefault(c["ref"], {"ref": c["ref"], "quantity": r["quantity"], "measured": c["measured_printed"], "theories": {}, "misses": {}})
            e["theories"][r["candidate"]] = z
            if abs(z) > 2 and r["classification"] not in ("not_testable_circular", "not_testable_print_precision", "not_testable"):
                e["misses"][r["candidate"]] = z
    rows = [e for e in by.values() if len(e["misses"]) >= 2]
    for e in rows:
        e["n_theories"] = len(e["theories"])
        e["n_miss"] = len(e["misses"])
        e["signs"] = "".join("+" if z > 0 else "-" for z in e["misses"].values())
    return sorted(rows, key=lambda e: (-e["n_miss"], e["ref"])), len(by)
