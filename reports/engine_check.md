# Engine check (rules.verify) on the pinned FSOT engine

CI job `engine-verify` runs `python engine_check.py`. It builds the ledger, sets aside the stored
`math_rule` / `math_check` rows, runs `rules.verify` on the engine in `engine/FSOT-2.1-Lean`, and
compares the fresh rows with `data/ledger/math_*.jsonl`.

## Which engine
- Hub path `C:\Users\damia\Desktop\FSOT-2.1-Lean\vendor\fsot_compute.py` is the FSOT-2.1-Lean copy, edition AEB2AD,
  sha256 `aeb2adad6e80f487772c5df90a2e3dda71624ab831a6a83b94ab471ac9aac170`.
- That is the pin in `lean_anchors.ENGINE_SHA256`, in FSOT-2.1-Lean `vendor/fsot_compute_AUTHORITY_PIN.json`, and in
  FSOT-2.1-Cpp `AUTHORITY_PIN.json` (`AEB2AD`). The other content in the 14 copies (D1D38A, in FSOT-Genetics and the
  coffee reference folder) is the decimal-knob edition the Lean pin file names as `decimal_knob_pin`. It is not the authority.
- Vendored from FSOT-2.1-Lean@b866a5090c1a09799385f8753fcf003d10924fcb (the commit `README.md` records). The three
  files used are byte-identical at 1864f72, the current GitHub head of the audit clone.
- Files: `vendor/fsot_compute.py`, `vendor/fsot_seed_flavor.py`, `scripts/apply_codata_measured_leaves.py`.
  SHA-256 of each is in `engine/FSOT-2.1-Lean/PROVENANCE.json` and checked by `tests/test_engine_pin.py`.
- `FSOT_LEAN_HUB=<checkout>` overrides. With no variable, the Desktop hub is used if it exists, else `engine/`.

## Result at this commit
- On the data before the PDG 2026 sift (3da930e) the check passes: 90 of 90 checks hold, and the recomputed
  `math_check` rows equal `data/ledger/math_check.jsonl` exactly.
- On the current ledger it fails. The engine is unchanged. The verify scaffolding still expects the PDG 2024 ledger:
  1. `rules.verify`: "lithium ledger residual collided with the review's 4.4". Lithium now reads 4.3σ, and the rule
     requires it to differ from the printed 4.4 by more than 0.2.
  2. `lean_more.py` looks up dial variants `pdg_mc_2024`, `pdg_2024_recommended`, `pdg_2024_magnitude`. The ledger now has
     `pdg_mc_2026`, `pdg_2026_recommended`, `pdg_2026_magnitude`, so the lookup raises KeyError first.
  3. With those variant names read as their 2026 rows (diagnostic only, not committed), the engine leaves move against
     the `EXPECTED_Z` / `EXPECTED_OUTSIDE` tables, which were set on 2026-12-08 against PDG 2024:
     m_W 0.844 (expected -0.0191), m_Z -0.2648 (-0.3148), m_H 0.8349 (0.1985), m_t -0.1477 (-0.0341),
     D_H 1.2649 (-0.0799, and now outside the bar), Vub -0.925 (-0.39), Vcs 0.8846 (-0.2628),
     Vcb 0.9184 (0.6616), Vtb -0.1199 (-0.4029), Vcd 0.2043 (expected outside, 1.0374).
  The stored predictions that the replay must equal (m_W, m_Z, m_H, m_t, D_H, Vub, Vcs, Vcb, Vtb) were scored against
  the 2024 prints, so they fail the same way.
- No tolerance, expected value or rule was changed. Re-pinning those expected values is a ruling for Damian.
