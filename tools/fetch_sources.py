"""Fetch every cited document/data file once, record url, HTTP status, bytes, sha256, licence and where it is stored.

Network script, run by hand (not in CI): python3 tools/fetch_sources.py <scratch dir outside the repo>
Writes vendor/references/fetch_log.jsonl (rows sorted by url). Re-running re-fetches and rewrites the log; a changed sha256
for the same versioned url is reported on stdout.
Files are downloaded to the scratch dir; only the ones listed in STORE are copied into vendor/ (small and licence-compatible).
"""
from __future__ import annotations

import datetime as dt
import gzip
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import data_sources as D  # noqa: E402

UA = "toe-data source audit (dappalumbo91/toe-data; contact via GitHub)"
BOOK = re.compile(r"isbnsearch\.org/isbn/(\d+)")
# Data files committed into vendor/ (small; licence allows): url -> (vendor path, licence note)
STORE = {
    "https://dcc.ligo.org/public/0203/P2500636/001/Table1_all_waveforms.csv": ("vendor/lvk-o4a-burst/Table1_all_waveforms.csv", "LIGO DCC public data file"),
    "https://dcc.ligo.org/public/0203/P2500636/001/DataFilesREADME.txt": ("vendor/lvk-o4a-burst/DataFilesREADME.txt", "LIGO DCC public data file"),
    "https://dcc.ligo.org/public/0179/P2100387/012/Table6-SGR1935-50p.dat": ("vendor/lvk-o3-magnetar/Table6-SGR1935-50p.dat", "LIGO DCC public data file (ApJ 966, 137, CC BY 4.0)"),
    "https://dcc.ligo.org/public/0179/P2100387/012/Table7-J1818-50p.dat": ("vendor/lvk-o3-magnetar/Table7-J1818-50p.dat", "same"),
    "https://dcc.ligo.org/public/0179/P2100387/012/Table8-unknown-50p.dat": ("vendor/lvk-o3-magnetar/Table8-unknown-50p.dat", "same"),
    "https://dcc.ligo.org/public/0179/P2100387/012/table4-fmode90-labeled.dat": ("vendor/lvk-o3-magnetar/table4-fmode90-labeled.dat", "same"),
    "https://dcc.ligo.org/public/0179/P2100387/012/table9-1935_90p_SD-labeled.dat": ("vendor/lvk-o3-magnetar/table9-1935_90p_SD-labeled.dat", "same"),
    "https://dcc.ligo.org/public/0179/P2100387/012/table10-1818_90p_SD-labeled.dat": ("vendor/lvk-o3-magnetar/table10-1818_90p_SD-labeled.dat", "same"),
    "https://dcc.ligo.org/public/0179/P2100387/012/table11-unknown_90p_SD-labeled.dat": ("vendor/lvk-o3-magnetar/table11-unknown_90p_SD-labeled.dat", "same"),
    "https://dcc.ligo.org/public/0179/P2100387/012/Table12_SGR_1935_burst_2656.txt": ("vendor/lvk-o3-magnetar/Table12_SGR_1935_burst_2656.txt", "same"),
    "https://dcc.ligo.org/public/0179/P2100387/012/Table13_J1818.txt": ("vendor/lvk-o3-magnetar/Table13_J1818.txt", "same"),
    "https://raw.githubusercontent.com/dappalumbo91/FSOT-2.1-Lean/1864f72c64ef7a54c3bb9e931f397e68d57068f1/data/frb_orifice_outgassing_benchmark.json":
        ("vendor/fsot-lean-data/frb_orifice_outgassing_benchmark.json.gz", "Damian's own repository (Apache-2.0); gzip -9 -n, bytes unchanged inside"),
    "https://www.nu-fit.org/sites/default/files/v61.tbl-parameters.pdf": ("vendor/nufit-6.1/v61.tbl-parameters.pdf", "NuFIT; already committed (see vendor/nufit-6.1/SOURCES.md)"),
}
# Extra data files the modules use or quote that are not a SOURCES 'url' (verified or referenced)
EXTRA = [
    (["bh_expansion:lvk-o4a-allsky-burst"], "https://dcc.ligo.org/public/0203/P2500636/001/Table1_all_waveforms.csv"),
    (["bh_expansion:lvk-o4a-allsky-burst"], "https://dcc.ligo.org/public/0203/P2500636/001/DataFilesREADME.txt"),
    (["bh_expansion:lvk-o4a-allsky-burst"], "https://dcc.ligo.org/public/0197/P2400601/008/O4a_short_burst_v8.pdf"),
    (["bh_expansion:lvk-o3a-frb"], "https://dcc.ligo.org/public/0175/P2100124/014/o3_frb_v14.pdf"),
    (["bh_expansion:lvk-o3-magnetar"], "https://dcc.ligo.org/public/0179/P2100387/012/Search%20for%20Gravitational-wave%20Transients%20Associated%20with%20Magnetar%20Bursts%20in%20Advanced%20LIGO%20and%20Advanced%20Virgo%20Data%20from%20the%20Third%20Observing%20Run%20-%20Abbott_2024_ApJ_966_137.pdf"),
] + [(["bh_expansion:lvk-o3-magnetar"], u) for u in STORE if "P2100387" in u] + [
    (["bh_expansion:chime-cat2", "frb_flow:chime-cat2"], "https://assets.chime-frb.ca/catalogs/catalog2/releases/20251231/data/chimefrbcat2.csv"),
    (["bh_expansion:chime-cat1"], "https://assets.chime-frb.ca/catalogs/catalog1/releases/210806.vFINAL/data/catalog1.210806.vFINAL.csv"),
    (["bh_expansion:chime-rep2023"], "https://assets.chime-frb.ca/catalogs/repeaters/releases/2023v1/data/repeaters_catalog1_sources.json"),
    (["frb_flow:xu2022"], "https://psr.pku.edu.cn/upload/FRB20201124A_Pub1/burst-info_and_waiting-time.zip"),
    (["bh_expansion:fsot-frb-orifice"], "https://raw.githubusercontent.com/dappalumbo91/FSOT-2.1-Lean/1864f72c64ef7a54c3bb9e931f397e68d57068f1/data/frb_orifice_outgassing_benchmark.json"),
]
# A module url that is dead or blocked from the box: fetch these instead (the module text is not edited).
ALT = {
    "bh_expansion:iau2015-b3": ["https://www.iau.org/common/Uploaded%20files/IAUGA2015-Resolution-B3-recommended-nominal-conversion.pdf",
                                "arxiv:1510.07674"],
}
INSECURE = {"https://www.nu-fit.org/sites/default/files/v61.tbl-parameters.pdf"}  # self-signed certificate (vendor/nufit-6.1/SOURCES.md)
VERIFIED = {
    "https://assets.chime-frb.ca/catalogs/catalog2/releases/20251231/data/chimefrbcat2.csv": "verified against vendor/chime-frb/SOURCES.md; a 16-column subset with all rows is committed there (4 MB original not committed)",
    "https://assets.chime-frb.ca/catalogs/catalog1/releases/210806.vFINAL/data/catalog1.210806.vFINAL.csv": "verified against vendor/chime-frb/SOURCES.md (referenced, not committed)",
    "https://assets.chime-frb.ca/catalogs/repeaters/releases/2023v1/data/repeaters_catalog1_sources.json": "verified against vendor/chime-frb/SOURCES.md (referenced, not committed)",
    "https://psr.pku.edu.cn/upload/FRB20201124A_Pub1/burst-info_and_waiting-time.zip": "verified against vendor/fast-frb20201124a/SOURCES.md; both text files are committed there gzipped",
}
IN_REPO = {"bh_expansion:omni-lock8": "data/rules/FSOT-Omni-Solver.jsonl (this repository)",
           "fsot_audit:fsot_lean_repo": "vendor/fsot-lean-history/commits.tsv (GitHub REST API listing, stored)",
           "fsot_audit:fsot_lean_ba6a828": "vendor/fsot-lean-history/ba6a828_fsot_compute.patch (stored)",
           "fsot_refine:prymordial": "vendor/bbn-prymordial/prymordial_inputs.json (commit, per-file sha256 of PRyMrates)",
           "bh_expansion:pantheon-data": "vendor/Pantheon+SH0ES.dat and vendor/Pantheon+SH0ES_STAT+SYS.cov (stored)",
           "ledger:pantheon": "vendor/Pantheon+SH0ES.dat and vendor/Pantheon+SH0ES_STAT+SYS.cov (stored)",
           "ledger:codata-2022": "vendor/allascii.txt (stored)", "ledger:pdg-2026-mc": "vendor/mass_width_2026.txt (stored)"}


