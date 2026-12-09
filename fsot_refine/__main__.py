"""Write or check reports/fsot_refine.{md,json}. Report-only: candidate results never fail a run."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))

import residuals as R  # noqa: E402

from fsot_refine import candidates as C  # noqa: E402
from fsot_refine.sources import SOURCES  # noqa: E402

ENGINE = ROOT / "engine" / "FSOT-2.1-Lean"
PIN = "aeb2adad6e80f487772c5df90a2e3dda71624ab831a6a83b94ab471ac9aac170"


def _meas(conn):
    conn.row_factory = sqlite3.Row
    out = {}
    for r in conn.execute("SELECT id, observable_id, variant, value_text, value_real, unc_plus, unc_minus, source_id, use_for_dial "
                          "FROM measurement WHERE limit_kind IS NULL"):
        out[(r["observable_id"], r["variant"])] = dict(r)
    return out


def build():
    eng = (ENGINE / "vendor" / "fsot_compute.py").read_bytes()
    sha = hashlib.sha256(eng).hexdigest()
    if sha != PIN:
        raise SystemExit(f"engine pin mismatch {sha}")
    mod = R.engine_module(ENGINE)
    rows, notes = R.replay(mod, ROOT / "toe.sqlite", alias=False)
    if notes:
        raise SystemExit(f"engine replay notes: {notes}")
    (F, sA, sckm, sdm2, sh0, shiggs, slam, smt, sneff, sdelta, spmns) = mod._engine()
    import fsot_seed_flavor as SF
    conn = sqlite3.connect(ROOT / "toe.sqlite")
    meas = _meas(conn)
    pred = {(r["observable_id"], r["variant"]): r["predicted"] for r in rows}
    base = {(r["observable_id"], r["variant"]): r["z"] for r in rows}
    # Derived (non-engine) leaves stored in the ledger, scored one-sided against their bar (Li-7, approved Dec 9, 2026 3:45 PM EST).
    from toedata import derived as DV
    derived_leaves = []
    cn = sqlite3.connect(ROOT / "toe.sqlite")
    cn.row_factory = sqlite3.Row
    for d_ in cn.execute("SELECT p.id, p.observable_id, p.value_real, m.id AS mid, m.variant, m.value_text, m.value_real AS bound, m.unc_plus, m.unc_minus, m.limit_kind "
                         "FROM prediction p JOIN measurement m ON m.id = p.measurement_id WHERE p.run_id != 1 ORDER BY p.id"):
        z_d = DV.one_sided_z(d_["value_real"], d_["bound"], d_["unc_plus"], d_["unc_minus"], d_["limit_kind"])
        pred[(d_["observable_id"], d_["variant"])] = d_["value_real"]
        base[(d_["observable_id"], d_["variant"])] = z_d
        derived_leaves.append({"prediction_id": d_["id"], "observable_id": d_["observable_id"], "variant": d_["variant"], "measurement_id": d_["mid"],
                               "measured": d_["value_text"], "limit_kind": d_["limit_kind"], "predicted": d_["value_real"], "z": z_d})
    cn.close()
    pm = spmns()
    dm = sdm2()
    seeds = {
        "lambda": slam(), "A": sA(), "rho_bar": SF.seed_rho_bar(), "eta_bar": SF.seed_eta_bar(),
        "dm2_31_abs": dm["dm2_31_abs"], "dm2_21": dm["dm2_21"],
        "pmns": {"sin2_12": pm["sin2_theta_12"], "sin2_23": pm["sin2_theta_23"], "sin2_13": pm["sin2_theta_13"],
                 "delta_cp": math.degrees(sdelta()), "dm2_21": dm["dm2_21"]},
        "m_W": pred[("m_W", "pdg_mc_2026")], "m_Z": pred[("m_Z", "pdg_mc_2026")],
        "H0": pred[("H0", "planck_2018_lcdm")], "Omega_m": pred[("Omega_m", "ttteee_lowE_lensing")],
        "omega_c": pred[("omega_c", "ttteee_lowE_lensing")], "D_H": pred[("D_H", "pdg_2026_recommended")],
        "w_a_engine": float(-(F.GAMMA * F.E * F.PHI / F.PI)),
        # h-free and h-carrying cosmology leaves of the pinned engine (wave 1 / validation suite / wave 3), for the weak-spot pass
        "omega_b_leaf": float(abs(F.S_COSM) * (1 - F.S_CHEM)), "T_cmb_leaf": float(F.PHI ** 2 + F.P_BASE * abs(F.S_COSM)),
        "theta_star": float(F.P_BASE * F.PHI - F.GAMMA ** 2), "r_star": float(F.PI ** 3 / F.P_BASE - F.PHI),
        "age": float(F.A_IN * F.PHI + F.PHI ** 5), "eta_leaf": float(F.POOF ** 11 / (F.PI * F.GAMMA)),
        "N_eff": pred[("N_eff", "planck_plus_bao")], "Omega_L": pred[("Omega_L", "ttteee_lowE_lensing")],
        "Vud": pred[("Vud", "pdg_2026_magnitude")],
    }
    total0 = sum(z * z for z in base.values())

    out = []
    for fn in C.ALL:
        c = fn(seeds, meas, R.side_z)
        leaves = []
        newz = dict(base)
        for key, val in c["new"].items():
            mkey = key
            if isinstance(val, tuple):  # ("alt", variant, value): scored against another column, test only
                mkey, val = (key[0], val[1]), val[2]
            m = meas[mkey]
            z = R.side_z(val, m["value_real"], m["unc_plus"], m["unc_minus"])
            newz[key] = z
            leaves.append({"observable_id": key[0], "variant": mkey[1], "measurement_id": m["id"], "measured": m["value_text"],
                           "before": pred[key], "after": val, "z_before": base[key], "z_after": z,
                           "bar_before": R.bar(base[key]), "bar_after": R.bar(z)})
        total1 = sum(z * z for z in newz.values())
        nolocal = ("H0", "h0dn_2026_local")
        d_wo = sum(z * z for k, z in newz.items() if k != nolocal) - sum(z * z for k, z in base.items() if k != nolocal)
        broke = [l["observable_id"] for l in leaves if l["bar_before"] == "inside" and l["bar_after"] == "outside"]
        joined = [l["observable_id"] for l in leaves if l["bar_before"] == "outside" and l["bar_after"] == "inside"]
        verdict = ("improves the total without breaking an inside leaf" if total1 < total0 and not broke
                   else "rejected: breaks an inside leaf" if broke else "rejected: raises the total")
        if c["id"] == "pmns-inverted-ordering":
            verdict += " (test only; dial ordering unchanged)"
        out.append({k: v for k, v in c.items() if k != "new"} | {
            "status": C.STATUS, "leaves": leaves, "sum_z2_before": total0, "sum_z2_after": total1,
            "delta_sum_z2": total1 - total0, "delta_sum_z2_without_h0dn_row": d_wo, "inside_broken": broke, "outside_to_inside": joined, "verdict": verdict})

    # Row-1 floor from the toe-lean theorem: best any unitary row can do, with FSOT's |Vub|. A bound, not a prediction.
    mud, mus = meas[("Vud", "pdg_2026_magnitude")], meas[("Vus", "pdg_2026_magnitude")]
    vub = pred[("Vub", "pdg_2026_magnitude")]
    r = math.sqrt(1 - vub * vub)
    best = min(((R.side_z(r * math.cos(t), mud["value_real"], mud["unc_plus"], mud["unc_minus"]) ** 2
                 + R.side_z(r * math.sin(t), mus["value_real"], mus["unc_plus"], mus["unc_minus"]) ** 2), t)
               for t in (0.2200 + i * 1e-6 for i in range(10001)))
    floor = {"what": "smallest z_Vud² + z_Vus² any exactly unitary first row can reach, with |Vub| at FSOT's value; a bound, not a candidate",
             "min_sum_z2": best[0], "at_Vud": r * math.cos(best[1]), "at_Vus": r * math.sin(best[1]),
             "fsot_now_sum_z2": base[("Vud", "pdg_2026_magnitude")] ** 2 + base[("Vus", "pdg_2026_magnitude")] ** 2}

    nondial = []
    for v in ("desi_dr2_bbn_bao", "h0dn_quoted_early", "planck_2018_lensing_bao"):
        m = meas[("H0", v)]
        nondial.append({"variant": v, "measurement_id": m["id"], "measured": m["value_text"],
                        "z": R.side_z(seeds["H0"], m["value_real"], m["unc_plus"], m["unc_minus"])})

    good = [c["id"] for c in out if c["verdict"].startswith("improves")]
    adopted = []
    for fn in C.ADOPTED:
        a = fn(seeds, meas, R.side_z)
        for key, val in a["new"].items():
            m = meas[key]
            raw = seeds["dm2_31_abs"]
            adopted.append({"id": a["id"], "title": a["title"], "leaf": key[0], "variant": key[1], "measured": m["value_text"],
                            "engine_value": raw, "z_engine_value": R.side_z(raw, m["value_real"], m["unc_plus"], m["unc_minus"]),
                            "stored_value": val, "z_stored": base[key], "notes": a["notes"],
                            "approved": "Approved by Damian Dec 9, 2026 (2:42 PM EST); look-elsewhere caveat: the reading was chosen after the data were seen"})
    cosmo = _cosmo(seeds, meas)
    wa = _wa(seeds)
    weak = _weak_spots(seeds, meas)
    from fsot_refine import lithium as LI
    lith = LI.build(meas, dict(seeds, z_DH_leaf=base[("D_H", "pdg_2026_recommended")]))
    from fsot_refine import correction_light as CL
    cl = CL.build(ROOT / "toe.sqlite", meas, seeds, lith["rows"], base, total0)
    return {
        "title": "FSOT refinement candidates (report-only)",
        "status": "Every candidate is a proposal awaiting Damian's review. This module changes nothing: not the engine, lean_more.py, "
                  "a freeze, a rule, a gate, a tolerance or a stored prediction. The one adopted item (the Δm²32 reading) was applied "
                  "separately with Damian's approval and is listed under Adopted. Also stored separately with his approval (Dec 9, 2026, 3:45 PM EST): the Li-7 derived leaves (ledger predictions 34 and 35) and the correction-light ledger rows.",
        "engine_sha256": sha,
        "scored_leaves": len(base),
        "engine_leaves": len(base) - len(derived_leaves),
        "derived_leaves": derived_leaves,
        "sum_z2_baseline": total0,
        "baseline": [{"observable_id": k[0], "variant": k[1], "predicted": pred[k], "z": z, "bar": R.bar(z)} for k, z in base.items()],
        "candidates": out,
        "combined_improving": {"ids": good, "sum_z2_after": _combined(out, base, good)},
        "adopted": adopted,
        "cosmology_dh_diagnosis": cosmo,
        "w_a": wa,
        "weak_spots": weak,
        "lithium_pattern": lith,
        "correction_light": cl,
        "stopped": C.STOPPED,
        "vud_row1_floor": floor,
        "h0_non_dial_rows": nondial,
        "sources": SOURCES,
        "unified_form": UNIFIED,
    }


def _cosmo(seeds, meas):
    P = SOURCES["planck2018-vi-table1"]
    h = seeds["H0"] / 100.0
    wn = C.omega_nu()
    wm = seeds["Omega_m"] * h * h
    ob = meas[("omega_b", "ttteee_lowE_lensing")]
    h_pl = meas[("H0", "planck_2018_lcdm")]["value_real"] / 100.0
    tau = meas[("tau_n", "pdg_2026_bbn_input")]["value_real"]
    eta10, wb_dh = C.omega_b_from_dh(seeds["D_H"], tau)
    z = lambda v, m: R.side_z(v, m["value_real"], m["unc_plus"], m["unc_minus"])
    return {
        "omega_nu_planck_base": wn,
        "fsot_Omega_m_h2": wm, "z_Omega_m_h2_vs_planck": (wm - P["wm"]) / P["wm_unc"],
        "omega_b_from_Omega_m_h2_minus_omega_c_no_nu": wm - seeds["omega_c"],
        "omega_b_from_Omega_m_h2_minus_omega_c_minus_nu": wm - seeds["omega_c"] - wn,
        "z_omega_b_cosmo": z(wm - seeds["omega_c"] - wn, ob),
        "omega_b_if_h_were_planck": seeds["Omega_m"] * h_pl * h_pl - seeds["omega_c"] - wn,
        "z_omega_b_if_h_were_planck": z(seeds["Omega_m"] * h_pl * h_pl - seeds["omega_c"] - wn, ob),
        "eta10_from_fsot_dh": eta10, "omega_b_from_fsot_dh": wb_dh, "z_omega_b_from_dh": z(wb_dh, ob),
        "share_of_h": 2 * (h / h_pl - 1),
    }


# Transcribed for side-by-side context only (not ledger rows, not scored): printed values with their sources.
H0_CONTEXT = [
    ("DESI DR2 eq. (20), DESI+BBN+θ*", 68.45, 0.47, "desi-dr2-eq19-21"),
    ("DESI DR2 eq. (21), DESI+CMB (flat ΛCDM)", 68.17, 0.28, "desi-dr2-eq19-21"),
    ("Planck 2018 VI Table 2, TT,TE,EE+lowE+lensing+BAO", 67.66, 0.42, "planck2018-vi-table2"),
]
OM_CONTEXT = [("DESI DR2 eq. (21), DESI+CMB (flat ΛCDM)", 0.3027, 0.0036, "desi-dr2-eq19-21")]


def _weak_spots(seeds, meas):
    from fsot_refine import weak_spots as W
    z = lambda v, m: R.side_z(v, m["value_real"], m["unc_plus"], m["unc_minus"])
    # 1. H0 reading: the one engine number against every stored H0 row plus printed context rows
    h0rows = []
    for (o, v), m in sorted(meas.items(), key=lambda kv: kv[1]["id"]):
        if o == "H0":
            h0rows.append({"row": f"#{m['id']} {v}", "measured": m["value_text"], "dial": bool(m["use_for_dial"]), "z": z(seeds["H0"], m)})
    for name, c, u, src in H0_CONTEXT:
        h0rows.append({"row": name, "measured": f"{c} ± {u}", "dial": False, "z": (seeds["H0"] - c) / u, "source": src, "context_only": True})
    er = W.early_routes(seeds)
    mom = meas[("Omega_m", "ttteee_lowE_lensing")]
    om_pairs = []
    for r in er["routes"]:
        row = {"route": r["route"], "Omega_m": r["Omega_m"], "z_planck": z(r["Omega_m"], mom)}
        for name, c, u, src in OM_CONTEXT:
            row["z_desi_cmb"] = (r["Omega_m"] - c) / u
        om_pairs.append(row)
    om_pairs.append({"route": "Ω_m leaf as is (C_eff·C·ln π)", "Omega_m": seeds["Omega_m"], "z_planck": z(seeds["Omega_m"], mom),
                     "z_desi_cmb": (seeds["Omega_m"] - OM_CONTEXT[0][1]) / OM_CONTEXT[0][2]})
    for r in er["routes"]:
        r["z_H0_planck"] = z(r["H0"], meas[("H0", "planck_2018_lcdm")])
        r["z_H0_h0dn"] = z(r["H0"], meas[("H0", "h0dn_2026_local")])
        r["z_Omega_m_planck"] = z(r["Omega_m"], mom)
        r["z_Omega_L_planck"] = z(r["Omega_L_flat"], meas[("Omega_L", "ttteee_lowE_lensing")])
        P = SOURCES["planck2018-vi-table2"]
        r["z_age_planck_printed"] = (r["age_gyr"] - P["age"]) / P["age_unc"]
        r["z_theta_star_planck_printed"] = (r["theta_star_100"] - P["theta_star_100"]) / P["theta_star_100_unc"]
    # 2. BBN through PRyMordial (outputs vendored with provenance)
    bbn = json.loads((ROOT / "vendor" / "bbn-prymordial" / "results.json").read_text(encoding="utf-8"))
    mdh, myp, mli = meas[("D_H", "pdg_2026_recommended")], meas[("Y_p", "pdg_2026_recommended")], meas[("Li7_H", "pdg_2026_recommended")]
    names = {"planck_omega_b_sm_neff": "Planck ω_b 0.02237, SM N_eff (code check)", "planck_omega_b": "Planck ω_b 0.02237 (reference)",
             "engine_eta_leaf": "FSOT η leaf Poof¹¹/(πγ)", "engine_omega_b_leaf": "FSOT ω_b leaf abs(S_cosm)·(1−S_chem)",
             "dh_route": "D/H route (η that reproduces FSOT's D/H)", "omega_m_h2_route": "Ω_m h² route (Ω_m h² − ω_c − ω_ν)"}
    bbn_rows = []
    for key, r in bbn["runs"].items():
        rate, lab = key.split(":")
        bbn_rows.append({"rates": rate, "input": names[lab], "eta10": r["eta0b"] * 1e10, "omega_b": r["Omegabh2"], "N_eff": r["Neff"],
                         "D_H": r["DH_e5"] * 1e-5, "z_D_H": z(r["DH_e5"] * 1e-5, mdh), "Y_p": r["YP_BBN"], "z_Y_p": z(r["YP_BBN"], myp),
                         "Y_p_cmb_convention": r["YP_CMB"], "Li7_H": r["Li7H_e10"] * 1e-10, "z_Li7_H": z(r["Li7H_e10"] * 1e-10, mli)})
    bbn_meta = {k: bbn[k] for k in ("code", "repo", "commit", "commit_date", "paper", "license", "environment", "settings", "notes")}
    bbn_meta["measured"] = {"D_H": f"#{mdh['id']} {mdh['value_text']}", "Y_p": f"#{myp['id']} {myp['value_text']}", "Li7_H": f"#{mli['id']} {mli['value_text']}"}
    return {"h0_reading": h0rows, "early_routes": er, "omega_m_pairing": om_pairs, "bbn": {"meta": bbn_meta, "rows": bbn_rows},
            "vud": W.vud_branch(seeds, meas, R.side_z), "theta23": W.theta23_branch(seeds, meas, R.side_z)}


def _wa(seeds):
    import csv
    path = ROOT / "vendor" / "desi-dr2" / "desi_dr2_table5_wa.tsv"
    fsot = {"engine (pinned AEB2AD, -gamma*e*phi/pi)": seeds["w_a_engine"],
            "Lean freeze closure (data/contested_observables_closure.json computed, FSOT-2.1-Lean@981ca9f)": -1.020856}
    rows = []
    for r in csv.DictReader(path.open(encoding="utf-8"), delimiter="\t"):
        t = r["wa_printed"].replace("−", "-")
        if r["kind"] == "upper68":
            lim = float(t.lstrip("<").strip())
            res = {k: ("below the 68% upper limit" if v < lim else "above the 68% upper limit") for k, v in fsot.items()}
        else:
            if "±" in t:
                c, u = t.split("±"); up = dn = float(u)
            else:
                c, rest = t.split("+", 1); u1, u2 = rest.split("-"); up, dn = float(u1), float(u2)
            res = {k: R.side_z(v, float(c), up, dn) for k, v in fsot.items()}
        rows.append({"model": r["model"], "dataset": r["dataset"], "printed": r["wa_printed"], "kind": r["kind"], "z": res})
    return {"fsot_values": fsot, "rows": rows,
            "stored_freeze": "The Lean freeze stores sigma_equivalent 1.0 for w_a against 'measured -1.018' (reference DESI_DR2); "
                             "-1.018 is not a value printed in DESI DR2 Table V. The freeze and its gate are not changed.",
            "ledger_status": "Ledger: the rows are not in data/ledger yet, because the source label (68pct and 68% upper limit) needs a label-mapping row for desi-dr2, "
                             "which needs Damian's approval; see tools/ledger_desi_wa.py"}


def _combined(out, base, ids):
    z = dict(base)
    for c in out:
        if c["id"] in ids:
            for l in c["leaves"]:
                z[(l["observable_id"], "with_SK_NO" if l["variant"] == "with_SK_IO" else l["variant"])] = l["z_after"]
    return sum(v * v for v in z.values())


UNIFIED = (
    "No single physical correction emerged. What works is a definition map: evaluate the measured quantity's exact published "
    "definition on FSOT's existing seeds (PDG eqs. 12.3-12.4 for the CKM moduli; NuFIT's Δm²3ℓ ≡ Δm²31 = Δm²32 + Δm²21, now "
    "adopted; Planck's Ω_m h² = ω_b + ω_c + ω_ν for the cosmology leaves). Written as one layer, prediction = O_measured(FSOT "
    "seeds), it adds no parameter. It is bookkeeping, not new physics. Applied to cosmology (Dec 9 weak-spot pass) the same layer "
    "becomes one function: FSOT's h-free densities (ω_b, ω_c) plus Planck's definitions give ω_m, and every h-carrying leaf "
    "(H0, Ω_m, Ω_Λ, Age, θ*) becomes a function of a single h. The Ω_m and Age leaves agree on h ≈ 67.3-67.5, θ* with r* gives 66.6 "
    "and the H0 leaf gives 68.4, so the layer exposes a dataset-class split rather than resolving it. It does not resolve H0 (an open tension), "
    "sin²θ23 (octant) or V_ud (row-1 theorem; the printed high-scale running is null)."
)


def _fmt(x, nd=4):
    return "" if x is None else (f"{x:+.{nd}f}" if isinstance(x, float) else str(x))


def _val(x):
    return f"{x:.6g}" if isinstance(x, float) else str(x)


W_NOW = ("H0 = 100·(1 + S_cosm·A_bleed/A_in) (engine wave 1), Ω_m = C_eff·C·ln π and ω_c = (1 − S_chem)·φ·A_in (validation suite), "
         "ω_b = |S_cosm|·(1 − S_chem) (wave 1; not a scored toe-data leaf), Age = A_in·φ + φ⁵, θ* = P_base·φ − γ², r* = π³/P_base − φ "
         "(wave 3), η = Poof¹¹/(πγ) (wave 3). Each is its own closed form in fsot_compute.py; none is computed from another.")


def render_md(d):
    L = [f"# {d['title']}", "", f"**{d['status']}**", "",
         "Generated by `python -m fsot_refine` from the pinned engine (sha256 `" + d["engine_sha256"][:12] + "…`, edition AEB2AD) "
         "replayed through `tools/residuals.py`, against the active toe-data dial rows. z = (prediction − measured) / the printed "
         "uncertainty on the prediction's side. The score is the sum of z² over all "
         f"{d['scored_leaves']} scored leaves ({d['engine_leaves']} engine leaves, both H0 rows count, plus {len(d['derived_leaves'])} derived Li-7 leaves: one-sided against the PDG lower bound #5555 and two-sided against #422, approved by Damian Dec 9, 2026 4:05 PM EST). Baseline: **{d['sum_z2_baseline']:.4f}**.", "",
         "## Per-miss summary", "",
         "| miss | piece tried | source | z before → after | Δ sum z² | verdict |", "|---|---|---|---|---:|---|"]
    for c in d["candidates"]:
        zs = "; ".join(f"{l['observable_id']} {_fmt(l['z_before'], 3)} → {_fmt(l['z_after'], 3)}" for l in c["leaves"]
                       if l["observable_id"] in c["miss"] or l["bar_before"] != l["bar_after"] or abs(l["z_after"] - l["z_before"]) > 0.05)
        src = "; ".join(SOURCES[s]["short"] + (f" (doi:{SOURCES[s]['doi']})" if SOURCES[s].get("doi") else "") for s in c["sources"])
        L.append(f"| {', '.join(c['miss'])} | {c['title']} | {src} | {zs} | {c['delta_sum_z2']:+.4f} | {c['verdict']} |")
    for s in d["stopped"]:
        L.append(f"| {s['miss']} | {s['considered']} | | unchanged | 0 | stopped: see below |")
    ci = d["combined_improving"]
    L += ["", f"Improving candidates applied together ({', '.join(ci['ids']) or 'none'}): sum z² "
          f"{d['sum_z2_baseline']:.4f} → {ci['sum_z2_after']:.4f}.", "", "## Candidates", ""]
    for c in d["candidates"]:
        L += [f"### {c['id']}: {c['title']}", "", f"Status: **{c['status']}**. Verdict: {c['verdict']}.", "",
              f"- FSOT now: {c['fsot_now']}", f"- Missing piece: {c['missing_piece']}"]
        for s in c["sources"]:
            S = SOURCES[s]
            L.append(f"- Source: {S['cite']}" + (f", doi:{S['doi']}" if S.get("doi") else "") + f", {S['url']}"
                     + (f" (sha256 `{S['sha256'][:16]}…`)" if S.get("sha256") else "")
                     + (f". Printed: “{S['printed']}”" if S.get("printed") else f". {S.get('summary', '')}"))
        for n in c["notes"]:
            L.append(f"- Note: {n}")
        L += ["", f"Sum z² {c['sum_z2_before']:.4f} → {c['sum_z2_after']:.4f} (Δ {c['delta_sum_z2']:+.4f}). "
              f"Inside leaves broken: {', '.join(c['inside_broken']) or 'none'}. Outside → inside: {', '.join(c['outside_to_inside']) or 'none'}.", "",
              "| leaf | scored against | measured | before | after | z before | z after | bar |", "|---|---|---|---:|---:|---:|---:|---|"]
        for l in c["leaves"]:
            L.append(f"| {l['observable_id']} | #{l['measurement_id']} {l['variant']} | {l['measured']} | {_val(l['before'])} | {_val(l['after'])} | "
                     f"{_fmt(l['z_before'])} | {_fmt(l['z_after'])} | {l['bar_before']} → {l['bar_after']} |")
        L.append("")
    L += ["## Branches stopped", ""]
    for s in d["stopped"]:
        L += [f"- **{s['id']}** ({s['miss']}). FSOT now: {s['fsot_now']} Considered: {s['considered']} Why stopped: {s['why_stopped']}"]
    f = d["vud_row1_floor"]
    L += ["", "## V_ud: the row-1 floor", "",
          f"{f['what']}. Minimum z_Vud² + z_Vus² = {f['min_sum_z2']:.4f} at |Vud| = {f['at_Vud']:.6f}, |Vus| = {f['at_Vus']:.6f}; "
          f"FSOT now has {f['fsot_now_sum_z2']:.4f}. The numbers at the minimum are the result of a minimisation and are not a "
          "prediction; they only show how much of the V_ud miss any unitary theory must keep.", "",
          "## H0 against the stored non-dial rows", "", "These rows are stored with use_for_dial = 0; they are not scored and the dials are not changed.", "",
          "| row | measured | z |", "|---|---|---:|"]
    for n in d["h0_non_dial_rows"]:
        L.append(f"| #{n['measurement_id']} {n['variant']} | {n['measured']} | {_fmt(n['z'], 3)} |")
    L += ["", "## Adopted (approved by Damian)", ""]
    for a in d["adopted"]:
        L += [f"- **{a['id']}**: {a['title']}. {a['approved']}. Engine value {a['engine_value']:.6e} eV² scored z = "
              f"{a['z_engine_value']:+.4f}; stored leaf {a['stored_value']:.6e} eV² scores z = {a['z_stored']:+.4f} against {a['measured']}. "
              "It is now on lean_more.py's inside list as stored prediction 33; the engine is unchanged and still names the "
              "expression dm2_31_abs (see docs/PREDICTION_MAPPING.md)."]
    c = d["cosmology_dh_diagnosis"]
    L += ["", "## Cosmology vs D/H: diagnosis", "",
          f"- Planck's base Ω_m includes one 0.06 eV neutrino. From Planck 2018 VI Table 1's best-fit column, ω_ν = Ωm h² − Ωb h² − Ωc h² = {c['omega_nu_planck_base']:.6f}.",
          f"- FSOT: Ω_m h² = Ω_m × (H0/100)² = {c['fsot_Omega_m_h2']:.5f}, against Planck's printed 0.1430 ± 0.0011: z = {c['z_Omega_m_h2_vs_planck']:+.2f}.",
          f"- Implied ω_b = Ω_m h² − ω_c − ω_ν = {c['omega_b_from_Omega_m_h2_minus_omega_c_minus_nu']:.5f} (without ω_ν {c['omega_b_from_Omega_m_h2_minus_omega_c_no_nu']:.5f}); "
          f"against Planck ω_b 0.02237 ± 0.00015 (toe-data #399): z = {c['z_omega_b_cosmo']:+.1f}.",
          f"- With the same Ω_m and ω_c but Planck's h (67.36), ω_b would be {c['omega_b_if_h_were_planck']:.5f} (z = {c['z_omega_b_if_h_were_planck']:+.1f}).",
          f"- FSOT's D/H through standard BBN (Fields et al. sensitivities, τn = 878.4 s from toe-data #423, PDG's η→ω_b pair) gives η10 = {c['eta10_from_fsot_dh']:.3f}, "
          f"ω_b = {c['omega_b_from_fsot_dh']:.5f}: z = {c['z_omega_b_from_dh']:+.2f} against Planck. FSOT's D/H agrees with Planck's baryon density.",
          f"- Diagnosis: a genuine inconsistency among the leaves, driven by H0, not a relabel and not a neutrino or radiation bookkeeping slip "
          f"(ω_ν moves ω_b by only {c['omega_nu_planck_base']:.5f}; radiation is not part of Ω_m in Planck's definition). FSOT's Ω_m and ω_c each match Planck's "
          f"values, but Planck's Ω_m is ω_m/h² at Planck's h. FSOT's H0 is {100*c['share_of_h']/2:.2f}% above Planck's, so Ω_m h² comes out "
          f"{100*c['share_of_h']:.1f}% high and the whole excess lands on ω_b, the smallest term. Three leaves (Ω_m, ω_c, H0) are matched to "
          "Planck's ΛCDM numbers separately, but only two of them are independent under Planck's definitions.",
          "- Candidate fixes are the three closures above (A, B, C): each derives one of H0, Ω_m, ω_c from the other two plus the "
          "D/H-implied ω_b, with no new parameter. None is adopted."]
    w5 = d["weak_spots"]
    er = w5["early_routes"]
    v = er["validation_at_planck"]
    L += ["", "## Weak-spot pass (Dec 9, 2026): H0 / Ω_m / ω_c", "",
          "Damian asked (Dec 9, 2026, 2:56 PM EST) to refine every discrepancy area without adopting a closure. Everything here is a "
          "proposal awaiting Damian's review; no stored prediction changes.", "",
          "**How the engine gets them.** " + W_NOW, "",
          "**The inconsistent step.** FSOT's h-free physical densities give ω_m = ω_b + ω_c + ω_ν = "
          f"{er['omega_m']:.5f} (ω_ν = {er['omega_nu']:.6f} for Planck's one 0.06 eV neutrino, from T0 and the Fermi-Dirac integral). "
          "Every h-carrying leaf then implies its own h under Planck's flat-ΛCDM definitions. The Ω_m, Age and θ*/r* leaves all land "
          "on Planck-like values (66.6 to 67.5); the H0 leaf alone sits at 68.4. So the conflict is Ω_m (and Age, θ*) matched to Planck's "
          "CMB-only fit while H0 is matched to a BAO-calibrated value. It is a dataset-class mismatch between leaves, not a missing radiation "
          "or neutrino term (those move ω_m by under 0.5%) and not a redshift-convention slip.", "",
          f"Code check at Planck's printed point (Table 2, TT,TE,EE+lowE+lensing): D_M(z*) vs printed r*/θ*: {v['D_M_code_over_printed_r_star_over_theta_star_minus_1']:+.1e}; "
          f"Age {v['age_code_gyr']:.4f} vs printed {v['age_printed_gyr']} Gyr; Ω_m {v['Omega_m_code']:.4f} vs printed {v['Omega_m_printed']}. "
          f"The Hu & Sugiyama z* formula gives {v['z_star_HS96_at_planck']:.1f} against the printed {v['z_star_printed']}; that 0.18% moves D_M(z*) by about 3×10⁻⁵, "
          "about 0.1σ in θ*.", "",
          "| route | how h is set | H0 | z Planck | z H0DN | Ω_m (z Planck) | Ω_Λ flat (z) | Age Gyr (z vs 13.797 ± 0.023) | 100θ* with FSOT r* (z vs 1.04110 ± 0.00031) |",
          "|---|---|---:|---:|---:|---|---|---|---|"]
    for r in er["routes"]:
        L.append(f"| {r['route']} | {r['how']} | {r['H0']:.3f} | {r['z_H0_planck']:+.2f} | {r['z_H0_h0dn']:+.2f} | {r['Omega_m']:.5f} ({r['z_Omega_m_planck']:+.2f}) | "
                 f"{r['Omega_L_flat']:.5f} ({r['z_Omega_L_planck']:+.2f}) | {r['age_gyr']:.4f} ({r['z_age_planck_printed']:+.2f}) | "
                 f"{r['theta_star_100']:.5f} ({r['z_theta_star_planck_printed']:+.2f}) |")
    L += ["", "Scored candidates from these routes are cosmo-age-route, cosmo-acoustic-route and cosmo-flat-lambda above. Under the "
          "sum-z² rule every route that lowers H0 is rejected, because the H0DN local row is a dial and grows by more than the Planck row "
          "shrinks; the 'without the H0DN row' column shows the Planck-only effect side by side:", "",
          "| candidate | Δ sum z² (all dials) | Δ sum z² without the H0DN row | verdict |", "|---|---:|---:|---|"]
    for c in d["candidates"]:
        if c["id"].startswith("cosmo"):
            L.append(f"| {c['id']} | {c['delta_sum_z2']:+.3f} | {c['delta_sum_z2_without_h0dn_row']:+.3f} | {c['verdict']} |")
    L += ["", "**Is FSOT's H0 an early-universe or a local value?** One engine number, side by side against every stored H0 row and "
          "three printed context rows (context rows are transcribed, not ledger rows, not scored):", "",
          "| row | measured | dial | z |", "|---|---|---|---:|"]
    for r in w5["h0_reading"]:
        L.append(f"| {r['row']} | {r['measured']} | {'yes' if r['dial'] else 'no'} | {r['z']:+.2f} |")
    L += ["", "It is 6.2σ below the local ladder and within 0.1σ of the BAO+BBN calibrated values (DESI DR2 eqs. 19-20): FSOT's H0 reads "
          "as an early-universe, BAO-calibrated number, not a local one. The implication: if H0 is that class, Ω_m should be paired with "
          "the same class. Against DESI+CMB (eq. 21, Ω_m = 0.3027 ± 0.0036; transcribed, correlation −0.975 with H0 not used):", "",
          "| Ω_m from | Ω_m | z vs Planck 0.3153 ± 0.0073 | z vs DESI+CMB 0.3027 ± 0.0036 |", "|---|---:|---:|---:|"]
    for r in w5["omega_m_pairing"]:
        L.append(f"| {r['route']} | {r['Omega_m']:.5f} | {r['z_planck']:+.2f} | {r['z_desi_cmb']:+.2f} |")
    L += ["", "Reading: either FSOT's set is CMB-class (then the H0 leaf is the odd one out, about 67.3-67.5 would be consistent) or "
          "BAO-class (then the Ω_m leaf is, and ω_m/h² = 0.3067 is the consistent value). Neither choice is adopted; it is Damian's call.", ""]
    b = w5["bbn"]
    mt = b["meta"]
    L += ["## Weak-spot pass: D/H through a BBN network", "",
          f"Code: {mt['code']} ({mt['paper']}), {mt['repo']} commit `{mt['commit'][:12]}` ({mt['commit_date']}), {mt['license']}. "
          f"Python {mt['environment']['python']}, numpy {mt['environment']['numpy']}, scipy {mt['environment']['scipy']}, numba {mt['environment']['numba']}. "
          f"Full network, τn = {mt['settings']['tau_n_s']} s ({mt['settings']['tau_n_source']}), N_eff = {mt['settings']['N_eff_target']:.6f} "
          f"(FSOT's stored leaf; PRyMordial's own SM value is {mt['settings']['N_eff_sm_prymordial']:.5f}). AlterBBN's download page returned a "
          "bot-check page to curl, so PRyMordial was used. Outputs are in vendor/bbn-prymordial/results.json; nothing runs the code at test time.", "",
          f"Measured: D/H {mt['measured']['D_H']}; Y_p {mt['measured']['Y_p']}; Li-7/H {mt['measured']['Li7_H']}. Y_p is the BBN mass fraction "
          "(PRyMordial YP_BBN).", "",
          "| rates | input | η10 | ω_b | D/H | z | Y_p | z | Li-7/H | z |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in b["rows"]:
        L.append(f"| {r['rates']} | {r['input']} | {r['eta10']:.4f} | {r['omega_b']:.5f} | {r['D_H']:.4e} | {r['z_D_H']:+.2f} | {r['Y_p']:.5f} | "
                 f"{r['z_Y_p']:+.2f} | {r['Li7_H']:.3e} | {r['z_Li7_H']:+.1f} |")
    L += ["", "Findings: FSOT's η leaf, its ω_b leaf and Planck's ω_b agree with each other to 0.4% and give the same light-element pattern. "
          "The network's own rate set moves D/H by 2% (PRIMAT vs NACRE II), as large as the measurement error: with PRIMAT rates even "
          "Planck's ω_b lands at −2.2σ, with NACRE II at −0.3σ. FSOT's closed-form D/H (+1.26σ) needs η10 = 5.98, 2.6% below its own η "
          "leaf, so the D/H leaf and the η leaf are mildly inconsistent through standard BBN. The Ω_m h² route (η10 = 7.25) is excluded by "
          "D/H at over 20σ, which confirms the H0 diagnosis above. Y_p sits inside 1.2σ for every input. Li-7/H misses by 14-25σ for every "
          "input including Planck's: that is the known cosmological lithium problem, not an FSOT-specific miss.", ""]
    for n in mt["notes"]:
        L.append(f"- {n}")
    vb = w5["vud"]
    tb = w5["theta23"]
    hs = vb["high_scale_reading"]
    rb = tb["running_bound"]
    L += ["", "## Weak-spot pass: V_ud and θ23 as tree-level or high-scale values", "",
          f"**V_ud.** {vb['fsot_now']} {hs['what']} Result: |V_ud| = {hs['vud_after']:.6f}, z {hs['z_after']:+.3f} (Δz {hs['delta_z']:+.4f}). "
          f"{hs['verdict']} {vb['radiative']}", "",
          "| other printed V_ud route (PDG 2026 rev. 67) | value | total unc | z |", "|---|---:|---:|---:|"]
    for r in vb["other_printed_routes"]:
        L.append(f"| {r['route']} | {r['value']} | {r['unc_total']} | {r['z']:+.2f} |")
    L += ["", vb["reading"], "",
          f"**θ23.** {tb['fsot_now']} {rb['what']} With m1 ≤ {rb['m1_max_eV']:.4f} eV, the largest shift is Δθ23 = {rb['max_delta_theta23_rad']:.2e} rad, "
          f"Δsin²θ23 = {rb['max_delta_sin2_theta23']:.2e}, against {rb['needed_delta_sin2_theta23']:+.4f} needed (at most {rb['max_z_change']:.4f} in z). "
          f"{rb['verdict']} {tb['octant']} {tb['msw']}", ""]
    li = d["lithium_pattern"]
    gm = li["grid_meta"]
    sn, nd, gp = li["sensitivities"], li["single_knob_needs"], li["gap_predictions"]
    L += ["## Lithium as a puzzle piece (Dec 9, 2026)", "",
          f"Status: {li['status']}. Runs: {gm['code']} commit `{gm['commit'][:12]}` ({gm['paper']}); base: {gm['base']}. {gm['local_patch']} "
          f"Rate shifts: {gm['rate_shift_convention']}.", "",
          f"Measured: Li-7/H {li['measured']['Li7_H']}, D/H {li['measured']['D_H']}, Y_p {li['measured']['Y_p']}. {li['measured']['pdg_note']}", "",
          "### How the miss behaves", "",
          "| config | η10 | N_eff | τn | rates | D/H (z) | Y_p (z) | ³He/H | Li-7/H (z) | ×measured | ⁷Be share | Li-6/H |",
          "|---|---:|---:|---:|---|---|---|---:|---|---:|---:|---:|"]
    for r in li["rows"]:
        rs = "NACRE II" if r["nacreii"] else ("PRIMAT" + ("".join(f" {k}{v:+.0f}σ" for k, v in r["rate_shift"].items())))
        L.append(f"| {r['config']} | {r['eta10']:.3f} | {r['N_eff']:.3f} | {r['tau_n']} | {rs} | {r['D_H']:.3e} ({r['z_D_H']:+.1f}) | {r['Y_p']:.4f} ({r['z_Y_p']:+.1f}) | "
                 f"{r['He3_H']:.3e} | {r['Li7_H']:.3e} ({r['z_Li7_H']:+.1f}) | {r['Li7_over_measured']:.2f} | {r['Be7_share']:.3f} | {r['Li6_H']:.2e} |")
    L += ["", f"Sensitivities at FSOT's η: d ln Li/d ln η = {sn['dlnLi_dlneta']:+.2f} (D/H {sn['dlnDH_dlneta']:+.2f}); d ln Li/dN_eff = {sn['dlnLi_dNeff']:+.3f}; "
          f"d ln Li/dτn = {sn['dlnLi_dtau_per_s']:+.1e} per s; NACRE II vs PRIMAT {100 * sn['nacreii_vs_primat']:+.1f}%. Each key rate at +1σ: "
          + ", ".join(f"{k} {100 * v:+.2f}%" for k, v in li["per_rate_1sigma"].items()) + f" (quadrature {100 * li['rate_sigma_frac']:.1f}%).", "",
          f"What a single knob would need to reach the measured Li-7 (log-linear, extrapolated): η10 ≈ {nd['eta10_for_measured_Li']:.2f}, where D/H ≈ "
          f"{nd['D_H_at_that_eta']:.1e} (z ≈ {nd['z_D_H_at_that_eta']:+.0f}); ΔN_eff ≈ {nd['DeltaNeff_for_measured_Li']:+.0f}, where Y_p ≈ {nd['Y_p_at_that_DeltaNeff']:.2f} "
          f"(z ≈ {nd['z_Y_p_at_that_DeltaNeff']:+.0f}); or {nd['rate_sigmas_for_measured_Li']:.0f}σ of the combined key-rate uncertainty. τn does nothing.", "",
          "Reading: the miss is a constant factor of about 3.8 (2.8 against the 2σ upper edge of the plateau value), it is the same for FSOT's η, Planck's η and "
          "the D/H-route η, D/H and Y_p stay within about 2.5σ in every standard run, and no single standard input can move Li-7 alone. "
          "95% of the mass-7 is made as ⁷Be, so it is a ⁷Be-production problem.", "",
          "### Shared misses in toe-data (FSOT vs the mainstream reference, same measured row)", "",
          "| miss | FSOT z | mainstream z | mainstream reference | same way | environment-dependent step | correction-light route |", "|---|---:|---:|---|---|---|---|"]
    for m in li["shared_misses"]:
        f = lambda x: "" if x is None else f"{x:+.2f}"
        sw = {True: "yes", False: "no", None: "untested"}[m["same_way"]]
        L.append(f"| {m['miss']} | {f(m['fsot'])} | {f(m['mainstream'])} | {m['mainstream_ref']} | {sw} | {m['environment_dependent_step']} | {m['correction_light_route']} |")
    L += ["", "### Published explanations and what FSOT can derive", "", "| class | status (as printed) | sources | FSOT |", "|---|---|---|---|"]
    for x in li["literature"]:
        L.append(f"| {x['class']} ({x['examples']}) | {x['status']} | {x['cites']} | {x['fsot']} |")
    L += ["", "No class yields a parameter-free mechanism from FSOT's structure; nothing is scored into the total.", "",
          "### Gap predictions (falsifiable, proposals awaiting Damian's review)", ""]
    L += [f"- {t}" for t in gp["statements"]]
    L += [f"- Depletion needed if FSOT's η is right: ×{gp['depletion_factor_needed_vs_PDG']:.2f} ({gp['depletion_dex']:.2f} dex) against PDG's plateau value.", "",
          "### Black holes and lithium", "", li["black_hole_link"], ""]
    cl = d["correction_light"]
    lb = cl["li_bound"]
    L += ["## Li-7: both lithium rows scored, each as its own leaf (approved by Damian, 2026-12-09, 4:05 PM EST; the bound itself 3:33 PM EST)", "",
          f"Ledger row #{lb['row_lower_bound']['id']} (variant pdg_2026_lower_bound, limit_kind = lower, printed {lb['row_lower_bound']['printed']}) sits beside the "
          f"two-sided row #{lb['row_two_sided']['id']}, which is a dial bar again, like #5555 (both lithium rows count). PDG 2026 review 24, eq. (24.4): \"{lb['row_lower_bound']['quote']}\" "
          f"Label: {lb['row_lower_bound']['mapping']}. Scoring is one-sided: at or above 1.45 × 10⁻¹⁰ is consistent (z = 0); below scores against the printed 0.25 × 10⁻¹⁰. "
          "The stored prediction (ledger prediction 34, theory run 2, rule 15) is the η leaf through PRyMordial with PRIMAT rates; NACRE II is shown beside it and is not stored.", "",
          "| prediction | Li-7/H | z against #422 (two-sided) | z against #5555 (lower bound) | 34 engine leaves + #422 only | 34 engine leaves + #5555 only (previous state) | both Li-7 leaves (stored) |", "|---|---:|---:|---:|---:|---:|---:|"]
    for r in lb["rows"]:
        L.append(f"| {r['label']} | {r['Li7_H']:.3e} | {r['z_two_sided']:+.2f} | {r['z_lower_bound']:+.2f} | {r['total_two_sided']:.2f} | {r['total_lower_bound']:.2f} | {r['total_both']:.2f} |")
    L += ["", f"Total z² now: {lb['total_z2_baseline']:.4f} over {d['scored_leaves']} leaves. {lb['total_definition_note']}", "",
          "## Correction-light measurements and the shared-shape test (Dec 9, 2026)", "",
          f"Status: {cl['status']}. Each row is in the ledger with use_for_dial = 0 and its source's own label; the label mapping (rows 34–43) was approved as the standard mapping. "
          "Values are read from the ledger; z uses the printed uncertainty on the prediction's side.", "",
          "| ledger row | observable | route | printed | source label → mapped | FSOT | z | correction-light? |", "|---|---|---|---|---|---|---:|---|"]
    for x in cl["ledger_rows"]:
        pr = x["printed"].replace("|", "\\|")
        L.append(f"| #{x['ledger_id']} | {x['observable']} | {x['route']} | {pr} | {x['label']} → {x['label_pgi'] or 'unmapped'} | {x['fsot']:.6g} | {x['z']:+.2f} | yes |")
    for x in cl["dependent"]:
        L.append(f"| #{x['id']} | {x['observable']} | {x['route']} | {x['printed']} | ledger | {x['fsot']:.6g} | {x['z']:+.2f} | no (correction-dependent) |")
    L += ["", "FSOT's Li-7 is the η leaf through standard BBN (PRyMordial, PRIMAT rates); on the A(Li) scale it is "
          f"{cl['fsot_values']['A_Li7']:.3f}. The H0DN paper also quotes the TDCOSMO 2025 value and calls it compatible at about 0.5σ.", "",
          "| observable | correction-dependent z | correction-light z values | all closer by z | all closer by central value |", "|---|---:|---|---|---|"]
    for o in ("H0", "Vud", "Li7_H"):
        t = cl["shared_shape_test"][o]
        L.append(f"| {o} | {t['dependent_z']:+.2f} | " + ", ".join(f"{q['key']} {q['z']:+.2f}" for q in t["light"]) +
                 f" | {'yes' if t['all_closer_by_z'] else 'no'} | {'yes' if t['all_closer_by_center'] else 'no'} |")
    L += [""] + [f"- {t}" for t in cl["shared_shape_test"]["reading"]]
    L += ["", "### Label-mapping rows added (approved by Damian, Dec 9, 2026, 3:45 PM EST)", "", "| row | source | source label | when | mapped label | basis |", "|---|---|---|---|---|---|"]
    for m in cl["added_mapping_rows"]:
        L.append(f"| {m['row']} | {', '.join(m['source_ids'])} | {m['label']} | {m['when'] or ''} | {m['pgi_label'] or 'unmapped'} | {m['decision']} |")
    L += ["", "### DESI DR2 Table V w_a rows (ledger observable w_a, side by side; none is a dial and w_a is in no total)", "",
          "| ledger row | variant | printed | limit | mapped label |", "|---|---|---|---|---|"]
    for r in cl["desi_wa_rows"]:
        L.append(f"| #{r['id']} | {r['variant']} | {r['value_text']} | {r['limit_kind'] or ''} | {r['unc_label_pgi'] or 'unmapped'} |")
    L += [""]
    w = d["w_a"]
    L += ["", "## w_a against DESI DR2 Table V", "", f"FSOT values: " + "; ".join(f"{k} = {v:.6f}" for k, v in w["fsot_values"].items()) + ".",
          "", f"{w['stored_freeze']} {w['ledger_status']}.", "", "| model | data | printed w_a | " + " | ".join(["z (engine)", "z (freeze closure)"]) + " |", "|---|---|---|---:|---:|"]
    for r in w["rows"]:
        vals = [(f"{v:+.2f}" if isinstance(v, float) else v) for v in r["z"].values()]
        L.append(f"| {r['model']} | {r['dataset']} | {r['printed']} | {vals[0]} | {vals[1]} |")
    L += ["", "## Unified form?", "", d["unified_form"], "", "## Baseline (pinned engine, active dial rows)", "",
          "| leaf | variant | predicted | z | bar |", "|---|---|---:|---:|---|"]
    for b in d["baseline"]:
        L.append(f"| {b['observable_id']} | {b['variant']} | {_val(b['predicted'])} | {_fmt(b['z'])} | {b['bar']} |")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    d = build()
    js = json.dumps(d, indent=1, ensure_ascii=False, default=str) + "\n"
    md = render_md(d)
    pj, pm = ROOT / "reports" / "fsot_refine.json", ROOT / "reports" / "fsot_refine.md"
    if a.check:
        ok = pj.exists() and pm.exists() and pj.read_text(encoding="utf-8") == js and pm.read_text(encoding="utf-8") == md
        print("fsot_refine report is current" if ok else "fsot_refine report is stale")
        return 0 if ok else 1
    pj.write_text(js, encoding="utf-8")
    pm.write_text(md, encoding="utf-8")
    print(f"wrote {pm.relative_to(ROOT)} and {pj.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
