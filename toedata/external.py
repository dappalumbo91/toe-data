"""Live scoring of outside theories' stated predictions (data/external_theories/).

    python -m toedata.external            # write reports/external_theories.{md,json}
    python -m toedata.external --check    # exit 1 if the reports are not current

Nothing scored is stored in data/: z is recomputed here, every run, from the
current measurement rows (ledger `measurement` and active `records`).

Scoring (approved by Damian on 2026-12-09):
  * z = (prediction - measured) / sigma_side, with sigma_side the measured
    uncertainty on the side facing the prediction (plus side if the prediction
    is above the center, minus side if below). Uncertainties are never combined:
    not the prediction's own band, not statistical with systematic, not two
    measurements. Each uncertainty keeps its printed label in the report.
  * |z| <= 1 verified_1sigma; |z| <= 2 verified_2sigma; 2 < |z| <= 3
    tension_2to3sigma; |z| > 3 falsified. Limits: within_upper_limit /
    above_upper_limit (within_lower_limit / below_lower_limit).
  * If half a unit of the print's last decimal digit exceeds sigma, the print cannot
    resolve the measurement: falsified if even the nearest point of the print
    interval is > 3 sigma away, else not_testable_print_precision.
  * Fitted, circular or formula-searched predictions (genuineness fit, input or
    selected_relation) cannot count as verified: they are not_testable_circular,
    but a miss beyond 3 sigma still counts as falsified.
  * Disagreeing measurements are each scored and listed side by side; the row's
    headline class is the one against its first listed measurement.
Rounding: z is computed and classified as an exact rational (fractions.Fraction)
from the exact printed values, so a z of exactly 1, 2 or 3 sits inside the
lower class. The report shows z rounded half-to-even to 4 decimals for display
only.
"""
from __future__ import annotations

import json
import re
import sys
from fractions import Fraction
from pathlib import Path

from . import store
from .exact import parse_printed

REPORT_MD = store.ROOT / "reports" / "external_theories.md"
REPORT_JSON = store.ROOT / "reports" / "external_theories.json"
ACTIVE_ROLES = ("measured", "measured_reference", "bound")
CIRCULAR = ("fit", "input", "selected_relation")
CLASSES = ("verified_1sigma", "verified_2sigma", "tension_2to3sigma", "falsified", "within_upper_limit",
           "above_upper_limit", "within_lower_limit", "below_lower_limit", "not_testable_print_precision",
           "not_testable_circular", "not_testable")


def _fr(x) -> Fraction | None:
    if x is None:
        return None
    if isinstance(x, float):
        return Fraction(repr(x))
    return Fraction(x)


def _unc(text: str | None) -> Fraction | None:
    if text is None:
        return None
    v, st = parse_printed(text)
    return abs(v) if v is not None and st == "ok" else None


def measurements() -> dict[str, dict]:
    """ref -> {value, plus, minus, limit, printed, unc_printed, label, unit, source}. Exact values only."""
    out: dict[str, dict] = {}
    for m in store.ledger_rows("measurement"):
        out[f"measurement:{m['id']}"] = {
            "value": _fr(m.get("value_exact")), "plus": _fr(m.get("unc_plus")), "minus": _fr(m.get("unc_minus")),
            "limit": m.get("limit_kind"), "printed": m["value_text"], "unc_printed": m.get("uncertainty_text"),
            "label": m.get("confidence"), "unit": m.get("unit"),
            "source": f"{m['source_id']} / {m['quantity']} / {m.get('variant')}"}
    for r in store.records():
        if r["role"] not in ACTIVE_ROLES or r.get("value_exact_status") != "ok":
            continue
        plus = _unc(r.get("unc_text"))
        minus = _unc(r.get("unc_lower_text")) if r.get("unc_lower_text") else plus
        unc_printed = None if r.get("unc_text") is None else (
            r["unc_text"] if not r.get("unc_lower_text") else f"+{r['unc_text']} −{r['unc_lower_text']}")
        out[f"record:{r['id']}"] = {
            "value": Fraction(r["value_exact"]), "plus": plus, "minus": minus, "limit": r.get("limit_kind"),
            "printed": r["value_text"], "unc_printed": unc_printed, "label": r.get("unc_label_source"),
            "unit": r.get("unit"), "source": r.get("edition") or r.get("source")}
    return out


