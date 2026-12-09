"""Replay two catalog leaves from the FSOT-2.1-Lean hub.

The inverse-alpha leaf and the proton-electron ratio are the expressions
in scripts/apply_codata_measured_leaves.py, evaluated on
vendor/fsot_compute.py. This module does not score any other bar, and it
does not call seed_alpha_inv.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import sys
from pathlib import Path

from mpmath import ln

WINDOWS_HUB = Path(r"C:\Users\damia\Desktop\FSOT-2.1-Lean")
VENDORED_HUB = Path(__file__).resolve().parent / "engine" / "FSOT-2.1-Lean"


def resolve_hub() -> Path:
    """FSOT_LEAN_HUB if set, else Damian's Desktop hub if present, else the pinned copy in engine/."""
    override = os.environ.get("FSOT_LEAN_HUB")
    if override:
        return Path(override)
    if (WINDOWS_HUB / "vendor" / "fsot_compute.py").exists():
        return WINDOWS_HUB
    return VENDORED_HUB


HUB = resolve_hub()
ENGINE = HUB / "vendor" / "fsot_compute.py"
LEAF = HUB / "scripts" / "apply_codata_measured_leaves.py"
ENGINE_SHA256 = "aeb2adad6e80f487772c5df90a2e3dda71624ab831a6a83b94ab471ac9aac170"

ALPHA_INV_EXPRESSION = "e^3*phi^4 - psi_con - (POOF*SUCTION)^2*(C_factor^2/P_base)"
ALPHA_EXPRESSION = f"1/({ALPHA_INV_EXPRESSION})"
RATIO_EXPRESSION = "6*pi^5 + ln2/e^3 + alpha^2*(1 + psi_con/e^3)"

_INVERSE_BLOCK = """\
_YY = (float(F.POOF) * float(F.SUCTION)) ** 2
_INTERFACE = float(F.C_FACTOR) ** 2 / float(F.P_BASE)
ALPHA_INV = float(F.E) ** 3 * float(F.PHI) ** 4 - float(F.PSI_CON) - _YY * _INTERFACE
ALPHA = 1.0 / ALPHA_INV
ALPHA_FORMULA = "e^3*phi^4 - psi_con - (POOF*SUCTION)^2*(C_factor^2/P_base)"
"""

_RATIO_BLOCK = """\
_PROTON_RATIO = (
    6.0 * float(F.PI) ** 5
    + math.log(2.0) / float(F.E) ** 3
    + ALPHA**2 * (1.0 + float(F.PSI_CON) / float(F.E) ** 3)
)
M_P = M_E * _PROTON_RATIO
M_P_FORMULA = "m_e*(6*pi^5 + ln2/e^3 + alpha^2*(1 + psi_con/e^3))"
"""


def _commit() -> str:
    if HUB == VENDORED_HUB:
        return json.loads((HUB / "PROVENANCE.json").read_text(encoding="utf-8"))["origin_commit"]
    try:
        out = subprocess.check_output(
            ["git", "-C", str(HUB), "rev-parse", "HEAD"],
            text=True,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return out.strip()


def leaves() -> dict[str, float | str]:
    """Return the catalog values. Raises SystemExit if the hub leaf moved."""
    raw = ENGINE.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != ENGINE_SHA256:
        raise SystemExit(f"FSOT engine pin moved: {digest}")
    text = LEAF.read_text(encoding="utf-8").replace("\r\n", "\n")
    if _INVERSE_BLOCK not in text or _RATIO_BLOCK not in text:
        raise SystemExit("FSOT catalog leaf no longer matches the scored expressions")
    vendor = str(HUB / "vendor")
    if vendor not in sys.path:
        sys.path.insert(0, vendor)
    import fsot_compute as F

    e = float(F.E)
    phi = float(F.PHI)
    psi = float(F.PSI_CON)
    poof = float(F.POOF)
    suction = float(F.SUCTION)
    c_factor = float(F.C_FACTOR)
    p_base = float(F.P_BASE)
    pi = float(F.PI)
    alpha_inv = e**3 * phi**4 - psi - (poof * suction) ** 2 * (c_factor**2 / p_base)
    alpha = 1.0 / alpha_inv
    ratio = 6.0 * pi**5 + math.log(2.0) / e**3 + alpha**2 * (1.0 + psi / e**3)
    alpha_inv_m = F.E**3 * F.PHI**4 - F.PSI_CON - (F.POOF * F.SUCTION) ** 2 * F.C_FACTOR**2 / F.P_BASE
    alpha_m = 1 / alpha_inv_m
    ratio_m = 6 * F.PI**5 + ln(2) / F.E**3 + alpha_m**2 * (1 + F.PSI_CON / F.E**3)
    if abs(alpha_inv - float(alpha_inv_m)) > 1e-12:
        raise SystemExit("float leaf and 50-digit inverse alpha disagree")
    if abs(alpha - float(alpha_m)) > 1e-15:
        raise SystemExit("float leaf and 50-digit alpha disagree")
    if abs(ratio - float(ratio_m)) > 1e-9:
        raise SystemExit("float leaf and 50-digit proton-electron ratio disagree")
    engine_alpha = float(F.ALPHA)
    old_cube = float((F.PHI * F.G_CAT / F.C_FACTOR) ** 3)
    if abs(alpha - engine_alpha) < 1e-4:
        raise SystemExit("catalog leaf collapsed onto the engine ALPHA seed")
    if abs(alpha_inv - old_cube) < 1e-4:
        raise SystemExit("catalog leaf collapsed onto seed_alpha_inv")
    return {
        "engine_sha256": digest,
        "commit": _commit(),
        "alpha": alpha,
        "alpha_inv": alpha_inv,
        "ratio": ratio,
        "alpha_expression": ALPHA_EXPRESSION,
        "alpha_inv_expression": ALPHA_INV_EXPRESSION,
        "ratio_expression": RATIO_EXPRESSION,
        "alpha_inv_mp": float(alpha_inv_m),
        "ratio_mp": float(ratio_m),
    }
