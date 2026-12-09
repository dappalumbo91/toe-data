"""Loader for the FAST FRB 20201124A burst table (Xu et al. 2022), vendored in vendor/fast-frb20201124a."""
from __future__ import annotations

import gzip
import hashlib
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAST_DIR = ROOT / "vendor" / "fast-frb20201124a"
FAST_BURSTS = FAST_DIR / "FRB20201124A_2021AprMay_FAST_BurstInfo.txt.gz"
FAST_WAITS = FAST_DIR / "FRB20201124A_2021AprMay_FAST_WaitingTime.txt.gz"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _f(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def load_fast() -> list[dict]:
    """Columns 1-9 of the BurstInfo table: BAT (MJD @1500 MHz), S/N, peak flux, its error, fluence (Jy ms), its error,
    equivalent width (ms), its error, bandwidth (MHz). Sorted by arrival time."""
    out = []
    with gzip.open(FAST_BURSTS, "rt") as fh:
        for line in fh:
            if line.startswith("#") or not line.strip():
                continue
            c = line.split()
            out.append({"mjd": float(c[0]), "snr": _f(c[1]), "peak_jy": _f(c[2]), "fluence": _f(c[4]),
                        "width_ms": _f(c[6]), "bw_mhz": _f(c[8])})
    out.sort(key=lambda r: r["mjd"])
    return out


def load_fast_waits() -> list[float]:
    with gzip.open(FAST_WAITS, "rt") as fh:
        return [float(x) for x in fh if x.strip() and not x.startswith("#")]