def now():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def curl(url, dest: Path):
    k = ["-k"] if url in INSECURE else []
    r = subprocess.run(["curl", "-sSL", "-m", "120", *k, "-A", UA, "-o", str(dest), "-w", "%{http_code} %{url_effective} %{content_type}", url],
                       capture_output=True, text=True)
    parts = (r.stdout or "000  ").split(" ", 2)
    return int(parts[0] or 0), parts[1] if len(parts) > 1 else url, (parts[2] if len(parts) > 2 else "").strip(), r.stderr.strip()[:200]


def arxiv_version(aid):
    r = subprocess.run(["curl", "-sS", "-m", "60", "-A", UA, f"https://export.arxiv.org/api/query?id_list={aid}"], capture_output=True, text=True)
    m = re.search(r"<id>https?://arxiv\.org/abs/([^<]+?)(v\d+)</id>", r.stdout)
    return m.group(2) if m else None


def arxiv_license(aid, ver):
    r = subprocess.run(["curl", "-sS", "-m", "60", "-A", UA, f"https://arxiv.org/abs/{aid}{ver}"], capture_output=True, text=True)
    m = re.search(r'href="(https?://(?:creativecommons\.org|arxiv\.org)/licenses/[^"]+)"', r.stdout)
    return m.group(1) if m else "not shown on the abs page"


