"""Import the measured side of FSOT-2.1-Lean benchmark panels, stage by stage (read-only on that repo).

Stage 1 (atomic constants): data/codata_full_table_open_benchmark.json and
data/nist_codata_constants_benchmark.json. Only the `measured` value is taken,
as the JSON text prints it; the `computed` side is an FSOT output and is not a
record. Rows the panel itself classes as derived, file metadata, or cited only
to an internal catalog are listed in reports/skipped_FSOT-2.1-Lean.md.

    python tools/import_lean.py /workspace/toe-audit/FSOT-2.1-Lean
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402
from toedata.exact import as_text, parse_printed  # noqa: E402
from tools.link_pgi import _norm  # noqa: E402

REPO = "FSOT-2.1-Lean"
ALLASCII = "https://physics.nist.gov/cuu/Constants/Table/allascii.txt"
KEEP = {"si_definition": "definition", "conventional_exact": "definition", "codata_measured": "measured_reference"}


def _row_lines(lines: list[str], field: str, label: str) -> list[int]:
    """1-based line numbers of each `"measured":` that follows a `"<field>": "<label>"` line."""
    out = []
    needle = f'"{field}": {json.dumps(label)}'
    for i, l in enumerate(lines):
        if l.strip().rstrip(",") == needle:
            for j in range(i - 12, i + 15):
                if 0 <= j < len(lines) and lines[j].strip().startswith('"measured":'):
                    out.append(j + 1)
                    break
    return out


def main(root_arg: str) -> None:
    root = Path(root_arg)
    commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    recs, skipped, links = [], [], []

    def add(rid, rel, line, name, symbol, text, role, source, extra, notes=()):
        value, status = parse_printed(text)
        assert status == "ok", (rid, text)
        r = {k: None for k in store.RECORD_KEYS}
        r.update(id=rid, repo=REPO, name=name, symbol=symbol, value_text=text, value_exact=as_text(value), value_exact_status=status,
                 role=role, source=source, url=ALLASCII, redistribution="committed", notes=list(notes),
                 origin={"repo": REPO, "commit": commit, "path": rel, "line": line}, extra=extra)
        recs.append({k: r[k] for k in store.RECORD_KEYS})

    rel = "data/codata_full_table_open_benchmark.json"
    lines = (root / rel).read_text(encoding="utf-8").splitlines()
    d = json.loads("\n".join(lines), parse_float=str, parse_int=str)
    for r in d["material_records"]:
        cls, prop, name = r.get("accuracy_class"), r["property"], r["name"]
        line = _row_lines(lines, "property", prop)
        if cls not in KEEP:
            skipped.append(f"{rel}:{line[0] if line else '?'} {prop}: panel class `{cls}` (not a measured print)")
            continue
        if r["measured"] != r.get("accepted_reference"):
            skipped.append(f"{rel}:{line[0]} {prop}: measured {r['measured']} differs from the row's own accepted_reference "
                           f"{r.get('accepted_reference')} (sign dropped vs CODATA print; derived)")
            continue
        add(f"lean.codata_full.{prop.lower()}", rel, line[0], name.replace("_", " "), prop, r["measured"], KEEP[cls],
            r.get("adoption") or "CODATA (NIST allascii, as cited by the panel)",
            {"panel": "CODATA_Full_Table_Open", "accuracy_class": cls, "field_bar": r.get("field_bar"),
             "printed_as": "JSON number in the panel file"})
    rel = "data/nist_codata_constants_benchmark.json"
    lines = (root / rel).read_text(encoding="utf-8").splitlines()
    d = json.loads("\n".join(lines), parse_float=str, parse_int=str)
    for r in d["material_records"]:
        name = r["property"]
        line = _row_lines(lines, "property", name)
        src = r.get("source") or (d["source"][0] if "lab" in r and r.get("name") is None else None)
        if r.get("source"):
            skipped.append(f"{rel}:{line[0] if line else '?'} {name}: cited only to `{r['source']}` (an internal catalog), primary source not named")
            continue
        add(f"lean.nist_codata.{name.replace(' ', '_')}", rel, line[0], name, None, r["measured"], "measured_reference",
            "NIST CODATA allascii, as cited by the panel (edition not stated in the panel)",
            {"panel": "NIST_CODATA_Constants", "printed_as": "JSON number in the panel file"},
            notes=["The panel cites the live allascii URL without an edition."])
    ids = [r["id"] for r in recs]
    assert len(ids) == len(set(ids))
    store.write_jsonl(store.RECORDS / REPO / "benchmarks_atomic.jsonl", sorted(recs, key=lambda r: r["id"]))
    (store.ROOT / "reports" / f"skipped_{REPO}.md").write_text(
        f"# Rows not imported from {REPO}@{commit[:7]} (stage 1, atomic constants)\n\nThe `computed` side of every row is an FSOT output and is never a record.\n\n"
        + "\n".join(f"- {s}" for s in skipped) + "\n", encoding="utf-8")
    ledger = [m for m in store.ledger_rows("measurement") if m["source_id"] == "codata-2022"]
    codata = {_norm(m["quantity"]): m["id"] for m in ledger}
    for r in recs:
        mid = codata.get(_norm(r["name"]))
        if mid:
            links.append({"key": "codata2022." + _norm(r["name"]).replace(" ", "_"), "measurements": [mid], "records": [r["id"]],
                          "basis": "same quantity name in the CODATA listing"})
    store.write_jsonl(store.DATA / "links" / "lean_ledger.jsonl", sorted(links, key=lambda l: (l["key"], l["records"])))
    print(len(recs), "records,", len(skipped), "skipped,", len(links), "links; no link:", [r["name"] for r in recs if not codata.get(_norm(r["name"]))])


if __name__ == "__main__":
    main(sys.argv[1])
