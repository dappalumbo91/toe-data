"""FSOT-2.1-Cpp engine outputs -> data/predictions/FSOT-2.1-Cpp/ (never measurements).

reference/pin_lineage_2026-10-02.tsv: one prediction per row and hub pin, value as printed.
reference/prediction_map_2026-10-02.tsv: which prediction is scored against which reference key (no values).

    python tools/import_cpp_predictions.py /workspace/toe-audit/FSOT-2.1-Cpp
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402
from toedata.exact import as_text, parse_printed  # noqa: E402

REPO = "FSOT-2.1-Cpp"


def pred(**kw) -> dict:
    base = {k: None for k in store.PREDICTION_KEYS}
    base.update(kw)
    v, st = parse_printed(base["value_text"]) if base["value_text"] else (None, "empty")
    base["value_exact"], base["value_exact_status"] = as_text(v), st
    if base["notes"] is None:
        base["notes"] = []
    return {k: base[k] for k in store.PREDICTION_KEYS}


def main(root_arg: str) -> None:
    root = Path(root_arg)
    commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    recs = {r["id"] for r in store.records()}
    rel = "reference/pin_lineage_2026-10-02.tsv"
    lines = (root / rel).read_text(encoding="utf-8").splitlines()
    header = [l for l in lines if l.startswith("#")]
    pins = [l for l in lines if l.startswith("#row")][0].lstrip("#").split("\t")[1:]
    lineage = []
    for n, line in enumerate(lines, 1):
        if line.startswith("#") or not line.strip():
            continue
        f = line.split("\t")
        for pin, val in zip(pins, f[1:]):
            lineage.append(pred(id=f"cpp.pin_lineage.{f[0]}@{pin}", repo=REPO, name=f[0], value_text=val, engine_pin=pin,
                                route="closed form", notes=header[:2],
                                origin={"repo": REPO, "commit": commit, "path": rel, "line": n}))
    rel2 = "reference/prediction_map_2026-10-02.tsv"
    lines = (root / rel2).read_text(encoding="utf-8").splitlines()
    cols = [l for l in lines if l.startswith("#id")][0].lstrip("#").split("\t")
    pm = []
    for n, line in enumerate(lines, 1):
        if line.startswith("#") or not line.strip():
            continue
        r = dict(zip(cols, line.split("\t")))
        target = f"cpp.published.{r['ref_key']}"
        pm.append(pred(id=f"cpp.prediction_map.{r['id']}", repo=REPO, name=r["id"], route=r["route"],
                       compares_to=target if target in recs else f"(not a record) {r['ref_key']}",
                       notes=[r["history_note"]] if r.get("history_note") else [],
                       origin={"repo": REPO, "commit": commit, "path": rel2, "line": n},
                       extra={"source": r["source"], "ref_key": r["ref_key"], "scale": r["scale"], "record": r["record"]}))
    assert len({p["id"] for p in lineage + pm}) == len(lineage + pm)
    store.write_jsonl(store.PREDICTIONS / REPO / "pin_lineage.jsonl", lineage)
    store.write_jsonl(store.PREDICTIONS / REPO / "prediction_map.jsonl", pm)
    print(len(lineage), "pin-lineage values,", len(pm), "prediction-map rows;",
          sum(p["compares_to"].startswith("(not") for p in pm), "map rows point at keys that are not records")


if __name__ == "__main__":
    main(sys.argv[1])
