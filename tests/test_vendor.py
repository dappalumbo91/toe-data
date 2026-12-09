"""Re-read the vendored catalogs with the frozen legacy parsers and compare with the JSONL rows."""

import importlib.util
import sqlite3
import sys
import unittest

from tests.helpers import ROOT
from toedata import store

LEGACY = ROOT / "legacy"
VENDOR = ROOT / "vendor"


def _load(name: str):
    sys.path.insert(0, str(LEGACY))
    spec = importlib.util.spec_from_file_location(name, LEGACY / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _memory() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript((ROOT / "schema.sql").read_text(encoding="utf-8").replace("PRAGMA foreign_keys = ON;", ""))
    return conn


VENDOR_COLS = ("source_id", "quantity", "variant", "value_text", "uncertainty_text", "value_real", "unc_plus",
               "unc_minus", "unit", "exact", "truncated", "confidence")


class Vendor(unittest.TestCase):
    def test_codata_and_pdg(self):
        legacy = _load("build_from_modules")
        legacy.CODATA_DST = VENDOR / "allascii.txt"
        legacy.PDG_PATH = VENDOR / "mass_width_2026.txt"
        conn = _memory()
        legacy.load_codata(conn)
        legacy.load_pdg(conn)
        fresh = [tuple(r[c] for c in VENDOR_COLS) for r in conn.execute("SELECT * FROM measurement ORDER BY id")]
        stored = [tuple(r[c] for c in VENDOR_COLS) for r in store.ledger_rows("measurement") if r["source_id"] == "codata-2022"]
        self.assertEqual(fresh, stored)
        # pdg_particle carries the PDG 2026 Monte Carlo prints under the ids the 2024 import gave (other tables point at them).
        # f(2)(2150) is the one line the 2026 file adds; it is not imported because particle_account has no row for it.
        only_2026 = {("9070225", "f(2)(2150)          0")}
        fresh_pdg = sorted(tuple(r)[1:] for r in conn.execute("SELECT * FROM pdg_particle") if (r["pdg_ids"], r["name_field"]) not in only_2026)
        stored_pdg = sorted(tuple(r.values())[1:] for r in store.ledger_rows("pdg_particle"))
        self.assertEqual(fresh_pdg, stored_pdg)
        self.assertEqual(sum(1 for r in conn.execute("SELECT * FROM pdg_particle")), len(stored_pdg) + len(only_2026))

    def test_sparc_and_pantheon(self):
        legacy = _load("build_from_modules")
        catalogs = _load("catalogs")
        catalogs.VENDOR = VENDOR
        catalogs.SPARC_GALAXIES = VENDOR / "SPARC_Lelli2016c.mrt"
        catalogs.SPARC_CURVES = VENDOR / "MassModels_Lelli2016c.mrt"
        catalogs.PANTHEON = VENDOR / "Pantheon+SH0ES.dat"
        catalogs.PANTHEON_COV = VENDOR / "Pantheon+SH0ES_STAT+SYS.cov"
        conn = _memory()
        catalogs.seed_catalogs(conn, legacy.add_measurement)
        for table in ("sparc_galaxy", "sparc_point", "sparc_baryon", "pantheon_sn", "pantheon_cov"):
            fresh = [tuple(r) for r in conn.execute(f'SELECT * FROM "{table}" ORDER BY rowid')]
            stored = [tuple(r.values()) for r in store.ledger_rows(table)]
            self.assertEqual(fresh, stored, table)
        for source in ("sparc", "pantheon"):
            cols = VENDOR_COLS + ("bar_role", "use_for_dial", "table_ref", "notes", "observable_id")
            fresh = [tuple(r[c] for c in cols) for r in conn.execute("SELECT * FROM measurement WHERE source_id = ? ORDER BY id", (source,))]
            stored = [tuple(r[c] for c in cols) for r in store.ledger_rows("measurement") if r["source_id"] == source]
            self.assertEqual(fresh, stored, source)


if __name__ == "__main__":
    unittest.main()
