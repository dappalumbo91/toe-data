"""One-time import of the external-theory survey into data/external_theories/.

    python tools/import_external_theories.py /workspace/toe-audit/toe_survey

Reads the survey's candidates.jsonl and predictions.jsonl (hand-transcribed from
public GitHub repos read through the GitHub API at a pinned commit, plus two
papers) and writes one file per repo, one row per stated prediction. No z value,
classification or code is stored: toedata.external scores the rows live.
Approved by Damian on 2026-12-09.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from toedata import store  # noqa: E402
from toedata.exact import parse_printed  # noqa: E402

OUT = store.DATA / "external_theories"
FORMULA = re.compile(r"[√^ζφ]|ln\(")

# Survey-curated flags (kept on the rows; they do not change the score).
FLAGS = {
    ("Panta-Rhei-Research/site", "D/H"): ["internal_inconsistency: predictions/d-h.md lines 188-197 state '+2.7% (+2.3σ)' against Cooke et al. 2018, contradicting the registry value 2.52e-5 (-0.4%)"],
    ("MettaMazza/SFT-v3", "Omega_m"): ["internal_inconsistency: README states Omega_m = 1/3 (line 84) and Omega_m = 5/16 (line 354)"],
    ("NachoPeinador/Arithmetic-Vacuum-Alpha", "1/alpha(0)"): ["mislabelled_reference: target 137.035999206 is labelled 'CODATA 2022' (README line 78); the CODATA 2022 center is 137.035999177"],
    ("Trinity-S-AI-DNA/trinity", "m_p/m_e"): ["print_formula_mismatch: the stated closed form 6π⁵ evaluates to 1836.118..., not the printed 1836.15"],
    ("sys1own/shbt-precision", "sin^2 theta_W"): ["equals_measured_center: printed value equals the PDG 2026 center to all printed digits; audit needed"],
    ("MettaMazza/SFT-v3", "1/alpha(0)"): ["audit_needed: 12-digit integer ratio landing on the CODATA 2022 center"],
    ("FloatingPragma/observer-patch-holography", "w_a"): ["marginal_1d_only: the repo's registered test is the joint (w0, wa) posterior"],
    ("FloatingPragma/observer-patch-holography", "w_0"): ["marginal_1d_only: the repo's registered test is the joint (w0, wa) posterior"],
    ("lit:shaposhnikov-wetterich-2010", "m_H"): ["own_theory_band: the paper prints 'a few GeV' theory uncertainty; it is not combined with the measurement"],
    ("kuwrom/one-field", "sin^2 theta_23"): ["compared_to_superseded_edition: the repo compares to the NuFIT 6.0 IC19 without-SK snapshot"],
}
CONV = {"MeV -> GeV": "1/1000", "h -> H0 = 100 h km/s/Mpc (definition)": "100"}


def reading(p: dict) -> tuple[str, str]:
    """(number text read from the print, how it was read). Never a survey-computed value."""
    pr = p["predicted_printed"].replace("!", " ").replace("≈", "").strip().strip("\"")
    q = p["quote"]
    if p["candidate"] == "Arithmon/K7" and FORMULA.search(pr):
        m = re.search(r",I,([-0-9.eE]+),", q)
        return m.group(1), "decimal column printed beside the formula in the same CSV row"
    if pr.startswith("(w_0, w_a)"):
        return ("-1" if p["quantity"] == "w_0" else "0"), "component of the printed pair (w_0, w_a) = (-1, 0)"
    if "–" in pr:
        return pr.split("–")[1].split()[0], "upper end of the printed range"
    if pr.endswith("...") or pr.endswith("…"):
        return pr.rstrip(".…"), "digits printed before the trailing '...'"
    if p["candidate"] == "FloatingPragma/observer-patch-holography" and pr.startswith("0.96602149563741751458"):
        return "463690317905960407/480000000000000000", "exact fraction printed in the same sentence"
    return pr, "as printed"


def main(survey: Path) -> int:
    cands = {c["id"]: c for c in map(json.loads, (survey / "candidates.jsonl").read_text(encoding="utf-8").splitlines())}
    preds = [json.loads(l) for l in (survey / "predictions.jsonl").read_text(encoding="utf-8").splitlines()]
    by: dict[str, list[dict]] = {}
    for p in preds:
        c = cands[p["candidate"]]
        lit = p["candidate"].startswith("lit:")
        rtext, basis = reading(p)
        val, status = parse_printed(rtext)
        refs = []
        for x in p["comparisons"]:
            t = x["toe_ref"]
            refs.append("measurement:" + t.split("=")[1] if t.startswith("measurement.id=") else "record:" + t)
        fname = ("literature__" + p["candidate"][4:]) if lit else p["candidate"].replace("/", "__")
        rows = by.setdefault(fname, [])
        row = {
            "id": f"ext.{fname}.{len(rows) + 1:03d}",
            "theory": c["name"],
            "candidate": p["candidate"],
            "url": c["url"],
            "license": c.get("license_spdx"),
            "author_as_shown": c.get("author_as_shown"),
            "paper": c.get("paper"),
            "quantity": p["quantity"],
            "value_text": p["predicted_printed"],
            "value_reading": rtext,
            "value_reading_basis": basis,
            "value_exact": None if val is None else str(val),
            "value_exact_status": status,
            "unit_conversion": CONV.get(p["unit_conversion"]) if p["unit_conversion"] else ("1/1000" if "meV" in p["predicted_printed"] else None),
            "quote": p["quote"],
            "permalink": p["permalink"],
            "genuineness": p["genuineness"],
            "genuineness_basis": p["notes"],
            "flags": FLAGS.get((p["candidate"], p["quantity"]), []),
            "compares_to": refs,
            "redistribution": "referenced",
            "retrieved": "2026-12-09",
            "origin": {"repo": "literature" if lit else p["candidate"], "commit": c.get("commit_sha"),
                       "path": p["path"], "line": p["line"]},
        }
        assert tuple(row) == store.EXTERNAL_KEYS
        rows.append(row)
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("*.jsonl"):
        f.unlink()
    for name, rows in sorted(by.items()):
        store.write_jsonl(OUT / f"{name}.jsonl", rows)
    print(len(by), "files", sum(map(len, by.values())), "rows")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
