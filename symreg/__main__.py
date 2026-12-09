"""python -m symreg [--check] : write (or check) reports/symreg_pilot.{md,json} from symreg/results/pilot_fast_v1.json."""
from __future__ import annotations

import json
import sys

from symreg import config as C
from symreg import report as R

HEADER = "REPORT-ONLY / HYPOTHESIS TEST awaiting Damian's review. Touches no ledger, rule, gate, tolerance, score, label mapping or freeze."


def _f(v, n=3):
    return "n/a" if v is None else (f"{v:.{n}f}" if isinstance(v, float) else str(v))


def _p(v):
    return "n/a" if v is None else (f"{v:.3f}" if v >= 0.001 else f"{v:.1e}")


def verdict(d):
    if d["survives"]:
        return "**survives**"
    why = []
    if not d["selected_variables"] and d.get("selected") and d["n_null"] and "regression" in d.get("_kind", ""):
        why.append("the search's answer was a plain constant (no law)")
    if not d["passes_held_out"]:
        why.append("no held-out gain")
    if not d["passes_cv"]:
        why.append("no day-CV gain")
    if not d["beats_null"]:
        why.append("does not beat the null")
    return "does not survive (" + "; ".join(why) + ")"


def build():
    res = R.load_results()
    cfg_path = R.CONFIGS / f"{R.PILOT}.json"
    cfg = C.load(cfg_path)
    a = R.analyse(cfg, res)
    a["config_sha256_on_disk"] = C.sha256(cfg_path)
    a["config_locked_sha256"] = C.lock_entries()[cfg_path.name]["sha256"]
    a["config_versions"] = C.lock_entries()
    for t in a["targets"]:
        a["targets"][t]["_kind"] = cfg["targets"][t]["kind"]
    T = a["targets"]
    wi, wb, fs = T.get("wait_inside"), T.get("wait_between"), T.get("fluence_shape")
    L = [f"# Guarded symbolic regression: pilot on FRB 20201124A (FAST)", "", HEADER, ""]
    L += ["## Summary", ""]
    L += ["We let a free equation-finding program (PySR) search the 1,863 FAST bursts from FRB 20201124A "
          "(Xu et al. 2022, Nature 609, 685) for formulas, with six guards fixed in advance so it cannot turn into a numerology "
          "machine: unit checks, a simplicity penalty, held-out days, shuffled and synthetic null data, a settings file locked "
          "by its hash before the run, and no language model judging anything.", ""]
    surv = [t for t, d in T.items() if d["survives"]]
    L.append("- **What survived:** " + (", ".join(f"the {t} formula" for t in surv) if surv else "nothing")
             + f" ({len(surv)} of {len(T)} targets).")
    if fs:
        pk = fs.get("peak_over_completeness")
        L.append(f"- **Fluence shape:** the selected formula for the number of bursts per 0.1 dex of fluence is `{fs['selected']}`. "
                 + (f"It peaks at {_f(fs.get('peak_Jyms'), 3)} Jy ms ({_f(pk, 1)}× the completeness limit). " if fs.get("peak_inside_range") else
                    f"In plain words: the count per decade of fluence is nearly flat just above the completeness limit and falls to half by "
                    f"about {_f(fs.get('half_count_fluence_Jyms'), 1)} Jy ms, then keeps dropping exponentially, so bursts run out above a few Jy ms. ")
                 + f"It beats the best power law on the held-out days by {_f(fs['held_out_skill'], 3)} nats per burst; "
                 f"none of the {fs['n_null']} power-law null data sets did as well (p = {_p(fs['null_p'])}, Holm {_p(fs['null_p_holm'])}). "
                 + ("It survives: the burst sizes have a scale (a cut-off), they are not scale-free." if fs["survives"] else "It does not survive."))
    if wi:
        L.append(f"- **Waits inside an opening (< 1 s):** the locked selection rule picked "
                 + ("a plain constant" if not wi["selected_variables"] else f"`{wi['selected']}`")
                 + f" from {wi['n_train']} training waits"
                 + (", i.e. no law. " if not wi["selected_variables"] else ". ")
                 + ("Some bigger formulas on the search's shortlist did a little better on the held-out days, but they are not counted (see below). " if any((e['held_out_skill'] or 0) > 0 and e['complexity'] > 1 for e in wi['front']) else "")
                 + ("The power check shows why this is not a 'no': a planted law as weak as frb_flow's ρ ≈ 0.24 link was also missed with this few waits, while a strong one was found." if wi['injection'] and not wi['injection'][-1]['found_variables'] and wi['injection'][0]['found_variables'] else ""))
    if wb:
        L.append(f"- **Quiet time between openings (≥ 1 s):** "
                 + ("a plain constant again" if not wb["selected_variables"] else f"`{wb['selected']}`")
                 + f" from {wb['n_train']} training waits: "
                 + ("nothing about the last burst or the opening that just ended predicts how long the source stays quiet. This matches frb_flow's 'no memory across the long gaps'." if not wb["selected_variables"] else f"held-out skill {_f(wb['held_out_skill'])}, null p {_p(wb['null_p_holm'])} (Holm)."))
        if wb["injection"]:
            ok = [i for i in wb["injection"] if i["found_variables"]]
            L.append(f"  The power check here found {len(ok)} of {len(wb['injection'])} planted laws "
                     f"(shares {', '.join(str(i['share']) for i in wb['injection'])}), so with {wb['n_train']} waits a real link of "
                     + ("even the weak size would have shown up." if len(ok) == len(wb["injection"]) else "the strong size would have shown up; the weak one would not."))
    L.append(f"- **Locked settings:** `symreg/configs/{R.PILOT}.json`, sha256 `{a['config_sha256']}` (locked 2026-12-09 5:23 PM EST, "
             "committed and pushed before the first real run). Data tables hash `" + str(a["design_sha256"]) + "`.")
    L += ["", "## How to read the numbers", "",
          "- **Held-out skill (waits):** how much of the scatter in log(wait) on the held-out days the formula explains beyond "
          "a constant typical wait. 0 = no better, 1 = perfect. Training used the first 60% of observing days only.",
          "- **Held-out skill (fluence shape):** how much more likely the held-out bursts are under the formula than under the "
          "best power law, in nats per burst (> 0 = better than a power law).",
          "- **Day-CV:** the same formula with its constants refitted on 4 of 5 blocks of days and scored on the fifth.",
          "- **Null p:** the identical search was rerun on data where any real link was destroyed (waits shuffled within each "
          "day, or replaced by random waits; fluences drawn from a power law). p is the share of those runs that did at least "
          "as well as the real data. Holm corrects for testing three targets.",
          "- **MDL-BIC:** how the one answer per run is chosen from the shortlist (training data only): misfit + cost of each "
          "fitted constant + cost of writing the formula down. A bigger formula has to pay for its extra pieces.", ""]
    L += ["## Results", "", "| target | selected formula | train / test | held-out skill | day-CV mean | null p (shuffled / synthetic) | Holm p | verdict |",
          "|---|---|---|---|---|---|---|---|"]
    for t, d in T.items():
        pk = d["null_p_by_kind"]
        L.append(f"| {t} | `{d['selected']}` | {d['n_train']} / {d['n_test']} | {_f(d['held_out_skill'], 4)} | {_f(d['cv_mean'], 4)} | "
                 f"{_p(pk.get('perm'))} / {_p(pk.get('synth'))} | {_p(d['null_p_holm'])} | {verdict(d)} |")
    L += ["", "Null runs per target: " + ", ".join(f"{t} {d['n_null']} ({', '.join(f'{k} {v}' for k, v in d['n_null_by_kind'].items())})" for t, d in T.items())
          + ". Share of null runs whose answer was a plain constant: "
          + ", ".join(f"{t} {_f(d['null_selected_constant_frac'], 2)}" for t, d in T.items()) + ".", ""]
    if fs:
        L += [f"Fluence shape details: training power-law index a = {_f(fs.get('powerlaw_index_train'), 3)} (dN/dF ∝ F^-a); "
              f"formula peak {_f(fs.get('peak_Jyms'), 3)} Jy ms = {_f(fs.get('peak_over_completeness'), 2)}× the 53 mJy ms completeness limit; "
              f"day-CV gains {', '.join(_f(v, 3) for v in fs['cv_by_day'])} nats per burst. Null held-out gains: median {_f(fs['null_skill_median'], 4)}, "
              f"95th percentile {_f(fs['null_skill_95pct'], 4)}.", ""]
    L += ["## The search's shortlist (Pareto front) on the real data", "",
          "Every formula below passed the unit check. Only the lowest MDL-BIC one is the answer; the held-out column for the "
          "others is shown for transparency and is **not** a finding, because picking the best of these by their held-out score "
          "would be choosing after seeing the test data (the nulls were not run that way).", ""]
    for t, d in T.items():
        L += [f"**{t}**", "", "| size | formula | MDL-BIC | held-out skill |", "|---|---|---|---|"]
        for e in d["front"]:
            mark = " ← answer" if e["equation"] == d["selected"] else ""
            L.append(f"| {e['complexity']} | `{e['equation']}`{mark} | {_f(e['mdl_bic'], 1)} | {_f(e['held_out_skill'], 4)} |")
        L.append("")
    L += ["## Power check: can the pipeline find a law that is really there?", "",
          "A relief-valve law (wait = constant × input × random scatter) was planted in the real inputs at two strengths, then "
          "the same locked pipeline was run. 'share' is the part of the log-wait scatter the planted law carries; 0.06 is about "
          "the size of the ρ ≈ 0.24 link frb_flow measured.", "",
          "| target | planted | share | found | held-out skill | p vs the real nulls |", "|---|---|---|---|---|---|"]
    for t, d in T.items():
        for i in d["injection"]:
            L.append(f"| {t} | {i['planted']} | {i['share']} | `{i['found']}` | {_f(i['held_out_skill'], 4)} | {_p(i['beats_real_nulls_p'])} |")
    L += ["", "## Comparison with the engineering analogues", "",
          "The signatures each analogue predicts were written into the locked config before the run (`analogue_signatures`).", ""]
    for t, d in T.items():
        an = d["analogues"]
        L.append(f"- **{t}:** agrees with {'; '.join(an['agrees_with']) or 'none'}" + (f"; disagrees with {'; '.join(an['disagrees_with'])}" if an["disagrees_with"] else "") + ".")
    if fs and fs["survives"] and wb and not wb["survives"] and wi and not wi["survives"]:
        L += ["", "Put together: (1) burst sizes have a cut-off scale of a few Jy ms, so the source is not scale-free; that "
              "argues against pure earthquake-style criticality and fits a release with limited capacity, but a finite-size "
              "stick-slip system looks the same, so it does not single out the relief valve. (2) Between openings the quiet "
              "time is unpredictable from anything before it, and the power check says a link even as weak as ρ ≈ 0.24 would "
              "have been caught: whatever opens the gate is not a reservoir refilling to a set level. (3) Inside an opening the "
              "data (" + str(wi["n_train"] + (wi["n_test"] or 0)) + " waits) are too few for this strict method to confirm or rule out the size-wait link frb_flow saw; "
              "the next step there is more repeater data (e.g. FAST's FRB 20121102A burst list), not a looser rule."]
    L.append("")
    L += ["## Next: the repeated-miss patterns (reports/fsot_data_map.md)", "",
          "The guards (lock, unit check, MDL-BIC, held-out split, nulls, power check) are generic and reusable. Pointing them "
          "at the data map's miss tables needs three things first, in a new locked config: (1) a table builder for residuals "
          "with each source's own uncertainty, scored with a chi-square loss rather than log-scatter; (2) held-out by whole "
          "domain or probe class (e.g. learn on BAO and CMB rows, predict lensing, masers and sirens), with nulls that shuffle "
          "residuals across rows; (3) sourced inputs per row (redshift, scale, probe type), since the miss tables do not carry "
          "them yet. Those tables are small (about 14 H0 rows, 36 leaves, 56 outside-theory quantities), so the power check "
          "will matter: with this few points only a strong law can be found.", ""]
    L += ["## What this does not do", "",
          "- It does not touch FSOT's scored predictions, the ledger, any rule, gate, tolerance, label mapping or freeze.",
          "- No FSOT constant was offered to the search; nothing here is evidence for or against a specific FSOT number.",
          "- The unit check lets constants carry units (PySR's default), so it blocks adding unlike quantities and putting "
          "quantities with units inside exp/log, but it cannot block a single constant × power-law product.",
          "- The earlier frb_flow pass had already looked at this table, so the lock protects the search settings, not true blindness.", ""]
    L += ["## Config versions", ""]
    for name, e in a["config_versions"].items():
        L.append(f"- `{name}`: sha256 `{e['sha256']}`, locked {e['locked']}; reason: {e['reason']}")
    sw = a.get("software") or {}
    L += ["", "## Reproduce", "", "See `symreg/README.md`. Software: " + ", ".join(f"{k} {v}" for k, v in sw.items()) + ". "
          "Data: `vendor/fast-frb20201124a/` (Xu et al. 2022, doi:10.1038/s41586-022-05071-8; figshare doi:10.6084/m9.figshare.19688818, "
          "CC BY 4.0; download steps and checksums in its SOURCES.md). No new data were fetched for this pilot.", ""]
    for t in a["targets"]:
        a["targets"][t].pop("_kind", None)
    return "\n".join(L), json.dumps(a, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    md, js = build()
    if "--check" in argv:
        ok = R.OUT_MD.exists() and R.OUT_MD.read_text(encoding="utf-8") == md and R.OUT_JSON.read_text(encoding="utf-8") == js
        print("symreg report current" if ok else "symreg report out of date")
        return 0 if ok else 1
    R.OUT_MD.write_text(md, encoding="utf-8")
    R.OUT_JSON.write_text(js, encoding="utf-8")
    print("wrote", R.OUT_MD, R.OUT_JSON)
    return 0


if __name__ == "__main__":
    sys.exit(main())
