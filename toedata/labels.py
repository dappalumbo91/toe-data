"""The approved uncertainty-label mapping (docs/LABEL_MAPPING.md, data/label_mapping.jsonl).

Approved by Damian on Dec 9, 2026. A null pgi_label means the row stays
unmapped on purpose and only the source label is kept.
"""

from __future__ import annotations

from . import store

# PGI's 22 labels, from procedural-generated-intelligence@4e962a9:pgi/corpus/measured.py UNCERTAINTY_KINDS.
PGI_LABELS = frozenset({
    "exact", "standard uncertainty", "asymmetric standard uncertainty", "uncertainty at CL = 90%", "probable error",
    "90% credible interval", "uncertainty as printed, level not stated", "3 sigma", "68% interval",
    "statistical and systematic, printed separately", "99.7% interval", "acceptance interval", "PDG estimated range",
    "exact, printed truncated", "no uncertainty printed", "IUPAC standard atomic weight uncertainty", "2 sigma",
    "68.3% credible interval", "95% interval", "maximum relative uncertainty, ppm as printed",
    "relative standard uncertainty", "asymmetric, level not stated",
})
# Labels toe-data allows: PGI's 22 plus the ones Damian added for toe-data only (PGI itself is unchanged).
TOE_ONLY_LABELS = frozenset({"uncertainty at CL = 95%"})
ALLOWED_LABELS = PGI_LABELS | TOE_ONLY_LABELS
PGI_REPO = "procedural-generated-intelligence"


def mapping() -> list[dict]:
    return store.read_jsonl(store.DATA / "label_mapping.jsonl")


def _when_ok(when: dict, facts: dict) -> bool:
    return all(facts.get(k) == v for k, v in when.items())


def match(scope: str, source_id: str | None, label, facts: dict) -> list[dict]:
    return [m for m in mapping() if m["scope"] == scope and (not m["source_ids"] or source_id in m["source_ids"])
            and m["label"] == label and _when_ok(m["when"], facts)]


def ledger_label(m: dict) -> str | None:
    """Mapped label for one ledger measurement row; raises unless exactly one mapping row applies."""
    hits = match("measurement", m["source_id"], m["confidence"],
                 {"value_exact_status": m["value_exact_status"], "limit": m["limit_kind"] is not None})
    if len(hits) != 1:
        raise LookupError(f"measurement {m['id']}: {len(hits)} mapping rows apply")
    return hits[0]["pgi_label"]


def coffee_label(label: str, unc_text: str | None) -> str | None:
    hits = match("fsot-coffee", None, label, {"unc_text_blank": not (unc_text or "").strip()})
    if len(hits) != 1:
        raise LookupError(f"coffee label {label!r}: {len(hits)} mapping rows apply")
    return hits[0]["pgi_label"]


def record_label(r: dict) -> str | None:
    """PGI records already carry PGI labels; fsot-coffee and other repos use their approved rows; anything else stays unmapped."""
    if r["repo"] == PGI_REPO:
        return r["unc_label_source"] if r["unc_label_source"] in PGI_LABELS else None
    if r["repo"] == "fsot-coffee":
        return coffee_label(r["unc_label_source"] or "", r["unc_text"])
    if r["unc_label_source"] is None:
        return None
    hits = match("record", r["repo"], r["unc_label_source"], {})
    return hits[0]["pgi_label"] if len(hits) == 1 else None


def table_labels() -> list[dict]:
    return [{"table_name": t, "unc_label_pgi": m["pgi_label"], "mapping_row": m["row"]}
            for m in mapping() if m["scope"] == "table" for t in m["source_ids"]]
