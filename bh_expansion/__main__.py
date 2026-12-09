"""Write or check reports/bh_expansion.{md,json}. HYPOTHESIS TEST, report-only: results never fail a run."""
from __future__ import annotations

import argparse
import json
import math
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))

import residuals as R  # noqa: E402

from bh_expansion import model as M  # noqa: E402
from bh_expansion import probes as P  # noqa: E402
from bh_expansion.sources import SOURCES  # noqa: E402
from fsot_refine.sources import SOURCES as FS  # noqa: E402

STATUS = "HYPOTHESIS TEST / PROPOSAL awaiting Damian's review (report-only; nothing stored, engine/freezes/rules untouched)"
FSOT_H0 = None  # read from the engine replay in build()
M_BH_CUT = 20.0  # M⊙, the black-hole formation threshold Croker et al. 2024 print ('m ≳ 20 M⊙')
BAO_BINS = [("bgs", "bao_bgs_dv", None), ("lrg1", "bao_lrg1_dm", "bao_lrg1_dh"), ("lrg2", "bao_lrg2_dm", "bao_lrg2_dh"),
            ("lrg3elg", "bao_lrg3elg_dm", "bao_lrg3elg_dh"), ("elg2", "bao_elg2_dm", "bao_elg2_dh"),
            ("qso", "bao_qso_dm", "bao_qso_dh"), ("lya", "bao_lya_dm", "bao_lya_dh")]
LENS_CONFIGS = [(zl, zs) for zl in (0.3, 0.5, 0.7) for zs in (1.0, 1.5, 2.0)]

# Printed H0 values from the literature used side by side (context only, not ledger rows). Each uncertainty keeps its label;
# components printed separately are scored separately, never combined.
CONTEXT = [
    {"row": "DESI DR2 eq. (20), DESI+BBN+θ*", "probe": "bao_bbn_theta", "value": 68.45, "parts": [("68% credible", 0.47, 0.47)], "src": "desi-dr2-eq14"},
    {"row": "DESI DR2 eq. (21), DESI+CMB", "probe": "bao_cmb", "value": 68.17, "parts": [("68% credible", 0.28, 0.28)], "src": "desi-dr2-eq14"},
    {"row": "Planck 2018 VI Table 2, +BAO", "probe": "bao_cmb", "value": 67.66, "parts": [("68%", 0.42, 0.42)], "src": "planck2018-vi-table2"},
    {"row": "SH0ES (Riess et al. 2022)", "probe": "local_ladder", "value": 73.04, "parts": [("total incl. systematics", 1.04, 1.04)], "src": "riess2022"},
    {"row": "CCHP TRGB HST+JWST (Freedman et al. 2025)", "probe": "local_ladder", "value": 70.39,
     "parts": [("stat", 1.22, 1.22), ("sys", 1.33, 1.33), ("σ_SN", 0.70, 0.70)], "src": "freedman2025"},
    {"row": "CCHP TRGB JWST only", "probe": "local_ladder", "value": 68.81, "parts": [("stat", 1.79, 1.79), ("sys", 1.32, 1.32)], "src": "freedman2025"},
    {"row": "CCHP JAGB JWST only", "probe": "local_ladder", "value": 67.80, "parts": [("stat", 2.17, 2.17), ("sys", 1.64, 1.64)], "src": "freedman2025"},
    {"row": "Megamaser Cosmology Project (Pesce et al. 2020)", "probe": "masers", "value": 73.9, "parts": [("1σ", 3.0, 3.0)], "src": "pesce2020"},
    {"row": "GW170817 standard siren (Abbott et al. 2017)", "probe": "siren", "value": 70.0, "parts": [("68% credible", 12.0, 8.0)], "src": "abbott2017"},
    {"row": "TDCOSMO 2025 + Pantheon+ Ω_m", "probe": "lensing", "value": 71.6, "parts": [("68%", 3.9, 3.3)], "src": "tdcosmo2025"},
]
LEDGER_PROBE = {"planck_2018_lcdm": "cmb", "h0dn_2026_local": "local_ladder", "h0dn_quoted_early": "cmb",
                "desi_dr2_bbn_bao": "bao_bbn", "planck_2018_lensing_bao": "bao_bbn",
                # ledger rows added Dec 9, 2026 (Damian, 3:45 PM EST); probe mapping only, no change to the hypothesis logic
                "tdcosmo_2025_flat_lcdm": "lensing", "h0licow_xiii_2020_flat_lcdm": "lensing", "mcp_2020_fiducial": "masers",
                "gw170817_bright_siren": "siren", "gwtc3_spectral_with_gw170817": "siren", "gwtc3_galaxy_catalog_gladeplus": "siren"}
PROBE_NOTE = {
    "cmb": "flat-ΛCDM fit to the acoustic angle θ* with Planck ω_b, ω_c (z ≈ 1090)",
    "bao_bbn": "flat-ΛCDM fit of (Ω_m, H0) to DESI DR2 BAO, ω_b from BBN (0.02218), z 0.3-2.3",
    "bao_bbn_theta": "as bao_bbn plus θ*",
    "bao_cmb": "flat-ΛCDM fit of (ω_c, H0) to DESI DR2 BAO + θ* + Planck ω_c prior (an approximation of the full CMB likelihood)",
    "local_ladder": "kinematic Hubble-flow fit (q0 = −0.55, j0 = 1) at the Pantheon+SH0ES Hubble-flow redshifts (z 0.023-0.15)",
    "masers": "kinematic fit at z 0.01-0.035 (maser galaxy range)",
    "siren": "kinematic fit at z = 0.01",
    "lensing": "flat-ΛCDM time-delay distance, Ω_m from a supernova shape fit; range over 9 lens/source redshift pairs",
}


