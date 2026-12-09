"""v2 residual tables: one row per scored residual, with the residual z exactly as toe-data's own scorer reports it
(each row against its own source's uncertainty, side facing the prediction, never combined), a held-out group, and
per-row inputs that come from a cited source (symreg/sources.py) or are left missing (None). Pure Python."""
from __future__ import annotations

import hashlib
import json
import math
import random
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_MAP = ROOT / "reports" / "fsot_data_map.json"
EXTERNAL = ROOT / "reports" / "external_theories.json"
DB = ROOT / "toe.sqlite"

# Redshift range of the data behind each H0 row: (z_lo, z_hi, source keys). Rows not listed stay missing.
H0_REDSHIFT = {
    "#408 planck_2018_lcdm": (1089.92, 1089.92, ["planck2018-zstar"]),
    "#411 desi_dr2_bbn_bao": (0.295, 2.330, ["desi-dr2-zeff"]),
    "DESI DR2 eq. (20), DESI+BBN+θ*": (0.295, 1089.92, ["desi-dr2-zeff", "planck2018-zstar"]),
    "DESI DR2 eq. (21), DESI+CMB (flat ΛCDM)": (0.295, 1089.92, ["desi-dr2-zeff", "planck2018-zstar"]),
    "#5574 tdcosmo_2025_flat_lcdm": (0.228, 0.745, ["tdcosmo2025-lenses"]),
    "#5575 h0licow_xiii_2020_flat_lcdm": (0.295, 0.745, ["wong2020-lenses"]),
}
H0_MISSING_REASON = {
    "#409 h0dn_2026_local": "H0DN 2026 not fetched; no printed Hubble-flow redshift range in toe-data",
    "#410 h0dn_quoted_early": "quoted CMB value; its data set's z* is not printed in a fetched source",
    "#438 planck_2018_lensing_bao": "the BAO redshifts behind this Planck column are not printed in a fetched source",
    "#5576 mcp_2020_fiducial": "Pesce et al. 2020 prints velocities, not redshifts",
    "#5577 gw170817_bright_siren": "Abbott et al. 2017 prints a Hubble-flow velocity, not a redshift",
    "#5578 gwtc3_spectral_with_gw170817": "no single printed redshift range extracted from GWTC-3 cosmology",
    "#5579 gwtc3_galaxy_catalog_gladeplus": "no single printed redshift range extracted from GWTC-3 cosmology",
    "Planck 2018 VI Table 2, TT,TE,EE+lowE+lensing+BAO": "the BAO redshifts behind this Planck column are not printed in a fetched source",
}


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _confidence(conn, mid):
    r = conn.execute("SELECT confidence, uncertainty_text FROM measurement WHERE id = ?", (mid,)).fetchone()
    return (r[0] or "as printed") if r else "as printed in the source"


def h0_rows(cfg) -> list[dict]:
    dm = json.loads(DATA_MAP.read_text(encoding="utf-8"))
    conn = sqlite3.connect(DB)
    uses_rd = cfg["h0_uses_sound_horizon"]
    out = []
    for r in dm["h0_by_class"]:
        row = r["row"]
        mid = int(row[1:].split()[0]) if row.startswith("#") else None
        zr = H0_REDSHIFT.get(row)
        out.append({"id": row, "group": r["class"], "z": r["z"], "measured": r["measured"],
                    "sigma_label": (_confidence(conn, mid) if mid else "as printed in the source (bh_expansion CONTEXT)"),
                    "inputs": {"uses_rd": 1.0 if uses_rd[r["class"]] else 0.0,
                               "z_lo": zr[0] if zr else None, "z_hi": zr[1] if zr else None},
                    "input_sources": {"uses_rd": "config h0_uses_sound_horizon (from the class label the row's own source states)",
                                      "z_lo": zr[2] if zr else H0_MISSING_REASON.get(row, "not sourced"),
                                      "z_hi": zr[2] if zr else H0_MISSING_REASON.get(row, "not sourced")}})
    return out


def leaf_rows(cfg) -> list[dict]:
    dm = json.loads(DATA_MAP.read_text(encoding="utf-8"))
    conn = sqlite3.connect(DB)
    out = []
    for s in dm["scorecard"]:
        o = conn.execute("SELECT domain_id, dimensionless FROM observable WHERE id = ?", (s["observable_id"],)).fetchone()
        out.append({"id": s["leaf"], "group": o[0] if o else None, "z": s["z"], "measured": s["measured"],
                    "sigma_label": _confidence(conn, s["measurement_id"]),
                    "inputs": {"blocks": float(s["blocks"]), "dimensionless": float(o[1]) if o else None},
                    "input_sources": {"blocks": "fsot-audit-scorecard", "dimensionless": "toedata-observable-domain"}})
    return out