def plan(cat):
    """url -> set of catalog ids; plus notes for sources that cannot be fetched."""
    jobs, notes = {}, {}
    for c in cat:
        if c["id"] in IN_REPO:
            notes[c["id"]] = IN_REPO[c["id"]]
            continue
        u = c["url"] or ""
        gh = re.match(r"https://github\.com/([^/]+/[^/]+)/blob/([0-9a-f]{40})/(.+)$", u)
        if gh:
            u = f"https://raw.githubusercontent.com/{gh.group(1)}/{gh.group(2)}/{gh.group(3)}"
        if c["id"] in ALT:
            for a in ALT[c["id"]]:
                if a.startswith("arxiv:"):
                    jobs.setdefault(("arxiv", a[6:], None), set()).add(c["id"])
                else:
                    jobs.setdefault(("url", a, None), set()).add(c["id"])
            continue
        if u.startswith("http://www.nu-fit.org/"):
            jobs.setdefault(("url", u.replace("http://", "https://"), c.get("sha256_in_module")), set()).add(c["id"])
            continue
        if BOOK.search(u):
            notes[c["id"]] = f"print book (ISBN {BOOK.search(u).group(1)}); not fetchable; the quoted text is kept in the module's 'printed' field"
            continue
        if c["arxiv"] and not (re.search(r"\.(pdf|csv|txt|json)$", u) and "arxiv.org" not in u):
            m = re.search(r"arxiv\.org/pdf/([^\s]+?)(v\d+)?$", u)
            jobs.setdefault(("arxiv", c["arxiv"], m.group(2) if m and m.group(2) else None), set()).add(c["id"])
            if c.get("sha256_in_module") and u and "arxiv.org/pdf" in u:
                jobs.setdefault(("url", u, c["sha256_in_module"]), set()).add(c["id"])
            continue
        if u and re.search(r"\.(pdf|csv|txt|json|dat|zip|gz|tsv)(\?|$)", u, re.I):
            jobs.setdefault(("url", u, c.get("sha256_in_module")), set()).add(c["id"])
        elif c["doi"]:
            jobs.setdefault(("doi", c["doi"], None), set()).add(c["id"])
        elif u:
            jobs.setdefault(("page", u, None), set()).add(c["id"])
        else:
            notes[c["id"]] = "no url or identifier in the module"
    for ids, u in EXTRA:
        jobs.setdefault(("url", u, None), set()).update(ids)
    merged = {}
    for (kind, ref, extra), ids in jobs.items():
        key = next((k for k in merged if k[0] == kind and k[1] == ref), None)
        if key is None:
            merged[(kind, ref, extra)] = set(ids)
        else:
            ids_ = merged.pop(key) | ids
            merged[(kind, ref, key[2] or extra)] = ids_
    return merged, notes


