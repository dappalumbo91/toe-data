"""fsot-coffee external_data_manifest.csv -> data/references/fsot-coffee.jsonl (one row per external file, verbatim fields).

    python tools/import_coffee_refs.py /workspace/toe-audit/fsot-coffee
"""

from __future__ import annotations

import csv
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402

REPO = "fsot-coffee"
REL = "external_data_manifest.csv"
NO_DL = "no download URL, DOI or regenerate command recorded in the source manifest"


def main(root_arg: str) -> None:
    root = Path(root_arg)
    commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    out = []
    with open(root / REL, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        start = 2
        for row in reader:
            line, start = start, reader.line_num + 1
            notes = [x for x in (row["notes"], f"remote_verified: {row['remote_verified']}" if row["remote_verified"] else "",
                                 f"regenerate: {row['regenerate_command']}" if row["regenerate_command"] else "") if x]
            dl = row["direct_download_url"] or (f"regenerate: {row['regenerate_command']}" if row["regenerate_command"] else None)
            if not (row["canonical_url"] or dl or row["doi"]):
                notes.append(NO_DL)
            out.append({
                "id": f"coffee.ext.{line:05d}", "repo": REPO, "title": row["description"] or None, "kind": row["kind"] or None,
                "source": row["source_title_authors_year"] or row["source_key"] or None, "doi": row["doi"] or None,
                "url": row["canonical_url"] or None, "download": dl, "sha256": row["sha256"] or None,
                "size_bytes": int(row["size_bytes"]) if row["size_bytes"].strip().isdigit() else None,
                "hash_check": row["hash_check"] or None, "access": row["access"] or None, "license": row["license"] or None,
                "local_path": row["local_path"], "used_by": row["used_by"] or None, "notes": notes,
                "origin": {"repo": REPO, "commit": commit, "path": REL, "line": line}})
    store.write_jsonl(store.REFERENCES / f"{REPO}.jsonl", out)
    bad = [r["id"] for r in out if not (r["url"] or r["download"] or r["doi"])]
    print(len(out), "references;", len(bad), "with no URL/DOI (kept, see notes):", bad[:10])


if __name__ == "__main__":
    main(sys.argv[1])