def _bins(conn):
    meas = {r[0]: (r[1], r[2]) for r in conn.execute(
        "SELECT observable_id, value_real, unc_plus FROM measurement WHERE id BETWEEN 439 AND 451")}
    T = SOURCES["desi-dr2-table4"]
    out = []
    for key, a, b in BAO_BINS:
        if b is None:
            out.append({"z": T["zeff"][key], "kind": "dv", "val": (meas[a][0],), "err": (meas[a][1],)})
        else:
            out.append({"z": T["zeff"][key], "kind": "dmdh", "val": (meas[a][0], meas[b][0]), "err": (meas[a][1], meas[b][1]),
                        "r": T["r_mh"][key]})
    return out


def _mock_bins(bins, vec):
    out = []
    for b, v in zip(bins, vec):
        nb = dict(b)
        nb["val"] = v
        out.append(nb)
    return out


def predict(c, early, bins, rd_true, theta, pan_hf_z, pan_all_z):
    """Per-probe H0 that each standard analysis would report in cosmology c (a BHCosmo or ΛCDM-like object with e2/h)."""
    mock = _mock_bins(bins, P.bao_vector(c.e2, rd_true, bins))
    wb_bbn = SOURCES["desi-dr2-eq14"]["wb_bbn"]
    pl = FS["planck2018-vi-table2"]
    cmb_h = 100 * M.K.solve(lambda h: P.LCDM(early, pl["wb"] + pl["wc"], h).dm_star() - c.dm_target, 0.55, 0.85)
    om_sn = P.sn_omega_m(c.e2, pan_all_z, early)
    lens = P.lensing_h0(c.e2, om_sn, LENS_CONFIGS)
    lh = sorted(x["H0"] for x in lens)
    return {
        "H0_true": 100 * c.h,
        "cmb": cmb_h,
        "bao_bbn": P.fit_bao(early, mock, wb_bbn)["H0"],
        "bao_bbn_theta": P.fit_bao(early, mock, wb_bbn, theta=theta)["H0"],
        "bao_cmb": P.fit_bao(early, mock, pl["wb"], theta=theta, wc_prior=(pl["wc"], 0.0012))["H0"],
        "local_ladder": P.local_h0(c.e2, pan_hf_z),
        "masers": P.local_h0(c.e2, [0.01 + 0.001 * i for i in range(26)]),
        "siren": P.local_h0(c.e2, [0.01]),
        "lensing": lh[len(lh) // 2], "lensing_min": lh[0], "lensing_max": lh[-1], "sn_Omega_m": om_sn,
    }


def cpl_fit(c, zmax=2.5, n=60):
    """CMB-anchored CPL: ω_m fixed to the early value, ω_DE0 by flatness; least squares on E²(z) relative error."""
    e = c.e
    wde0 = c.h ** 2 - e.wm - e.wr
    zs = [zmax * i / n for i in range(n + 1)]
    tgt = [c.e2(z) for z in zs]

    def cost(p):
        w0, wa = p
        s = 0.0
        for z, t in zip(zs, tgt):
            a = 1 / (1 + z)
            f = a ** (-3 * (1 + w0 + wa)) * math.exp(-3 * wa * (1 - a))
            m = e.wm * (1 + z) ** 3 + e.wr * (1 + z) ** 4 + wde0 * f
            s += ((m - t) / t) ** 2
        return s
    p, v = P.nelder_mead(cost, [-1.0, 0.0], [0.05, 0.1], tol=1e-16, maxit=2000)
    return {"w0": p[0], "wa": p[1], "rms_rel_E2": math.sqrt(v / (n + 1))}


def _side(pred, val, up, dn):
    return R.side_z(pred, val, up, dn)


def build():
    conn = sqlite3.connect(ROOT / "toe.sqlite")
    pl = FS["planck2018-vi-table2"]
    early = M.Early(pl["wb"], pl["wc"], pl["t0"], pl["neff"], pl["z_star"])
    dm_target = pl["r_star"] / (pl["theta_star_100"] / 100)
    rd_true = P.r_drag(pl["wb"] + pl["wc"], pl["wb"], early.wnu)
    theta = (dm_target / rd_true, pl["theta_star_100_unc"] / pl["theta_star_100"])
    bins = _bins(conn)
    rows = P.pantheon_rows()
    h0_pan, pan_hf_z = P.pantheon_local_h0(rows)
    pan_all_z = sorted({float(r["zHD"]) for r in rows if r["IS_CALIBRATOR"] == "0" and float(r["zHD"]) > 0.01})

    # validation of the probe code on real data
    wb_bbn = SOURCES["desi-dr2-eq14"]["wb_bbn"]
    validation = {
        "bao_bbn": {"code": P.fit_bao(early, bins, wb_bbn), "printed": {"H0": 68.51, "Omega_m": 0.2977}},
        "bao_bbn_theta": {"code": P.fit_bao(early, bins, wb_bbn, theta=theta), "printed": {"H0": 68.45, "Omega_m": 0.2967}},
        "bao_cmb": {"code": P.fit_bao(early, bins, pl["wb"], theta=theta, wc_prior=(pl["wc"], 0.0012)), "printed": {"H0": 68.17, "Omega_m": 0.3027}},
        "local_ladder": {"code": {"H0": h0_pan, "n_rows": len(pan_hf_z)}, "printed": {"H0": 73.04, "note": "SH0ES with full covariance and calibrators; code uses MU_SH0ES diagonal errors"}},
        "cmb": {"code": {"H0": 100 * M.BHCosmo(early, M.psi_md14, 0.0, dm_target).h}, "printed": {"H0": 67.36}},
    }

    # derived Ξ (energy-conserving upper bound: all the mass of every star above 20 M⊙ becomes vacuum energy)
    xi_bounds = {"MD14 (Salpeter)": M.imf_mass_fraction_above(M_BH_CUT, "salpeter"),
                 "MF17 (Kroupa)": M.imf_mass_fraction_above(M_BH_CUT, "kroupa")}
    xi_ceiling_8 = {"MD14 (Salpeter)": M.imf_mass_fraction_above(8.0, "salpeter"), "MF17 (Kroupa)": M.imf_mass_fraction_above(8.0, "kroupa")}
    moments = {k: dict(zip(("int_psi_dt", "int_psi_1pz3_dt"), M.sfr_moments(early, f))) for k, f in M.SFRD.items()}
    smbh = {}
    for k, mo in moments.items():
        boost = mo["int_psi_1pz3_dt"] / mo["int_psi_dt"]
        smbh[k] = {"mean_(1+z)^3_weight": boost,
                   "Omega_DE_from_SMBH_local_density": SOURCES["lacy2024"]["rho_smbh_local"] * boost / M.RHO_C100 / 0.6736 ** 2,
                   "Omega_DE_from_SMBH_GWB_density": SOURCES["lacy2024"]["rho_smbh_gwb"] * boost / M.RHO_C100 / 0.6736 ** 2}

    scen = []
    base = M.BHCosmo(early, M.psi_md14, 0.0, dm_target)
    specs = [("ΛCDM (no black-hole energy)", "baseline", M.psi_md14, 0.0, False, "MD14 (Salpeter)")]
    for k, f in M.SFRD.items():
        specs.append((f"Ξ = IMF bound, {k}", "derived (upper bound)", f, xi_bounds[k], False, k))
    for k, f in M.SFRD.items():
        specs.append((f"Ξ fitted so black holes are all of dark energy, {k}", "FIT (1 parameter, to θ*)", f, 0.0, True, k))
    for name, kind, f, xi, allde, sk in specs:
        c = base if (xi == 0.0 and not allde) else M.BHCosmo(early, f, xi, dm_target, xi_all=allde)
        pr = predict(c, early, bins, rd_true, theta, pan_hf_z, pan_all_z)
        scen.append({"name": name, "kind": kind, "sfrd": sk, "Xi": c.xi, "Xi_over_IMF_bound": c.xi / xi_bounds[sk] if xi_bounds[sk] else None,
                     "H0_true": 100 * c.h, "Omega_BH0": c.omega_bh0(), "Omega_DE0": c.omega_de0(),
                     "BH_share_of_DE": c.omega_bh0() / c.omega_de0(), "baryon_survival": c.baryon_survival(),
                     "Omega_b_today_h70": early.wb * c.baryon_survival() / c.h ** 2 * (c.h / 0.7),
                     "w_eff": {str(z): c.w_eff(z) for z in (0.0, 0.5, 1.0, 1.5, 2.0)}, "cpl": cpl_fit(c), "predictions": pr})

    # z_form sensitivity for the derived bound (MD14)
    zform = [{"z_form": zf, "H0_true": 100 * M.BHCosmo(early, M.psi_md14, xi_bounds["MD14 (Salpeter)"], dm_target, z_form=zf).h}
             for zf in (10.0, 20.0, 30.0)]

    # what is required: Ξ that would make the true (local) H0 hit each target
    def xi_for(target, f):
        def g(xi):
            return 100 * M.BHCosmo(early, f, xi, dm_target).h - target
        lo, hi = 0.0, 40.0
        if g(hi) < 0:
            return None
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            if g(mid) > 0:
                hi = mid
            else:
                lo = mid
        return 0.5 * (lo + hi)
    fsot_h0 = _fsot_h0()
    required = []
    for label, tgt in (("FSOT H0 leaf", fsot_h0), ("DESI DR2 BAO+BBN (ledger #411)", 68.51), ("SH0ES 2022", 73.04),
                       ("H0DN 2026 local (ledger #409)", 73.50)):
        xi = xi_for(tgt, M.psi_md14)
        row = {"target": label, "H0": tgt, "Xi_MD14": xi}
        if xi is not None:
            c = M.BHCosmo(early, M.psi_md14, xi, dm_target)
            row |= {"Xi_over_IMF_bound": xi / xi_bounds["MD14 (Salpeter)"], "baryon_survival": c.baryon_survival(),
                    "Omega_Lambda_residual": c.wl / c.h ** 2, "BH_share_of_DE": c.omega_bh0() / c.omega_de0()}
        required.append(row)

    # side-by-side table against every H0 row (ledger + context)
    table = []
    for r in conn.execute("SELECT id, variant, value_text, value_real, unc_plus, unc_minus, confidence, use_for_dial FROM measurement "
                          "WHERE observable_id = 'H0' AND limit_kind IS NULL ORDER BY id"):
        mid, var, vt, v, up, dn, conf, dial = r
        probe = LEDGER_PROBE.get(var)
        table.append({"row": f"#{mid} {var}", "ledger": True, "dial": bool(dial), "probe": probe, "measured": vt, "value": v,
                      "parts": [(conf, up, dn)]})
    for cx in CONTEXT:
        table.append({"row": cx["row"], "ledger": False, "dial": False, "probe": cx["probe"],
                      "measured": f"{cx['value']} " + " ".join(f"(+{a}/−{b} {lab})" if a != b else f"± {a} ({lab})" for lab, a, b in cx["parts"]),
                      "value": cx["value"], "parts": cx["parts"], "source": cx["src"]})
    for t in table:
        t["predicted"] = {}
        t["z"] = {}
        for s in scen:
            pv = s["predictions"][t["probe"]]
            t["predicted"][s["name"]] = pv
            t["z"][s["name"]] = {lab: _side(pv, t["value"], up, dn) for lab, up, dn in t["parts"]}
        t["z_fsot_leaf"] = {lab: _side(fsot_h0, t["value"], up, dn) for lab, up, dn in t["parts"]}

    spread = []
    for s in scen:
        p = s["predictions"]
        spread.append({"name": s["name"], "local_minus_cmb": p["local_ladder"] - p["cmb"], "bao_bbn_minus_cmb": p["bao_bbn"] - p["cmb"],
                       "ordering": " > ".join(k for k, _ in sorted(((k, p[k]) for k in ("cmb", "bao_bbn", "bao_cmb", "local_ladder", "lensing")),
                                                                    key=lambda kv: -kv[1]))})
    observed_spread = {"H0DN_local_minus_Planck": 73.50 - 67.36, "DESI_BAO_BBN_minus_Planck": 68.51 - 67.36,
                       "ordering_observed": "local_ladder (73.5) > lensing (71.6) > bao_bbn (68.5) > bao_cmb (68.2) > cmb (67.4)"}

    # w0/wa context: DESI DR2 Table V rows (vendor TSV, not ledger rows)
    desi_w = [("DESI+CMB+Pantheon+", -0.838, 0.055, 0.055, -0.62, 0.22, 0.19), ("DESI+CMB+Union3", -0.667, 0.088, 0.088, -1.09, 0.31, 0.27),
              ("DESI+CMB+DESY5", -0.752, 0.057, 0.057, -0.86, 0.23, 0.20), ("DESI+CMB", -0.42, 0.21, 0.21, -1.75, 0.58, 0.58)]
    wtab = []
    for name, w0, w0u, w0d, wa, wau, wad in desi_w:
        row = {"dataset": name, "w0": w0, "wa": wa, "per_scenario": {}}
        for s in scen:
            row["per_scenario"][s["name"]] = {"z_w0": _side(s["cpl"]["w0"], w0, w0u, w0d), "z_wa": _side(s["cpl"]["wa"], wa, wau, wad)}
        wtab.append(row)

    dip = P.pantheon_dipole(rows)
    mig = (280.0, -15.0)
    cmbd = (SOURCES["planck2018-i"]["l"], SOURCES["planck2018-i"]["b"])
    dip["sep_from_Migkas2021_deg"] = P.angsep(dip["direction_higher_H_l_deg"], dip["direction_higher_H_b_deg"], *mig)
    dip["sep_from_CMB_dipole_deg"] = P.angsep(dip["direction_higher_H_l_deg"], dip["direction_higher_H_b_deg"], *cmbd)
    dip05 = P.pantheon_dipole(rows, zmin=0.01, zmax=0.05, hf_only=False)
    direction = {
        "model_prediction": "isotropic: the black-hole vacuum energy enters Friedmann's equations as a spatial average (Croker & Weiner "
                            "2019), so the model predicts no H0 dipole beyond our own motion. If the energy instead stayed where the "
                            "black holes are, the local fractional change would be about ½·Ω_BH·δ_BH (δ_BH the local black-hole "
                            "over-density on the probed scale); no published δ_BH map is used, so only the bound ½·Ω_BH is given.",
        "half_Omega_BH_bound": {s["name"]: 0.5 * s["Omega_BH0"] for s in scen},
        "pantheon_hubble_flow_dipole": dip, "pantheon_z_0.01_0.05_dipole": dip05,
        "published": ["migkas2021", "sorrenti2023"],
    }

    fsot = _fsot_terms(fsot_h0, required, xi_bounds)
    return {
        "title": "Black-hole energy feeding expansion: H0 per probe (hypothesis test)",
        "status": STATUS,
        "hypothesis": "Damian (Dec 9, 2026): energy falling into black holes changes form and is distributed into the expansion; "
                      "that is why H0 depends on the observable and the tool.",
        "literature": [{"status": a, "summary": b, "sources": c} for a, b, c in LITERATURE],
        "equations": EQUATIONS,
        "verdict": VERDICT,
        "inputs": {"planck": {k: pl[k] for k in ("wb", "wc", "t0", "neff", "z_star", "r_star", "theta_star_100")},
                   "D_M_star_target_mpc": dm_target, "r_d_true_mpc": rd_true, "omega_nu": early.wnu, "rho_crit_100_Msun_Mpc3": M.RHO_C100,
                   "M_BH_cut_Msun": M_BH_CUT, "Xi_IMF_bound": xi_bounds, "Xi_ceiling_all_stars_above_8Msun": xi_ceiling_8,
                   "sfr_moments": moments, "smbh_channel": smbh},
        "validation": validation,
        "scenarios": scen,
        "z_form_sensitivity_MD14_bound": zform,
        "required": required,
        "h0_table": table,
        "spread": spread, "observed_spread": observed_spread,
        "w0wa": wtab,
        "direction": direction,
        "fsot": fsot,
        "sources": SOURCES,
    }


def _engine():
    """The pinned FSOT-2.1-Lean engine (sha256 checked against fsot_refine's pin)."""
    import hashlib
    from fsot_refine.__main__ import PIN
    vend = ROOT / "engine" / "FSOT-2.1-Lean" / "vendor"
    sha = hashlib.sha256((vend / "fsot_compute.py").read_bytes()).hexdigest()
    if sha != PIN:
        raise SystemExit(f"engine pin mismatch {sha}")
    if str(vend) not in sys.path:
        sys.path.insert(0, str(vend))
    import fsot_compute as F
    return F


def _fsot_h0():
    F = _engine()
    return float(100 * (1 + F.S_COSM * F.A_BLEED / F.A_IN))


def _fsot_terms(fsot_h0, required, xi_bounds):
    F = _engine()
    terms = {"A_bleed/A_in": float(F.A_BLEED / F.A_IN), "|S_cosm|·A_bleed/A_in": float(abs(F.S_COSM) * F.A_BLEED / F.A_IN),
             "Poof": float(F.POOF), "suction": float(F.SUCTION), "P_base": float(F.P_BASE), "C_cosm": float(F.C_COSM)}
    xi_fsot = next(r for r in required if r["target"] == "FSOT H0 leaf")
    return {
        "H0_leaf": fsot_h0, "H0_leaf_formula": "100·(1 + S_cosm·A_bleed/A_in)",
        "reading": "FSOT's H0 leaf is one number. In this model one number is the TRUE (local) expansion rate, and the CMB-ΛCDM "
                   "inference stays at Planck's value. So FSOT's leaf, read through the model, says black holes supply the share of "
                   "dark energy listed under 'required' for the FSOT target.",
        "required_Xi_for_leaf": xi_fsot,
        "candidate_terms": terms,
        "verdict": "No FSOT term is forced to equal Ξ or the black-hole share of dark energy; matching one after seeing the "
                   "required value would be selection, not derivation. A_bleed ('bleed') has no defined link to black-hole mass "
                   "conversion in the engine (A_bleed = sin(π/e)·φ/√2), so it is listed, not used.",
    }


LITERATURE = [
    ("Established", "Black holes exist across ~10 decades of mass; Kerr fits short-timescale data. The cosmic star-formation rate "
     "density is measured to z ~ 8 (MD14, MF17). Energy-momentum is covariantly conserved; an exchange term between species is "
     "standard (interacting dark-sector models). Supermassive black holes hold only ~10^6 M⊙ Mpc⁻³ (Lacy et al. 2024).", ["md14", "mf17", "lacy2024"]),
    ("Proposed", "Croker & Weiner (2019): bound relativistic material contributes to Friedmann's equations with its pressure; "
     "vacuum-interior black holes act as a dark-energy species. Farrah et al. (2023): SMBHs in red ellipticals grew by k = 3.11 "
     "+1.19 −1.33 (90%), k = 0 excluded at 99.98%; with k = 3 black holes from star formation could give Ω_Λ (with a free high-z "
     "SFRD slope, Pop III IMF and accretion). Croker et al. (2024): fit Ξ = 1.39 to DESI DR1 BAO+BBN assuming all dark energy is "
     "black holes, H0 = 69.94 ± 0.81, 30% of baryons consumed. Ahlen et al. (2025): the same conversion relaxes DESI DR2's "
     "neutrino-mass bound.", ["croker-weiner2019", "farrah2023", "croker2024", "ahlen2025"]),
    ("Contested", "Andrae & El-Badry (2023): with k = 3 Gaia BH1/BH2 would have formed below 2.2 M⊙ (combined probability both above "
     "the TOV limit 6.9%). Rodriguez (2023): NGC 3201 black holes and missing IMBHs disfavour k = 3. Amendola et al. (2024): LVK "
     "mergers give k < 2.1 (2σ, log-uniform delays) or k < 1.1 (CCBH-corrected). Lacy et al. (2024): SMBH accretion history gives "
     "0 < k ≲ 2 unless the GWB-based SMBH density (7.4e6) is adopted. Lei et al. (2024): JWST AGN in early-type hosts give "
     "k = −0.03 ± 1.334 (68%), >2σ from k = 3.", ["andrae-elbadry2023", "rodriguez2023", "amendola2024", "lacy2024", "lei2024"]),
    ("Direction", "Migkas et al. (2021): apparent 9% H0 variation toward (l, b) ∼ (280°, −15°), >5σ, possibly a ∼900 km/s bulk "
     "flow. Sorrenti et al. (2023): the Pantheon+ dipole amplitude roughly matches the CMB dipole but its direction differs at "
     "slightly more than 3σ; not significant for z_cut ≳ 0.05.", ["migkas2021", "sorrenti2023"]),
]


VERDICT = [
    "Derived (no free parameter): with the measured star-formation history, a published IMF and every star above 20 M⊙ turned "
    "entirely into vacuum energy (an upper bound), black holes supply about 2% of dark energy and raise the true H0 by about 0.06 "
    "km/s/Mpc. That is 1% of the observed local-minus-CMB gap of 6.1. The hypothesis in this form does not explain the Hubble tension.",
    "Ordering: in the all-dark-energy fit the predicted order is local > lensing > BAO+CMB > BAO+BBN > CMB, the observed order "
    "except that DESI's BAO+BBN (68.51) sits above its BAO+CMB (68.17). The reason is the one Damian gave: the CMB-ΛCDM inference "
    "never sees energy that appeared after z ≈ 20, while local probes measure today's rate. In the derived case the shifts "
    "(≤ 0.1 km/s/Mpc) are smaller than the probe pipelines' own ±0.15 offsets, so no ordering is predicted there.",
    "If Ξ is instead FIT so black holes are all of dark energy (Croker et al. 2024's assumption), the true H0 is 70.4-70.7, BAO+BBN "
    "comes out 68.1-68.2 (DESI 68.51 ± 0.58), lensing 70.3-70.6 and CCHP TRGB is matched, but it needs 52-56× the IMF ceiling and "
    "consumes 53-56% of all baryons, leaving Ω_b h70 ≈ 0.020-0.021, below Macquart et al.'s 95% range (0.026-0.072), and the local "
    "ladder (H0DN 73.50 ± 0.81) is still missed by 3.6-3.9σ.",
    "Reaching SH0ES (73.04) needs Ξ ≈ 7.5 (≈100× the IMF ceiling), 98% of baryons converted and a negative leftover Λ; H0DN's 73.50 "
    "would need more baryons than exist. Energy conservation therefore caps how much of the tension black-hole conversion can carry.",
    "w0/wa: the derived bound is indistinguishable from ΛCDM (w0 ≈ −1.000, wa ≈ −0.007). The all-dark-energy fit gives wa ≈ −0.42 "
    "to −0.48 (the sign DESI prefers) but w0 ≈ −0.98 to −0.99, still 2.6-4.2σ from the DESI+CMB+SN w0 values.",
    "Direction: the model predicts isotropy. Pantheon+ Hubble-flow SNe show no significant dipole here (0.85% ± 1.19%), consistent "
    "with that; the cluster anisotropy of Migkas et al. (9%) is far above the ½·Ω_BH ≈ 0.7% ceiling of the derived case, so if "
    "real it is not this mechanism.",
    "FSOT: read as the true expansion rate, FSOT's H0 leaf (68.445) needs black holes to supply ~40% of dark energy (Ξ ≈ 1.47, "
    "20× the IMF ceiling, 19% of baryons converted). The model says the CMB-ΛCDM inference stays at Planck's value whatever the "
    "true rate is, so to use this mechanism FSOT's single H0 leaf would have to be split into a true rate and a CMB-inferred rate.",
]


EQUATIONS = [
    "Continuity with exchange (energy conserved, form changes): ρ̇_b + 3Hρ_b = −Q, ρ̇_X + 3H(1+w)ρ_X = +Q, Q = Ξ ψ(t) a^−3",
    "Vacuum-like new form w = −1 ⇔ black-hole mass ∝ a^k with k = −3w = 3 (Farrah et al. 2023 fn. 3; Croker et al. 2024 eq. 7)",
    "ρ_BH(z) = Ξ ∫_z^{z_form} ψ(z') (1+z')³ dt',  Δρ_b,comoving(z) = −Ξ ∫_z^{z_form} ψ dt',  dt = dz/((1+z)H)",
    "H²(z) = (8πG/3)[ρ_b,early(1+z)³ − Δρ_b(z)(1+z)³ + ρ_c + ρ_γ + ρ_ν + ρ_BH(z) + ρ_Λ,res], flat",
    "h is set by the CMB acoustic angle with early physics untouched: D_M(z*) = r*/θ* (Planck 2018 printed r*, θ*)",
    "Ξ_IMF bound = ∫_{20}^{100} m φ(m) dm / ∫_{0.1}^{100} m φ(m) dm (all mass of every star above 20 M⊙ converted)",
    "Each probe's reported H0 = that probe's standard flat-ΛCDM (or kinematic) fit applied to the model's observables",
]


def _f(x, nd=2):
    return "—" if x is None else f"{x:+.{nd}f}" if isinstance(x, float) and abs(x) < 1e6 else str(x)


def render_md(d):
    sc = d["scenarios"]
    names = [s["name"] for s in sc]
    L = [f"# {d['title']}", "", f"**Status:** {d['status']}. Every number below is a hypothesis test and proposal awaiting "
         "Damian's review; nothing is stored as a prediction.", "", f"**Hypothesis.** {d['hypothesis']}", "",
         "## Verdict", ""]
    L += [f"- {v}" for v in d["verdict"]]
    L += ["", "## Literature (what is established, proposed, contested)", ""]
    L += [f"- **{x['status']}.** {x['summary']} [{', '.join(x['sources'])}]" for x in d["literature"]]
    L += ["", "## Equations", ""]
    L += [f"- {e}" for e in d["equations"]]
    inp = d["inputs"]
    L += ["", "## Is the coupling derived or free?", "",
          "- **k (how the converted energy dilutes): derived.** Energy conservation plus 'the new form is vacuum energy (w = −1)' gives "
          "k = 3 exactly. Any other form would dilute (k = −3w < 3) and feed expansion less, so w = −1 is the strongest case.",
          f"- **Ξ (how much mass becomes black hole per unit of star formation): not fixed by energy conservation.** Its physical "
          f"ceiling for stellar collapse is the IMF mass fraction above {inp['M_BH_cut_Msun']:.0f} M⊙ (whole star converted, no ejecta): "
          + ", ".join(f"{k}: {v:.4f}" for k, v in inp["Xi_IMF_bound"].items())
          + ". Taking every star above 8 M⊙ (an over-generous ceiling) gives "
          + ", ".join(f"{k}: {v:.4f}" for k, v in inp["Xi_ceiling_all_stars_above_8Msun"].items()) + ".",
          "- Croker et al. 2024 instead **fit** Ξ = 1.39 to DESI BAO assuming black holes are all of dark energy. The 'all of dark "
          "energy' rows below do the same with θ*, and are labelled FIT.",
          "", "Star-formation inputs (Planck background): " + "; ".join(
              f"{k}: ∫ψdt = {v['int_psi_dt']:.3e}, ∫ψ(1+z)³dt = {v['int_psi_1pz3_dt']:.3e} M⊙ Mpc⁻³" for k, v in inp["sfr_moments"].items()),
          "", "Supermassive black holes (accretion history ∝ SFRD, MD14 Fig. 15), local mass densities from Lacy et al. 2024: "
          + "; ".join(f"{k}: Ω_DE = {v['Omega_DE_from_SMBH_local_density']:.2e} (1.0e6 M⊙/Mpc³) or {v['Omega_DE_from_SMBH_GWB_density']:.2e} (7.4e6)"
                      for k, v in inp["smbh_channel"].items()) + " — negligible.", "",
          "## Scenarios", "",
          "| scenario | kind | Ξ | Ξ / IMF bound | true H0 | Ω_BH | BH share of DE | baryons left | Ω_b h70 today | CPL w0 | CPL wa |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for s in sc:
        L.append(f"| {s['name']} | {s['kind']} | {s['Xi']:.4f} | {s['Xi_over_IMF_bound']:.1f} | {s['H0_true']:.3f} | {s['Omega_BH0']:.4f} | "
                 f"{100*s['BH_share_of_DE']:.1f}% | {100*s['baryon_survival']:.1f}% | {s['Omega_b_today_h70']:.4f} | {s['cpl']['w0']:.4f} | {s['cpl']['wa']:+.4f} |")
    L += ["", "Baryon census check: Macquart et al. 2020 print Ω_b = 0.051 +0.021 −0.025 h70⁻¹ (95% confidence), so a surviving "
          "Ω_b h70 below 0.026 is outside their 95% range.", "",
          "z_form sensitivity (MD14 bound): " + ", ".join(f"z_form {r['z_form']:.0f}: H0 {r['H0_true']:.3f}" for r in d["z_form_sensitivity_MD14_bound"]), "",
          "## Probe code validated on the real data first", "", "| probe | code on real data | printed |", "|---|---|---|"]
    for k, v in d["validation"].items():
        c = v["code"]
        L.append(f"| {k} | H0 {c['H0']:.2f}" + (f", Ω_m {c['Omega_m']:.4f}" if "Omega_m" in c else "") + f" | H0 {v['printed']['H0']}"
                 + (f", Ω_m {v['printed']['Omega_m']}" if "Omega_m" in v["printed"] else "") + " |")
    L += ["", "## Predicted H0 per probe", "", "| probe | how it is analysed | " + " | ".join(names) + " |",
          "|---|---|" + "---:|" * len(names)]
    for k in ("H0_true", "cmb", "bao_bbn", "bao_bbn_theta", "bao_cmb", "lensing", "local_ladder", "masers", "siren"):
        L.append(f"| {k} | {PROBE_NOTE.get(k, 'the model expansion rate today')} | " + " | ".join(
            f"{s['predictions'][k]:.2f}" + (f" ({s['predictions']['lensing_min']:.2f}-{s['predictions']['lensing_max']:.2f})" if k == "lensing" else "")
            for s in sc) + " |")
    L += ["", "## Against every H0 row (z = (prediction − value)/(printed error on the side facing the prediction); components "
          "printed separately are scored separately)", "",
          "| row | ledger | probe | measured | FSOT leaf z | " + " | ".join(f"{n}: pred (z)" for n in names) + " |",
          "|---|---|---|---|---|" + "---|" * len(names)]
    for t in d["h0_table"]:
        zf = ", ".join(f"{lab}: {z:+.2f}" for lab, z in t["z_fsot_leaf"].items())
        cells = []
        for n in names:
            zz = ", ".join(f"{z:+.2f}" for z in t["z"][n].values())
            cells.append(f"{t['predicted'][n]:.2f} ({zz})")
        L.append(f"| {t['row']} | {'yes' if t['ledger'] else 'context'} | {t['probe']} | {t['measured']} | {zf} | " + " | ".join(cells) + " |")
    L += ["", "## Spread and ordering", "", f"Observed: local − Planck = {d['observed_spread']['H0DN_local_minus_Planck']:.2f}, DESI BAO+BBN − "
          f"Planck = {d['observed_spread']['DESI_BAO_BBN_minus_Planck']:.2f}; {d['observed_spread']['ordering_observed']}.", "",
          "| scenario | local − CMB | BAO+BBN − CMB | predicted ordering |", "|---|---:|---:|---|"]
    for s in d["spread"]:
        L.append(f"| {s['name']} | {s['local_minus_cmb']:+.2f} | {s['bao_bbn_minus_cmb']:+.2f} | {s['ordering']} |")
    L += ["", "## What would be required (Damian's method: adjust until it hits the target)", "",
          "| target | H0 | Ξ needed (MD14) | × IMF bound | baryons left | residual Ω_Λ | BH share of DE |", "|---|---:|---:|---:|---:|---:|---:|"]
    for r in d["required"]:
        if r["Xi_MD14"] is None:
            L.append(f"| {r['target']} | {r['H0']:.2f} | not reachable for Ξ ≤ 40 | | | | |")
        else:
            L.append(f"| {r['target']} | {r['H0']:.3f} | {r['Xi_MD14']:.3f} | {r['Xi_over_IMF_bound']:.1f} | {100*r['baryon_survival']:.1f}% | "
                     f"{r['Omega_Lambda_residual']:+.4f} | {100*r['BH_share_of_DE']:.1f}% |")
    L += ["", "## w0 / wa (DESI DR2 Table V rows, context only; w0 and wa are strongly correlated, so these single-number z's "
          "overstate independence)", "", "| dataset | w0 | wa | " + " | ".join(f"{n}: z_w0, z_wa" for n in names) + " |", "|---|---:|---:|" + "---|" * len(names)]
    for r in d["w0wa"]:
        L.append(f"| {r['dataset']} | {r['w0']} | {r['wa']} | " + " | ".join(
            f"{r['per_scenario'][n]['z_w0']:+.2f}, {r['per_scenario'][n]['z_wa']:+.2f}" for n in names) + " |")
    dr = d["direction"]
    dp, d5 = dr["pantheon_hubble_flow_dipole"], dr["pantheon_z_0.01_0.05_dipole"]
    L += ["", "## Direction", "", f"- Model: {dr['model_prediction']}",
          "- ½·Ω_BH bound per scenario: " + ", ".join(f"{k}: {100*v:.2f}%" for k, v in dr["half_Omega_BH_bound"].items()),
          f"- Pantheon+SH0ES Hubble-flow SNe ({dp['n_sne']} unique, z {dp['z_range'][0]}-{dp['z_range'][1]}, computed here with diagonal "
          f"errors only, not a published result): monopole H0 {dp['H0_monopole_kinematic']:.2f}; dipole δH/H = {100*dp['dipole_dH_over_H']:.2f}% ± "
          f"{100*dp['dipole_dH_over_H_err']:.2f}% toward (l, b) = ({dp['direction_higher_H_l_deg']:.0f}°, {dp['direction_higher_H_b_deg']:.0f}°), "
          f"{dp['sep_from_Migkas2021_deg']:.0f}° from Migkas et al.'s (280°, −15°) and {dp['sep_from_CMB_dipole_deg']:.0f}° from the CMB dipole.",
          f"- All Pantheon+ SNe at z 0.01-0.05 ({d5['n_sne']}): δH/H = {100*d5['dipole_dH_over_H']:.2f}% ± {100*d5['dipole_dH_over_H_err']:.2f}% toward "
          f"({d5['direction_higher_H_l_deg']:.0f}°, {d5['direction_higher_H_b_deg']:.0f}°).",
          "- Published: Migkas et al. 2021 report an apparent 9% H0 variation toward (l, b) ∼ (280° ± 35°, −15° ± 20°) at >5σ from "
          "clusters, possibly a ∼900 km/s bulk flow; Sorrenti et al. 2023 find the Pantheon+ dipole direction differs from the CMB "
          "dipole by slightly more than 3σ and is no longer significant for z_cut ≳ 0.05.", "",
          "## FSOT tie-in", "", f"- {d['fsot']['reading']}",
          f"- FSOT H0 leaf {d['fsot']['H0_leaf']:.3f} needs Ξ = {d['fsot']['required_Xi_for_leaf']['Xi_MD14']:.3f} with MD14 "
          f"({d['fsot']['required_Xi_for_leaf']['Xi_over_IMF_bound']:.1f}× the IMF bound).",
          "- Candidate FSOT terms (listed, not used): " + ", ".join(f"{k} = {v:.4f}" for k, v in d["fsot"]["candidate_terms"].items()),
          f"- {d['fsot']['verdict']}", "", "## Sources", ""]
    for k, s in d["sources"].items():
        L.append(f"- **{k}**: {s['cite']}. {s['url']}" + (f" (sha256 {s['sha256']})" if s.get("sha256") else ""))
    return "\n".join(L) + "\n"


def _round(o):
    if isinstance(o, float):
        return float(f"{o:.10g}")
    if isinstance(o, dict):
        return {str(k): _round(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_round(v) for v in o]
    return o


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    d = _round(build())
    js = json.dumps(d, ensure_ascii=False, indent=1) + "\n"
    md = render_md(d)
    jp, mp = ROOT / "reports" / "bh_expansion.json", ROOT / "reports" / "bh_expansion.md"
    if a.check:
        ok = jp.exists() and mp.exists() and jp.read_text(encoding="utf-8") == js and mp.read_text(encoding="utf-8") == md
        print("bh_expansion report current" if ok else "bh_expansion report stale: run python -m bh_expansion")
        return 0 if ok else 1
    jp.write_text(js, encoding="utf-8")
    mp.write_text(md, encoding="utf-8")
    print(f"wrote {jp} and {mp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
