"""Numbers for reports/fsot_rebuild.json. Heavy parts (look-elsewhere Monte Carlo, BAO chi^2) run here, not in CI tests.

Everything is a proposal awaiting Damian's review: no engine, ledger, rule, gate, tolerance, scoring, mapping or freeze is touched.
"""
from __future__ import annotations

import bisect
import json
import math
import random
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
import residuals as R  # noqa: E402

from fsot_rebuild.cosmo import Model, solve_h  # noqa: E402

ENGINE = ROOT / "engine" / "FSOT-2.1-Lean"
PIN = "aeb2adad6e80f487772c5df90a2e3dda71624ab831a6a83b94ab471ac9aac170"
V = ROOT / "vendor"
THETA_STAR = 1.04110e-2      # Planck 2018 VI Table 2, TT,TE,EE+lowE+lensing (printed 100θ* = 1.04110)
Z_STAR_PRINTED = 1089.92     # same column; the Hu-Sugiyama fit is rescaled to it (ratio to the fit at Planck's point)
PLANCK = (0.02237, 0.1200, 0.6736)
T0 = 2.7255
# look-elsewhere vocabulary and family: as in the FSOT data map section 5 (two-term engine expressions); random-constant
# null as in frb_flow/fsot_map.py (every vocabulary value replaced by a log-uniform random number over the same range)
VOCAB = ["POOF", "SUCTION", "CHAOS", "A_BLEED", "A_IN", "C_EFF", "B_IN", "P_VAR", "THETA_S", "ETA_EFF", "PSI_CON", "GAMMA_C",
         "OMEGA", "P_BASE", "P_NEW", "C_FACTOR", "K", "C_COSM", "S_COSM", "S_QUANT", "S_CHEM", "PI", "E", "PHI", "GAMMA", "G_CAT"]
POWERS = (-3, -2, -1, 1, 2, 3)
PREF = (1, 2, 3, 0.5, 1 / 3)


def family(vals):
    out = []
    for i, x in enumerate(vals):
        for p in POWERS:
            xp = x ** p
            out += [a * xp for a in PREF]
            for j in range(i + 1, len(vals)):
                for q in POWERS:
                    v = xp * vals[j] ** q
                    out += [a * v for a in PREF]
    return sorted(v for v in out if v > 0 and math.isfinite(v))


def count(fam, lo, hi):
    return bisect.bisect_right(fam, hi) - bisect.bisect_left(fam, lo)


def random_null(vals, lo, hi, n=200, seed=12):
    logs = [math.log(v) for v in vals]
    a, b = min(logs), max(logs)
    rng = random.Random(seed)
    ks = []
    for _ in range(n):
        ks.append(count(family([math.exp(rng.uniform(a, b)) for _ in vals]), lo, hi))
    return {"P_at_least_one_hit": sum(1 for k in ks if k) / n, "mean_hits": sum(ks) / n, "n_draws": n}


def le_window(fam, vals, lo, hi, n=200):
    return {"window": [lo, hi], "family_size": len(fam), "hits": count(fam, lo, hi), "random_constants": random_null(vals, lo, hi, n)}


def meas(conn, mid):
    v, up, dn, lk = conn.execute("SELECT value_real, unc_plus, unc_minus, limit_kind FROM measurement WHERE id=?", (mid,)).fetchone()
    return {"id": mid, "value": v, "up": up, "dn": dn, "limit": lk}


def z(pred, m):
    return R.side_z(pred, m["value"], m["up"], m["dn"])


