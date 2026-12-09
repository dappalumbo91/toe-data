"""Write DESI DR2 Table V w_a rows into the ledger (BLOCKED until the label mapping covers them).

Approved by Damian Dec 9, 2026 (2:42 PM EST): "add a sourced DESI w_a record". The rows keep the printed text and the
source's own label: two-sided rows are "marginalized posterior means and 68% credible intervals" (confidence 68pct),
one-sided rows are "68% upper limits" (confidence 68pct, limit_kind upper). data/label_mapping.jsonl has no desi-dr2 row
for 68pct, and label-mapping changes need Damian's approval, so this tool stops with the proposed rows unless one exact
mapping row applies to each measurement. Every combination is kept side by side; use_for_dial = 0 for all (no dial is
chosen here). Run: python tools/ledger_desi_wa.py [--write]
"""
from __future__ import annotations

import csv
import glob
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from toedata import labels, store  # noqa: E402
from toedata.exact import parse_printed  # noqa: E402

TSV = ROOT / "vendor" / "desi-dr2" / "desi_dr2_table5_wa.tsv"
FIRST_ID = 5555


def _num(t: str) -> float:
    v, _ = parse_printed(t.replace("−", "-").strip())
    return float(v)


def rows() -> list[dict]:
    out = []
    for i, r in enumerate(csv.DictReader(TSV.open(encoding="utf-8"), delimiter="\t")):
        text = r["wa_printed"]
        variant = ("desi_dr2_" + r["model"] + "_" + r["dataset"]).lower()
        for a, b in (("+", "_plus_"), ("(", ""), (")", ""), (" ", "_"), (",", ""), ("θ∗", "theta"), ("ω", "omega"), ("ω", "omega"), ("×", "x"), ("ωk", "ok"), ("ω", "o"), ("Ω", "o")):
            variant = variant.replace(a, b)
        variant = "_".join(p for p in variant.split("_") if p)
        base = {"id": FIRST_ID + i, "observable_id": "w_a", "source_id": "desi-dr2", "quantity": "w_a", "variant": variant,
                "value_text": text, "range_low": None, "range_high": None, "unit": "1", "exact": 0, "truncated": 0,
                "confidence": "68pct", "bar_role": "derived_under_" + r["model"], "use_for_dial": 0,
                "table_ref": "DESI DR2 Results II, Table V, arXiv:2503.14738v3",
                "notes": f"{r['model']}, {r['dataset']}. Printed jointly with w0 and strongly correlated with it."}
        if r["kind"] == "upper68":
            base |= {"uncertainty_text": "68% upper limit", "value_real": _num(text.lstrip("<").strip()), "unc_plus": None,
                     "unc_minus": None, "limit_kind": "upper"}
        else:
            if "±" in text:
                c, u = text.split("±")
                up = dn = _num(u)
                utext = "± " + u.strip()
            else:
                c, rest = text.split("+", 1)
                u1, u2 = rest.split("−")
                up, dn = _num(u1), _num(u2)
                utext = "+" + u1.strip() + " −" + u2.strip()
            base |= {"uncertainty_text": utext, "value_real": _num(c), "unc_plus": up, "unc_minus": dn, "limit_kind": None}
        out.append(base)
    return out


def main(argv: list[str]) -> int:
    rs = rows()
    blocked = []
    for r in rs:
        hits = labels.match("measurement", r["source_id"], r["confidence"], {"value_exact_status": "ok", "limit": r["limit_kind"] is not None})
        if len(hits) != 1:
            blocked.append((r["id"], r["limit_kind"]))
    if blocked or "--write" not in argv:
        print(json.dumps(rs, ensure_ascii=False, indent=1))
        if blocked:
            print(f"BLOCKED: {len(blocked)} rows have no approved label-mapping row. Proposed (needs Damian):")
            print('  measurement | 68pct | desi-dr2 (limit=False) -> "68% interval" (same as row 32 for the Cpp CPL w0/w_a file)')
            print('  measurement | 68pct | desi-dr2 (limit=True)  -> unmapped (no PGI label for a 68% upper limit)')
        return 1 if blocked else 0
    raise SystemExit("write path intentionally not implemented until the mapping is approved")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
