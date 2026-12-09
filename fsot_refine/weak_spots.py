"""Weak-spot pass of Dec 9, 2026 (Damian, 2:56 PM EST: "those are all areas worth refining"). All PROPOSALS.

* Early-universe routes to h from FSOT's own leaves. FSOT's physical densities ω_b = |S_cosm|(1−S_chem) (engine wave-1
  leaf) and ω_c = (1−S_chem)φA_in are h-free; with Planck's one 0.06 eV neutrino they fix ω_m. Each other h-carrying
  leaf (Ω_m, Age, θ* with r*) then gives its own h.
* V_ud and θ23: tree-level / high-scale readings with printed corrections (computed branches, not candidates).
"""
from __future__ import annotations

import math

from . import cosmo as K
from .sources import SOURCES

_ROUTES = {}
_KEYS = ("omega_b_leaf", "omega_c", "N_eff", "T_cmb_leaf", "theta_star", "r_star", "age", "Omega_m", "H0")


def early_routes(seeds):
    key = tuple(round(seeds[k], 15) for k in _KEYS)
    if key in _ROUTES:
        return _ROUTES[key]
    P = SOURCES["planck2018-vi-table2"]
    wb, wc, neff, t0 = seeds["omega_b_leaf"], seeds["omega_c"], seeds["N_eff"], seeds["T_cmb_leaf"]
    # validation: the same code at Planck's printed point
    vbg = K.Background(P["wb"], P["wc"], P["t0"], P["neff"], P["z_star"])
    vage = K.Background(P["wb"], P["wc"], P["t0"], P["neff"], 1e8, n=4000)
    val = {"D_M_code_over_printed_r_star_over_theta_star_minus_1": vbg.comoving_distance(P["h"]) / (P["r_star"] / (P["theta_star_100"] / 100)) - 1,
           "age_code_gyr": K.age_gyr(vage, P["h"]), "age_printed_gyr": P["age"], "Omega_m_code": vbg.w_m0() / P["h"] ** 2,
           "Omega_m_printed": 0.3153, "z_star_HS96_at_planck": K.z_star(P["wb"], vbg.w_m0()), "z_star_printed": P["z_star"]}
    zs = K.z_star(wb, wb + wc + vbg.wnu0)
    bg = K.Background(wb, wc, t0, neff, zs)
    ba = K.Background(wb, wc, t0, neff, 1e8, n=4000)
    wm = bg.w_m0()
    target = seeds["r_star"] / seeds["theta_star"]
    h_ac = K.solve(lambda h: bg.comoving_distance(h) - target, 0.55, 0.80)
    h_age = K.solve(lambda h: K.age_gyr(ba, h) - seeds["age"], 0.55, 0.80)
    h_om = math.sqrt(wm / seeds["Omega_m"])
    rows = []
    for name, h, how in (("H0 leaf", seeds["H0"] / 100, "H0 = 100·(1 + S_cosm·A_bleed/A_in)"),
                         ("Ω_m route", h_om, "h = √(ω_m/Ω_m) with FSOT's Ω_m leaf C_eff·C·ln π"),
                         ("Age route", h_age, "Age(h) = FSOT's Age leaf A_in·φ + φ⁵"),
                         ("acoustic route", h_ac, "D_M(z*) = r*/θ* with FSOT's leaves r* = π³/P_base − φ, θ* = P_base·φ − γ²")):
        rows.append({"route": name, "how": how, "H0": 100 * h, "Omega_m": wm / h / h, "Omega_L_flat": 1 - (wm + bg.w_rad0()) / h / h,
                     "age_gyr": K.age_gyr(ba, h), "theta_star_100": 100 * seeds["r_star"] / bg.comoving_distance(h)})
    out = {"omega_m": wm, "omega_nu": bg.wnu0, "omega_rad": bg.w_rad0(), "z_star_HS96": zs, "D_M_target_mpc": target,
           "inputs": {k: seeds[k] for k in _KEYS}, "validation_at_planck": val, "routes": rows}
    _ROUTES[key] = out
    return out


_ROUTE_SOURCES = ["planck2018-vi-table2", "hu-sugiyama-1996-e1", "planck2018-vi-table1"]
_ROUTE_NOW = ("FSOT's h-free physical densities ω_b = |S_cosm|(1−S_chem) and ω_c = (1−S_chem)φA_in fix ω_m = ω_b + ω_c + ω_ν. "
              "Its h-carrying leaves are separate closed forms: H0 = 100(1 + S_cosm·A_bleed/A_in), Ω_m = C_eff·C·ln π, "
              "Age = A_in·φ + φ⁵, θ* = P_base·φ − γ², r* = π³/P_base − φ.")