def half_ulp(reading: str) -> Fraction | None:
    """Half a unit of the last printed digit of a decimal reading; None for fractions, formulas and integers."""
    if "/" in reading:
        return None
    m = re.search(r"[-+−]?(\d[\d ]*)(?:\.(\d[\d ]*))?\s*(?:(?:e|E)([-+−]?\d+)|×\s*10\^?([⁻⁺−\-]?[⁰¹²³⁴⁵⁶⁷⁸⁹\d]+))?", reading)
    if not m:
        return None
    if m.group(2) is None and not (m.group(3) or m.group(4)):
        return None  # an integer is read as an exact claim (e.g. 1/alpha = 137, w0 = -1), not a rounded print
    dec = len((m.group(2) or "").replace(" ", ""))
    exp = m.group(3) or m.group(4) or "0"
    exp = int(exp.translate(str.maketrans("⁻⁺−⁰¹²³⁴⁵⁶⁷⁸⁹", "-+-0123456789")))
    return Fraction(1, 2) * Fraction(10) ** (exp - dec)


def classify_z(z: Fraction) -> str:
    a = abs(z)
    return "verified_1sigma" if a <= 1 else "verified_2sigma" if a <= 2 else \
        "tension_2to3sigma" if a <= 3 else "falsified"


def score_one(pred: Fraction, res: Fraction | None, m: dict) -> dict:
    """Score a prediction against one measurement. Returns raw_class plus exact z (or None)."""
    if m["limit"] in ("upper", "lower"):
        ok = pred <= m["value"] if m["limit"] == "upper" else pred >= m["value"]
        return {"z": None, "z_nearest": None, "side": None,
                "raw_class": f"within_{m['limit']}_limit" if ok else
                ("above_upper_limit" if m["limit"] == "upper" else "below_lower_limit")}
    d = pred - m["value"]
    side = "plus" if d > 0 else "minus"
    sig = m[side] if d != 0 else (m["plus"] or m["minus"])
    if not sig:
        return {"z": None, "z_nearest": None, "side": None, "raw_class": "not_testable"}
    z = d / sig
    if res is not None and res > sig:
        zn = max(abs(d) - res, Fraction(0)) / sig
        return {"z": z, "z_nearest": zn, "side": side,
                "raw_class": "falsified" if zn > 3 else "not_testable_print_precision"}
    return {"z": z, "z_nearest": None, "side": side, "raw_class": classify_z(z)}


def apply_rule(raw: str, genuineness: str) -> str:
    """The approved rule: circular/fitted/formula-searched cannot verify, but can still be falsified."""
    if genuineness in CIRCULAR and raw != "falsified":
        return "not_testable_circular"
    return raw


def _disp(z: Fraction | None) -> str | None:
    return None if z is None else f"{round(float(z), 4):+.4f}" if abs(z) < 10 ** 6 else f"{float(z):+.4e}"


def score(rows: list[dict] | None = None, meas: dict | None = None) -> list[dict]:
    rows = store.external_theories() if rows is None else rows
    meas = measurements() if meas is None else meas
    out = []
    for r in rows:
        pred = Fraction(r["value_exact"]) * (Fraction(r["unit_conversion"]) if r["unit_conversion"] else 1)
        res = half_ulp(r["value_reading"])
        if res is not None and r["unit_conversion"]:
            res *= Fraction(r["unit_conversion"])
        comps = []
        for ref in r["compares_to"]:
            m = meas.get(ref)
            if m is None:
                comps.append({"ref": ref, "missing": True, "classification": "not_testable"})
                continue
            s = score_one(pred, res, m)
            comps.append({"ref": ref, "measured_printed": m["printed"], "uncertainty_printed": m["unc_printed"],
                          "uncertainty_label": m["label"], "unit": m["unit"], "source": m["source"],
                          "side_used": s["side"], "z": _disp(s["z"]), "z_nearest": _disp(s["z_nearest"]),
                          "raw_class": s["raw_class"], "classification": apply_rule(s["raw_class"], r["genuineness"])})
        head = comps[0]["classification"] if comps else "not_testable"
        out.append({"id": r["id"], "theory": r["theory"], "candidate": r["candidate"], "quantity": r["quantity"],
                    "value_text": r["value_text"], "genuineness": r["genuineness"], "flags": r["flags"],
                    "permalink": r["permalink"], "classification": head,
                    "disagreeing_measurements": len({c["raw_class"] for c in comps}) > 1, "comparisons": comps})
    return out


