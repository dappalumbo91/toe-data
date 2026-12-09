"""Import FSOT-2.1-Cpp reference files and rule documents (read-only on that repo).

    python tools/import_cpp.py /workspace/toe-audit/FSOT-2.1-Cpp

Records: reference/published_2026-10-02.tsv (direct rows only), the accepted
values in reference/scoring_criteria_ironout1/2.tsv, the printed (w0, w_a) pairs
in reference/cpl_w0wa_joint_2026-11-18.tsv, and the NuFIT 6.1 extract.
Not imported as records: rows the file marks `derived` or computes from other
rows (ratios, inverses, AME binding energies), the Scout-derived rho, and engine
outputs (pin_lineage, prediction_map). Rules: the scoring-criteria and
validate-bar rows verbatim, plus CONTRIBUTING, FREEZES, EVIDENCE_TIERS,
PROMOTION_WATCH and LOOK_ELSEWHERE block by block, and AUTHORITY_PIN.json.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402
from toedata.exact import as_text, parse_printed  # noqa: E402
from tools.mdrules import blocks  # noqa: E402

REPO = "FSOT-2.1-Cpp"
SKIPPED: list[str] = []
# scoring-criteria rows whose accepted value is not a number a source printed (kept as rule records only)
NOT_A_RECORD = {
    "validation_suite|Age_over_T_CMB": "a ratio computed from two PDG values",
    "43.5sn Gamma1s_meV": "an SM benchmark computed for the route, not printed by a source",
    "wave4|m_c/m_b": "a mass ratio, scheme/scale ambiguous per the file",
    "m_pi/m_p rows": "a mass ratio, pion ambiguous per the file",
    "dynamical_systems|Henon_Lyapunov": "a numerical result with no publication cited",
    "wave8|gamma_2_Stieltjes": "a mathematical constant, not an observable",
}


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:60]


def record(**kw) -> dict:
    base = {k: None for k in store.RECORD_KEYS}
    base.update(kw)
    value, status = parse_printed(base["value_text"])
    base["value_exact"], base["value_exact_status"] = as_text(value), status
    base.setdefault("notes", [])
    if base["notes"] is None:
        base["notes"] = []
    return {k: base[k] for k in store.RECORD_KEYS}


def tsv(path: Path):
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("#") or not line.strip():
            continue
        yield n, line, line.split("\t")


def main(root_arg: str) -> None:
    root = Path(root_arg)
    commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()

    def origin(path: str, line: int | None) -> dict:
        return {"repo": REPO, "commit": commit, "path": path, "line": line}

    ev = {}
    for name in ("pdg2024_extracts", "pdg2026_extracts"):
        for n, line, f in tsv(root / "reference" / "evidence" / f"{name}.tsv"):
            ev[f"{name}:{f[0]}:{f[1]}"] = (f"reference/evidence/{name}.tsv", n, f[2].strip())
    for n, line, f in tsv(root / "reference" / "evidence" / "arxiv_extracts.tsv"):
        ev[f"arxiv_extracts:{f[0]}:{f[1]}"] = ("reference/evidence/arxiv_extracts.tsv", n, f[2].strip())

    recs, rules = [], []
    rel = "reference/published_2026-10-02.tsv"
    for n, line, f in tsv(root / rel):
        f += [""] * (9 - len(f))
        key, kind, central, sm, sp, unit, source, evidence, note = f[:9]
        if kind != "direct" or source == "derived":
            SKIPPED.append(f"{rel}:{n} {key}: kind {kind}, computed from other rows")
            continue
        if key == "g_e_abs":
            SKIPPED.append(f"{rel}:{n} {key}: sign dropped vs CODATA print; derived")
            continue
        if re.search(r"B=.*Dm\(", evidence):
            SKIPPED.append(f"{rel}:{n} {key}: binding energy computed from AME mass excesses ({evidence})")
            continue
        prior = next((r for r in recs if r["id"] == f"cpp.published.{key}"), None)
        if prior is not None:
            same = (prior["value_text"], prior["unc_text"]) == (central, sp or None)
            SKIPPED.append(f"{rel}:{n} {key}: repeats line {prior['origin']['line']}" + (" with identical values" if same else " WITH DIFFERENT VALUES"))
            if same:
                prior["notes"] = prior["notes"] + ([note] if note and note not in prior["notes"] else [])
                prior["extra"].setdefault("repeated_at_lines", []).append(n)
                continue
            key = f"{key}@L{n}"
        quote = ev.get(evidence)
        extra = {"kind": kind, "evidence": evidence, "unc_columns": "sigma_minus/sigma_plus"}
        if quote:
            extra["evidence_quote"] = {"path": quote[0], "line": quote[1], "text": quote[2]}
        recs.append(record(
            id=f"cpp.published.{key}", repo=REPO, name=evidence if source == "CODATA2022" else key, symbol=key,
            value_text=central, unc_text=sp or None, unc_lower_text=sm if sm and sm != sp else None,
            unc_label_source=None, unit=unit or None,
            role="standard_model_value" if "theory" in note.lower() else "measured_reference",
            source=source, locator=evidence or None, redistribution="committed", notes=[note] if note else [],
            origin=origin(rel, n), extra=extra))

    for name in ("scoring_criteria_ironout1", "scoring_criteria_ironout2"):
        rel = f"reference/{name}.tsv"
        text = (root / rel).read_text(encoding="utf-8").splitlines()
        header = [(i + 1, l) for i, l in enumerate(text) if l.startswith("#")]
        rules.append({"id": f"cpp.{name}.header", "repo": REPO, "category": "scoring", "title": f"{rel} header",
                      "text": "\n".join(l for _, l in header), "status": "documented", "origin": origin(rel, header[0][0])})
        for n, line, f in tsv(root / rel):
            f += [""] * (7 - len(f))
            key, change, target, accepted, sigma, citation, note = f[:7]
            rid = f"cpp.{name}.{slug(key)}"
            rules.append({"id": rid, "repo": REPO, "category": "scoring", "title": key, "text": line,
                          "status": "documented", "origin": origin(rel, n)})
            if key in NOT_A_RECORD:
                SKIPPED.append(f"{rel}:{n} {key}: accepted value {accepted} is {NOT_A_RECORD[key]}; kept as a rule record")
            elif parse_printed(accepted)[1] == "ok":
                recs.append(record(
                    id=rid, repo=REPO, name=key, value_text=accepted, unc_text=sigma or None, unc_label_source=None,
                    role="standard_model_value" if "theory number" in note else "accepted_value", source=citation, redistribution="committed", notes=[note] if note else [],
                    origin=origin(rel, n), extra={"change": change, "unc_columns": "sigma",
                                                  "rule_record": rid}))

    rel = "reference/vw_validate_bars.tsv"
    lines = (root / rel).read_text(encoding="utf-8").splitlines()
    for n, line in enumerate(lines, 1):
        if line.strip():
            rules.append({"id": f"cpp.vw_validate_bars.{n:03d}", "repo": REPO, "category": "tolerance",
                          "title": line.split("\t")[0][:80], "text": line, "status": "documented", "origin": origin(rel, n)})

    rel = "reference/cpl_w0wa_joint_2026-11-18.tsv"
    for n, line, f in tsv(root / rel):
        rid, w0, w0m, w0p, wa, wam, wap, rho, rho_status, source = f[:10]
        for sym, val, lo, hi in (("w0", w0, w0m, w0p), ("wa", wa, wam, wap)):
            recs.append(record(
                id=f"cpp.cpl.{rid}.{sym}", repo=REPO, name=f"CPL {sym} ({rid})", symbol=sym, value_text=val,
                unc_text=hi, unc_lower_text=lo if lo != hi else None,
                unc_label_source="68% intervals as printed (minus, plus)", role="measured_reference",
                source=source, redistribution="committed", origin=origin(rel, n),
                extra={"not_imported": "rho (Scout-derived from chains, not printed)"}))
        SKIPPED.append(f"{rel}:{n} {rid}: rho {rho} ({rho_status}) is derived from chains, not printed")

    rel = "reference/evidence/nufit61_v61_parameters.txt"
    text = (root / rel).read_text(encoding="utf-8").splitlines()
    n = text.index("0.470 +0.017 -0.014") + 1
    recs.append(record(
        id="cpp.nufit61.no_with_sk.sin2_theta23", repo=REPO, name="sin^2 theta_23, normal ordering, with SK (IC24)",
        symbol="sin^2 theta_23", value_text="0.470", unc_text="+0.017", unc_lower_text="-0.014", unc_label_source=None,
        role="measured_reference", source="NuFIT 6.1 (2025), v61.tbl-parameters.pdf",
        url="http://www.nu-fit.org/sites/default/files/v61.tbl-parameters.pdf", retrieved="2026-10-07",
        redistribution="committed", notes=[l.lstrip("# ") for l in text if l.startswith("#")][2:],
        origin=origin(rel, n), extra={"printed": "0.470 +0.017 -0.014", "range_3sigma_printed": "0.435 -> 0.584"}))

    docs = (("CONTRIBUTING.md", "policy"), ("docs/FREEZES.md", "freeze"), ("docs/EVIDENCE_TIERS.md", "gate"),
            ("docs/PROMOTION_WATCH.md", "gate"), ("docs/LOOK_ELSEWHERE.md", "scoring"))
    for rel, cat in docs:
        for line, title, body in blocks((root / rel).read_text(encoding="utf-8")):
            rules.append({"id": f"cpp.{slug(Path(rel).stem)}.{line:04d}", "repo": REPO, "category": cat, "title": title or rel,
                          "text": body, "status": "documented", "origin": origin(rel, line)})
    rel = "AUTHORITY_PIN.json"
    rules.append({"id": "cpp.authority_pin", "repo": REPO, "category": "pin", "title": "engine authority pin",
                  "text": (root / rel).read_text(encoding="utf-8").strip(), "status": "documented", "origin": origin(rel, 1)})

    ids = [r["id"] for r in recs]
    assert len(ids) == len(set(ids)), "duplicate record ids"
    rids = [r["id"] for r in rules]
    assert len(rids) == len(set(rids)), "duplicate rule ids"
    store.write_jsonl(store.RECORDS / REPO / "reference.jsonl", sorted(recs, key=lambda r: r["id"]))
    store.write_jsonl(store.RULES / f"{REPO}.jsonl", sorted(rules, key=lambda r: r["id"]))
    (store.ROOT / "reports").mkdir(exist_ok=True)
    (store.ROOT / "reports" / f"skipped_{REPO}.md").write_text(
        f"# Rows not imported from {REPO}@{commit[:7]}\n\nEach is computed from other values or is an engine output, so it is not a sourced record.\n\n"
        + "\n".join(f"- {s}" for s in SKIPPED) + "\n", encoding="utf-8")
    print(len(recs), "records,", len(rules), "rules,", len(SKIPPED), "skipped")


if __name__ == "__main__":
    main(sys.argv[1])