def _route_candidate(seeds, route, cid, title):
    r = next(x for x in early_routes(seeds)["routes"] if x["route"] == route)
    return {
        "id": cid, "title": title, "miss": ["H0"], "fsot_now": _ROUTE_NOW,
        "missing_piece": ("Planck's definitions: flat ΛCDM Friedmann background with T0, N_eff (one 0.06 eV neutrino), "
                          "Ω_m = ω_m/h² and Ω_Λ = 1 − Ω_m − Ω_r. h is solved from the named FSOT leaf instead of being a separate closed "
                          "form; Ω_m and Ω_Λ then follow. No new parameter."),
        "sources": _ROUTE_SOURCES,
        "new": {("H0", "planck_2018_lcdm"): r["H0"], ("H0", "h0dn_2026_local"): r["H0"],
                ("Omega_m", "ttteee_lowE_lensing"): r["Omega_m"], ("Omega_L", "ttteee_lowE_lensing"): r["Omega_L_flat"]},
        "notes": [f"{r['how']}: H0 = {r['H0']:.3f}, Ω_m = {r['Omega_m']:.5f}, Ω_Λ = {r['Omega_L_flat']:.5f}, Age = {r['age_gyr']:.4f} Gyr, "
                  f"100θ* = {r['theta_star_100']:.5f}"],
    }


def cosmo_age_route(seeds, meas, side_z):
    """h from FSOT's own Age leaf and physical densities; Ω_m, Ω_Λ follow."""
    return _route_candidate(seeds, "Age route", "cosmo-age-route",
                            "Cosmology route D: H0 from FSOT's Age leaf and physical densities (Ω_m, Ω_Λ follow)")


def cosmo_acoustic_route(seeds, meas, side_z):
    """h from FSOT's θ* and r* leaves (how Planck gets H0); Ω_m, Ω_Λ follow."""
    return _route_candidate(seeds, "acoustic route", "cosmo-acoustic-route",
                            "Cosmology route E: H0 from FSOT's θ* and r* leaves and physical densities (Ω_m, Ω_Λ follow)")


def cosmo_flat_lambda(seeds, meas, side_z):
    """Keep every FSOT leaf; derive Ω_Λ = 1 − Ω_m − Ω_r (flat, Planck's base model) instead of S_quant/e + γ²."""
    er = early_routes(seeds)
    h = seeds["H0"] / 100
    ol = 1 - seeds["Omega_m"] - er["omega_rad"] / h / h
    return {
        "id": "cosmo-flat-lambda",
        "title": "Cosmology F: Ω_Λ from flatness, 1 − Ω_m − Ω_r, with FSOT's Ω_m and H0",
        "miss": ["Omega_L"],
        "fsot_now": f"Ω_Λ = S_quant/e + γ² = {seeds['Omega_L']:.5f} and Ω_m = C_eff·C·ln π are separate leaves; Ω_m + Ω_Λ = "
                    f"{seeds['Omega_L'] + seeds['Omega_m']:.5f}, so together they imply Ω_K ≈ {1 - seeds['Omega_L'] - seeds['Omega_m']:+.4f} "
                    "in a model Planck fits as flat.",
        "missing_piece": "Planck's base model is flat (Ω_K = 0): Ω_Λ = 1 − Ω_m − Ω_r, with Ω_r from T0 and N_eff. No new parameter.",
        "sources": ["planck2018-vi-table2"],
        "new": {("Omega_L", "ttteee_lowE_lensing"): ol},
        "notes": [f"Ω_r = {er['omega_rad'] / h / h:.3e}; Ω_Λ = {ol:.5f}"],
    }


CANDIDATES = [cosmo_age_route, cosmo_acoustic_route, cosmo_flat_lambda]


