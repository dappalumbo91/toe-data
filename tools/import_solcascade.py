"""Import SolCascade src/solcascade/constants.py (read-only on that repo).

Only module-level names bound to a number literal are records; the printed
literal is kept as written. A literal times a unit factor (half-lives written
as `23.45 * 60.0`) keeps the first literal with its stated unit. Expressions
computed from other names are derived and are not imported. Each record's
notes are the comment lines directly above it, verbatim.

    python tools/import_solcascade.py /workspace/toe-audit/SolCascade
"""

from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toedata import store  # noqa: E402
from toedata.exact import as_text, parse_printed  # noqa: E402
from tools.link_pgi import _norm  # noqa: E402

REPO = "SolCascade"
REL = "src/solcascade/constants.py"
SI = "SI 2019 redefinition (exact)"
CODATA = "CODATA 2022: Mohr, Newell, Taylor, and Tiesinga, Rev. Mod. Phys. 97, 025002 (2025)"
AME = "AME2020: Wang et al., Chin. Phys. C 45, 030003 (2021)"
BH = "H.-S. Bosch and G. M. Hale, Nucl. Fusion 32, 611 (1992)"
NS = "W. M. Nevins and R. Swain, Nucl. Fusion 40, 865 (2000), as reprinted by A. Tentori and F. Belloni, Nucl. Fusion 63, 086001 (2023), eqs. (9)-(15) and table 1"
ENSDF = "ENSDF April 2014, as listed in the IAEA comparison against Nubase2012 (NNDC ENSDF index)"
WF = "Wesson, Tokamaks; Freidberg, Plasma Physics and Fusion Energy (order of magnitude)"

# name: (role, source, unit, CODATA name or None)
PLAN = {
    "SPEED_OF_LIGHT_M_S": ("definition", SI, "m s^-1", "speed of light in vacuum"),
    "ELEMENTARY_CHARGE_C": ("definition", SI, "C", "elementary charge"),
    "PLANCK_H_J_S": ("definition", SI, "J s", "Planck constant"),
    "BOLTZMANN_J_K": ("definition", SI, "J K^-1", "Boltzmann constant"),
    "AVOGADRO_PER_MOL": ("definition", SI, "mol^-1", "Avogadro constant"),
    "ALPHA_INVERSE": ("measured_reference", CODATA, None, "inverse fine-structure constant"),
    "ELECTRON_MASS_KG": ("measured_reference", CODATA, "kg", "electron mass"),
    "AME2020_U_KEV": ("measured_reference", AME, "keV", None),
    "MASS_EXCESS_NEUTRON_KEV": ("measured_reference", AME, "keV", None),
    "MASS_EXCESS_DEUTERIUM_KEV": ("measured_reference", AME, "keV", None),
    "MASS_EXCESS_TRITIUM_KEV": ("measured_reference", AME, "keV", None),
    "MASS_EXCESS_HELIUM4_KEV": ("measured_reference", AME, "keV", None),
    "DT_TRIPLE_PRODUCT_BENCHMARK_KEV_S_M3": ("accepted_value", WF, "keV s m^-3", None),
    "FISSION_RECOVERABLE_ENERGY_MEV": ("accepted_value", "conventional recoverable energy per fission (engineering value; not an ENDF isotope Q)", "MeV", None),
    "HALF_LIFE_U239_S": ("measured_reference", ENSDF, "min", None),
    "HALF_LIFE_NP239_S": ("measured_reference", ENSDF, "d", None),
    "HALF_LIFE_TH233_S": ("measured_reference", ENSDF, "min", None),
    "HALF_LIFE_PA233_S": ("measured_reference", ENSDF, "d", None),
}
NOT_A_RECORD = {
    "MONATOMIC_TRANSLATIONAL_DEGREES": "a counting convention (3 translational degrees of freedom), not a measurement",
    "BOHM_DENOMINATOR": "the conventional 16 in the historical Bohm formula, kept as a convention",
    "MOLAR_MASS_U238_G": "no source named in the file for these molar masses",
    "MOLAR_MASS_TH232_G": "no source named in the file for these molar masses",
    "WARP_SHELL_MASS_KG": "a scenario mass from the local warp ledger, not an observable",
}


