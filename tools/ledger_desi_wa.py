"""Write DESI DR2 Table V w_a rows into the ledger.

Approved by Damian Dec 9, 2026 (2:42 PM EST): "add a sourced DESI w_a record"; the label mapping (rows 42 and 43 of
data/label_mapping.jsonl, 68pct -> "68% interval", upper limits unmapped) was approved at 3:45 PM EST. The rows keep the printed
text and the source's own label: two-sided rows are "marginalized posterior means and 68% credible intervals" (confidence 68pct),
one-sided rows are "68% upper limits" (confidence 68pct, limit_kind upper). Every combination is kept side by side; use_for_dial = 0
for all (no w_a dial is chosen, and w_a stays out of every total). Run: python tools/ledger_desi_wa.py [--write]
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
FIRST_ID = 5556  # 5555 is the Li-7 lower-bound row
PAPER = "https://arxiv.org/pdf/2503.14738v3 sha256 1e82f26e4cc3901b16168cd147f252bfa804f9c3caad3f4f7e3532640d237841"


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
                "notes": f"{r['model']}, {r['dataset']}. Printed jointly with w0 and strongly correlated with it. Table V caption: marginalized posterior means and 68% credible intervals where two-sided, 68% upper limits where one-sided. Paper {PAPER}."}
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
    from toedata.exact import as_text, parse_printed as pp
    for r in rs:
        v, st = pp(r["value_text"].replace("<", "").replace("−", "-"))
        r["value_exact"], r["value_exact_status"] = as_text(v), st
        r["unc_label_source"] = r["confidence"]
        hits = labels.match("measurement", r["source_id"], r["confidence"], {"value_exact_status": st, "limit": r["limit_kind"] is not None})
        if len(hits) != 1:
            raise SystemExit(f"row {r['id']}: {len(hits)} label-mapping rows apply")
        r["unc_label_pgi"] = hits[0]["pgi_label"]
    taken = {m["id"] for p in (store.LEDGER / "measurement").glob("*.jsonl") for m in store.read_jsonl(p)}
    if "--write" not in argv:
        for r in rs:
            print(r["id"], r["variant"], r["value_text"], r["limit_kind"], "->", r["unc_label_pgi"])
        return 0
    if taken & {r["id"] for r in rs}:
        raise SystemExit("ids already used; rows are probably already in the ledger")
    op = store.LEDGER / "observable.jsonl"
    obs = store.read_jsonl(op)
    if not any(o["id"] == "w_a" for o in obs):
        obs.append({"id": "w_a", "domain_id": "late", "name": "Dark-energy evolution parameter w_a (CPL)", "symbol": "w_a", "quantity_kind": "cosmology",
                    "dimensionless": 1, "unit": "1", "why": "DESI DR2 Table V, w0waCDM. Printed jointly with w0 and strongly correlated with it. Every combination is kept side by side; no w_a dial is chosen.",
                    "required": 0, "sort_order": 144})
        store.write_jsonl(op, obs)
    path = store.LEDGER / "measurement" / "desi-dr2.jsonl"
    store.write_jsonl(path, store.read_jsonl(path) + rs)
    print(f"wrote {len(rs)} rows, ids {rs[0]['id']}..{rs[-1]['id']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
