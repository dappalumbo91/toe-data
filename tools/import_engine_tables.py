"""Engine output tables from other repos -> data/predictions/ (never measurements).

- FSOT-Omni-Solver locked/fsot_targets.tsv: engine targets with their engine.hpp source line.
- FSOT-2.0-code fsot-2.0/fsot/bundled_data/canonical_constants.json: engine seeds and layer values (flattened keys).

    python tools/import_engine_tables.py /workspace/toe-audit
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402
from toedata.exact import as_text, parse_printed  # noqa: E402


def pred(**kw):
    b = {k: None for k in store.PREDICTION_KEYS}
    b.update(kw)
    v, st = parse_printed(b["value_text"])
    b["value_exact"], b["value_exact_status"] = as_text(v), st
    b["notes"] = b["notes"] or []
    return {k: b[k] for k in store.PREDICTION_KEYS}


def head(root):
    return subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()


def main(audit: Path) -> None:
    repo, rel = "FSOT-Omni-Solver", "locked/fsot_targets.tsv"
    root = audit / repo
    c = head(root)
    lines = (root / rel).read_text(encoding="utf-8").splitlines()
    hdr = [l for l in lines if l.startswith("#")]
    out = []
    for n, l in enumerate(lines, 1):
        if l.startswith("#") or l.startswith("name\t") or not l.strip():
            continue
        name, value, src = (l.split("\t") + ["", ""])[:3]
        out.append(pred(id=f"omni.target.{name}", repo=repo, name=name, value_text=value, route=src or None,
                        engine_pin="FSOT-2.1-Cpp@3466e8d engine (per file header)", notes=hdr,
                        origin={"repo": repo, "commit": c, "path": rel, "line": n}))
    store.write_jsonl(store.PREDICTIONS / repo / "fsot_targets.jsonl", out)
    n1 = len(out)

    repo, rel = "FSOT-2.0-code", "fsot-2.0/fsot/bundled_data/canonical_constants.json"
    root = audit / repo
    c = head(root)
    text = (root / rel).read_text(encoding="utf-8")
    lines = text.splitlines()
    d = json.loads(text, parse_float=str, parse_int=str)
    out = []

    def walk(prefix, v):
        if isinstance(v, dict):
            for k, x in v.items():
                walk(f"{prefix}.{k}" if prefix else k, x)
        elif isinstance(v, str) and parse_printed(v)[1] == "ok" and prefix != "source":
            key = prefix.split(".")[-1]
            ln = next((i for i, l in enumerate(lines, 1) if l.strip().startswith(f'"{key}": {json.dumps(v)}')), None)
            out.append(pred(id=f"fsot20.canonical.{prefix}", repo=repo, name=prefix, value_text=v, route=prefix.split(".")[0],
                            engine_pin=f"engine named by the file: {d.get('source')}", notes=[],
                            origin={"repo": repo, "commit": c, "path": rel, "line": ln}))
    walk("", d)
    store.write_jsonl(store.PREDICTIONS / repo / "canonical_constants.jsonl", out)
    print(n1, "Omni-Solver targets,", len(out), "FSOT-2.0 canonical values")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
