"""The clue: is |S_cosm|·A_bleed/A_in ≈ Ω_m structural or numerology? Reads the pinned engine; changes nothing."""
from __future__ import annotations

from mpmath import mp, mpf


def _S(F, D, observed, look=1, hits=0):
    return F.scalar_from_fold(D_eff=int(D), look=mpf(look), hits=hits, observed=observed)


def clue(F) -> dict:
    mp.dps = 30
    r = F.A_BLEED / F.A_IN
    x = -F.S_COSM * r
    om = F.C_EFF * F.C_FACTOR * F.ln(F.PI)
    h0 = 100 * (1 + F.S_COSM * F.A_BLEED / F.A_IN)

    defs = {
        "S_cosm": {"value": float(F.S_COSM), "definition": "domain_scalar('Cosmology'): S = K·(T1 + T2 + T3), Cosmology rung D_eff = 25, "
                   "look δψ = 1, hits 0, observed = False (bulk medium). T2 = 1; T3 ∝ β ≈ 2.6e-17 ≈ 0."},
        "A_bleed": {"value": float(F.A_BLEED), "definition": "sin(π/e)·φ/√2 (engine 3.2)"},
        "A_in": {"value": float(F.A_IN), "definition": "A_bleed·(1 + cos θ_S/φ) (engine 3.5)"},
        "A_bleed/A_in": {"value": float(r), "definition": "= φ/(φ + cos θ_S), exact from 3.5"},
        "Poof": {"value": float(F.POOF), "definition": "exp[(−ln π/e)/(η_eff·ln φ)], η_eff = 1/(π − 1) (engine 2.8)"},
        "suction": {"value": float(F.SUCTION), "definition": "Poof·(−cos(θ_S − π)) = Poof·cos θ_S (engine 3.6)"},
        "Omega_m (engine)": {"value": float(om), "definition": "C_eff·C_factor·ln π (engine validation suite)"},
    }
    # Poof enters S_cosm only through C_eff and B_in in T1 (the T3 valve holds β).
    si = F.ScalarInput(N=mpf(1), P=mpf(1), D_eff=mpf(25), delta_psi=mpf(1), delta_theta=mpf(1), recent_hits=mpf(0), observed=False)
    valve = 1 + F.POOF * F.cos(F.THETA_S + F.PI) + F.SUCTION * F.sin(F.THETA_S)
    t3_scale = F.BETA * valve
    ceff0 = (1 + (1 / F.PI ** 4) * F.G_CAT / (F.PI * F.PHI))
    bin0 = ceff0 * (1 - F.sin(F.THETA_S) / F.PHI)
    si.poof, si.C_eff, si.B_in, si.suction = mpf(0), ceff0, bin0, mpf(0)
    s_nopoof = F.compute_scalar(si)

    # rung scan: same product with the scalar of each nest generation (both looks)
    scan = []
    for g, grp in enumerate(F.NEST_GENERATIONS):
        for n in grp:
            d = F.DOMAINS[n]
            s = F.domain_scalar(n)
            scan.append({"generation": g, "domain": n, "D_eff": int(d.D_eff), "bulk_medium": not bool(d.observed),
                         "S": float(s), "|S|·A_bleed/A_in": float(abs(s) * r),
                         "rel_to_Omega_m": float(abs(s) * r / om - 1)})
    # continuous D scan, bulk look, to see whether D = 25 is special or one point of a smooth curve
    dscan = [{"D": D, "|S|·A_bleed/A_in": float(abs(_S(F, D, False)) * r)} for D in range(5, 26)]
    cross = None
    for a, b in zip(dscan, dscan[1:]):
        if (a["|S|·A_bleed/A_in"] - float(om)) * (b["|S|·A_bleed/A_in"] - float(om)) <= 0:
            fa = a["|S|·A_bleed/A_in"] - float(om)
            fb = b["|S|·A_bleed/A_in"] - float(om)
            cross = a["D"] + (b["D"] - a["D"]) * fa / (fa - fb)
    return {
        "definitions": defs,
        "product_|S_cosm|·A_bleed/A_in": float(x),
        "Omega_m_engine": float(om),
        "difference": float(x - om),
        "relative_difference": float(x / om - 1),
        "planck_Omega_m": {"value": 0.3153, "unc": 0.0073, "label": "68%, Planck 2018 TT,TE,EE+lowE+lensing (ledger #405)"},
        "difference_in_planck_sigma": float((x - om) / mpf("0.0073")),
        "H0_rewrite": {"H0": float(h0),
                       "form": "H0 = 100·(1 + S_cosm·A_bleed/A_in) = 100·(1 − |S_cosm|·φ/(φ + cos θ_S))",
                       "note": "S_cosm < 0, so the bracket is 1 minus a positive term. The term equals the engine Ω_m to 0.07%."},
        "poof_in_S_cosm": {"S_cosm": float(F.S_COSM), "S_cosm_with_Poof_removed_from_C_eff_and_B_in": float(s_nopoof),
                           "fractional_change": float(F.S_COSM / s_nopoof - 1),
                           "product_without_Poof": float(-s_nopoof * r),
                           "T3_valve_scale_beta_times_poof_factor": float(t3_scale)},
        "nest_scan": scan,
        "D_scan_bulk_look": dscan,
        "D_where_product_equals_Omega_m": float(cross) if cross is not None else None,
    }
