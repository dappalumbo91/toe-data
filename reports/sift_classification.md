# Sift classification of cross-reference differences

Per Damian (2026-12-09 12:53 ET): "sift through the ones that are correct or closest, keep those and discard the rest."

- **(a) mismatch:** a repo copy that does not match the source it cites (misprint, rounding, dropped sign, wrong attribution).
- **(b) superseded edition:** an older edition replaced by a newer edition of the same source series: CODATA 2018 → 2022; PDG 2022/2024 → PDG 2026 (F. Takahashi et al., IJMPA 41, 2630011 (2026)).
- **(c) independent disagreement:** different experiments, methods, schemes or analyses. These are kept side by side, unchanged.
- **Uncertain:** not clearly (b) or (c). Kept and listed for Damian.

Discarded values are logged in `reports/discarded.md` and `reports/discarded.jsonl` and are no longer records. The discard was applied by `tools/sift_outdated.py`.

**Scope of the discard:** only active repo records under `data/records/`.

**Not changed:**
- The dial ledger table `data/ledger/` is unchanged because other tables reference it by foreign key. Its older-edition rows (PDG 2024) therefore still show in `reports/xref.md`.
- The predictions store and the fsot_unified D-01..D-16 engine conflicts are not measurements and are not in scope.

## The 41 keys that differed before the sift