def _external(cfg):
    d = json.loads(EXTERNAL.read_text(encoding="utf-8"))
    cap = cfg["external_abs_z_cap"]
    kept, dropped = [], []
    for p in d["predictions"]:
        c = p["comparisons"][0] if p["comparisons"] else None
        z = c.get("z") if c else None
        if z in (None, ""):
            dropped.append({"id": p["id"], "reason": "no numeric z (limit or not testable)"})
            continue
        z = float(z)
        if abs(z) > cap:
            dropped.append({"id": p["id"], "reason": f"|z| = {abs(z):.4g} > {cap} (gross miss, kept as data, not regressed)", "z": z})
            continue
        kept.append((p, c, z))
    return kept, dropped


def external_rows(cfg) -> tuple[list[dict], list[dict]]:
    kept, dropped = _external(cfg)
    labels = cfg["genuineness_labels"]
    out = []
    for p, c, z in kept:
        out.append({"id": p["id"], "group": p["candidate"], "z": z, "measured": c.get("measured_printed"),
                    "sigma_label": c.get("uncertainty_label"), "ref": c["ref"],
                    "inputs": {f"g_{g}": 1.0 if p["genuineness"] == g else 0.0 for g in labels},
                    "input_sources": {f"g_{g}": "external-theories" for g in labels}})
    return out, dropped


def shared_rows(cfg) -> tuple[list[dict], list[dict]]:
    dm = json.loads(DATA_MAP.read_text(encoding="utf-8"))
    refs = [r["ref"] for r in dm["external_repeats"]]
    names = {q: f"q{i:02d}" for i, q in enumerate(refs)}
    rows, dropped = external_rows(cfg)
    out = []
    for r in rows:
        if r["ref"] not in names:
            continue
        out.append(dict(r, inputs={names[q]: 1.0 if r["ref"] == q else 0.0 for q in refs},
                        input_sources={names[q]: "external-theories" for q in refs}))
    legend = {names[r["ref"]]: f"{r['ref']} ({r['quantity']})" for r in dm["external_repeats"]}
    return out, legend


def build(cfg) -> dict:
    ext, ext_drop = external_rows(cfg)
    sh, legend = shared_rows(cfg)
    return {"h0_probes": h0_rows(cfg), "leaves36": leaf_rows(cfg), "external_all": ext, "shared_shape": sh,
            "external_dropped": ext_drop, "shared_legend": legend,
            "inputs_hashes": {"reports/fsot_data_map.json": _sha(DATA_MAP), "reports/external_theories.json": _sha(EXTERNAL)}}


# ---------------------------------------------------------------- splits, nulls, injections
def group_folds(rows, mode: str, k: int) -> list[set]:
    """'each': one fold per group (leave-one-group-out). 'balanced': k folds of whole groups, largest groups first,
    each to the currently smallest fold (deterministic)."""
    groups = {}
    for r in rows:
        groups[r["group"]] = groups.get(r["group"], 0) + 1
    order = sorted(groups, key=lambda g: (-groups[g], str(g)))
    if mode == "each":
        return [{g} for g in order]
    folds, size = [set() for _ in range(k)], [0] * k
    for g in order:
        i = min(range(k), key=lambda j: (size[j], j))
        folds[i].add(g)
        size[i] += groups[g]
    return folds


def complete(rows, names) -> list[dict]:
    """Rows where every input the target uses is sourced (missing inputs are never filled in)."""
    return [r for r in rows if all(r["inputs"].get(n) is not None for n in names)]


def shuffle_z(rows, seed: int) -> list[dict]:
    rng = random.Random(seed)
    zs = [r["z"] for r in rows]
    rng.shuffle(zs)
    return [dict(r, z=z) for r, z in zip(rows, zs)]


def gaussian_z(rows, seed: int) -> list[dict]:
    rng = random.Random(seed)
    return [dict(r, z=rng.gauss(0.0, 1.0)) for r in rows]


def inject(rows, var: str, amp: float, seed: int) -> list[dict]:
    """Planted law z = amp * standardised(var) + N(0, 1): the residual really does follow this input."""
    rng = random.Random(seed)
    x = [r["inputs"][var] for r in rows]
    m = sum(x) / len(x)
    sd = math.sqrt(sum((v - m) ** 2 for v in x) / max(1, len(x) - 1)) or 1.0
    return [dict(r, z=amp * (r["inputs"][var] - m) / sd + rng.gauss(0.0, 1.0)) for r in rows]


def table_hash(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=repr, ensure_ascii=False).encode()).hexdigest()
