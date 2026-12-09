# Prediction mapping decisions

How an FSOT engine quantity is mapped onto the measured quantity it is scored against, where the mapping is a choice.
The engine itself (engine/FSOT-2.1-Lean, pinned AEB2AD) and the FSOT-2.1-Lean repo are never edited for these.

## Δm²3ℓ: the engine's atmospheric splitting is read as Δm²32

**Approved by Damian on 2026-12-09 (2:42 PM EST).**

- Engine: `seed_dm2()["dm2_31_abs"] = (G_Catalan*SUCTION)^3*(1+(POOF*SUCTION)^2)` = 2.444060e-3 eV², and
  `seed_dm2()["dm2_21"] = (POOF*G_Catalan*P_new)^3` = 7.52467e-5 eV².
- Measurement: NuFIT 6.1 IC24 with SK, normal ordering, Δm²3ℓ = +2.511 +0.021 −0.020 × 10⁻³ eV² (ledger #395). NuFIT defines
  "∆m²3ℓ ≡ ∆m²31 > 0 for NO and ∆m²3ℓ ≡ ∆m²32 < 0 for IO" (NuFIT 6.0, JHEP 12 (2024) 216, arXiv:2410.05380, Table 1 caption).
- Mapping: the engine's atmospheric expression is read as Δm²32, so the leaf is Δm²31 = Δm²32 + the engine's own Δm²21
  = 2.519306e-3 eV². z goes from −3.3470 to +0.3955, so the leaf moved from lean_more.py's outside list to its inside list and is
  stored as prediction 33 (expression `(G_Catalan*SUCTION)^3*(1+(POOF*SUCTION)^2) + (POOF*G_Catalan*P_new)^3`).
- **Look-elsewhere caveat:** this reading was chosen after the data were seen. Before the choice the engine compared the same
  expression directly with Δm²31.
- **Name inconsistency, documented, not fixed:** the engine still calls the expression `dm2_31_abs`, and
  `seed_neutrino_mass_ratio_m3_m2()` in the engine uses it as Δm²31. toe-data's mapping treats it as Δm²32; the engine is not changed.
- Lean freezes: none of the FSOT-2.1-Lean freeze files at origin/main 981ca9f contains this leaf (searched
  predictions/LEDGER_A_FREEZE.yaml, predictions/toe_prereg_freeze*.json, data/contested_observables_closure.json,
  data/freeze_z_sources.json, data/freeze_total_miss_baseline.json, data/domain_table_freeze.json,
  papers/03-fsot-theory-of-everything-claim/FREEZE.yaml for neutrino/Δm² entries). No freeze was touched.

## Li-7: FSOT's η leaf through standard BBN, scored against the lower bound

**Approved by Damian on 2026-12-09 (3:45 PM EST).**

- Prediction: ledger prediction 34 (theory run 2, hypothesis 12), ⁷Li/H = 5.497003 × 10⁻¹⁰. It is not an engine leaf. FSOT's η leaf
  `POOF^11/(π·γ)` = 6.139749535425554 × 10⁻¹⁰ and N_eff = 3 + 2·POOF·SUCTION come from the pinned engine; PRyMordial
  (Burns, Tait, Valli, EPJC 84, 86 (2024), arXiv:2307.07061, commit `725d8a8db3ad5ea2630580d825c9d0d69ed76533`, GPL-3.0, outputs only) with the
  PRIMAT key-rate set, τn = 878.4 s and the 63-reaction network gives the abundance (`vendor/bbn-prymordial/results.json`, see `SOURCES.md` there).
  NACRE II key rates give 5.202808 × 10⁻¹⁰, noted beside it and not stored. The rate uncertainty is about ±3.3%.
- Bar: ledger row 5555, PDG 2026 review 24 eq. (24.4), printed (1.45 ± 0.25) × 10⁻¹⁰, read as a lower bound ("Strictly speaking, the inferred
  primordial 7Li abundance should be regarded as a lower bound rather than a direct measurement."). Row 5555 is now the Li-7 dial bar
  (`use_for_dial` 1); the two-sided row 422 is kept unchanged with `use_for_dial` 0.
- Score (`toedata/derived.py`, `one_sided_z`): z = 0 at or above the bound, (predicted − bound)/unc_minus below it. The prediction is above it, so z = 0, bar `inside_limit`.
  The total z² stays 77.3907 and is over 35 leaves. Against the two-sided row the same leaf would be z = +16.19 and the total 339.44.
- Look-elsewhere caveat: the lower-bound reading was chosen after the +16σ miss was seen. It is the review's own wording, but a one-sided score cannot fail by being too high.
  A prediction below the bound would score against it.
- Replay: `rules.py` rule 15 (`derived-leaf`). The engine, `lean_more.py` and the Lean freezes are not changed.

## Both lithium rows count (approved by Damian, 2026-12-09, 4:05 PM EST)

- Damian: "Loosen the one-row rule so both lithium rows count." The dial swap of 3:45 PM EST is undone: #422 (two-sided) is a dial bar again (`use_for_dial` 1), and #5555 (PDG lower bound) stays a dial bar.
- Stored predictions: prediction 34 (against #5555, one-sided, z = 0, `inside_limit`) and prediction 35 (same value, against #422, normal side rule, z = +16.188, outside). Both are on theory run 2.
- Rule change, **approved by Damian, Dec 9, 2026**: the one-dial-row-per-observable gate (`rules.py` `_dial`, and the tension-set check) is loosened in the narrowest way. Several dial rows for one observable are allowed only for
  Li-7 (and the pre-existing H0 pair), and only when each row is a separate approved source/mapping: checked by `_derived_dial_pair`, which requires the Li-7 dial rows to be exactly #422 (two-sided) and #5555 (lower bound), both from pdg-2026,
  each mapped by exactly one approved mapping row (row 6). Each row is scored as its own leaf. Justification: independent measurements of different kinds (a direct measurement and a bound) are both evidence, and the discard rule says genuine disagreements stay side by side.
- Effect: 36 scored leaves (34 engine + 2 Li-7); total z² 339.4424 = 77.3907 + 262.0517 (#422's z²). No new freeze is made: the freeze rule only allows a freeze with a lower total z².
- Rule 15 (`derived-leaf`, the Li-7 recompute check) is kept: **approved by Damian, Dec 9, 2026** (4:05 PM EST).