| # | key | class | action in active records | remaining difference after the sift |
|---|---|---|---|---|
| 1 | codata2022.electron_mass | (b) | discarded Lean CODATA 2018 copy `lean.nist_codata.electron_mass`; kept the CODATA 2022 records | none; the group agrees |
| 2 | codata2022.atomic_mass_constant | (b) | discarded `lean.nist_codata.atomic_mass_constant` (CODATA 2018) | none; the group agrees |
| 3 | codata2022.fine-structure_constant | (b) | discarded `lean.founding_quantum_vacuum_panel_benchmark.fine_structure_alpha` (CODATA 2018) | none; the group agrees |
| 4 | codata2022.inverse_fine-structure_constant | (b) | discarded `lean.toe_contested_sector_refresh.alpha_inv` 137.035999084 (CODATA 2018) | none; the group agrees |
| 5 | codata2022.proton_rms_charge_radius | (c) | kept all: PDG (`cpp.published.r_p_fm` 0.8409 fm) vs CODATA 2022 (8.4075e-16 m) | PDG vs CODATA |
| 6 | m_h | (b) | discarded Lean 125.25 (PDG 2022) and Cpp ironout1 125.20 (PDG 2024); kept the PDG 2026 records 125.13 | only ledger #371 (PDG 2024, dial ledger) |
| 7 | m_w | (b) | discarded `cpp.published.m_W_GeV` 80.3692 (PDG 2024); kept PDG 2026 80.3625 | only ledger #372 (PDG 2024) |
| 8 | m_z | (b) | discarded `cpp.published.m_Z_GeV` 91.1880 (PDG 2024); kept PDG 2026 91.1879 | only ledger #373 (PDG 2024) |
| 9 | m_b | (b) | discarded `cpp.published.m_b_GeV` 4.183 (PDG 2024); kept PDG 2026 4.186 | only ledger #369 (PDG 2024) |
| 10 | m_c | (b) | discarded `cpp.published.m_c_GeV` 1.2730 (PDG 2024); kept PDG 2026 1.2729 | only ledger #368 (PDG 2024) |
| 11 | m_t | (b) | discarded `cpp.published.m_t_GeV` 172.57 (PDG 2024); kept PDG 2026 172.60 | only ledger #370 (PDG 2024) |
| 12 | m_d | (b), ledger only | no active record discarded; the only PDG 2024 copy is ledger #366 | ledger #366 (PDG 2024) vs PDG 2026 |
| 13 | m_s | (b), ledger only | no active record discarded; the only PDG 2024 copy is ledger #367 | ledger #367 (PDG 2024) vs PDG 2026 |
| 14 | bbn.d_h | (b) + (c) | discarded `lean.toe_contested_sector_refresh.d_h` and `cpp.published.D_H` (PDG 2024 2.547e-5); kept PDG 2026 25.08e-6 | Cooke 2018 (`cpp.published.D_H_Cooke2018` 2.527e-5, independent measurement, (c)); ledger #419 (PDG 2024) |
| 15 | bbn.li_h | (b) | discarded `lean.sota_observable_ledger_report.li7_abundance` 1.6e-10 (PDG 2024); kept PDG 2026 1.45e-10 | only ledger #422 (PDG 2024) |
| 16 | bbn.y_p | **uncertain** | kept all | ledger #420 0.245 (PDG 2024 BBN), `cpp.published.Y_p` 0.2448 (PDG 2024 astrophysical-constants review), `pgi.pdg2026.bbn.y_p` 0.245 |
| 17 | tau_n | (b) + (c) | discarded `cpp.published.tau_n_s` and `cpp.scoring_criteria_ironout1.tau_n_ucntau_877_82_0_287` (PDG 2024 878.4); kept PDG 2026 878.3 | UCNtau 2021 and 2025 single experiments ((c)); ledger #423 (PDG 2024 BBN input 879.4) |
| 18 | ckm.v_ud | (c) | kept all: fit vs direct | fit vs direct, all PDG 2026 or matching |
| 19 | ckm.v_us | (c) | kept all: fit vs direct | fit vs direct |
| 20 | ckm.v_ub | (b) + (c) | discarded `cpp.published.CKM_V_ub` (PDG 2024 fit) and the ironout2 direct pin 0.00382 (PDG 2024 direct); kept PDG 2026 fit and direct | fit vs direct; ledger #358 (PDG 2024 direct) |
| 21 | ckm.v_cd | (b) + (c) | discarded `cpp.published.CKM_V_cd` (PDG 2024 fit); kept PDG 2026 fit | direct PDG 2026 vs fit PDG 2026 ((c)); ledger #359 (PDG 2024) |
| 22 | ckm.v_cs | (b) + (c) | discarded `cpp.published.CKM_V_cs` (PDG 2024 fit); kept PDG 2026 fit | direct PDG 2026 vs fit PDG 2026 ((c)); ledger #360 (PDG 2024) |
| 23 | ckm.v_cb | (b) + (c) | discarded `cpp.published.CKM_V_cb` (PDG 2024 fit) and the ironout2 direct pin 0.0411 (PDG 2024 direct); kept PDG 2026 fit and direct | fit vs direct; ledger #361 (PDG 2024 direct) |
| 24 | ckm.v_td | (b) + (c) | discarded `cpp.published.CKM_V_td` (PDG 2024 fit); kept PDG 2026 fit | direct PDG 2026 vs fit PDG 2026 ((c)); ledger #362 (PDG 2024 direct) |
| 25 | ckm.v_ts | (b) + (c) | discarded `cpp.published.CKM_V_ts` (PDG 2024 fit); kept PDG 2026 fit | direct PDG 2026 vs fit PDG 2026 ((c)); ledger #363 (PDG 2024 direct) |
| 26 | ckm.v_tb | (c) + **uncertain** | kept all | fit PDG 2026 0.999115 vs direct single-top 1.010. The direct copy is PDG 2024 (`cpp.scoring_criteria_ironout2.ckm_v_tb_pin_wave9...`, ledger #364), and no PDG 2026 direct record exists |
| 27 | nufit.sin2_12 | (c) | kept all | PDG 2026 0.307 vs NuFIT 6.0 0.308; the stage-3 record `lean.neutrino_physics_panel_benchmark.sin2_theta12` 0.307 matches PDG 2024 and PDG 2026 |
| 28 | nufit.sin2_13 | (c) + **uncertain** | kept all | PDG 2026 listing 0.0218 vs PDG 2026 summary 0.0217 (same edition, different tables); NuFIT 6.0 NO/IO |
| 29 | nufit.sin2_23 | (b) + (c) | discarded `cpp.published.sin2_23` 0.558 (PDG 2024 NO); kept PDG 2026 NO 0.533 | PDG 2026 vs NuFIT 6.0; NO vs IO |
| 30 | nufit.dm2_21 | (b) + (c) | discarded `cpp.published.dm2_21` and `lean.neutrino_physics_panel_benchmark.delta_m21_sq_ev2` (PDG 2024 7.53e-5); kept PDG 2026 7.60e-5 | PDG 2026 vs NuFIT 6.0 7.49e-5; `cpp.scoring_criteria_ironout1.43_5pp_dm2_21_solar` 7.49e-5 is a NuFIT-matching scoring target, kept |
| 31 | nufit.dm2_3l | (b) + (c) | discarded `cpp.published.dm2_32` 2.455e-3 (PDG 2024 NO); kept PDG 2026 NO 2.445e-3 | PDG 2026 vs NuFIT 6.0; NO vs IO (sign) |
| 32 | nufit.delta_cp | (c) | kept all | NuFIT 6.0 analyses (with/without SK) and NO/IO |
| 33 | sigma0_had | (b) | discarded `cpp.published.sigma_had0_nb` 41.481 (PDG 2024); kept PDG 2026 41.4802 | none; the group agrees |
| 34 | t_cmb | (c) + **uncertain** | kept all | Fixsen 2009 2.72548 K vs CO fit (Noterdaeme 2011) 2.725; `cpp.published.T0_K` 2.7255 (PDG 2024 astrophysical constants) may be Fixsen 2009 rounded |
| 35 | a_mu.experiment | (c) | kept all | 2025 world average, FNAL run 1–6, PDG 2026, CODATA 2022 |
| 36 | h0 | (c) | kept all | Planck vs SH0ES vs ACT and others |
| 37–41 | gw150914.d_l, gw150914.m1, gw150914.m2, gw150914.m_final, gw150914.spin_final | **uncertain** | kept all | ledger (discovery paper, PRL 116, 061102 (2016)) vs PGI GWTC-1 (confident, GW150914 version 3). It is unclear whether this is a catalogue edition or a different analysis. |

## Conflict records

| conflict | class | action |
|---|---|---|
| migration.lean.nist_codata_mixed_editions | (b) | Lean CODATA 2018 copies of m_e and u discarded; conflict record kept as history |
| migration.lean.alpha_inv_edition | (b) | Lean 137.035999084 (CODATA 2018) discarded; conflict record kept |
| migration.lean.m_h_edition | (b) | Lean 125.25 (PDG 2022) discarded; conflict record kept |
| migration.lean.d_h_attribution | (a) wrong attribution, value = PDG 2024 (b) | Lean 2.547e-5 discarded as superseded by PDG 2026; conflict record kept |
| migration.lean.li7_attribution | (a) wrong attribution, value = PDG 2024 (b) | Lean 1.6e-10 discarded as superseded by PDG 2026; conflict record kept |
| migration.lean.neutrino_panel_rows_vs_pdg | (a) rows not printed by the assigned source / (b) | stage-3 moved 18 neutrino rows to manifests; the stage-3 record Δm²21 7.53e-5 was then discarded as superseded by PDG 2026; conflict record kept |
| migration.lean.actuarial_panel_vs_ssa_2020 | not a measurement-edition question | 60 SSA rows already moved to row manifests by the stage-3 correction; conflict record kept |

## Not in scope (unchanged)

- fsot_unified engine conflicts unified.d-01 .. unified.d-16 (16 conflicts).
- The predictions store (`data/predictions/` and bulk shards). 20 prediction rows and 5 bulk prediction rows point via `compares_to` at discarded records; they are listed in `reports/discarded.md`.
- The dial ledger `data/ledger/` (foreign keys).

## Counts

- **Discarded from active records:** 29, all class (b) older edition.
  - 4 are CODATA 2018 copies.
  - 25 are PDG 2022 or PDG 2024 copies.
  - The 2 Lean rows with (a) wrong-attribution conflicts (D/H, Li/H) are counted under (b) because their values are the older PDG 2024 prints.
- **Class (a) discarded on its own:** 0.
- **Class (c) discarded:** 0. Every (c) member is kept side by side.
- **Uncertain, kept and listed for Damian:** bbn.y_p, ckm.v_tb (direct 1.010), nufit.sin2_13 (listing vs summary), t_cmb (`cpp.published.T0_K`), and the 5 GW150914 keys.