def main():
    only = sys.argv[sys.argv.index("--only") + 1:] if "--only" in sys.argv else None
    scratch = Path(sys.argv[1]).resolve()
    if ROOT in scratch.parents or scratch == ROOT:
        raise SystemExit("scratch dir must be outside the repo")
    scratch.mkdir(parents=True, exist_ok=True)
    cat = D.catalog()
    jobs, notes = plan(cat)
    rows = []
    old = {}
    if only is not None and D.LOG.exists():
        for r in D.log_rows():
            old[tuple(r["for"]) if r["kind"] == "note" else (r["kind"], r["url"])] = r
    keep_ids = set()
    for (kind, ref, extra), ids in sorted(jobs.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        keep_ids |= ids
        if only is not None and not any(o in ref or o in " ".join(ids) for o in only):
            match = [r for key_, r in old.items() if r["kind"] != "note" and r["kind"] == kind and (r["url"] == ref or r["url"].startswith(f"https://arxiv.org/pdf/{ref}v") or r["url"] == f"https://doi.org/{ref}")]
            if match:
                match[0]["for"] = sorted(ids)
                rows.append(match[0])
                continue
        row = {"for": sorted(ids), "kind": kind}
        if kind == "arxiv":
            ver = extra or arxiv_version(ref)
            time.sleep(3)
            url = f"https://arxiv.org/pdf/{ref}{ver or ''}"
            row["license"] = arxiv_license(ref, ver or "")
            time.sleep(3)
        elif kind == "doi":
            url = f"https://doi.org/{ref}"
        else:
            url = ref
        dest = scratch / hashlib.sha1(url.encode()).hexdigest()[:16]
        code, final, ctype, err = curl(url, dest)
        if "arxiv.org" in url:
            time.sleep(3)
        row.update({"url": url, "final_url": final, "http": code, "content_type": ctype, "fetched": now()})
        ok = code == 200 and dest.exists() and dest.stat().st_size > 0 and not ("html" in ctype and kind in ("arxiv", "url"))
        if ok:
            row["bytes"] = dest.stat().st_size
            row["sha256"] = hashlib.sha256(dest.read_bytes()).hexdigest()
            if extra and kind == "url":
                row["expected_sha256"] = extra
                row["matches_module_sha256"] = row["sha256"] == extra
            if url in STORE:
                path, lic = STORE[url]
                (ROOT / path).parent.mkdir(parents=True, exist_ok=True)
                if path.endswith(".gz") and not url.endswith(".gz"):
                    with open(dest, "rb") as fi, open(ROOT / path, "wb") as fo:
                        fo.write(gzip.compress(fi.read(), compresslevel=9, mtime=0))
                    row["stored_sha256"] = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
                else:
                    shutil.copyfile(dest, ROOT / path)
                row["stored"] = path
                row["license"] = lic
            elif kind == "doi" or kind == "page":
                row["note"] = "landing page; checksum of the page as served on the fetch date (pages change); the values used are the printed text kept in the module or ledger"
            elif url in VERIFIED:
                row["note"] = VERIFIED[url]
            else:
                row["note"] = "reference only (size or licence); re-fetch with the url and compare sha256"
        else:
            row["note"] = f"not fetchable from the box: HTTP {code} {ctype} {err}".strip()
            if kind == "doi":
                cr = scratch / (dest.name + ".crossref.json")
                c2, _, _, _ = curl(f"https://api.crossref.org/works/{ref}", cr)
                if c2 == 200:
                    row["crossref_metadata_sha256"] = hashlib.sha256(cr.read_bytes()).hexdigest()
                    row["note"] += "; Crossref metadata fetched instead (https://api.crossref.org/works/<doi>)"
        rows.append(row)
        print(code, url[:100], row.get("sha256", "")[:12], flush=True)
    for sid, n in sorted(notes.items()):
        rows.append({"for": [sid], "kind": "note", "url": "", "note": n, "fetched": None})
    D.LOG.parent.mkdir(parents=True, exist_ok=True)
    D.LOG.write_text("".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows), encoding="utf-8")
    print(f"wrote {D.LOG.relative_to(ROOT)}: {len(rows)} rows")


if __name__ == "__main__":
    main()
