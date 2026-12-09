"""Import PGI's sourced quantities and bounds as toe-data records (read-only on PGI).

    python tools/import_pgi.py /workspace/toe-audit/procedural-generated-intelligence

PGI keeps its own corpus. These records are a copy for cross-checking, with
origin = PGI commit, path and line. Printed text and PGI's own uncertainty kind
(unc_label_source) are kept. value_exact is parsed by toedata.exact and must
equal PGI's own exact parse.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402
from toedata.exact import as_text, parse_printed  # noqa: E402

REPO = "procedural-generated-intelligence"
PATH = "pgi/corpus/measured.py"


def record(**kw) -> dict:
    base = {k: None for k in store.RECORD_KEYS}
    base.update(kw)
    return {k: base[k] for k in store.RECORD_KEYS}


def main(pgi_root: str) -> None:
    root = Path(pgi_root)
    commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    sys.path.insert(0, str(root))
    target = str((root / PATH).resolve())
    where: dict[str, int] = {}

    def profiler(frame, event, arg):
        # Record the module-level line of measured.py that created each Quantity/Bound.
        if event != "return" or frame.f_code.co_name != "__init__":
            return
        obj = frame.f_locals.get("self")
        if type(obj).__name__ not in ("Quantity", "Bound") or not hasattr(obj, "id"):
            return
        f = frame.f_back
        while f is not None and not (f.f_code.co_filename == target and f.f_code.co_name == "<module>"):
            f = f.f_back
        if f is not None:
            where.setdefault(obj.id, f.f_lineno)

    sys.setprofile(profiler)
    try:
        from pgi.corpus.measured import BOUNDS, QUANTITIES  # type: ignore
    finally:
        sys.setprofile(None)

    src_lines = (root / PATH).read_text(encoding="utf-8").splitlines()

    def line_of(ident: str, *texts: str | None) -> int:
        """The line that holds the printed value when it can be found, else the line that built the record."""
        if ident not in where:
            raise SystemExit(f"{ident}: no line")
        call = where[ident]
        for printed in [t for t in texts if t]:
            quoted = (f'"{printed}"', f"'{printed}'")
            hits = [i + 1 for i, l in enumerate(src_lines) if any(q in l for q in quoted)]
            near = [h for h in hits if call <= h <= call + 25]
            if near:
                return near[0]
            if len(hits) == 1:
                return hits[0]
        return call

    def located(ident: str, *texts: str | None) -> tuple[int, bool]:
        line = line_of(ident, *texts)
        window = " ".join(src_lines[line - 1:line + 25]).replace(" ", "")
        return line, any(t and t.replace(" ", "") in window for t in texts)

    out, mismatches = [], 0
    for q in QUANTITIES:
        qline, found = located(q.id, q.value_text, q.printed)
        value, status = parse_printed(q.value_text)
        if not q.truncated and status == "ok" and value != q.value:
            mismatches += 1
            value, status = None, "parse_mismatch"
        out.append(record(
            id=f"pgi.{q.id}", repo=REPO, name=q.name, symbol=q.symbol or None, value_text=q.value_text,
            value_exact=as_text(value), value_exact_status=status,
            unc_text=q.uncertainty_text or None, unc_lower_text=q.lower_text or None,
            systematic_text=q.systematic_text or None, systematic_lower_text=q.systematic_lower_text or None,
            unc_label_source=q.uncertainty_kind, unc_label_pgi=None, unit=q.unit or None,
            role="definition" if q.exact else "measured", source=q.source, edition=q.edition or None,
            url=q.url or None, retrieved_from=q.retrieved_from or None, retrieved=q.retrieved or None,
            redistribution="committed", notes=list(q.notes),
            origin={"repo": REPO, "commit": commit, "path": PATH, "line": qline},
            extra={k: v for k, v in {"keys": list(q.keys), "phrases": list(q.phrases), "record": q.record,
                                     "printed": q.printed, "forbids": list(q.forbids),
                                     "origin_note": None if found else "this line builds the record from a table row; the printed text is not verbatim in the file"}.items()
                    if v not in ("", [], True, None)},
        ))
    for b in BOUNDS:
        kind = "two_sided" if b.lower_text and b.upper_text else "upper" if b.upper_text else "lower"
        out.append(record(
            id=f"pgi.{b.id}", repo=REPO, name=b.name, symbol=b.symbol or None, value_exact_status="empty",
            limit_kind=kind, lower_text=b.lower_text or None, upper_text=b.upper_text or None, unit=b.unit or None,
            role="bound", source=b.source, edition=b.edition or None, url=b.url or None,
            retrieved_from=b.retrieved_from or None, retrieved=b.retrieved or None, redistribution="committed",
            notes=[], origin={"repo": REPO, "commit": commit, "path": PATH, "line": line_of(b.id)},
            extra={k: v for k, v in {"keys": list(b.keys), "phrases": list(b.phrases), "conditions": list(b.conditions),
                                     "forbids": list(b.forbids)}.items() if v},
        ))
    out.sort(key=lambda r: r["id"])
    store.write_jsonl(store.RECORDS / REPO / "measured.jsonl", out)
    print(len(out), "records;", mismatches, "parse mismatches")


if __name__ == "__main__":
    main(sys.argv[1])
