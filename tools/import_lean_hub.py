"""FSOT-2.1-Lean hub: rule documents, the citation ledger as a source registry, one reference manifest
entry per benchmark panel, and the computed side of the stage-1 panels as predictions.

The panels mix measured values (often bulk mirrors of third-party data: DESI, climate, Gaia, LMFDB,
PubChem, MPCORB, ...) with FSOT computed values. They are referenced by sha256 at the pinned commit,
with the upstream anchors the citation ledger lists, instead of being copied row by row.

    python tools/import_lean_hub.py /workspace/toe-audit/FSOT-2.1-Lean
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402
from toedata.exact import as_text, parse_printed  # noqa: E402
from tools.mdrules import blocks  # noqa: E402

REPO = "FSOT-2.1-Lean"
DOCS = (("CONTRIBUTING.md", "policy"), ("docs/EVIDENCE_TIERS.md", "gate"), ("docs/FREEZE_HYGIENE.md", "freeze"),
        ("docs/FROZEN_KNOBS.md", "freeze"), ("docs/LEDGERS.md", "policy"), ("docs/COUNT_VOCABULARY.md", "convention"),
        ("docs/FSOT_PROPER_DENSIFY_POLICY.md", "policy"))
STAGE1 = ("data/codata_full_table_open_benchmark.json", "data/nist_codata_constants_benchmark.json")


def slug(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", t.lower()).strip("_")[:80]


def main(root_arg: str) -> None:
    root = Path(root_arg)
    commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    O = lambda path, line: {"repo": REPO, "commit": commit, "path": path, "line": line}

    rules = []
    for rel, cat in DOCS:
        for line, title, body in blocks((root / rel).read_text(encoding="utf-8")):
            rules.append({"id": f"lean.{slug(Path(rel).stem)}.{line:04d}", "repo": REPO, "category": cat, "title": title or rel,
                          "text": body, "status": "documented", "origin": O(rel, line)})
    store.write_jsonl(store.RULES / f"{REPO}.jsonl", rules)

    rel = "data/benchmark_anchor_citation_ledger.json"
    text = (root / rel).read_text(encoding="utf-8")
    lines = text.splitlines()
    led = json.loads(text)

    def line_of(title):
        needle = f'"title": {json.dumps(title, ensure_ascii=False)}'
        needle2 = f'"title": {json.dumps(title)}'
        for i, l in enumerate(lines, 1):
            if needle in l or needle2 in l:
                return i
        return None

    srcs, seen = [], set()
    entries = []
    for top in ("global_anchors", "registry_catalog"):
        v = led[top]
        groups = v.items() if isinstance(v, dict) else [(None, v)]
        for group, items in groups:
            if isinstance(items, list):
                entries += [(top + (f".{group}" if group else ""), e) for e in items if isinstance(e, dict)]
    for where, e in entries:
        sid = "lean.src." + slug(e.get("id") or e.get("title") or e.get("url") or "")
        if sid in seen:
            sid += f".{len(seen)}"
        seen.add(sid)
        srcs.append({"id": sid, "repo": REPO, "kind": e.get("kind"), "title": e.get("title"), "url": e.get("url"),
                     "publisher": e.get("publisher"), "family": e.get("family"), "auth": e.get("auth"),
                     "used_by": e.get("panels"), "notes": [x for x in (e.get("note"), f"listed under {where}") if x],
                     "origin": O(rel, line_of(e.get("title")) if e.get("title") else None)})
    store.write_jsonl(store.SOURCES / f"{REPO}.jsonl", srcs)

    panels = {p["benchmark_file"]: p for p in led["panels"]}
    refs, preds = [], []
    for path in sorted((root / "data").glob("*_benchmark.json")):
        rel = f"data/{path.name}"
        raw = path.read_bytes()
        p = panels.get(rel, {})
        anchors = [a for a in p.get("public_anchors", []) if a.get("kind") not in ("process", "vendor_cache", "unresolved")]
        try:
            d = json.loads(raw)
        except ValueError:
            d = {}
        n_rows = sum(len(d.get(k) or []) for k in ("records", "material_records") if isinstance(d, dict) and isinstance(d.get(k), list))
        refs.append({"id": f"lean.panel.{path.stem}", "repo": REPO, "title": (d.get("domain") if isinstance(d, dict) else None) or path.stem,
                     "kind": "benchmark panel (measured values plus FSOT computed values)",
                     "source": "; ".join(sorted({a.get("title") or a.get("url") for a in anchors if a.get("title") or a.get("url")})) or None,
                     "doi": None, "url": f"https://github.com/dappalumbo91/{REPO}/blob/{commit}/{rel}",
                     "download": f"curl -LO https://raw.githubusercontent.com/dappalumbo91/{REPO}/{commit}/{rel}",
                     "sha256": hashlib.sha256(raw).hexdigest(), "size_bytes": len(raw), "hash_check": "exact",
                     "access": "open", "license": "see the repository LICENSE for the panel; upstream data keep their own terms",
                     "local_path": rel, "used_by": None,
                     "notes": [f"{n_rows} rows; measured side is mostly third-party data, computed side is FSOT output",
                               *(f"upstream: {a.get('kind')}: {a.get('title')} {a.get('url') or ''}".strip() for a in anchors[:20])],
                     "origin": O(rel, 1)})
        if rel in STAGE1:
            lines = raw.decode("utf-8").splitlines()
            dd = json.loads(raw, parse_float=str, parse_int=str)
            for r in dd.get("material_records", []):
                if "computed" not in r:
                    continue
                lab = r["property"]
                ln = next((i for i, l in enumerate(lines, 1) if l.strip().rstrip(",") == f'"property": {json.dumps(lab)}'), None)
                v, st = parse_printed(r["computed"])
                rec = {k: None for k in store.PREDICTION_KEYS}
                rec.update(id=f"lean.{path.stem}.{slug(lab)}.computed", repo=REPO, name=r.get("name") or lab, value_text=r["computed"],
                           value_exact=as_text(v), value_exact_status=st, route=r.get("math") or r.get("eval_kind") or "panel computed",
                           engine_pin="AEB2AD (hub authority pin per the repo's AUTHORITY_PIN; panel authority_path names vendor/fsot_compute.py)",
                           compares_to=None, notes=[], origin=O(rel, ln),
                           extra={k: r[k] for k in ("eval_kind", "fsot_domain", "fsot_scalar", "error_pct", "accuracy_class") if k in r})
                preds.append({k: rec[k] for k in store.PREDICTION_KEYS})
    recs = {r["id"]: r for r in store.records() if r["repo"] == REPO}
    for p in preds:
        stem = p["id"].split(".")[1]
        for rid, r in recs.items():
            if r["origin"]["path"].endswith(stem + ".json") and (r["symbol"] == p["name"] or r["name"] in (p["name"], p["name"].replace("_", " "))):
                p["compares_to"] = rid
    store.write_jsonl(store.REFERENCES / f"{REPO}.jsonl", refs)
    store.write_jsonl(store.PREDICTIONS / REPO / "panel_computed_stage1.jsonl", preds)
    print(len(rules), "rules,", len(srcs), "sources,", len(refs), "panel references,", len(preds), "predictions",
          sum(1 for p in preds if p["compares_to"]), "linked to records")


if __name__ == "__main__":
    main(sys.argv[1])