def tally(scored: list[dict]) -> dict[str, int]:
    t = {c: 0 for c in CLASSES}
    for s in scored:
        t[s["classification"]] += 1
    return {k: v for k, v in t.items() if v}


def render(scored: list[dict]) -> tuple[str, str]:
    t = tally(scored)
    j = json.dumps({"rule": "approved by Damian 2026-12-09; see docs/EXTERNAL_THEORIES.md",
                    "z_display": "exact rational z, classified exactly; shown rounded half-to-even to 4 decimals",
                    "rows": len(scored), "tally": t, "predictions": scored}, ensure_ascii=False, indent=1) + "\n"
    L = ["# External theories: live scores", "",
         "Generated by `python -m toedata.external` from data/external_theories/ and the current measurement rows. "
         "Do not edit by hand. The scoring rule (approved by Damian on 2026-12-09) is in docs/EXTERNAL_THEORIES.md.", "",
         "z = (prediction − measured)/σ on the side facing the prediction; uncertainties are never combined. "
         "z is classified as an exact rational; the z shown is rounded half-to-even to 4 decimals. "
         "Fitted, circular or formula-searched predictions cannot count as verified, but a miss beyond 3σ still counts as falsified.", "",
         f"Rows: {len(scored)} from {len({s['candidate'] for s in scored})} sources.", "",
         "| class | rows |", "|---|---|"] + [f"| {k} | {v} |" for k, v in t.items()] + ["", "## By theory", ""]
    by: dict[str, list[dict]] = {}
    for s in scored:
        by.setdefault(s["candidate"], []).append(s)
    L += ["| theory | rows | " + " | ".join(CLASSES) + " |", "|---|---|" + "---|" * len(CLASSES)]
    for c, ss in sorted(by.items()):
        tt = tally(ss)
        L.append(f"| {c} | {len(ss)} | " + " | ".join(str(tt.get(k, "")) for k in CLASSES) + " |")
    L += ["", "## Predictions", "",
          "Each measurement the prediction is compared with is listed on its own line, side by side.", "",
          "| id | quantity | printed | genuineness | measured | uncertainty (label) | side | z | class | flags |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    esc = lambda x: str(x).replace("|", "\\|").replace("\n", " ")  # noqa: E731
    for s in scored:
        first = True
        for c in s["comparisons"] or [{"ref": "—", "classification": "not_testable"}]:
            meas = "missing " + c["ref"] if c.get("missing") else (
                f"{c.get('measured_printed', '—')} [{c['ref']}]" if c["ref"] != "—" else "no matching measurement")
            unc = f"{c.get('uncertainty_printed')} ({c.get('uncertainty_label')})" if c.get("measured_printed") else ""
            z = c.get("z") or ""
            if c.get("z_nearest"):
                z += f" (nearest print point {c['z_nearest']})"
            L.append("| " + " | ".join(esc(x) for x in (
                f"[{s['id']}]({s['permalink']})" if first else "″", s["quantity"] if first else "",
                s["value_text"] if first else "", s["genuineness"] if first else "", meas, unc,
                c.get("side_used") or "", z, c["classification"],
                "; ".join(s["flags"]) if first else "")) + " |")
            first = False
    return "\n".join(L) + "\n", j


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    md, js = render(score())
    if "--check" in argv:
        ok = REPORT_MD.exists() and REPORT_MD.read_text(encoding="utf-8") == md and \
            REPORT_JSON.exists() and REPORT_JSON.read_text(encoding="utf-8") == js
        print("external theory reports current" if ok else "external theory reports are stale: run python -m toedata.external")
        return 0 if ok else 1
    REPORT_MD.parent.mkdir(exist_ok=True)
    REPORT_MD.write_text(md, encoding="utf-8")
    REPORT_JSON.write_text(js, encoding="utf-8")
    print(json.dumps(tally(score())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
