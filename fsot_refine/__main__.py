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
        broke = [l["observable_id"] for l in leaves if l["bar_before"] == "inside" and l["bar_after"] == "outside"]
        joined = [l["observable_id"] for l in leaves if l["bar_before"] == "outside" and l["bar_after"] == "inside"]
        verdict = ("improves the total without breaking an inside leaf" if total1 < total0 and not broke
                   else "rejected: breaks an inside leaf" if broke else "rejected: raises the total")
        if c["id"] == "pmns-inverted-ordering":
            verdict += " (test only; dial ordering unchanged)"
        out.append({k: v for k, v in c.items() if k != "new"} | {
            "status": C.STATUS, "leaves": leaves, "sum_z2_before": total0, "sum_z2_after": total1,
            "delta_sum_z2": total1 - total0, "inside_broken": broke, "outside_to_inside": joined, "verdict": verdict})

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
    return {
        "title": "FSOT refinement candidates (report-only)",
        "status": "Every candidate is a proposal awaiting Damian's review. Nothing here changes the engine, lean_more.py, a freeze, "
                  "a rule, a gate, a tolerance or a stored prediction.",
        "engine_sha256": sha,
        "scored_leaves": len(base),
        "sum_z2_baseline": total0,
        "baseline": [{"observable_id": k[0], "variant": k[1], "predicted": pred[k], "z": z, "bar": R.bar(z)} for k, z in base.items()],
        "candidates": out,
        "combined_improving": {"ids": good, "sum_z2_after": _combined(out, base, good)},
        "stopped": C.STOPPED,
        "vud_row1_floor": floor,
        "h0_non_dial_rows": nondial,
        "sources": SOURCES,
        "unified_form": UNIFIED,
    }


def _combined(out, base, ids):
    z = dict(base)
    for c in out:
        if c["id"] in ids:
            for l in c["leaves"]:
                z[(l["observable_id"], "with_SK_NO" if l["variant"] == "with_SK_IO" else l["variant"])] = l["z_after"]
    return sum(v * v for v in z.values())


UNIFIED = (
    "No single physical correction emerged. The candidates that lower the total are both definition maps: they evaluate the "
    "measured quantity's exact published definition (PDG eqs. 12.3-12.4 for the CKM moduli; NuFIT's Δm²3ℓ ≡ Δm²31 with "
    "Δm²31 = Δm²32 + Δm²21) on FSOT's existing seeds instead of a truncated or differently labelled stand-in. That can be "
    "written as one layer, prediction = O_measured(FSOT seeds), where O is the observable's printed definition, and it adds "
    "no parameter. It is bookkeeping, not new physics, and it does not touch the real misses: H0 (an open tension), "
    "sin²θ23 (octant; running needs an unprinted absolute mass), D/H (FSOT's own cosmology leaves imply a baryon density "
    "far from Planck's, so the mainstream BBN chain makes D/H worse), V_ud (bounded by the row-1 theorem) and w_a (no "
    "toe-data measurement)."
)


def _fmt(x, nd=4):
    return "" if x is None else (f"{x:+.{nd}f}" if isinstance(x, float) else str(x))


def _val(x):
    return f"{x:.6g}" if isinstance(x, float) else str(x)


def render_md(d):
    L = [f"# {d['title']}", "", f"**{d['status']}**", "",
         "Generated by `python -m fsot_refine` from the pinned engine (sha256 `" + d["engine_sha256"][:12] + "…`, edition AEB2AD) "
         "replayed through `tools/residuals.py`, against the active toe-data dial rows. z = (prediction − measured) / the printed "
         "uncertainty on the prediction's side. The score is the sum of z² over all "
         f"{d['scored_leaves']} scored engine leaves (both H0 rows count). Baseline: **{d['sum_z2_baseline']:.4f}**.", "",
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
