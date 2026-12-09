"""Re-run the pinned engine (read-only) with one named constant perturbed, and score every leaf.

Nothing here edits the engine: the vendored source is read, one assignment is rewritten in memory, and the
module is executed in a throwaway namespace. lean_more.bundle (with its stops turned into notes) gives the
34 engine leaves; the two derived Li-7 leaves follow η = POOF^11/(π·γ) and N_eff through PRyMordial's own
log-linear sensitivities at FSOT's η (vendor/bbn-prymordial/li_grid.json, as in reports/fsot_refine.md).
"""
from __future__ import annotations

import json
import math
import re
import sqlite3
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VENDOR = ROOT / "engine" / "FSOT-2.1-Lean" / "vendor"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import residuals as R  # noqa: E402

SRC_C = (VENDOR / "fsot_compute.py").read_text(encoding="utf-8")
SRC_F = (VENDOR / "fsot_seed_flavor.py").read_text(encoding="utf-8")


def _assign_re(name: str):
    return re.compile(rf"^({re.escape(name)}\s*=\s*)([^#\r\n]+?)(\s*(?:#[^\r\n]*)?)(\r?)$", re.M)


def names() -> list[str]:
    """Module-level named constants of the engine in definition order (§2-§3 seeds and the cached domain scalars)."""
    out = []
    for m in re.finditer(r"^([A-Z][A-Z0-9_]*)\s*=", SRC_C, re.M):
        n = m.group(1)
        if n not in out and n not in ("DOMAINS", "SPECIES") and not n.startswith("_"):
            out.append(n)
    return out


def definition(name: str) -> str:
    m = _assign_re(name).search(SRC_C)
    return (m.group(2) + (m.group(3) or "")).strip() if m else ""


def _load(src_c: str):
    for k in ("fsot_compute", "fsot_seed_flavor"):
        sys.modules.pop(k, None)
    mc = types.ModuleType("fsot_compute")
    mc.__file__ = str(VENDOR / "fsot_compute.py")
    sys.modules["fsot_compute"] = mc
    exec(compile(src_c, str(VENDOR / "fsot_compute.py"), "exec"), mc.__dict__)
    mf = types.ModuleType("fsot_seed_flavor")
    mf.__file__ = str(VENDOR / "fsot_seed_flavor.py")
    sys.modules["fsot_seed_flavor"] = mf
    exec(compile(SRC_F, str(VENDOR / "fsot_seed_flavor.py"), "exec"), mf.__dict__)
    return mc


def variant_src(name: str | None, mode: str) -> str:
    if name is None:
        return SRC_C
    rx = _assign_re(name)
    if not rx.search(SRC_C):
        raise KeyError(name)
    if mode == "plus1":
        rep = r"\1(\2) * mpf('1.01')\3\4"
    elif mode == "minus1":
        rep = r"\1(\2) * mpf('0.99')\3\4"
    elif mode == "one":
        rep = r"\1mpf(1)\3\4"
    elif mode == "zero":
        rep = r"\1mpf(0)\3\4"
    else:
        raise ValueError(mode)
    return rx.sub(rep, SRC_C, count=1)


class Runner:
    def __init__(self):
        sys.path.insert(0, str(VENDOR))
        self.lm = R.engine_module(ROOT / "engine" / "FSOT-2.1-Lean")
        self.conn = sqlite3.connect(ROOT / "toe.sqlite")
        self.conn.row_factory = sqlite3.Row
        li = json.loads((ROOT / "vendor" / "bbn-prymordial" / "li_grid.json").read_text(encoding="utf-8"))["runs"]
        L = lambda k: math.log(li[k]["Li7H"])
        self.li0 = li["base"]["Li7H"]
        self.dlnLi_dlneta = (L("eta_6.8") - L("eta_5.5")) / math.log(6.8 / 5.5)
        self.dlnLi_dNeff = (L("neff_p0.3") - L("neff_m0.3")) / (li["neff_p0.3"]["Neff"] - li["neff_m0.3"]["Neff"])
        self.li_rows = {r["id"]: dict(r) for r in self.conn.execute("SELECT id, value_real, unc_plus, unc_minus, limit_kind FROM measurement WHERE id IN (422, 5555)")}
        self.base = None

    def run(self, name: str | None = None, mode: str = "plus1") -> dict:
        try:
            F = _load(variant_src(name, mode))
            self.lm._NOTES.clear()
            b = self.lm.bundle(self.conn)
            eta = float(F.POOF ** 11 / (F.PI * F.GAMMA))
            neff = 3 + 2 * float(F.POOF) * float(F.SUCTION)
        except Exception as exc:  # a neutral value can make a leaf undefined (log of 0, division by 0)
            return {"error": f"{type(exc).__name__}: {exc}"[:200]}
        out = {}
        for it in b["predictions"] + b["gaps"]:
            out[(it["observable_id"], it["variant"])] = (float(it["value"]), float(it["z"]))
        if self.base is None:
            self.eta0, self.neff0 = eta, neff
        li = self.li0 * math.exp(self.dlnLi_dlneta * math.log(eta / self.eta0) + self.dlnLi_dNeff * (neff - self.neff0)) if eta > 0 else float("nan")
        from toedata.derived import one_sided_z
        for mid, var in ((5555, "pdg_2026_lower_bound"), (422, "pdg_2026_recommended")):
            m = self.li_rows[mid]
            out[("Li7_H", var)] = (li, one_sided_z(li, m["value_real"], m["unc_plus"], m["unc_minus"], m["limit_kind"]))
        return out

    def close(self):
        _load(SRC_C)
        self.conn.close()
