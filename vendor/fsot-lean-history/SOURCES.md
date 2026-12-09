# FSOT-2.1-Lean commit history (for the numerology audit)

Source: Damian's repository https://github.com/dappalumbo91/FSOT-2.1-Lean (public, Apache-2.0), default branch `main`.

| file | how it was made | sha256 |
|---|---|---|
| `commits.tsv` (91,552 bytes, 632 rows) | `gh api --paginate "repos/dappalumbo91/FSOT-2.1-Lean/commits?per_page=100" --jq '.[] \| [.sha, .commit.author.date, (.commit.message\|split("\n")[0])] \| @tsv'`, run Dec 9, 2026 (about 4:50 PM EST). Columns: full sha, author date (UTC, as GitHub prints it), first line of the commit message as written. Newest first; the newest row is 981ca9f (2026-12-09T19:24:31Z). | `9fd23bea5e19584be763299a0743a12a5a451a19ed2445c7084f16993e5855ed` |
| `ba6a828_fsot_compute.patch` (7,828 bytes) | `gh api repos/dappalumbo91/FSOT-2.1-Lean/commits/ba6a8288c03945a81ed2ffeceb73e58d1cd2feff --jq '.files[] \| select(.filename=="vendor/fsot_compute.py") \| .patch'`: the diff of `vendor/fsot_compute.py` in commit ba6a828 ("Replace decimal knobs with pi identities"), https://github.com/dappalumbo91/FSOT-2.1-Lean/commit/ba6a8288c03945a81ed2ffeceb73e58d1cd2feff | `b3d71f9cdef47f107b018a55f69c1fd6fb31b243172926f7c2d41647197f539c` |

Re-fetch without `gh`: `https://api.github.com/repos/dappalumbo91/FSOT-2.1-Lean/commits?per_page=100&page=N` (N = 1..7). A later
fetch has more rows at the top; the rows already listed do not change unless history is rewritten.

Used by `fsot_audit/` (post-hoc list in reports/fsot_data_map.md). Text kept as written; nothing derived is stored.
