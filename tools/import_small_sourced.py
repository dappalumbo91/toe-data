"""Sourced, printed values found by the deep scan of the other repos' data files.

- FSOT-FatBurn data/seed/trial_effect_anchors.json: each trial's printed treatment-arm and placebo-arm
  results (two records per trial; no difference is computed), with the trial name and DOI.
- FSOT-Monte-Carlo-Intelligence vendor/linguistics/data/LINGUISTIC_TARGETS.csv: printed value, sigma and source.

    python tools/import_small_sourced.py /workspace/toe-audit
"""

from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import labels, store  # noqa: E402
from toedata.exact import as_text, parse_single  # noqa: E402


def head(root):
    return subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()


def rec(**kw):
    r = {k: None for k in store.RECORD_KEYS}
    r.update(kw)
    v, st = parse_single(r["value_text"])
    r["value_exact"], r["value_exact_status"] = as_text(v), st
    r["notes"] = r["notes"] or []
    r["unc_label_pgi"] = labels.record_label(r)
    return {k: r[k] for k in store.RECORD_KEYS}


def main(audit: Path) -> None:
    repo, rel = "FSOT-FatBurn", "data/seed/trial_effect_anchors.json"
    root = audit / repo
    c = head(root)
    text = (root / rel).read_text(encoding="utf-8")
    lines = text.splitlines()
    tokens = json.loads(text, parse_float=str, parse_int=str)
    rows = next(v for v in tokens.values() if isinstance(v, list)) if isinstance(tokens, dict) else tokens
    out = []
    for r in rows:
        ln = next((i for i, l in enumerate(lines, 1) if f'"agent_id": {json.dumps(r["agent_id"])}' in l), None)
        base = dict(repo=repo, unit=r.get("unit"), role="measured", source=f"{r['trial']}; doi:{r['citation']}",
                    url=f"https://doi.org/{r['citation']}", redistribution="committed",
                    notes=[x for x in (r.get("dose_note"),) if x],
                    origin={"repo": repo, "commit": c, "path": rel, "line": ln},
                    extra={"agent_id": r["agent_id"], "endpoint": r["endpoint"], "n": r.get("n"), "duration_weeks": r.get("duration_weeks"),
                           "route": r.get("route")})
        out.append(rec(id=f"fatburn.trial.{r['agent_id']}.treatment", name=f"{r['endpoint']} ({r['agent_id']} arm)", value_text=r["measured"], **base))
        if r.get("placebo") is not None:
            out.append(rec(id=f"fatburn.trial.{r['agent_id']}.placebo", name=f"{r['endpoint']} (placebo arm, {r['trial']})", value_text=r["placebo"], **base))
    store.write_jsonl(store.RECORDS / repo / "trial_effect_anchors.jsonl", out)
    n1 = len(out)

    repo, rel = "FSOT-Monte-Carlo-Intelligence", "vendor/linguistics/data/LINGUISTIC_TARGETS.csv"
    root = audit / repo
    c = head(root)
    out = []
    with open(root / rel, encoding="utf-8", newline="") as f:
        rd = csv.DictReader(f)
        start = 2
        for r in rd:
            ln, start = start, rd.line_num + 1
            out.append(rec(id=f"mci.linguistics.{r['name']}", repo=repo, name=r["name"], value_text=r["measured"], unc_text=r["sigma"] or None,
                           unit=r["unit"] or None, role="measured_reference", source=r["source"], redistribution="committed",
                           notes=[r["note"]] if r.get("note") else [], origin={"repo": repo, "commit": c, "path": rel, "line": ln},
                           extra={"group": r.get("group"), "unc_columns": "sigma"}))
    store.write_jsonl(store.RECORDS / repo / "linguistic_targets.jsonl", out)
    print(n1, "FatBurn trial records,", len(out), "linguistic targets")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