def main(root_arg: str) -> None:
    root = Path(root_arg)
    commit = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    src = (root / REL).read_text(encoding="utf-8")
    lines = src.splitlines()
    recs, skipped = [], []
    for node in ast.parse(src).body:
        if not (isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)):
            continue
        name = node.targets[0].id
        v = node.value
        lit = v
        if isinstance(v, ast.BinOp) and isinstance(v.op, ast.Mult) and isinstance(v.left, ast.Constant) and isinstance(v.right, ast.Constant):
            lit = v.left
        numeric = isinstance(lit, ast.Constant) or (isinstance(lit, ast.UnaryOp) and isinstance(lit.operand, ast.Constant))
        if not numeric:
            skipped.append(f"{REL}:{node.lineno} {name}: computed from other names (derived)")
            continue
        if name in NOT_A_RECORD:
            skipped.append(f"{REL}:{node.lineno} {name}: {NOT_A_RECORD[name]}")
            continue
        text = ast.get_source_segment(src, lit)
        notes, i = [], node.lineno - 2
        while i >= 0 and lines[i].lstrip().startswith("#"):
            notes.insert(0, lines[i].lstrip("# ").rstrip())
            i -= 1
        if name.startswith(("BOSCH_HALE_", "NEVINS_SWAIN_")):
            source = BH if name.startswith("BOSCH") else NS
            role, unit, cname = "fit_coefficient", None, None
            if name.endswith("_KEV"):
                unit = "keV"
            elif name.endswith("_MEV"):
                unit = "MeV"
            elif name.endswith("_MEV_B"):
                unit = "MeV b"
            elif name.endswith("_SQRT_KEV"):
                unit = "keV^(1/2)"
        else:
            role, source, unit, cname = PLAN[name]
        value, status = parse_printed(text)
        assert status == "ok" and float(value) == ast.literal_eval(lit), (name, text)
        rec = {k: None for k in store.RECORD_KEYS}
        rec.update(id=f"solcascade.{name.lower()}", repo=REPO, name=cname or name, symbol=name, value_text=text,
                   value_exact=as_text(value), value_exact_status=status, unit=unit, role=role, source=source,
                   redistribution="committed", notes=notes,
                   origin={"repo": REPO, "commit": commit, "path": REL, "line": node.lineno},
                   extra={"code": lines[node.lineno - 1].strip()})
        recs.append({k: rec[k] for k in store.RECORD_KEYS})
    assert {r["symbol"] for r in recs} >= set(PLAN), set(PLAN) - {r["symbol"] for r in recs}
    store.write_jsonl(store.RECORDS / REPO / "constants.jsonl", recs)
    (store.ROOT / "reports" / f"skipped_{REPO}.md").write_text(
        f"# Names not imported from {REPO}@{commit[:7]}:{REL}\n\n" + "\n".join(f"- {s}" for s in skipped) + "\n", encoding="utf-8")
    ledger = [m for m in store.ledger_rows("measurement") if m["source_id"] == "codata-2022"]
    codata = {_norm(m["quantity"]): m["id"] for m in ledger}
    links = []
    for r in recs:
        if r["name"] != r["symbol"]:
            mid = codata[_norm(r["name"])]
            links.append({"key": "codata2022." + _norm(r["name"]).replace(" ", "_"), "measurements": [mid], "records": [r["id"]],
                          "basis": "same quantity name in the CODATA 2022 listing"})
    store.write_jsonl(store.DATA / "links" / "solcascade_ledger.jsonl", sorted(links, key=lambda l: l["key"]))
    print(len(recs), "records,", len(skipped), "skipped,", len(links), "links")


if __name__ == "__main__":
    main(sys.argv[1])
