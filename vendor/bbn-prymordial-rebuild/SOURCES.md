# PRyMordial runs for fsot_rebuild (Dec 9, 2026) — results, not data

Code: PRyMordial (A.-K. Burns, T. M. P. Tait, M. Valli, Eur. Phys. J. C 84, 86 (2024), arXiv:2307.07061), https://github.com/vallima/PRyMordial
at commit `725d8a8db3ad5ea2630580d825c9d0d69ed76533`, with the same two print lines (YLi6, YHe3) described in `vendor/bbn-prymordial/SOURCES.md`.
GPL-3.0: the code is not vendored, only `rebuild_grid.py` (driver) and its output.

`rebuild_grid.json` (sha256 `249c8ad6ceab2362cffa3522120b4b57f220ae9bcd5fa13507e72563f6965d05`): one full-network run per config,
PRIMAT key rates unless `nacre`, τn = 878.4 s, N_eff from FSOT's leaf. Rate multipliers use PRyMordial's own `NP_delta_<reaction>`
(rate = median × (1 + NP_delta)). Inputs: FSOT's ω_b leaf |S_cosm|(1 − S_chem) = 0.02246162141864744 and η leaf POOF¹¹/(πγ).
`rebuild_grid.py` sha256 `622594522693421153f0128332d06e345e2d7c60fdadc96dbcdfc0021d8a6a4c`.

Re-run: set up PRyMordial as in `vendor/bbn-prymordial/SOURCES.md`, edit the two paths at the top of `rebuild_grid.py`, then
`python rebuild_grid.py rebuild_grid.json` (about 25 runs, ~15 s each).
