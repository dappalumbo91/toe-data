"""Generic pass for the remaining repos (read-only on them).

For each repo:
- rule records: markdown/text documents whose names mark them as rules (LOCK, FREEZE, CONTRIBUTING,
  CLAIMS, GATES, POLICY, EVIDENCE, METHODOLOGY, PROTOCOL, CONTRACT, RULES), split into verbatim blocks;
- reference manifests: every committed data file (csv, tsv, json, jsonl, txt, yaml, ...), with sha256,
  size, a pinned GitHub link and download step, and the text of the nearest SOURCE.txt as its source.
  FSOT output files (results, runs, predictions, traces, residuals, golden, stamps) are marked as such.
Values inside these files are not copied row by row here.

    python tools/import_repo_generic.py /workspace/toe-audit REPO [REPO ...]
"""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402
from tools.mdrules import blocks  # noqa: E402

DATA_EXT = {".csv", ".tsv", ".json", ".jsonl", ".txt", ".dat", ".yaml", ".yml", ".xml", ".parquet", ".npy", ".npz",
            ".h5", ".alog", ".fits", ".gz", ".zip", ".mrt", ".ndjson"}
SKIP_NAME = re.compile(r"(^|/)(package(-lock)?\.json|tsconfig[^/]*\.json|Cargo\.lock|requirements[^/]*\.txt|CMakeLists\.txt|"
                       r"\.github/|\.vscode/|__pycache__/|node_modules/|lake-manifest\.json|SOURCE\.txt$|LICENSE|NOTICE|"
                       r"[^/]*\.url$|\.gitattributes|\.gitignore)", re.I)
RULE_NAME = re.compile(r"(LOCK|FREEZE|CONTRIBUTING|CLAIMS?_|CLAIMS?\.|GATES?|POLICY|EVIDENCE|METHODOLOGY|PROTOCOL|CONTRACT|RULES)", re.I)
OUTPUT_PATH = re.compile(r"(^|/)(results?|runs?|predictions?|out|outputs|logs?|golden|certificates?)(/|$)|trace|residual|stamp|_log\.", re.I)
PRIVATE = {"fsot-coffee", "fsot-rna-codon-lab", "FSOT-Qwen", "fsot-3.0-fluid-os", "fsot-3.1-fluid-os"}


def category(name: str) -> str:
    n = name.upper()
    if "LOCK" in n or "FREEZE" in n:
        return "freeze"
    if "GATE" in n or "EVIDENCE" in n or "CLAIM" in n:
        return "gate"
    if "CONTRACT" in n:
        return "contract"
    return "policy"


def slug(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", t.lower()).strip("_")[:90]


def nearest_source(root: Path, rel: str) -> str | None:
    d = (root / rel).parent
    while True:
        for name in ("SOURCE.txt", "SOURCE.md", "SOURCES.md"):
            if (d / name).exists():
                text = " ".join((d / name).read_text(encoding="utf-8", errors="replace").split())
                return f"{d.relative_to(root) / name}: {text[:600]}"
        if d == root:
            return None
        d = d.parent


def run(audit: Path, repo: str) -> tuple[int, int]:
    root = audit / repo
    commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    files = subprocess.check_output(["git", "-C", str(root), "ls-files"], text=True).splitlines()
    O = lambda path, line: {"repo": repo, "commit": commit, "path": path, "line": line}
    rules, refs = [], []
    for rel in files:
        p = root / rel
        if not p.is_file():
            continue
        name = Path(rel).name
        if Path(rel).suffix.lower() in (".md", ".txt") and RULE_NAME.search(name) and not SKIP_NAME.search(rel):
            for line, title, body in blocks(p.read_text(encoding="utf-8", errors="replace")):
                rules.append({"id": f"{slug(repo)}.{slug(rel)}.{line:05d}", "repo": repo, "category": category(name),
                              "title": title or rel, "text": body, "status": "documented", "origin": O(rel, line)})
            continue
        if Path(rel).suffix.lower() not in DATA_EXT or SKIP_NAME.search(rel):
            continue
        raw = p.read_bytes()
        lfs = raw.startswith(b"version https://git-lfs")
        out = bool(OUTPUT_PATH.search(rel))
        src = nearest_source(root, rel)
        notes = []
        if lfs:
            notes.append("git LFS pointer; sha256 is of the pointer file")
        if repo in PRIVATE:
            notes.append("private repository: the link needs the owner's access")
        if not src and not out:
            notes.append("upstream source not stated next to the file")
        refs.append({"id": f"{slug(repo)}.file.{slug(rel)}", "repo": repo, "title": rel,
                     "kind": "FSOT output file (values are engine or pipeline outputs, not measurements)" if out else "data file",
                     "source": src, "doi": None, "url": f"https://github.com/dappalumbo91/{repo}/blob/{commit}/{rel}",
                     "download": f"curl -LO https://raw.githubusercontent.com/dappalumbo91/{repo}/{commit}/{rel}",
                     "sha256": hashlib.sha256(raw).hexdigest(), "size_bytes": len(raw), "hash_check": "exact",
                     "access": "private repository" if repo in PRIVATE else "open (public repository)", "license": None,
                     "local_path": rel, "used_by": None, "notes": notes, "origin": O(rel, None)})
    ids = [r["id"] for r in rules]
    assert len(ids) == len(set(ids)), repo
    rids = [r["id"] for r in refs]
    if len(rids) != len(set(rids)):
        seen = {}
        for r in refs:
            seen[r["id"]] = seen.get(r["id"], 0) + 1
            if seen[r["id"]] > 1:
                r["id"] += f".{seen[r['id']]}"
    if rules:
        store.write_jsonl(store.RULES / f"{repo}.jsonl", rules)
    if refs:
        store.write_jsonl(store.REFERENCES / f"{repo}.jsonl", refs)
    return len(rules), len(refs), commit[:7], sum(1 for r in refs if r["kind"] == "data file")


if __name__ == "__main__":
    audit = Path(sys.argv[1])
    for repo in sys.argv[2:]:
        print(repo, *run(audit, repo), sep="\t")
