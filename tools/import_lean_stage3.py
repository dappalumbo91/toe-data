"""FSOT-2.1-Lean, stage 3.

(a) Measured rows that carry no source of their own get the panel's source from the citation ledger
    (data/benchmark_anchor_citation_ledger.json), but only when the ledger ties exactly one public authority to the panel
    (one literature or named-dataset anchor, no second authority, no unresolved token) and that authority is not an
    API, portal or bulk catalog. Each record says "source assigned from citation ledger entry X". Every other row stays
    referenced by its panel or file manifest. Printed values are copied as the file prints them.
(b) The computed side of every Lean panel and data JSON not covered by stage 1 -> predictions, one gzip JSONL shard
    per file under data/predictions/FSOT-2.1-Lean/panels/. Never records.
(c) The citations-doc sources (lean.citmd.*) and the citation-ledger sources (lean.src.*) are cross-linked where they
    name the same source (same URL, or same title when neither has a URL). Both rows and both origins stay.

    python tools/import_lean_stage3.py /workspace/toe-audit/FSOT-2.1-Lean
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402
from toedata.exact import as_text, parse_printed, parse_single  # noqa: E402

REPO = "FSOT-2.1-Lean"
LEDGER = "data/benchmark_anchor_citation_ledger.json"
AUTHORITY = ("literature", "dataset", "api", "url")
BULK = re.compile(r"open data|corpus|archive|catalog|portal|api\b|/api|database|\bdb\b", re.I)
# Panels whose single ledger anchor does not cover every row, found by reading the rows (kept as manifests).
ROWS_NAME_OTHER_SOURCES = {
    "data/sh0es_refined_benchmark.json": "row labels name other sources (Planck CMB, Freedman JWST, TDCOSMO, Carnegie, "
                                         "an FSOT document, H0-TOOL compilations); the single SH0ES anchor does not cover each row",
}
# Internal summary rows (panel bookkeeping, not third-party measurements).
INTERNAL_LAB = re.compile(r"tier_gap_fill|pooled", re.I)
SAME_SRC, ALSO_DOC = "same source as ", "also listed in docs/BENCHMARK_DATA_CITATIONS.md as "


def slug(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", t.lower()).strip("_")[:90]


def nurl(u):
    return re.sub(r"^https?://(www\.)?", "", u.strip().lower()).rstrip("/") if u else None


def ntitle(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def row_source(r):
    return r.get("literature_reference") or r.get("reference") or r.get("source") or r.get("verification_citations")


def file_key(rel: str) -> str:
    p = Path(rel)
    return p.stem if p.parent.as_posix() == "data" else slug(rel[:-5])


def token_lines(lines, key):
    """Line numbers holding `"key": ` in file order, with the text after the colon."""
    pat = f'"{key}":'
    return [(i, l.split(pat, 1)[1].strip().rstrip(",").strip()) for i, l in enumerate(lines, 1) if pat in l]


def match_line(cands, pos, text):
    for j in range(pos, len(cands)):
        tok = cands[j][1]
        if tok == text or tok == json.dumps(text) or tok.startswith(text + ",") or tok.startswith(json.dumps(text)):
            return cands[j][0], j + 1
    return None, pos


def main(root_arg: str) -> None:
    root = Path(root_arg)
    commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    O = lambda path, line: {"repo": REPO, "commit": commit, "path": path, "line": line}
    led = json.loads((root / LEDGER).read_text(encoding="utf-8"))
    led_lines = (root / LEDGER).read_text(encoding="utf-8").splitlines()
    srcs = store.read_jsonl(store.SOURCES / f"{REPO}.jsonl")
    by_url = defaultdict(list)
    by_title = defaultdict(list)
    for s in srcs:
        by_url[nurl(s["url"])].append(s["id"])
        by_title[ntitle(s["title"])].append(s["id"])

    # ---- (a) ledger-sourced records
    earlier = [r for p, r in store.files("records") if p.name != "benchmarks_ledger_sourced.jsonl"]
    have = {r["id"] for r in earlier}
    already = {(r["origin"]["path"], r["value_text"]) for r in earlier if r["repo"] == REPO}
    recs, why, panel_why, used = [], Counter(), Counter(), Counter()
    seen_rows = set()
    dom_lines = [i for i, l in enumerate(led_lines, 1) if '"domain":' in l]
    for idx, p in enumerate(led["panels"]):
        rel = p["benchmark_file"]
        path = root / rel
        if not path.exists():
            panel_why["panel file missing"] += 1
            continue
        try:
            text = path.read_text(encoding="utf-8")
            d = json.loads(text, parse_float=str, parse_int=str)
        except (ValueError, UnicodeDecodeError):
            panel_why["panel file is not strict JSON"] += 1
            continue
        rows = [r for k in ("records", "material_records") for r in ((d.get(k) if isinstance(d, dict) else None) or []) if isinstance(r, dict)]
        nos = [r for r in rows if "measured" in r and not row_source(r)]
        if not nos:
            continue
        auth = [a for a in p["public_anchors"] if a.get("kind") in AUTHORITY and "dappalumbo91" not in (a.get("url") or "")]
        unres = [a for a in p["public_anchors"] if a.get("kind") == "unresolved"]
        if not auth:
            cls = "no public authority in the ledger entry"
        elif len(auth) > 1:
            cls = "ambiguous: more than one public authority"
        elif unres:
            cls = "ambiguous: one authority plus unresolved source tokens"
        elif rel in ROWS_NAME_OTHER_SOURCES:
            cls = "ambiguous: " + ROWS_NAME_OTHER_SOURCES[rel]
        elif auth[0]["kind"] in ("api", "url") or BULK.search(auth[0]["title"] + " " + (auth[0].get("url") or "")):
            cls = "single authority is an API, portal or bulk catalog (stays referenced)"
        else:
            cls = "assigned"
        panel_why[cls] += 1
        if cls != "assigned":
            why[cls] += len(nos)
            continue
        a = auth[0]
        sid = (by_url.get(nurl(a.get("url"))) or by_title.get(ntitle(a["title"])) or [None])[0]
        entry = f"{LEDGER} panels[{idx}] (domain {p['domain']}" + (f"; registry id {sid}" if sid else "") + ")"
        led_line = next((i for i in dom_lines if f'"{p["domain"]}"' in led_lines[i - 1]), None)
        cands, pos = token_lines(text.splitlines(), "measured"), 0
        for r in rows:
            if "measured" not in r:
                continue
            ln, pos = match_line(cands, pos, r["measured"]) if isinstance(r["measured"], str) else (None, pos)
            if row_source(r):
                continue
            m = r["measured"]
            if INTERNAL_LAB.search(str(r.get("lab") or "")) or str(r.get("property")) == "pooled_median":
                why["panel summary row (internal lab), not a measurement"] += 1
                continue
            if (rel, m) in already:
                why["already a record from an earlier stage"] += 1
                continue
            if not isinstance(m, str) or parse_single(m)[1] != "ok":
                why["measured is not a single printed number"] += 1
                continue
            nm = str(r.get("name") or r.get("property") or r.get("label") or r.get("lab"))
            if (rel, nm, m) in seen_rows:
                why["same row repeated in the file"] += 1
                continue
            seen_rows.add((rel, nm, m))
            rid = f"lean.{file_key(rel)}.{slug(nm)}"
            k = 2
            while rid in have:
                rid = f"lean.{file_key(rel)}.{slug(nm)}.{k}"
                k += 1
            have.add(rid)
            v, st = parse_printed(m)
            rec = {k2: None for k2 in store.RECORD_KEYS}
            rec.update(id=rid, repo=REPO, name=nm, symbol=r.get("property"), value_text=m, value_exact=as_text(v),
                       value_exact_status=st, unit=r.get("unit"), role="measured_reference",
                       source=a["title"] + (f" ({a['url']})" if a.get("url") else ""), url=a.get("url"),
                       redistribution="committed",
                       notes=[f"source assigned from citation ledger entry {entry}; the row names no citation"]
                             + ([f"row ingest_source token: {r['ingest_source']}"] if r.get("ingest_source") else []),
                       origin=O(rel, ln),
                       extra={"panel": d.get("domain"), "lab": r.get("lab"), "printed_as": "JSON number in the panel file",
                              "source_assignment": {"ledger_path": LEDGER, "ledger_line": led_line, "panel_index": idx,
                                                    "anchor_kind": a["kind"], "registry_id": sid},
                              "ingest_source": r.get("ingest_source")})
            recs.append({k2: rec[k2] for k2 in store.RECORD_KEYS})
            used[a["title"]] += 1
            why["imported"] += 1
    store.write_jsonl(store.RECORDS / REPO / "benchmarks_ledger_sourced.jsonl", recs)

    # ---- (b) computed side -> predictions
    stage1 = store.read_jsonl(store.PREDICTIONS / REPO / "panel_computed_stage1.jsonl")
    done = {p["origin"]["path"] for p in stage1}
    pids = {p["id"] for p in stage1} | {r["id"] for r in store.records()}
    rec_by_row = {(r["origin"]["path"], r["origin"]["line"]): r["id"] for r in store.records() if r["repo"] == REPO}
    manifest = {r["local_path"]: r["id"] for r in store.references() if r["repo"] == REPO and r.get("local_path")}
    outdir = store.PREDICTIONS / REPO / "panels"
    for old in outdir.glob("*.jsonl.gz"):
        old.unlink()
    files = subprocess.check_output(["git", "-C", str(root), "ls-files", "data", "vendor"], text=True).splitlines()
    pwhy, nshard = Counter(), 0
    for rel in files:
        if not rel.endswith(".json") or rel in done:
            continue
        try:
            text = (root / rel).read_text(encoding="utf-8")
            d = json.loads(text, parse_float=str, parse_int=str)
        except (ValueError, UnicodeDecodeError):
            continue
        if not isinstance(d, dict):
            continue
        rows = [r for k in ("records", "material_records") for r in (d.get(k) or []) if isinstance(r, dict)]
        if not any("computed" in r for r in rows):
            continue
        lines = text.splitlines()
        cc, cpos = token_lines(lines, "computed"), 0
        mc, mpos = token_lines(lines, "measured"), 0
        fk, preds = file_key(rel), []
        for r in rows:
            mline = None
            if isinstance(r.get("measured"), str):
                mline, mpos = match_line(mc, mpos, r["measured"])
            if "computed" not in r:
                continue
            c = r["computed"]
            if not isinstance(c, str):
                pwhy["computed is null or not a scalar"] += 1
                continue
            ln, cpos = match_line(cc, cpos, c)
            lab = str(r.get("name") or r.get("property") or r.get("label") or r.get("lab"))
            pid = f"lean.{fk}.{slug(lab)}.computed"
            k = 2
            while pid in pids:
                pid = f"lean.{fk}.{slug(lab)}.computed.{k}"
                k += 1
            pids.add(pid)
            v, st = parse_printed(c)
            extra = {x: r[x] for x in ("lab", "property", "eval_kind", "fsot_domain", "fsot_scalar", "error_pct", "within_band",
                                       "accuracy_class", "measured") if x in r and not isinstance(r[x], (dict, list))}
            extra["panel"] = d.get("domain")
            extra["panel_manifest"] = manifest.get(rel)
            preds.append({"id": pid, "repo": REPO, "name": lab, "value_text": c, "value_exact": as_text(v), "value_exact_status": st,
                          "unit": r.get("unit"),
                          "engine_pin": "AEB2AD (hub authority pin per the repo's AUTHORITY_PIN; panel authority_path names vendor/fsot_compute.py)",
                          "route": r.get("math") if isinstance(r.get("math"), str) else (r.get("eval_kind") or "panel computed"),
                          "compares_to": rec_by_row.get((rel, mline)) or manifest.get(rel),
                          "notes": [], "origin": O(rel, ln), "extra": extra})
            pwhy["stored"] += 1
        if preds:
            store.write_jsonl(outdir / f"{fk}.jsonl.gz", preds)
            nshard += 1

    # ---- (c) cross-link the two source lists
    doc = store.read_jsonl(store.SOURCES / f"{REPO}.citations_md.jsonl")
    clean = lambda notes: [n for n in (notes or []) if not (n.startswith(SAME_SRC) or n.startswith(ALSO_DOC))]
    for s in srcs:
        s["notes"] = clean(s["notes"])
    back = defaultdict(list)
    dstat = Counter()
    for s in doc:
        s["notes"] = clean(s["notes"])
        hits = by_url.get(nurl(s["url"])) if s["url"] else by_title.get(ntitle(s["title"]))
        if not hits and s["url"]:
            hits = [h for h in by_title.get(ntitle(s["title"]), [])]
            dstat["matched by title, URL differs" if hits else "no match"] += 1
        elif hits:
            dstat["matched by URL" if s["url"] else "matched by title (no URL)"] += 1
        else:
            dstat["no match"] += 1
        if hits:
            s["notes"].append(SAME_SRC + ", ".join(sorted(hits)) + f" (citation ledger JSON {LEDGER})")
            for h in hits:
                back[h].append(s["id"])
    for s in srcs:
        if back.get(s["id"]):
            s["notes"].append(ALSO_DOC + ", ".join(sorted(back[s["id"]])))
    store.write_jsonl(store.SOURCES / f"{REPO}.jsonl", srcs)
    store.write_jsonl(store.SOURCES / f"{REPO}.citations_md.jsonl", doc)
    dstat["ledger sources with a doc twin"] = len(back)
    dstat["ledger sources only in the JSON"] = len(srcs) - len(back)

    out = {"records": dict(why), "panels": dict(panel_why), "sources_used": dict(used), "predictions": dict(pwhy),
           "prediction_shards": nshard, "source_dedup": dict(dstat)}
    rp = store.ROOT / "reports" / "lean_stage3.json"
    rp.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1])
