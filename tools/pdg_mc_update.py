"""Parse PDG mass_width files (Monte Carlo table) into pdg_particle-shaped rows."""
import re
from pathlib import Path

NUM = r'[0-9.]+E[+-]\d+'
LINE = re.compile(rf'^\s*(\d+(?:\s+\d+)*)\s+({NUM})\s+\+({NUM})\s+-({NUM})\s*(?:({NUM})\s+\+({NUM})\s+-({NUM}))?\s+(\S.*)$')
IDONLY = re.compile(r'^\s*(\d+)\s*$')
NOVAL = re.compile(r'^\s*(\d+)\s{20,}([A-Za-z\S].*)$')


def parse(path):
    out, pending = [], []
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        if raw.startswith("*") or not raw.strip():
            continue
        m = IDONLY.match(raw)
        if m:
            pending.append(m.group(1)); continue
        m = LINE.match(raw)
        if m:
            g = m.groups()
            ids = pending + g[0].split(); pending = []
            out.append({"pdg_ids": " ".join(ids), "mass": float(g[1]), "mp": float(g[2]), "mm": float(g[3]),
                        "width": float(g[4]) if g[4] else None, "wp": float(g[5]) if g[5] else None, "wm": float(g[6]) if g[6] else None,
                        "name_field": g[7].rstrip(), "mass_text": g[1], "raw": raw.strip()})
            continue
        mn = NOVAL.match(raw)
        if mn:
            ids = pending + [mn.group(1)]; pending = []
            out.append({"pdg_ids": " ".join(ids), "mass": None, "mp": None, "mm": None, "width": None, "wp": None, "wm": None,
                        "name_field": mn.group(2).rstrip(), "mass_text": None, "raw": raw.strip()})
            continue
        raise SystemExit(f"unparsed line: {raw[:90]}")
    return out
