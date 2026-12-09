# Migration log

This file records each repo carried into toe-data. Every record names its origin as repo, commit, path, and line. Imports are read-only on the source repo. PGI keeps its own corpus, and the copy here is for cross-checking.

| # | Repo | Commit | What was carried | Records | Rules | Tool |
|---|---|---|---|---:|---:|---|
| 0 | toe-data (module build) | c348c89 | every ledger table, now JSONL (`data/ledger/`) | 5,554 measurements + 31 other tables | | `tools/export_ledger.py` |
| 1 | procedural-generated-intelligence | 4e962a9 | `pgi/corpus/measured.py`: 2,052 quantities + 45 bounds; links to ledger rows in `data/links/pgi_ledger.jsonl`; side-by-side report in `reports/xref.md` | 2,097 | | `tools/import_pgi.py`, `tools/link_pgi.py` |
| 2 | FSOT-2.1-Cpp | 3bb6d4f | `reference/published_2026-10-02.tsv` direct rows (with verbatim evidence lines where they resolve), accepted values in `reference/scoring_criteria_ironout1/2.tsv`, printed (w0, w_a) in `reference/cpl_w0wa_joint_2026-11-18.tsv`, NuFIT 6.1 sin²θ23; rules: scoring criteria, `vw_validate_bars.tsv`, CONTRIBUTING, FREEZES, EVIDENCE_TIERS, PROMOTION_WATCH, LOOK_ELSEWHERE, AUTHORITY_PIN.json; 34 rows not imported, with reasons, in `reports/skipped_FSOT-2.1-Cpp.md`; links in `data/links/cpp_ledger.jsonl` | 196 | 190 | `tools/import_cpp.py`, `tools/mdrules.py`, `tools/link_cpp.py` |
| 3 | SolCascade | 74104f2 | `src/solcascade/constants.py`: number literals only (SI exact constants, CODATA 2022 α⁻¹ and m_e, AME2020 mass excesses, Bosch-Hale and Nevins-Swain fit coefficients and validity ranges, ENSDF half-lives, two conventional benchmarks), each with its comment lines as notes; 14 names not imported, with reasons, in `reports/skipped_SolCascade.md`; links in `data/links/solcascade_ledger.jsonl` | 50 | | `tools/import_solcascade.py` |
| 4 | fsot_unified (local archive, /workspace/fsot_unified) | a381108 | `DISCREPANCIES.md` D-01..D-16 as conflict records, verbatim, status `recorded`, with the repos each one names | | | `tools/import_unified_conflicts.py` (16 conflicts) |