def bao():
    rows = [l.split() for l in (V / "desi-dr2-bao" / "desi_gaussian_bao_ALL_GCcomb_mean.txt").read_text().splitlines() if l and not l.startswith("#")]
    cov = [[float(x) for x in l.split()] for l in (V / "desi-dr2-bao" / "desi_gaussian_bao_ALL_GCcomb_cov.txt").read_text().splitlines() if l.strip()]
    n = len(cov)
    M = [r[:] + [1.0 if i == j else 0.0 for j in range(n)] for i, r in enumerate(cov)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        pv = M[c][c]
        M[c] = [x / pv for x in M[c]]
        for r in range(n):
            if r != c:
                f = M[r][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    Ci = [r[n:] for r in M]

    def chi2(m):
        rd = m.r_drag()
        d = []
        for zz, v, q in rows:
            zz = float(zz)
            t = {"DV_over_rs": m.DV, "DM_over_rs": m.DM, "DH_over_rs": m.DH}[q](zz) / rd
            d.append(t - float(v))
        return sum(d[i] * Ci[i][j] * d[j] for i in range(n) for j in range(n))
    return chi2, len(rows)


class CMB:
    """h from the measured acoustic angle θ* for given physical densities and dark energy (r* is early physics: same for any w)."""
    def __init__(self):
        self.zhs_planck = Model(*PLANCK, t0=T0).z_star()

    def h(self, wb, wc, neff, w0=-1.0, wa=0.0, theta=THETA_STAR, n=2000):
        m = Model(wb, wc, 0.68, t0=T0, neff=neff)
        zs = Z_STAR_PRINTED * m.z_star() / self.zhs_planck
        rs = m.rs(zs)
        return solve_h(lambda h: rs / Model(wb, wc, h, t0=T0, neff=neff, w0=w0, wa=wa).DM(zs, n=n) - theta, 0.5, 0.99), rs, zs


def build():
    import hashlib
    sha = hashlib.sha256((ENGINE / "vendor" / "fsot_compute.py").read_bytes()).hexdigest()
    if sha != PIN:
        raise SystemExit("engine pin mismatch")
    F = R.engine_module(ENGINE)._engine()[0]
    import fsot_seed_flavor as SF
    f = lambda n: float(getattr(F, n))  # noqa: E731
    vals = [abs(f(n)) for n in VOCAB]
    fam = family(vals)
    conn = sqlite3.connect(ROOT / "toe.sqlite")
    M = {k: meas(conn, i) for k, i in {"H0_planck": 408, "H0_local": 409, "Omega_m": 405, "Omega_L": 407, "D_H": 419, "Y_p": 420,
                                         "Li7": 422, "Li7_lb": 5555, "Vud": 356, "Vus": 357, "omega_b": 399}.items()}
    refine = json.loads((ROOT / "reports" / "fsot_refine.json").read_text(encoding="utf-8"))
    base = {(b["observable_id"], b["variant"]): b["z"] for b in refine["baseline"]}
    total0 = sum(v * v for v in base.values())
    K = {"H0_planck": ("H0", "planck_2018_lcdm"), "H0_local": ("H0", "h0dn_2026_local"), "Omega_m": ("Omega_m", "ttteee_lowE_lensing"),
         "Omega_L": ("Omega_L", "ttteee_lowE_lensing"), "D_H": ("D_H", "pdg_2026_recommended"), "Y_p": ("Y_p", "pdg_2026_recommended"),
         "Li7": ("Li7_H", "pdg_2026_recommended"), "Vud": ("Vud", "pdg_2026_magnitude"), "Vus": ("Vus", "pdg_2026_magnitude")}

    def score(new):
        zz = dict(base)
        moved = []
        for k, (pred, mm) in new.items():
            znew = z(pred, mm)
            moved.append({"leaf": "|".join(K[k]), "measurement_id": mm["id"], "predicted": pred, "z_before": base[K[k]], "z_after": znew})
            zz[K[k]] = znew
        tot = sum(v * v for v in zz.values())
        return {"leaves_moved": moved, "sum_z2_before": total0, "sum_z2_after": tot, "delta_sum_z2": tot - total0,
                "inside_broken": [m["leaf"] for m in moved if abs(m["z_before"]) <= 1 < abs(m["z_after"])]}

    wb, wc = abs(f("S_COSM")) * (1 - f("S_CHEM")), (1 - f("S_CHEM")) * f("PHI") * f("A_IN")
    neff = 3 + 2 * f("POOF") * f("SUCTION")
    eta_leaf = f("POOF") ** 11 / (f("PI") * f("GAMMA"))
    w0 = -f("P_NEW") * f("PI") / f("G_CAT")
    wa = -(f("GAMMA") * f("E") * f("PHI") / f("PI"))
    grid = json.loads((V / "bbn-prymordial-rebuild" / "rebuild_grid.json").read_text())
    conv = grid["wb_leaf"]["Omegabh2_to_eta0b"]

    # ---- Target 1: one baryon density ----
    g = grid["wb_leaf"]
    t1 = {"id": "one-baryon-density", "target": 1,
          "reason": "η is the baryon-to-photon number ratio, fixed by the physical baryon density through a standard definition "
                    "(η = ω_b × PRyMordial's Omegabh2_to_eta0b). FSOT already has an h-free physical baryon density, the leaf |S_cosm|(1 − S_chem). "
                    "So η, and through standard BBN D/H, Y_p and Li-7, follow from that one number instead of from separate forms.",
          "omega_b_leaf": wb, "eta_from_leaf": wb * conv, "eta_leaf": eta_leaf, "eta_leaf_over_from_leaf_minus_1": eta_leaf / (wb * conv) - 1,
          "z_omega_b_vs_planck": z(wb, M["omega_b"]), "omega_m_sum": None, "bbn_primat": g, "bbn_nacreii": grid["wb_leaf_nacreii"],
          "score_primat": score({"D_H": (g["DH"], M["D_H"]), "Y_p": (g["YP_BBN"], M["Y_p"]), "Li7": (g["Li7H"], M["Li7"])}),
          "score_nacreii": score({"D_H": (grid["wb_leaf_nacreii"]["DH"], M["D_H"]), "Y_p": (grid["wb_leaf_nacreii"]["YP_BBN"], M["Y_p"]),
                                  "Li7": (grid["wb_leaf_nacreii"]["Li7H"], M["Li7"])}),
          "trials": 3, "trials_note": "FSOT's three existing baryon routes (ω_b leaf, η leaf, D/H leaf); one chosen, no new form",
          "look_elsewhere": le_window(fam, vals, 0.02237 - 0.00015, 0.02237 + 0.00015),
          "prediction_out_of_sample": {"He3_H": g["He3H"], "Li6_H": g["Li6H"],
                                       "text": "³He/H = %.3g and ⁶Li/H = %.2g from the same ω_b (no ³He or ⁶Li row is scored)." % (g["He3H"], g["Li6H"])}}
    pm = Model(wb, wc, 0.68, t0=T0, neff=neff)
    t1["omega_m_sum"] = pm.w_m0()

    # ---- Target 2: H0 two-class from FSOT's own dark energy ----
    cmb = CMB()
    h_l, rs, zs = cmb.h(wb, wc, neff)
    h_c, _, _ = cmb.h(wb, wc, neff, w0, wa)
    h_w0, _, _ = cmb.h(wb, wc, neff, w0, 0.0)
    h_lean, _, _ = cmb.h(wb, wc, neff, w0, -1.020856)
    th_leaf = f("P_BASE") * f("PHI") - f("GAMMA") ** 2
    h_l_t, _, _ = cmb.h(wb, wc, neff, theta=th_leaf)
    h_c_t, _, _ = cmb.h(wb, wc, neff, w0, wa, theta=th_leaf)
    h_planck, _, _ = cmb.h(0.02237, 0.1200, 3.046)
    mL = Model(wb, wc, h_l, t0=T0, neff=neff)
    mC = Model(wb, wc, h_c, t0=T0, neff=neff, w0=w0, wa=wa)
    chi2, nb = bao()
    bao_rows = {"planck_lcdm": chi2(Model(*PLANCK, t0=T0)), "fsot_lcdm_h_cmb": chi2(mL),
                "fsot_h0_leaf_lcdm": chi2(Model(wb, wc, 1 + f("S_COSM") * f("A_BLEED") / f("A_IN"), t0=T0, neff=neff)),
                "fsot_cpl_engine": chi2(mC), "fsot_w0_only": chi2(Model(wb, wc, h_w0, t0=T0, neff=neff, w0=w0))}
    sn = json.loads((V / "fsot-rebuild-sn" / "sn_result.json").read_text())
    om_l = mL.w_m0() / h_l ** 2
    ol_l = mL.wde / h_l ** 2
    # look-elsewhere: random (w0, wa) pairs from the same two-term vocabulary
    w0s = [-v for v in fam if 0.7 <= v <= 1.3]
    was = [s * v for v in fam if 0.1 <= v <= 2.0 for s in (-1, 1)]
    rng = random.Random(7)
    lo, hi = M["H0_local"]["value"] - M["H0_local"]["dn"], M["H0_local"]["value"] + M["H0_local"]["up"]
    pairs, hit, hit_bao = 300, 0, 0
    for _ in range(pairs):
        a, b = rng.choice(w0s), rng.choice(was)
        try:
            hh, _, _ = cmb.h(wb, wc, neff, a, b, n=400)
        except Exception:
            continue
        if lo <= 100 * hh <= hi:
            hit += 1
            if chi2(Model(wb, wc, hh, t0=T0, neff=neff, w0=a, wa=b)) <= bao_rows["planck_lcdm"]:
                hit_bao += 1
    t2 = {"id": "h0-two-class-fsot-dark-energy", "target": 2,
          "reason": "The CMB does not measure H0; it measures the acoustic angle θ*. Turning θ* into H0 needs a model of the expansion after "
                    "recombination. Planck's 67.4 assumes ΛCDM (w = −1). FSOT already has its own dark energy: w0 = −P_new·π/G and "
                    "w_a = −γeφ/π (engine), not built for H0. That dark energy is phantom (w < −1), so it was weaker in the past; with the "
                    "same measured θ* and FSOT's h-free densities the true expansion rate today comes out higher than a ΛCDM reading of the same sky.",
          "inputs": {"omega_b": wb, "omega_c": wc, "N_eff": neff, "w0": w0, "wa": wa, "theta_star_measured": THETA_STAR, "T0": T0},
          "h_lcdm_reading": 100 * h_l, "h_true_fsot_dark_energy": 100 * h_c, "gap": 100 * (h_c - h_l),
          "variants": {"w0 only (wa = 0)": 100 * h_w0, "Lean-freeze wa -1.020856": 100 * h_lean,
                       "FSOT θ* leaf P_base·φ − γ² instead of measured θ* (ΛCDM / FSOT dark energy)": [100 * h_l_t, 100 * h_c_t]},
          "code_check_planck_densities_lcdm": 100 * h_planck, "r_star": rs, "z_star": zs,
          "Omega_m_lcdm_reading": om_l, "Omega_L_lcdm_reading": ol_l, "Omega_m_true": mC.w_m0() / h_c ** 2,
          "score": score({"H0_planck": (100 * h_l, M["H0_planck"]), "H0_local": (100 * h_c, M["H0_local"]),
                          "Omega_m": (om_l, M["Omega_m"]), "Omega_L": (ol_l, M["Omega_L"])}),
          "bao_desi_dr2_chi2": bao_rows, "bao_points": nb, "sn_pantheon_plus": sn,
          "trials": 4, "trials_note": "ΛCDM reading; w0 only; w0 + engine w_a; w0 + Lean-freeze w_a (plus the earlier fsot_refine routes)",
          "look_elsewhere": {"pairs_drawn": pairs, "w0_pool": len(w0s), "wa_pool": len(was), "window": [lo, hi],
                             "fraction_hitting_local_H0": hit / pairs, "fraction_hitting_local_H0_and_BAO_no_worse_than_planck": hit_bao / pairs}}

    # ---- Target 3: Li-7 via 7Be destruction ----
    ks = [(1.0, grid["eta_leaf"]["Li7H"])] + [(float(k.split("_x")[1]), v["Li7H"]) for k, v in grid.items() if k.startswith("Be7nLi7p_x")]
    ks.sort()
    def k_for(target):
        for (k1, l1), (k2, l2) in zip(ks, ks[1:]):
            if l2 <= target <= l1:
                t = (math.log(target) - math.log(l1)) / (math.log(l2) - math.log(l1))
                return math.exp(math.log(k1) + t * (math.log(k2) - math.log(k1)))
    kc, khi, klo = k_for(1.45e-10), k_for(1.20e-10), k_for(1.70e-10)
    dh = [v["DH"] for k, v in grid.items() if k.startswith("Be7nLi7p_x")]
    t3 = {"id": "li7-be7-destruction", "target": 3,
          "reason": "94.8% of primordial mass-7 is made as ⁷Be, so lowering Li-7 means destroying ⁷Be before it decays. Neutron capture "
                    "⁷Be(n,p)⁷Li followed by ⁷Li(p,α) does that after deuterium has frozen out, so D/H barely moves. FSOT has no nuclear-rate "
                    "structure that sets this rate, so the needed factor is a requirement, not a derivation.",
          "grid": {k: {x: v[x] for x in ("DH", "YP_BBN", "He3H", "Li7H")} for k, v in grid.items()},
          "Be7nLi7p_factor_needed": kc, "Be7nLi7p_factor_1sigma": [klo, khi], "DH_spread_over_Be7nLi7p_runs": [min(dh), max(dh)],
          "score_if_factor_applied": score({"Li7": (1.45e-10, M["Li7"]), "D_H": (grid["eta_leaf"]["DH"], M["D_H"])}),
          "trials": len(grid) - 3, "trials_note": "rate multipliers on ⁷Be(n,p), ⁷Be(d,p)2α, ⁷Be(n,α), ³He(α,γ)",
          "look_elsewhere": le_window(fam, vals, klo, khi),
          "prediction_out_of_sample": "If primordial ⁷Be is destroyed (not stars depleting Li), interstellar Li in very metal-poor gas sits at "
                                      "the plateau, A(Li) ≈ 2.2 (Molaro et al. 2024 report this for one SMC sightline), not at 2.74. The lab "
                                      "⁷Be(n,p) rate (n_TOF, Damone et al. 2018) already excludes a factor ≈ %.1f for the nuclear reaction itself." % kc}

    # ---- Target 4: CKM row ----
    lam = SF.seed_lambda_ckm()
    from fsot_refine import candidates as RC
    cex = RC.ckm_exact({"lambda": lam, "A": SF.seed_A_wolfenstein(), "rho_bar": SF.seed_rho_bar(), "eta_bar": SF.seed_eta_bar()}, None, None)
    vud, vus, vub = cex["new"][("Vud", "pdg_2026_magnitude")], cex["new"][("Vus", "pdg_2026_magnitude")], cex["new"][("Vub", "pdg_2026_magnitude")]
    ratio = vus / vud
    t4 = {"id": "ckm-exactly-unitary", "target": 4,
          "reason": "FSOT builds the whole CKM matrix from four seeds (λ, A, ρ̄, η̄). Any 3×3 matrix built that way in PDG's exact "
                    "parametrisation is unitary to all orders, so FSOT implies an exactly unitary first row (no fourth generation, no leak).",
          "row1_sum_exact": vud ** 2 + vus ** 2 + vub ** 2, "Vud": vud, "Vus": vus, "Vub": vub,
          "score": score({"Vud": (vud, M["Vud"]), "Vus": (vus, M["Vus"])}),
          "Vus_over_Vud": ratio, "Vus_over_Vud_measured": {"value": 0.23108, "unc": 0.00051, "source": "pdg2026-vud-vus eq. (67.17)"},
          "z_Vus_over_Vud": (ratio - 0.23108) / 0.00051, "floor_any_unitary_row": refine["vud_row1_floor"]["min_sum_z2"],
          "trials": 1, "trials_note": "no new form; the seeds are the engine's",
          "prediction_out_of_sample": "PIONEER pion β decay and new neutron-decay data must give |V_ud| = %.5f (unitary); the superallowed "
                                      "nuclear extraction (0.97367) must move up. PDG 2026 notes that unitarity points to τn near 878.5 s." % vud}

    # ---- Target 5: neutrino ordering ----
    nf = json.loads((V / "nufit-6.1-chi2" / "fsot_point_eval.json").read_text())
    t23 = [tuple(map(float, l.split())) for l in (V / "nufit-6.1-chi2" / "v61_TByes_NO_T23_1d.tsv").read_text().splitlines() if l and not l.startswith("#")]
    inside = [s for s, d in t23 if d <= 1.0]
    t5 = {"id": "normal-ordering", "target": 5,
          "reason": "FSOT's adopted atmospheric reading Δm²31 = Δm²32 + Δm²21 (both FSOT splittings positive, approved Dec 9) is the "
                    "normal-ordering definition, and the engine's own mass ratio m3/m2 is written for the normal hierarchy. FSOT has no "
                    "negative splitting and no formula for the lightest mass, so the spectrum is m1 < m2 < m3.",
          "nufit_eval": nf, "dchi2_IO_minus_NO_at_fsot": nf["tables"]["IO"]["dchi2_joint_T23_DMA_DCP_at_fsot"] - nf["tables"]["NO"]["dchi2_joint_T23_DMA_DCP_at_fsot"],
          "sum_m_nu_if_m1_zero": math.sqrt(SF.seed_dm2()["dm2_21"]) + math.sqrt(SF.seed_dm2()["dm2_31_abs"] + SF.seed_dm2()["dm2_21"]),
          "trials": 2, "trials_note": "two orderings",
          "look_elsewhere_theta23": le_window(fam, vals, min(inside), max(inside)),
          "theta23_NO_1d_dchi2_le_1_range": [min(inside), max(inside)],
          "prediction_out_of_sample": "JUNO: normal ordering. DUNE/Hyper-K: θ23 in the upper octant (sin²θ23 = 0.547) and δ_CP ≈ 197°. "
                                      "Σm_ν ≥ 0.059 eV (equal to it if m1 = 0)."}

    comb = score({"H0_planck": (100 * h_l, M["H0_planck"]), "H0_local": (100 * h_c, M["H0_local"]), "Omega_m": (om_l, M["Omega_m"]),
                  "Omega_L": (ol_l, M["Omega_L"]), "D_H": (g["DH"], M["D_H"]), "Y_p": (g["YP_BBN"], M["Y_p"]), "Li7": (g["Li7H"], M["Li7"]),
                  "Vud": (vud, M["Vud"]), "Vus": (vus, M["Vus"])})
    return {"title": "FSOT rebuild toward five data targets (report-only)", "status": "proposal awaiting Damian's review",
            "engine_sha256": sha, "sum_z2_baseline": total0, "scored_leaves": len(base),
            "targets": [t1, t2, t3, t4, t5], "combined_1_2_4": comb}
