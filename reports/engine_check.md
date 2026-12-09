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

## Re-pin to PDG 2026 (approved by Damian Dec 9, 2026)

Expected values re-pinned to PDG 2026, approved by Damian Dec 9, 2026. The values were recomputed by the
unchanged pinned engine (AEB2AD, `engine/FSOT-2.1-Lean/vendor/fsot_compute.py`) against the current dial rows and
rounded to 4 decimals by script. The engine, the 5e-4 comparison and the |z| > 1 bar test are unchanged.
`continue-on-error` was removed from the `engine-verify` CI job, so it fails the run for real.

### Before / after, every leaf (z of the engine leaf against its dial row)
| Leaf | Dial variant now | Expected before (PDG 2024 era) | Engine z now | Moved? |
|---|---|---|---|---|
| m_e | codata_2022 | -0.5183 | -0.5183 | no |
| m_p | codata_2022 | -0.5505 | -0.5505 | no |
| m_mu | codata_2022 | -0.2587 | -0.2587 | no |
| m_tau | pdg_mc_2026 | 0.7960 | 0.7960 | no |
| G | codata_2022 | 0.0570 | 0.0570 | no |
| m_W | pdg_mc_2026 | -0.0191 | 0.8440 | yes |
| m_Z | pdg_mc_2026 | -0.3148 | -0.2648 | yes |
| m_H | pdg_mc_2026 | 0.1985 | 0.8349 | yes |
| m_t | pdg_mc_2026 | -0.0341 | -0.1477 | yes |
| N_eff | planck_plus_bao | 0.3243 | 0.3243 | no |
| Y_p | pdg_2026_recommended | -0.0730 | -0.0730 | no |
| D_H | pdg_2026_recommended | -0.0799 (inside) | 1.2649 (outside) | yes, crossed the bar |
| Omega_L | ttteee_lowE_lensing | -0.2690 | -0.2690 | no |
| Omega_m | ttteee_lowE_lensing | 0.0040 | 0.0040 | no |
| omega_c | ttteee_lowE_lensing | 0.4882 | 0.4882 | no |
| sigma8 | ttteee_lowE_lensing | -0.4530 | -0.4530 | no |
| tau_re | ttteee_lowE_lensing | -0.0005 | -0.0005 | no |
| Vus | pdg_2026_magnitude | 0.9877 | 0.9877 | no |
| Vub | pdg_2026_magnitude | -0.3900 | -0.9250 | yes |
| Vcs | pdg_2026_magnitude | -0.2628 | 0.8846 | yes |
| Vcb | pdg_2026_magnitude | 0.6616 | 0.9184 | yes |
| Vtd | pdg_2026_magnitude | 0.0068 | 0.0068 | no |
| Vts | pdg_2026_magnitude | -0.3670 | -0.3670 | no |
| Vtb | pdg_2026_magnitude | -0.4029 | -0.1199 | yes |
| sin2_12 | with_SK_NO | -0.0941 | -0.0941 | no |
| sin2_13 | with_SK_NO | -0.2598 | -0.2598 | no |
| dm2_21 | with_SK_NO | 0.1825 | 0.1825 | no |
| delta_cp | with_SK_NO | -0.3683 | -0.3683 | no |
| H0 (Planck) | planck_2018_lcdm | 2.0093 (outside) | 2.0093 (outside) | no |
| H0 (local) | h0dn_2026_local | -6.2407 (outside) | -6.2407 (outside) | no |
| Vud | pdg_2026_magnitude | 2.0444 (outside) | 2.0444 (outside) | no |
| Vcd | pdg_2026_magnitude | 1.0374 (outside) | 0.2043 (inside) | yes, crossed the bar |
| sin2_23 | with_SK_NO | 4.5262 (outside) | 4.5262 (outside) | no |
| dm2_3l | with_SK_NO | -3.6284 (outside) | -3.6284 (outside) | no |

### Leaves now OUTSIDE their bar (|z| > 1)
| Leaf | Engine value | z | Measurement print | Source |
|---|---|---|---|---|
| H0 | 68.44499556382667 | 2.0093 | 67.36 ± 0.54 km s^-1 Mpc^-1 | Planck 2018 |
| H0 | 68.44499556382667 | -6.2407 | 73.50 ± 0.81 km s^-1 Mpc^-1 | H0DN 2026 (local) |
| Vud | 0.9743242196875099 | 2.0444 | 0.97367 ± 0.00032 | PDG 2026 CKM |
| sin2_23 | 0.5469460932484744 | 4.5262 | 0.470 +0.017 −0.013 | NuFIT 6.0 |
| dm2_3l | 0.002444059579688145 | -3.6284 | +2.513 +0.021 −0.019 × 10^-3 eV^2 | NuFIT 6.0 |
| D_H | 2.5446825859417006e-05 | 1.2649 | (25.08 ± 0.29) × 10^-6 | PDG 2026 |

Vcd (engine 0.22514953904088916) is no longer outside: z 0.2043 against PDG 2026 `0.2247 ± 0.0022`.

