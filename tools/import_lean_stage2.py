"""FSOT-2.1-Lean, stage 2.

(a) every other JSON under data/ (subfolders included) and vendor/**/*benchmark*.json as file manifests;
(b) docs/BENCHMARK_DATA_CITATIONS.md: the global anchor table and the unresolved-token table -> source registry;
(c) measured rows whose own row names a literature source (arXiv id, DOI, journal-style citation, PDG/CODATA/NIST/Planck...)
    and that are not from a bulk-mirror API/catalog token -> records (measured value as the JSON prints it).
Rows sourced to API tokens or catalogs (LMFDB, GBIF, OBIS, PBDB, World Bank, OpenAlex, MAST, ...) stay referenced by their panel.

    python tools/import_lean_stage2.py /workspace/toe-audit/FSOT-2.1-Lean
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402
from toedata.exact import as_text, parse_single  # noqa: E402

REPO = "FSOT-2.1-Lean"
LIT = re.compile(r"arxiv[:\s]*\d{4}\.\d{4,5}|\bdoi\b|10\.\d{4,9}/|et al\.?|\b(19|20)\d{2}\)|\bPDG\b|CODATA|NIST|Planck 20|"
                 r"Phys\. Rev|Nature\b|Science\b|ApJ|MNRAS|A&A|J\. ?Chem|Astron\.", re.I)
INTERNAL = re.compile(r"fsot|vendor/|\.ya?ml|\.json|_lab\b|_api\b|_bridge|catalog|lmfdb|gbif|obis|pbdb|world_bank|openalex|"
                      r"smiles|quirk|term\d|densify|process", re.I)


def slug(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", t.lower()).strip("_")[:90]


def main(root_arg: str) -> None:
    root = Path(root_arg)
    commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    O = lambda path, line: {"repo": REPO, "commit": commit, "path": path, "line": line}
    done = {r["local_path"] for r in store.read_jsonl(store.REFERENCES / f"{REPO}.jsonl")}
    files = subprocess.check_output(["git", "-C", str(root), "ls-files", "data", "vendor"], text=True).splitlines()
    refs = []
    for rel in files:
        if not rel.endswith(".json") or rel in done or (rel.startswith("vendor/") and "benchmark" not in rel):
            continue
        raw = (root / rel).read_bytes()
        refs.append({"id": f"lean.file.{slug(rel)}", "repo": REPO, "title": rel,
                     "kind": "benchmark or data JSON (measured values may sit beside FSOT computed values)", "source": None,
                     "doi": None, "url": f"https://github.com/dappalumbo91/{REPO}/blob/{commit}/{rel}",
                     "download": f"curl -LO https://raw.githubusercontent.com/dappalumbo91/{REPO}/{commit}/{rel}",
                     "sha256": hashlib.sha256(raw).hexdigest(), "size_bytes": len(raw), "hash_check": "exact",
                     "access": "open (public repository)", "license": None, "local_path": rel, "used_by": None,
                     "notes": ["upstream sources per panel: data/benchmark_anchor_citation_ledger.json"], "origin": O(rel, None)})
    store.write_jsonl(store.REFERENCES / f"{REPO}.more.jsonl", refs)

    rel = "docs/BENCHMARK_DATA_CITATIONS.md"
    lines = (root / rel).read_text(encoding="utf-8").splitlines()
    srcs, section = [], None
    for n, l in enumerate(lines, 1):
        if l.startswith("## "):
            section = l[3:].strip()
            continue
        if section not in ("Global public anchors (deduplicated)", "Unresolved source tokens (need explicit public URL)"):
            continue
        if not l.startswith("|") or l.startswith("|---") or l.startswith("|------") or l.startswith("| Kind") or l.startswith("| Token"):
            continue
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if section.startswith("Global") and len(cells) >= 4:
            kind, title, url, used = cells[0], cells[1], cells[2], cells[-1]
        elif len(cells) >= 2:
            kind, title, url, used = "unresolved", cells[0].strip("`"), None, cells[-1]
        else:
            continue
        srcs.append({"id": f"lean.citmd.{n:05d}", "repo": REPO, "kind": kind, "title": title,
                     "url": url if url and url.startswith("http") else None, "publisher": None, "family": None, "auth": None,
                     "used_by": f"{used} panels", "notes": [f"section: {section}"] + ([f"location: {url}"] if url and not url.startswith("http") else []),
                     "origin": O(rel, n)})
    store.write_jsonl(store.SOURCES / f"{REPO}.citations_md.jsonl", srcs)

    have = {r["id"] for path, r in store.files("records") if path.name != "benchmarks_stage2.jsonl"}
    recs, why, seen_rows = [], Counter(), set()
    for path in sorted((root / "data").rglob("*.json")):
        rp = str(path.relative_to(root))
        if rp in ("data/codata_full_table_open_benchmark.json", "data/nist_codata_constants_benchmark.json"):
            continue
        try:
            text = path.read_text(encoding="utf-8")
            d = json.loads(text, parse_float=str, parse_int=str)
        except (ValueError, UnicodeDecodeError):
            continue
        if not isinstance(d, dict):
            continue
        flines = text.splitlines()
        mlines = [i for i, l in enumerate(flines, 1) if '"measured":' in l]
        for key in ("records", "material_records"):
            for r in d.get(key) or []:
                if not isinstance(r, dict) or "measured" not in r:
                    continue
                src = r.get("literature_reference") or r.get("reference") or r.get("source") or r.get("verification_citations")
                src = "; ".join(map(str, src)) if isinstance(src, list) else (str(src) if src else "")
                if not src:
                    why["no row source"] += 1
                    continue
                if INTERNAL.search(src) or not LIT.search(src) or ("_" in src and " " not in src):
                    why["source is an API/catalog/internal token"] += 1
                    continue
                m = r["measured"]
                if not isinstance(m, str) or parse_single(m)[1] != "ok":
                    why["measured is not a single printed number"] += 1
                    continue
                nm = str(r.get("name") or r.get("property"))
                if (rp, nm, m, src) in seen_rows:
                    why["same row repeated in the file"] += 1
                    continue
                seen_rows.add((rp, nm, m, src))
                line = next((i for i in mlines if f'"measured": {m}' in flines[i - 1]), None)
                rid = f"lean.{path.stem}.{slug(nm)}"
                k = 2
                while rid in have:
                    rid = f"lean.{path.stem}.{slug(nm)}.{k}"
                    k += 1
                have.add(rid)
                v, st = parse_single(m)
                rec = {k2: None for k2 in store.RECORD_KEYS}
                rec.update(id=rid, repo=REPO, name=nm, symbol=r.get("property"), value_text=m, value_exact=as_text(v),
                           value_exact_status=st, unit=r.get("unit"), role="measured_reference", source=src,
                           redistribution="committed", notes=[r["note"]] if r.get("note") else [], origin=O(rp, line),
                           extra={"panel": d.get("domain"), "lab": r.get("lab"), "printed_as": "JSON number in the panel file"})
                recs.append({k2: rec[k2] for k2 in store.RECORD_KEYS})
                why["imported"] += 1
    store.write_jsonl(store.RECORDS / REPO / "benchmarks_stage2.jsonl", recs)
    from tools.link_pgi import _norm
    codata = {_norm(m["quantity"]): m["id"] for m in store.ledger_rows("measurement") if m["source_id"] == "codata-2022"}
    links = [{"key": "codata2022." + _norm(r["name"].replace("_", " ")).replace(" ", "_"), "measurements": [codata[_norm(r["name"].replace("_", " "))]],
              "records": [r["id"]], "basis": "same quantity name in the CODATA listing"}
             for r in recs if _norm(r["name"].replace("_", " ")) in codata]
    T = "lean.toe_contested_sector_refresh."
    curated = [("h0", T + "h0_sh0es"), ("m_h", T + "m_h"), ("bbn.d_h", T + "d_h"),
               ("codata2022.inverse_fine-structure_constant", T + "alpha_inv"),
               ("codata2022.newtonian_constant_of_gravitation", T + "g_newton"),
               ("codata2022.fine-structure_constant", "lean.founding_quantum_vacuum_panel_benchmark.fine_structure_alpha"),
               ("m_tau", "lean.pdg_particle_properties_benchmark.tau")]
    ids = {r["id"] for r in recs}
    for key, rid in curated:
        assert rid in ids, rid
        mids = [codata[_norm(key.split(".", 1)[1].replace("_", " "))]] if key.startswith("codata2022.") else []
        links.append({"key": key, "measurements": mids, "records": [rid], "basis": "same observable (curated); the panel's own label names the source"})
    store.write_jsonl(store.DATA / "links" / "lean_stage2_ledger.jsonl", sorted(links, key=lambda l: (l["key"], l["records"])))
    print(len(links), "links to CODATA ledger rows")
    print(len(refs), "file manifests,", len(srcs), "sources from the citations doc,", len(recs), "records;", dict(why))
    print(Counter(r["source"][:70] for r in recs).most_common(25))


if __name__ == "__main__":
    main(sys.argv[1])
