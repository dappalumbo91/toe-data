"""Record fsot_unified DISCREPANCIES.md D-01..D-16 as conflict records, verbatim and unresolved.

    python tools/import_unified_conflicts.py /workspace/fsot_unified
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402

REPO = "fsot_unified"
REL = "DISCREPANCIES.md"


def main(root_arg: str) -> None:
    root = Path(root_arg)
    commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    repos = sorted({l.split("\t")[0] for l in (Path("/workspace/toe-audit/repos.tsv")).read_text().splitlines()[1:] if l.strip()},
                   key=len, reverse=True)
    lines = (root / REL).read_text(encoding="utf-8").splitlines()
    heads = [i for i, l in enumerate(lines) if l.startswith("## ")]
    out = []
    for j, i in enumerate(heads):
        m = re.match(r"## (D-\d\d) · (.*)", lines[i])
        if not m:
            continue
        end = heads[j + 1] if j + 1 < len(heads) else len(lines)
        body = "\n".join(lines[i:end]).rstrip().rstrip("-").rstrip()
        involves = sorted({r for r in repos if re.search(rf"(?<![\w-]){re.escape(r)}(?![\w-])", body)})
        out.append({"id": f"unified.{m.group(1).lower()}", "title": f"{m.group(1)} {m.group(2)}", "text": body,
                    "status": "recorded", "involves": involves,
                    "origin": {"repo": REPO, "commit": commit, "path": REL, "line": i + 1}})
    assert [c["id"] for c in out] == [f"unified.d-{n:02d}" for n in range(1, 17)], [c["id"] for c in out]
    store.write_jsonl(store.DATA / "conflicts" / "fsot_unified.jsonl", out)
    print(len(out), "conflicts")


if __name__ == "__main__":
    main(sys.argv[1])
