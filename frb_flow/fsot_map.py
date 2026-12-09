"""Try to map the analogues' dimensionless numbers onto FSOT engine terms. Derive, don't fit; everything that is a post-hoc
pick is labelled numerology, and a look-elsewhere count shows how easy a hit is."""
from __future__ import annotations

import math
import random

ENGINE_TERMS = ["POOF", "SUCTION", "CHAOS", "A_BLEED", "A_IN", "C_EFF", "B_IN", "P_VAR", "THETA_S", "ETA_EFF", "PSI_CON",
                "GAMMA_C", "OMEGA", "P_BASE", "P_NEW", "C_FACTOR", "K", "C_COSM", "ALPHA"]

TRANSFORMS = {
    "x": lambda x: x, "1−x": lambda x: 1 - x, "√x": lambda x: math.sqrt(x), "∛x": lambda x: x ** (1 / 3),
    "√(1−x)": lambda x: math.sqrt(1 - x), "∛(1−x)": lambda x: (1 - x) ** (1 / 3), "1/(1+x)": lambda x: 1 / (1 + x),
    "e^(−x)": lambda x: math.exp(-x), "1−x/2": lambda x: 1 - x / 2, "1−x²": lambda x: 1 - x * x,
}


def engine_values(F) -> dict:
    out = {}
    for n in ENGINE_TERMS:
        if hasattr(F, n):
            out[n] = abs(float(getattr(F, n)))
    return out


def candidates(vals: dict) -> list:
    res = []
    for n, x in vals.items():
        for tn, t in TRANSFORMS.items():
            try:
                v = t(x)
            except (ValueError, ZeroDivisionError):
                continue
            if isinstance(v, float) and 0 < v < 1.5:
                res.append((f"{tn.replace('x', n)}", v))
    return res


def look_elsewhere(vals: dict, lo: float, hi: float, n_mc: int = 2000, seed: int = 12) -> dict:
    cand = candidates(vals)
    hits = [(name, v) for name, v in cand if lo <= v <= hi]
    rng = random.Random(seed)
    logs = [math.log(v) for v in vals.values() if v > 0]
    a, b = min(logs), max(logs)
    any_hit = 0
    n_hits = []
    for _ in range(n_mc):
        fake = {f"r{i}": math.exp(rng.uniform(a, b)) for i in range(len(vals))}
        k = sum(1 for _, v in candidates(fake) if lo <= v <= hi)
        n_hits.append(k)
        any_hit += k > 0
    return {"window": [lo, hi], "n_candidates": len(cand), "hits": hits,
            "random_constants_P_at_least_one_hit": any_hit / n_mc,
            "random_constants_mean_hits": sum(n_hits) / n_mc}


def analogue_numbers() -> dict:
    def crit(g):
        return (2 / (g + 1)) ** (g / (g - 1))
    # Rayleigh collapse coefficient: t_c = R0 sqrt(rho/dp) * sqrt(3/2) * ∫_0^1 x^(3/2) dx / sqrt(1 - x^3) = sqrt(3/2) B(5/6,1/2)/3
    exact = math.sqrt(1.5) * math.gamma(5 / 6) * math.gamma(0.5) / (3 * math.gamma(5 / 6 + 0.5))
    return {"choked_critical_pressure_ratio": {"γ=5/3": crit(5 / 3), "γ=7/5": crit(1.4), "γ=4/3": crit(4 / 3)},
            "rayleigh_collapse_coefficient": exact,
            "critical_damping": {"ζ": 1.0, "Q": 0.5},
            "hydraulic_jump_loss_fraction_at_Fr2": _jump_loss(2.0)}


def _jump_loss(fr):
    r = (math.sqrt(1 + 8 * fr * fr) - 1) / 2
    h1 = 1.0
    h2 = r
    e1 = h1 + fr * fr * h1 / 2
    return (h2 - h1) ** 3 / (4 * h1 * h2) / e1


def mappings(F, drift_ci_events, drift_ci_pairs) -> dict:
    vals = engine_values(F)
    poof = vals["POOF"]
    an = analogue_numbers()
    rows = [
        {"analogue number": "relief-valve blowdown fraction b = (p_set − p_reseat)/p_set",
         "fsot term": "Poof (engine comment: outgassing)", "value": poof,
         "status": "PROPOSAL, not derived: the engine names Poof an outgassing/venting term, so b = Poof is the natural "
                   "reading, but nothing in fsot_compute.py fixes it to a valve. Testable consequence: each opening vents a fixed "
                   "fraction, so the wait after an opening tracks its energy. FAST long waits show no such link (see tests)."},
        {"analogue number": "per-sub-burst frequency step (observed 0.936 per event, 0.942 per pair)",
         "fsot term": "(1 − Poof)^(1/3)", "value": (1 - poof) ** (1 / 3),
         "status": "NUMEROLOGY: the cube root was picked after seeing the data. A story exists (emitting region's volume grows "
                   "by 1/(1 − Poof) per pop and ν ∝ 1/size), but the plasma-frequency reading ν ∝ n^(1/2) gives (1 − Poof)^(1/2) "
                   f"= {(1 - poof) ** 0.5:.4f}, outside both intervals. See the look-elsewhere count."},
        {"analogue number": "choked-flow critical pressure ratio", "fsot term": "none",
         "value": an["choked_critical_pressure_ratio"]["γ=4/3"],
         "status": "No engine term is defined as an adiabatic index or pressure ratio; a match would be numerology."},
        {"analogue number": "Rayleigh collapse coefficient", "fsot term": "none (G_CAT = 0.91597 is Catalan's constant)",
         "value": an["rayleigh_collapse_coefficient"],
         "status": f"NUMEROLOGY WARNING: Catalan's constant 0.915966 sits {abs(float(F.G_CAT) - an['rayleigh_collapse_coefficient']):.4f} "
                   "from Rayleigh's 0.9147, a coincidence of two unrelated integrals; not a mapping."},
        {"analogue number": "critical damping ζ = 1 ('settle fast, no swing back')", "fsot term": "none",
         "value": 1.0, "status": "The engine has no damping ratio. Not mapped."},
    ]
    return {"engine_values": vals, "analogue_numbers": an, "rows": rows,
            "look_elsewhere_drift_events": look_elsewhere(vals, *drift_ci_events),
            "look_elsewhere_drift_pairs": look_elsewhere(vals, *drift_ci_pairs),
            "engine_flow_terms_note": "fsot_compute.py's only flow-named terms are domain scalars ('Fluid_Dynamics': A_bleed/φ, "
                                      "'Acoustics': A_bleed/√2, 'Oceanography': A_in/φ); none is a cavitation number, Mach "
                                      "number, Froude number, blowdown fraction or damping ratio."}