def vud_branch(seeds, meas, side_z):
    A = SOURCES["antusch-maurer-2013-table1"]
    N = SOURCES["pdg2026-vud-neutron"]
    lam = seeds["lambda"]
    vud = seeds["Vud"]
    m = meas[("Vud", "pdg_2026_magnitude")]
    ratio = A["theta12_mz"] / A["theta12_10tev"]
    # FSOT's λ read as θ12^q at 10 TeV and run to MZ with the printed ratio; the rest of the row is unchanged
    vud_run = vud * math.cos(math.asin(lam) * ratio) / math.cos(math.asin(lam))
    zf = lambda v: side_z(v, m["value_real"], m["unc_plus"], m["unc_minus"])
    return {
        "fsot_now": f"|V_ud| = {vud:.6f} from FSOT's λ = {lam:.6f} (unitary row); z = {zf(vud):+.2f} against PDG 2026 {m['value_text']} "
                    f"(toe-data #{m['id']}, superallowed β decay).",
        "high_scale_reading": {
            "what": "Read FSOT's λ as the Cabibbo angle at a high scale (up to 10 TeV) and run it to MZ with the printed SM values "
                    "(Antusch & Maurer 2013, Table 1: θ12^q = 0.22736 at 10 TeV, 0.22735 at MZ).",
            "printed_ratio_theta12_MZ_over_10TeV": ratio, "vud_after": vud_run, "z_after": zf(vud_run), "delta_z": zf(vud_run) - zf(vud),
            "verdict": "No effect: θ12^q changes by 1 part in 2×10⁵ between MZ and 10 TeV and is untouched by SUSY threshold corrections "
                       "(their eq. 23). No tree-level or high-scale reading can move |V_ud| by the 2σ needed. Branch closed with a derived null.",
        },
        "radiative": "The superallowed extraction already contains Δ_R^V and δ_NS; adding them to FSOT's value would double count.",
        "other_printed_routes": [{"route": r[0], "value": r[1], "unc_total": r[2], "z": (vud - r[1]) / r[2]} for r in N["rows"]],
        "reading": "FSOT's |V_ud| is inside 1σ of both neutron-decay determinations PDG 2026 prints (eqs. 67.7, 67.8) and of the 2018 "
                   "superallowed value PDG quotes. The 2σ miss is against the 2026 superallowed value after the nuclear-structure (δ_NS) "
                   "shift. These are side-by-side context rows, not a dial change; the dial stays the PDG 2026 magnitude.",
        "sources": ["antusch-maurer-2013-table1", "pdg2026-vud-neutron"],
    }


def theta23_branch(seeds, meas, side_z):
    A = SOURCES["antusch2003-eq10"]
    M = SOURCES["antusch-maurer-2013-table1"]
    m = meas[("sin2_23", "with_SK_NO")]
    s2 = seeds["pmns"]["sin2_23"]
    th23 = math.asin(math.sqrt(s2))
    s12 = seeds["pmns"]["sin2_12"]
    d21 = seeds["dm2_21"]
    d32 = seeds["dm2_31_abs"]  # read as Δm²32 (approved reading)
    d31 = d32 + d21
    sum_max = 0.12  # toe-data #413: Σm_ν < 0.12 eV (Planck+BAO, upper-limit row)
    m1 = K.solve(lambda x: x + math.sqrt(x * x + d21) + math.sqrt(x * x + d31) - sum_max, 0.0, 0.05, 1e-13)
    m2, m3 = math.sqrt(m1 * m1 + d21), math.sqrt(m1 * m1 + d31)
    zeta = d21 / d32
    bracket = ((1 - s12) * (m2 + m3) ** 2 + s12 * (m1 + m3) ** 2 / (1 + zeta)) / d32  # phases 0 maximise it
    ytau = M["ytau_10tev"]
    rate = abs(A["C_SM"]) * ytau ** 2 / (32 * math.pi ** 2) * math.sin(2 * th23) * bracket
    t = math.log(1e4 / 91.1876)
    dth = rate * t
    ds2 = math.sin(2 * th23) * dth
    return {
        "fsot_now": f"sin²θ23 = ψ_con·e/π = {s2:.5f}; z = {side_z(s2, m['value_real'], m['unc_plus'], m['unc_minus']):+.2f} "
                    f"against NuFIT 6.1 {m['value_text']} (NO, toe-data #{m['id']}).",
        "running_bound": {
            "what": "Largest SM running of θ23 between MZ and 10 TeV from eq. (10) of Antusch et al. 2003 (C = −3/2), with the phases set "
                    "to maximise it, FSOT's own splittings (Δm²21 and Δm²32 under the approved reading), the lightest mass at the largest "
                    "value Σm_ν < 0.12 eV (toe-data #413) allows, and yτ at its printed 10 TeV value (the top of the printed range).",
            "m1_max_eV": m1, "m2_eV": m2, "m3_eV": m3, "bracket": bracket, "ytau": ytau, "ln_mu_ratio": t,
            "max_delta_theta23_rad": dth, "max_delta_sin2_theta23": ds2, "needed_delta_sin2_theta23": m["value_real"] - s2,
            "max_z_change": ds2 / m["unc_minus"],
            "verdict": "SM running cannot close it. Running to a higher scale needs yτ above 10 TeV (not printed by the source) and a scale "
                       "FSOT does not state; an MSSM reading needs tan β, which no source prints for FSOT. Branch stopped; those are the "
                       "missing values.",
        },
        "octant": "Against NuFIT 6.1's inverted-ordering column (sin²θ23 = 0.550, upper octant) FSOT's value is at −0.19σ (test row "
                  "pmns-inverted-ordering). The miss is an octant/ordering question in the data, not a missing correction; the dial stays NO.",
        "msw": "Matter effects are modelled inside NuFIT's fit; adding them would double count.",
        "sources": ["antusch2003-eq10", "antusch-maurer-2013-table1"],
    }