### Why the check still fails
1. Lithium guard. PDG 2026, review 24 "Big Bang Nucleosynthesis" (revised August 2025), section 24.5,
   https://pdg.lbl.gov/2026/reviews/rpp2026-rev-bbang-nucleosynthesis.pdf, prints: "exceeds the prediction of
   eq. 24.4 by a factor of 3.3, corresponding to a 4.4σ discrepancy." The 2024 edition printed "a factor 3.1 higher ...
   which is a 4.4 σ discrepancy." The σ print is unchanged at 4.4, so the guard's quoted value stays 4.4. The ledger
   residual `fields-lithium` is 4.2904, and |4.2904 − 4.4| = 0.110 < 0.2, so the guard fails. The 0.2 threshold was
   not changed.
2. Stored predictions versus the inside/outside lists. The stored D_H prediction (id 15) is still in the ledger, with a
   note that it is now outside. The check requires outside leaves not to be stored, and the inside count to be 28.
   With D_H on the outside list: "D_H is outside the bar and was stored", "prediction count 31",
   "gap-leaf inside-count: recomputed 27.0 stored 28.0".
3. Vcd. It is on the outside list, but the outside check requires |z| > 1 and Vcd is now 0.20. It is not stored as a
   prediction, so moving it to the inside list gives "missing Vcd prediction". Either way one of the two checks fails.

Items 2 and 3 need a ruling: retire or re-tag the stored D_H prediction, and decide whether Vcd gets a stored prediction
or leaves the outside list. No data row was changed here.

## Rulings applied Dec 9, 2026 (1:41 and 1:42 PM EST)
- **Lithium guard removed, approved by Damian Dec 9, 2026.** His reason: toe-data is the refinement funnel toward
  unification, so residuals are kept as data for refinement rather than blocked by a guard. The recomputed PDG 2026
  lithium residual (4.2904, `fields-lithium`) stays. The review copy check (the quoted 4.4σ) is unchanged.
- **D/H kept stored, flagged outside, approved by Damian Dec 9, 2026**; the funnel refines from it. Stored prediction
  id 15 is kept. Its notes now say "Flagged outside: z = +1.2649 against PDG 2026 (25.08 ± 0.29) × 10^-6". The
  outside-stored check accepts an outside leaf whose stored prediction carries that flag, and the two count checks
  leave flagged rows out of the inside count. Nothing else in that check changed.
- **V_cd moved to the inside list and stored, approved by Damian Dec 9, 2026.** Stored prediction id 32 has the engine
  output 0.22514953904088916 (leaf POOF*(1+eta_eff), the same as V_us), written by script from `lean_more.bundle()`.
  z = 0.2043 against PDG 2026 |V_cd| 0.2247 ± 0.0022. Provenance is in its notes.
- `data/ledger/math_check.jsonl` was refreshed from the fresh verify output. It still held the pre-PDG-2026 values for
  quadrature:fields-lithium (4.0000, now 4.2904), quadrature:fields-deuterium (0.1727, now 0.4655) and
  ckm-propagation (-2.2410, now -2.2402). The `gap-leaf:D_H` row became `gap-leaf:Vcd`.

## Re-pinned to NuFIT 6.1, approved by Damian Dec 9, 2026 (2:02 PM EST)
The ledger's NuFIT rows (#375-#398) moved from NuFIT 6.0 to the NuFIT 6.1 table (`vendor/nufit-6.1/`). `lean_more.py` stopped on five
values; each was recomputed from the unchanged pinned engine (AEB2AD) against the new dial rows, rounded to 4 decimals, and re-pinned
with the note "re-pinned to NuFIT 6.1, approved by Damian Dec 9, 2026":

| leaf | old z | new z | side |
|---|---:|---:|---|
| sin2_12 | -0.0941 | -0.2781 | inside, unchanged |
| sin2_13 | -0.2598 | -0.8147 | inside, unchanged |
| dm2_21 | +0.1825 | -0.1233 | inside, unchanged |
| delta_cp | -0.3683 | -0.4194 | inside, unchanged |
| dm2_3l (outside list) | -3.6284 | -3.3470 | outside, unchanged |
| sin2_23 (outside list) | +4.5262 | +4.5262 | outside, unchanged (6.1 prints the same 0.470 +0.017 -0.014) |

No leaf crossed the bar, so the inside and outside lists, the stored predictions, the rules and the tolerances are unchanged.

## Δm²3ℓ read as Δm²32, approved by Damian Dec 9, 2026 (2:42 PM EST)
The engine's atmospheric splitting (engine name `dm2_31_abs`) is read as Δm²32, and the leaf scored against NuFIT's Δm²3ℓ
(= Δm²31 for normal ordering, NuFIT 6.0 Table 1 caption) is Δm²32 + the engine's own Δm²21 = 2.5193063e-3 eV².
z moved from −3.3470 (outside) to +0.3955, so `dm2_3l` left `EXPECTED_OUTSIDE` and joined `EXPECTED_Z` (0.3955), and the
engine output is stored as prediction 33 (tools/ledger_dm2_32.py). The gap-leaf inside count is now 29. The gap-leaf rule text
in rules.py and math_rule.jsonl was updated to name the current outside leaves (H0, |Vud|, sin²θ23; D/H stored and flagged).
No tolerance, gate, freeze or engine file changed. Look-elsewhere caveat: the reading was chosen after the data were seen.
See docs/PREDICTION_MAPPING.md.
