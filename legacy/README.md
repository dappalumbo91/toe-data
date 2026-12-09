# Legacy module build (frozen)

These files built `toe.sqlite` before 2026-12-09 (commit `c348c89`). They are kept unchanged for provenance and are **not** run by `build_db.py`.

The data they produced is now in `data/ledger/*.jsonl`, which is the source of truth. `reports/parity_c348c89.md` shows that the JSONL build reproduces the module-built database row for row, in every table and every view.

The tests still use two pieces of this code as independent parsers. `load_codata` and `load_pdg` in `build_from_modules.py`, and `catalogs.py`, re-read the vendored CODATA, PDG, SPARC, and Pantheon+ files. `tests/test_vendor.py` then checks that the JSONL rows still match those files.

`build_from_modules.py` cannot run as it stands. It needs the Windows Desktop hub path named in `lean_anchors.py`.

Change data in `data/`, not here.
