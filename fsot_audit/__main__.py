"""python -m fsot_audit [--check]: writes reports/fsot_data_map.md and .json (report-only)."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sqlite3
import sys

from . import analysis as A
from . import engine_variant as V
from . import notes as N
from .sources import SOURCES, ref

ROOT = V.ROOT
PIN = "aeb2adad6e80f487772c5df90a2e3dda71624ab831a6a83b94ab471ac9aac170"
REFINE = ROOT / "reports" / "fsot_refine.json"
HISTORY = ROOT / "vendor" / "fsot-lean-history" / "commits.tsv"
# First message lines that record a match against a target or a polish (case-insensitive).
POSTHOC = re.compile(r"\bwas\b.*\b(against|vs)\b|\badd(ed|s)?\b.*%|leftover|polish|knob|->.*%|→.*%|\(\d+\.?\d*%\)", re.I)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def quote(path, phrase):
    for ln in (ROOT / path).read_text(encoding="utf-8").splitlines():
        if phrase in ln:
            return ln.strip()
    raise SystemExit(f"{path}: phrase not found: {phrase!r}")


def _fmt(s, vals):
    return s.format(**vals) if "{" in s else s


def build():
    if sha(V.VENDOR / "fsot_compute.py") != PIN:
        raise SystemExit("engine pin mismatch")
    refine = json.loads(REFINE.read_text(encoding="utf-8"))
    runner = V.Runner()
    try:
        base = runner.run()
        runner.base = base
        F = V._load(V.SRC_C)
        runner.lm._NOTES.clear()
        items = runner.lm.bundle(runner.conn)
        items = items["predictions"] + items["gaps"]
        card = A.scorecard(runner, base, items)
        total = sum(r["z"] ** 2 for r in card)
        if abs(total - refine["sum_z2_baseline"]) > 1e-6:
            raise SystemExit(f"scorecard total {total} != fsot_refine baseline {refine['sum_z2_baseline']}")
        abl = A.ablation(runner, base, card)
        F = V._load(V.SRC_C)
        fam = A.family(F)
        le = []
        for obs, (lo, hi, expr) in A.le_targets(card).items():
            r = A.look_elsewhere(fam, lo, hi)
            r.update({"leaf": obs, "expression": expr, "window_is": "(N_eff − 3)/2 within the measured 1σ bar" if obs == "N_eff" else "measured 1σ bar as printed"})
            le.append(r)
        om = [r for r in card if r["observable_id"] == "Omega_m"][0]
        conn = sqlite3.connect(ROOT / "toe.sqlite")
        v, up, dn = conn.execute("SELECT value_real, unc_plus, unc_minus FROM measurement WHERE id=?", (om["measurement_id"],)).fetchone()
        clue = A.look_elsewhere(fam, v - dn, v + up)
        clue.update({"leaf": "0.31555 = |S_cosm|·A_bleed/A_in vs Ω_m", "expression": "|S_cosm|*A_bleed/A_in", "window_is": "Planck Ω_m 1σ bar"})
        le.append(clue)
        lenz = {"six_pi5": 6 * math.pi ** 5}
    finally:
        runner.close()
    ext_rows, ext_n = A.external_repeats()

    # ---------- patterns ----------
    lp, ws, cd = refine["lithium_pattern"], refine["weak_spots"], refine["cosmology_dh_diagnosis"]
    li_base = [r for r in lp["rows"] if r["config"] == "base"][0]
    li_planck = [r for r in lp["rows"] if r["config"] == "planck_eta"][0]
    sk = lp["single_knob_needs"]
    zcard = {r["leaf"]: r["z"] for r in card}
    io = [c for c in refine["candidates"] if c["id"] == "pmns-inverted-ordering"][0]
    io_z = {r["observable_id"]: r["z_after"] for r in io["leaves"]}
    h0rows = []
    for r in ws["h0_reading"]:
        lab = r["row"].lower()
        cls = ("CMB only" if ("planck_2018_lcdm" in lab or "quoted_early" in lab) else
               "BAO-based" if ("bao" in lab or "desi" in lab) else "distance ladder" if "local" in lab else
               "lensing time delay" if ("tdcosmo" in lab or "h0licow" in lab) else "masers" if "mcp" in lab else
               "standard sirens" if "gw" in lab else "other")
        h0rows.append({"row": r["row"], "class": cls, "measured": r["measured"], "z": r["z"], "dial": r.get("dial")})
    vud = ws["vud"]["other_printed_routes"]
    vals = {"z_wm": cd["z_Omega_m_h2_vs_planck"], "z_wb": cd["z_omega_b_cosmo"], "z_dh_eta": li_base["z_D_H"],
            "z_dh_leaf": zcard["D_H|pdg_2026_recommended"], "z_desi": [r for r in h0rows if "desi_dr2_bbn_bao" in r["row"]][0]["z"],
            "z_planck": zcard["H0|planck_2018_lcdm"], "z_local": zcard["H0|h0dn_2026_local"], "li_ratio": li_base["Li7_over_measured"],
            "z_li": li_base["z_Li7_H"], "z_li_planck": li_planck["z_Li7_H"], "eta_need": sk["eta10_for_measured_Li"],
            "z_dh_need": sk["z_D_H_at_that_eta"], "dneff": sk["DeltaNeff_for_measured_Li"], "z_yp_need": sk["z_Y_p_at_that_DeltaNeff"],
            "row_floor": refine["vud_row1_floor"]["min_sum_z2"], "row_now": refine["vud_row1_floor"]["fsot_now_sum_z2"],
            "z_n1": vud[0]["z"], "z_n2": vud[1]["z"],
            "z_io": io_z.get("sin2_23", float("nan")), "z_dcp_io": io_z.get("delta_cp", float("nan"))}
    allhist = [l.split("\t") for l in HISTORY.read_text(encoding="utf-8").splitlines() if l.strip()]
    hist = [h for h in allhist if POSTHOC.search(h[2])]
    k_row = [a for a in abl if a["term"] == "K"][0]
    vals.update({"n_posthoc": len(hist), "n_commits": len(allhist),
                 "example": [h[2] for h in hist if h[0].startswith("6fad2a4")][0][:120],
                 "k_moved": k_row["n_observables_moved"], "n_obs": len({r["observable_id"] for r in card})})
    reqs = [{k: _fmt(v, vals) for k, v in q.items()} for q in N.requirements()]
    numer = [{k: _fmt(v, vals) for k, v in q.items()} for q in N.numerology()]
    linked = [
        {"relation": "Li-7/H from FSOT's η and N_eff leaves (standard BBN)", "z": li_base["z_Li7_H"], "form_choice": "none (derived)"},
        {"relation": "D/H from FSOT's η leaf (standard BBN)", "z": li_base["z_D_H"], "form_choice": "none (derived)"},
        {"relation": "Y_p from FSOT's η leaf (standard BBN)", "z": li_base["z_Y_p"], "form_choice": "none (derived)"},
        {"relation": "Ω_m·h² from the Ω_m and H0 leaves vs Planck", "z": cd["z_Omega_m_h2_vs_planck"], "form_choice": "none (definition)"},
        {"relation": "ω_b = Ω_m h² − ω_c − ω_ν from the leaves", "z": cd["z_omega_b_cosmo"], "form_choice": "none (definition)"},
        {"relation": "|V_ud| = sqrt(1 − λ²) from the λ seed (unitarity)", "z": zcard["Vud|pdg_2026_magnitude"], "form_choice": "none (unitarity)"},
    ] + [{"relation": f"|{o}| from the four Wolfenstein seeds", "z": zcard[f"{o}|pdg_2026_magnitude"], "form_choice": "shared seeds"}
         for o in ("Vcs", "Vcb", "Vub", "Vtd", "Vts", "Vtb", "Vcd")]
    ckm = [r for r in card if r["observable_id"].startswith("V")]
    dof = {"continuous_free_parameters_now": 0,
           "decimal_knobs_before_ba6a828": 3,
           "engine_result_rows_with_target_beside_form": (V.SRC_C.count("Result(") - 1),
           "scored_observables": vals["n_obs"],
           "observables_with_their_own_closed_form": len({r["observable_id"] for r in card if r["blocks"] > 0 and not r["observable_id"].startswith("V")}) + 1,
           "ckm_magnitudes_from_four_seeds": len({r["observable_id"] for r in ckm}),
           "ckm_net_constraints": len({r["observable_id"] for r in ckm}) - 4,
           "mean_blocks_per_closed_form": sum(r["blocks"] for r in card if r["blocks"]) / sum(1 for r in card if r["blocks"]),
           "lean_history_commits_total": vals["n_commits"], "lean_history_posthoc_lines": vals["n_posthoc"]}
    for a in abl:
        a["dz_dln_top"] = dict(list(a.pop("dz_dln").items())[:6])
    return {"title": "FSOT data map", "status": N.STATUS, "engine_sha256": PIN, "fsot_refine_json_sha256": sha(REFINE),
            "lean_history_sha256": sha(HISTORY), "total_sum_z2": total, "n_leaves": len(card),
            "n_inside": sum(1 for r in card if r["bar"] == "inside"), "scorecard": card, "ablation": abl, "dof": dof,
            "linked": linked, "h0_by_class": h0rows, "vud_routes": vud, "external_repeats": ext_rows, "external_quantities": ext_n,
            "nonleaf": [{"what": w, "report": p, "quote": quote(p, ph)} for w, p, ph in N.NONLEAF_QUOTES],
            "requirements": reqs, "numerology": numer, "look_elsewhere": le, "lenz": lenz, "values": vals,
            "lean_history_posthoc": [{"sha": h[0][:12], "date_utc": h[1], "first_line": h[2]} for h in hist],
            "sources": {k: ref(k) for k in SOURCES}}


def _z(x):
    return "" if x is None else f"{x:+.3f}"


def render(d):
    L = ["# FSOT data map: where the data points (report-only)", "",
         f"**Status: {d['status']}**", "",
         "Generated by `python -m fsot_audit` from the pinned engine (sha256 `" + d["engine_sha256"][:12] + "…`, AEB2AD), the ledger "
         "(`toe.sqlite`), `reports/fsot_refine.json` (sha256 `" + d["fsot_refine_json_sha256"][:12] + "…`) and the other reports named below. "
         "z = (prediction − measured) / the printed uncertainty on the prediction's side.", ""]
    ab = d["ablation"]
    lb = [a["term"] for a in ab if a["class"] == "load-bearing" and not a["math_constant"]]
    su = [a["term"] for a in ab if a["class"] == "single-use"]
    inert = [a["term"] for a in ab if a["class"] == "inert"]
    v = d["values"]
    own = [r for r in d["scorecard"] if r["blocks"] > 0]
    own_n, own_in = len(own), sum(1 for r in own if r["bar"] == "inside")
    own_out = [f"{r['leaf']} {r['z']:+.2f}" for r in own if r["bar"] == "outside"]
    L += ["## Plain summary", "",
          f"- **Score:** {d['n_leaves']} scored leaves, {d['n_inside']} inside their 1σ bar, total z² = {d['total_sum_z2']:.4f}. "
          "Most of the total is one leaf: Li-7 against the two-sided PDG row (z = +16.19).",
          f"- **What carries weight:** {len(lb)} engine terms move two or more observables ({', '.join(lb)}). "
          f"Single-use (moves one observable only, so it could be tuned to it): {', '.join(su) or 'none'}. Inert for every scored leaf: {', '.join(inert)}.",
          f"- **Terms that touch only one or two observables** (fit risk, because each can be tuned to what it touches): {', '.join(a['term'] + ' (' + ', '.join(a['observables_moved']) + ')' for a in ab if 0 < a['n_observables_moved'] <= 2)}. "
          "Almost all of them sit in the cosmology sector.",
          f"- **The constants are pinned very tightly:** a 1% change in POOF raises Σz² from {d['total_sum_z2']:.1f} to {[a for a in ab if a['term']=='POOF'][0]['plus1']['sum_z2']:.2g}; "
          f"POOF must be right to about {[a for a in ab if a['term']=='POOF'][0]['one_sigma_step_frac']:.0e} (relative) before any leaf moves by 1σ. Nudging a constant cannot repair a wrong form.",
          f"- **Own-form leaves mostly pass; the relations FSOT does not choose carry the big misses.** {own_in} of {own_n} leaves written as an engine closed form are inside "
          f"(outside: {', '.join(own_out)}). The relations fixed by definitions or standard physics (BBN from FSOT's η, Ω_m·h² from its Ω_m and H0, CKM unitarity) give "
          f"Li-7 {v['z_li']:+.1f}σ, D/H from η {v['z_dh_eta']:+.1f}σ, Ω_m h² {v['z_wm']:+.1f}σ and the implied ω_b {v['z_wb']:+.1f}σ. "
          "The CKM block is the honest exception: nine magnitudes from four seeds, all inside except V_ud, which is the unitarity question itself.",
          "- **Repeated across theories:** θ23 is missed high by every outside theory that predicts it (3 of 3) and by FSOT. The NuFIT 6.1 normal-ordering value (0.470) sits in the lower octant; "
          "all four predictions are above it (the outside rows are in section 3).",
          "- **The look-elsewhere test says most single-observable matches carry little evidence on their own:** two-term expressions in the "
          "engine's own vocabulary land inside most 1σ bars by chance (table in section 5).",
          "- **The repository history documents the method:** commit messages of the form 'X was A against B. Add term. 0.03%'. "
          "That is fitting by choice of form. A correct FSOT must fix its rules first and predict blind.",
          "- **The five requirements that matter most** are in section 4: close the cosmology sum, split or explain H0, get Li-7 without moving D/H, "
          "say whether the CKM row is unitary, and pick one neutrino ordering.", ""]

    L += ["## 1. Scorecard (all scored leaves)", "",
          "| leaf | measured (ledger id, source) | FSOT | z | bar | closed form | blocks | engine terms it names |", "|---|---|---:|---:|---|---|---:|---|"]
    for r in d["scorecard"]:
        L.append(f"| {r['leaf']} | {r['measured']} (#{r['measurement_id']}, {r['source_id']}) | {r['predicted']:.6g} | {r['z']:+.3f} | {r['bar']} | "
                 f"`{r['expression']}` | {r['blocks']} | {', '.join(r['direct_terms'])} |")
    L += ["", "Blocks = named quantities plus integer literals in the leaf's closed form (a rough count of form choices).", ""]

    L += ["## 2. Term ablation", "",
          "Each engine constant was multiplied by 1.01 and by 0.99, then set to 1 and to 0, in a throwaway copy of the pinned engine; everything "
          "computed from it downstream follows (the engine builds its constants in order at import). The Li-7 leaves follow η and N_eff through "
          "PRyMordial's own log-sensitivities (vendor/bbn-prymordial/li_grid.json). Classes: **load-bearing** = moves ≥ 2 observables; "
          "**single-use** = moves exactly one (could be tuned to it: a fit risk); **inert** = moves none. "
          "'Pinned at 1%' = observables a 1% change would move by ≥ 1σ (the data that constrain the term). "
          "'Named directly' = observables whose closed form writes the term (what it was put in for). "
          "1σ step = the fractional change in the term that moves the most sensitive leaf by 1σ.", "",
          "| term | definition | class | observables moved | pinned at 1% | named directly | 1σ step | Σz² at +1% | Σz² set to 1 | Σz² set to 0 |",
          "|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]

    def s(x):
        if "error" in x:
            return "breaks"
        return "n/a" if x["sum_z2"] is None else f"{x['sum_z2']:.4g}"
    for a in ab:
        nm = a["term"] + (" (math constant)" if a["math_constant"] else "")
        st = "" if a["one_sigma_step_frac"] is None else f"{a['one_sigma_step_frac']:.1e}"
        L.append(f"| {nm} | `{a['definition'][:60]}` | {a['class']} | {a['n_observables_moved']} | {len(a['observables_pinned_at_1pct'])} | "
                 f"{len(a['observables_named_directly'])} | {st} | {s(a['plus1'])} | {s(a['set_to_1'])} | {s(a['set_to_0'])} |")
    dof = d["dof"]
    L += ["", "### Degrees of freedom", "",
          f"- Continuous free parameters in the engine now: {dof['continuous_free_parameters_now']} (the {dof['decimal_knobs_before_ba6a828']} decimal knobs were replaced by π identities in FSOT-2.1-Lean ba6a828).",
          f"- Discrete form choices: {dof['observables_with_their_own_closed_form']} of {dof['scored_observables']} scored observables have their own closed form "
          f"(mean {dof['mean_blocks_per_closed_form']:.1f} blocks each). One form per observable means the forms, not the constants, are the fit freedom.",
          f"- The engine file prints {dof['engine_result_rows_with_target_beside_form']} `Result(name, form, value, target)` rows: each form is written next to its target.",
          f"- Genuine over-constraint: the CKM block ({dof['ckm_magnitudes_from_four_seeds']} magnitudes from 4 seeds, {dof['ckm_net_constraints']} net constraints) and the derived relations in the table below.", "",
          "### Relations FSOT does not get to choose", "", "| relation | z | form choice |", "|---|---:|---|"]
    for r in d["linked"]:
        L.append(f"| {r['relation']} | {r['z']:+.3f} | {r['form_choice']} |")

    L += ["", "## 3. Patterns in the misses", "", "### H0 by probe class (FSOT 68.445)", "", "| row | class | measured | z | dial |", "|---|---|---|---:|---|"]
    for r in d["h0_by_class"]:
        L.append(f"| {r['row']} | {r['class']} | {r['measured']} | {r['z']:+.3f} | {'yes' if r['dial'] else ''} |")
    L += ["", "FSOT's H0 is a BAO-class number: it matches the DESI BAO rows and misses the CMB-only and distance-ladder rows in opposite directions.", "",
          "### CKM first row", "", f"FSOT |V_ud| = 0.974324 (unitary row). Superallowed (#356) z = {[r['z'] for r in d['scorecard'] if r['leaf']=='Vud|pdg_2026_magnitude'][0]:+.3f}; "
          + "; ".join(f"{r['route']} z = {r['z']:+.2f}" for r in d["vud_routes"]) + ". "
          f"No exactly unitary row can get below Σz² = {v['row_floor']:.3f} on V_ud and V_us together (FSOT {v['row_now']:.3f}): the miss is the unitarity question itself, shared with the SM.", "",
          "### Light elements (D/H, Y_p, Li-7)", "",
          f"At FSOT's η: Li-7 ×{v['li_ratio']:.2f} the measured value (z {v['z_li']:+.2f}; Planck's η gives {v['z_li_planck']:+.2f}, the same miss). "
          f"The same η gives D/H z {v['z_dh_eta']:+.2f}, while FSOT's separate D/H closed form gives {v['z_dh_leaf']:+.2f}: two FSOT leaves disagree about the baryon density.", "",
          "### θ23", "", f"FSOT sin²θ23 = 0.5469: z +4.53 against NuFIT 6.1 normal ordering, {v['z_io']:+.2f} against inverted ordering (but δ_CP then goes to {v['z_dcp_io']:+.2f}).", "",
          f"### Misses repeated across outside theories ({d['external_quantities']} measured quantities scored in data/external_theories)", "",
          "| measurement | quantity | measured | theories scored | theories missing by > 2σ | signs |", "|---|---|---|---:|---:|---|"]
    for e in d["external_repeats"]:
        L.append(f"| {e['ref']} | {e['quantity']} | {e['measured']} | {e['n_theories']} | {e['n_miss']} | {e['signs']} |")
    L += ["", "### Findings outside the scored leaves (quoted from the reports)", ""]
    for q in d["nonleaf"]:
        L.append(f"- **{q['what']}** (`{q['report']}`): {q['quote']}")
    L += ["", "## 4. Requirements for a correct FSOT", ""]
    for i, q in enumerate(d["requirements"], 1):
        L += [f"### 4.{i} {q['pattern']}", "", f"- **Must produce:** {q['must_produce']}", f"- **Mainstream:** {q['mainstream']}",
              f"- **Would confirm a derivation (data it was not tuned on):** {q['confirm_with']}", ""]
    L += ["## 5. Numerology audit", "",
          "### Look-elsewhere counts", "",
          f"Family: every a·X^p and a·X^p·Y^q with X, Y from {len(A.VOCAB)} engine terms, p, q ∈ ±1..±3, a ∈ {{1, 2, 3, 1/2, 1/3}} "
          f"({d['look_elsewhere'][0]['family_size']} values). For each window: how many family members land inside, and for 2000 random targets "
          "(log-uniform within ×2 of the measured value, same relative window width) the mean number of hits and the chance of at least one. "
          "The real search space is larger (the stored leaves use more blocks), so these are lower bounds on the trial factor "
          f"({ref('gross_vitells2010')}).", "",
          "| leaf | FSOT form | window | hits | mean hits, random target | P(≥1 hit), random target |", "|---|---|---|---:|---:|---:|"]
    for r in d["look_elsewhere"]:
        L.append(f"| {r['leaf']} | `{r['expression']}` | {r['window'][0]:.6g} – {r['window'][1]:.6g} ({r['window_is']}) | {r['hits']} | "
                 f"{r['mean_hits_random_target']:.2f} | {r['P_at_least_one_random_target']:.3f} |")
    L += ["", "A probability near 1 means a hit in that window carries no evidence by itself. A probability near 0 means the window is narrow "
          "enough that a two-term hit would be notable, which is why the FSOT forms there are longer.", "",
          "### Post-hoc items", "", "| item | provenance | status | what would legitimise it |", "|---|---|---|---|"]
    for q in d["numerology"]:
        L.append(f"| {q['item']} | {q['provenance']} | {q['status']} | {q['legitimise']} |")
    L += ["", f"### FSOT-2.1-Lean commits whose first line records a match or polish ({len(d['lean_history_posthoc'])} of {d['dof']['lean_history_commits_total']}, vendor/fsot-lean-history/commits.tsv)", "",
          "| commit | date (UTC) | first line as written |", "|---|---|---|"]
    for h in d["lean_history_posthoc"]:
        L.append(f"| [{h['sha'][:7]}](https://github.com/dappalumbo91/FSOT-2.1-Lean/commit/{h['sha']}) | {h['date_utc'][:10]} | {h['first_line'].replace('|', '/')} |")
    L += ["", "## Proposals (not applied)", "",
          "- Proposal 1: add the closure relations in section 2 (Ω_m h² = ω_b + ω_c + ω_ν; BBN from the η leaf) as report-only checks, "
          "so a future form change that breaks them is visible. Justification: they are the only places FSOT cannot choose a form. Needs Damian's yes before any gate.",
          "- Proposal 2: before any new leaf form, record the trial count (how many forms were tried) beside it, so the look-elsewhere factor is known.",
          "- Proposal 3: state the neutrino mass ordering FSOT predicts before JUNO publishes.", "",
          "## Sources", ""]
    for k, s_ in d["sources"].items():
        L.append(f"- `{k}`: {s_}")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    d = build()
    js = json.dumps(d, indent=1, ensure_ascii=False, default=str) + "\n"
    md = render(d)
    pj, pm = ROOT / "reports" / "fsot_data_map.json", ROOT / "reports" / "fsot_data_map.md"
    if a.check:
        ok = pj.exists() and pm.exists() and pj.read_text(encoding="utf-8") == js and pm.read_text(encoding="utf-8") == md
        print("fsot_data_map report is current" if ok else "fsot_data_map report is stale")
        return 0 if ok else 1
    pj.write_text(js, encoding="utf-8")
    pm.write_text(md, encoding="utf-8")
    print(f"wrote {pm.relative_to(ROOT)} and {pj.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
