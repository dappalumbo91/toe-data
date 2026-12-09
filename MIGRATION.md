# Migration log

This file records each repo carried into toe-data. Every record names its origin as repo, commit, path, and line. Imports are read-only on the source repo. PGI keeps its own corpus, and the copy here is for cross-checking.

| # | Repo | Commit | What was carried | Records | Rules | Tool |
|---|---|---|---|---:|---:|---|
| 0 | toe-data (module build) | c348c89 | every ledger table, now JSONL (`data/ledger/`) | 5,554 measurements + 31 other tables | | `tools/export_ledger.py` |
| 1 | procedural-generated-intelligence | 4e962a9 | `pgi/corpus/measured.py`: 2,052 quantities + 45 bounds; links to ledger rows in `data/links/pgi_ledger.jsonl`; side-by-side report in `reports/xref.md` | 2,097 | | `tools/import_pgi.py`, `tools/link_pgi.py` |
