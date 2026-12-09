# Parity: module-built toe.sqlite (c348c89) vs JSONL-built toe.sqlite

A = `git show c348c89:toe.sqlite`, built by the old Python modules. B = `python build_db.py` from `data/ledger/*.jsonl`. Command: `python tools/parity.py A B`. Every table is compared row by row in rowid order, value and SQLite storage type, and every view's full output is compared. The four new tables (`measurement_exact`, `record`, `rule_record`, `conflict_record`) exist only in B.

| table | rows A | rows B |
|---|---:|---:|
| source | 28 | 28 |
| domain | 5 | 5 |
| criterion | 4 | 4 |
| dial_step | 3 | 3 |
| limit_check | 5 | 5 |
| correspondence | 4 | 4 |
| observable | 76 | 76 |
| measurement | 5554 | 5554 |
| pdg_particle | 231 | 231 |
| dataset | 13 | 13 |
| checklist | 22 | 22 |
| theory_run | 1 | 1 |
| prediction | 31 | 31 |
| sparc_galaxy | 175 | 175 |
| sparc_point | 3391 | 3391 |
| sparc_baryon | 3391 | 3391 |
| pantheon_sn | 1701 | 1701 |
| pantheon_cov | 1 | 1 |
| theory | 8 | 8 |
| pathway | 27 | 27 |
| solution | 83 | 83 |
| constant_account | 355 | 355 |
| particle_account | 231 | 231 |
| closure_check | 17 | 17 |
| paper | 19 | 19 |
| theory_quote | 36 | 36 |
| failure | 39 | 39 |
| failure_paper | 34 | 34 |
| hypothesis | 11 | 11 |
| dial_target | 16 | 16 |
| math_rule | 14 | 14 |
| math_check | 90 | 90 |
| view v_dial_card | 75 | 75 |
| view v_tension | 2 | 2 |
| view v_missing | 0 | 0 |
| view v_anchor | 45 | 45 |
| view v_score | 31 | 31 |
| view v_reasoning | 83 | 83 |
| view v_constant_reasoning | 355 | 355 |
| view v_hypothesis | 11 | 11 |
| view v_failure | 49 | 49 |
| view v_dial_target | 16 | 16 |
| view v_closure | 17 | 17 |
| view v_math | 90 | 90 |

Row-by-row value and storage-type differences: 0
