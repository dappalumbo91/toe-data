"""Store FSOT's Li-7 prediction as a derived leaf (theory_run 2, hypothesis 12, prediction 34).

Approved by Damian on Dec 9, 2026 (3:45 PM EST): "Add Li-7 to the total, scored against the PDG lower bound" (ledger row 5555).
The prediction is not an engine leaf. It is FSOT's η leaf (POOF^11/(π·γ), from the pinned engine) run through PRyMordial with the
PRIMAT key-rate set; PRyMordial's output is read from vendor/bbn-prymordial/results.json (NACRE II is noted beside it). The engine and
the Lean freezes are not touched. python tools/ledger_li7_prediction.py [--write]
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from toedata import derived, store  # noqa: E402

PIN = "aeb2adad6e80f487772c5df90a2e3dda71624ab831a6a83b94ab471ac9aac170"
LB = 5555


def build():
    x = derived.li7_leaf()
    bound = next(m for m in store.ledger_rows("measurement") if m["id"] == LB)
    z = derived.one_sided_z(x["value"], bound["value_real"], bound["unc_plus"], bound["unc_minus"], bound["limit_kind"])
    run = {"id": 2, "name": "FSOT η leaf through standard BBN (PRyMordial, PRIMAT rates)", "pin": PIN,
           "notes": (f"Derived leaf, not an engine leaf. The η leaf POOF^11/(π·γ) = {x['eta']!r} and N_eff = 3 + 2·POOF·SUCTION come from the pinned FSOT-2.1-Lean engine "
                     f"(sha256 {PIN}); they are run through {x['code']} ({x['paper']}), commit {x['commit']}, GPL-3.0 (outputs only are stored here), "
                     f"vendor/bbn-prymordial/results.json sha256 {x['results_sha256']}, τn = {x['tau_n']} s, 63-reaction network, PRIMAT key rates, "
                     f"python {x['environment']['python']}, numpy {x['environment']['numpy']}, scipy {x['environment']['scipy']}, numba {x['environment']['numba']}. "
                     "Approved by Damian on Dec 9, 2026 (3:45 PM EST). The engine and the Lean freezes are not touched. This run does not clear any failure."),
           "created_at": "2026-12-09T20:55:00.000Z"}
    hyp = {"id": 12, "name": "FSOT η leaf through standard BBN: primordial lithium", "failure_id": "fields-lithium",
           "assumption_dropped": "The primordial Li-7 abundance is read from stellar plateau stars as a measurement.",
           "assumption_used": "FSOT's η leaf POOF^11/(π·γ) and N_eff leaf are run through standard BBN (PRyMordial, PRIMAT key rates) with no new parameter; the result is scored one-sided against the PDG 2026 review-24 lower bound.",
           "expression": x["expression"],
           "notes": (f"Li-7/H = {x['value']:.6e} with PRIMAT rates; {x['value_nacreii']:.6e} with NACRE II rates (not stored; noted beside it). Standard BBN rate uncertainty is about ±3.3%. "
                     "PDG 2026 review 24 eq. (24.4) text: 'Strictly speaking, the inferred primordial 7Li abundance should be regarded as a lower bound rather than a direct measurement.' "
                     "Scored one-sided against ledger row 5555, (1.45 ± 0.25) × 10^-10: at or above the bound is consistent (z = 0); below it scores against the printed 0.25 × 10^-10. "
                     f"z = {z:+.4f}. The two-sided row 422 stays beside it: z = +16.19 against it, and it is not the scored row. This is the only FSOT output on the lithium row and it is "
                     "a derived value, not an engine leaf. This row does not clear fields-lithium. Approved by Damian on Dec 9, 2026 (3:45 PM EST)."),
           "created_at": "2026-12-09T20:55:00.000Z"}
    pred = {"id": 34, "run_id": 2, "observable_id": "Li7_H", "measurement_id": LB, "value_real": x["value"], "expression": x["expression"],
            "notes": (f"Derived leaf. PRIMAT rates {x['value']:.6e}; NACRE II rates {x['value_nacreii']:.6e} (side by side, not stored). η = {x['eta']!r}. "
                      f"Scored one-sided against ledger row {LB} (PDG 2026 rev. 24 eq. 24.4, read as a lower bound): z = {z:+.4f}, bar inside_limit. "
                      "Approved by Damian on Dec 9, 2026 (3:45 PM EST). Replayed by rule 15 (derived-leaf)."), "hypothesis_id": 12}
    return run, hyp, pred


def main(argv):
    run, hyp, pred = build()
    print(pred["value_real"], pred["notes"][:200])
    if "--write" not in argv:
        return 0
    for table, row in (("theory_run", run), ("hypothesis", hyp), ("prediction", pred)):
        path = store.LEDGER / f"{table}.jsonl"
        rows = store.read_jsonl(path)
        if any(r["id"] == row["id"] for r in rows):
            raise SystemExit(f"{table} {row['id']} already stored")
        if table == "prediction":
            row = {k: row[k] for k in rows[-1].keys()}
        elif table == "hypothesis":
            row = {k: row[k] for k in rows[-1].keys()}
        store.write_jsonl(path, rows + [row])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
