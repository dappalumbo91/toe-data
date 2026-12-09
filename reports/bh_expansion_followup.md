# Black-hole expansion follow-up: the Ω_m clue, multi-scale Poof variant, FRB repeater test (hypothesis test)

**Status:** HYPOTHESIS TEST / PROPOSAL awaiting Damian's review (report-only; nothing stored, engine/freezes/rules untouched).

## 1. The clue: |S_cosm|·A_bleed/A_in vs Ω_m

| term | value | engine definition |
|---|---|---|
| S_cosm | -0.5023773182 | domain_scalar('Cosmology'): S = K·(T1 + T2 + T3), Cosmology rung D_eff = 25, look δψ = 1, hits 0, observed = False (bulk medium). T2 = 1; T3 ∝ β ≈ 2.6e-17 ≈ 0. |
| A_bleed | 1.046973631 | sin(π/e)·φ/√2 (engine 3.2) |
| A_in | 1.666853845 | A_bleed·(1 + cos θ_S/φ) (engine 3.5) |
| A_bleed/A_in | 0.6281136368 | = φ/(φ + cos θ_S), exact from 3.5 |
| Poof | 0.1534822149 | exp[(−ln π/e)/(η_eff·ln φ)], η_eff = 1/(π − 1) (engine 2.8) |
| suction | 0.1470339854 | Poof·(−cos(θ_S − π)) = Poof·cos θ_S (engine 3.6) |
| Omega_m (engine) | 0.3153291882 | C_eff·C_factor·ln π (engine validation suite) |

- Product |S_cosm|·A_bleed/A_in = **0.3155500**; engine Ω_m = C_eff·C_factor·ln π = **0.3153292**; difference 2.21e-04 (0.070%), 0.030 of Planck's ±0.0073.
- Rewrite: H0 = 100·(1 + S_cosm·A_bleed/A_in) = 100·(1 − |S_cosm|·φ/(φ + cos θ_S)) = 68.4450. S_cosm < 0, so the bracket is 1 minus a positive term. The term equals the engine Ω_m to 0.07%.
- Poof in S_cosm: removing Poof from C_eff and B_in moves S_cosm from -0.502377 to -0.558016 (-9.97%); the product becomes 0.35050. The T3 valve term that holds Poof directly is ∝ β ≈ 2.3e-17.

Rung scan (same product with each domain's scalar):

| gen | domain | D_eff | bulk medium | S | \|S\|·A_bleed/A_in | rel. to Ω_m |
|---|---|---|---|---|---|---|
| 0 | Particle_Physics | 5 | no | 0.95020 | 0.59683 | +89.27% |
| 1 | Quantum_Mechanics | 5 | no | 0.95020 | 0.59683 | +89.27% |
| 2 | Atomic_Physics | 6 | no | 0.75876 | 0.47659 | +51.14% |
| 2 | High_Energy_Physics | 6 | no | 0.88733 | 0.55734 | +76.75% |
| 3 | Physical_Chemistry | 6 | no | 0.95529 | 0.60003 | +90.29% |
| 3 | Chemistry | 6 | no | 0.95529 | 0.60003 | +90.29% |
| 4 | Electromagnetism | 7 | no | 0.95573 | 0.60031 | +90.37% |
| 4 | Molecular_Chemistry | 7 | no | 0.95573 | 0.60031 | +90.37% |
| 5 | Optics | 8 | no | 0.95366 | 0.59901 | +89.96% |
| 5 | Acoustics | 8 | no | 0.95366 | 0.59901 | +89.96% |
| 5 | Materials_Science | 8 | no | 0.95366 | 0.59901 | +89.96% |
| 6 | Quantum_Computing | 8 | yes | -0.65263 | 0.40993 | +30.00% |
| 6 | Quantum_Optics | 8 | no | 0.95366 | 0.59901 | +89.96% |
| 7 | Biology | 9 | yes | -0.64566 | 0.40555 | +28.61% |
| 8 | Biochemistry | 10 | no | 0.94594 | 0.59416 | +88.43% |
| 9 | Neuroscience | 11 | no | 0.94127 | 0.59122 | +87.49% |
| 9 | Condensed_Matter | 11 | no | 0.94127 | 0.59122 | +87.49% |
| 10 | Thermodynamics | 12 | no | 0.93639 | 0.58816 | +86.52% |
| 10 | Fluid_Dynamics | 12 | yes | -0.61791 | 0.38812 | +23.08% |
| 10 | Nuclear_Physics | 12 | no | 0.93639 | 0.58816 | +86.52% |
| 10 | Ecology | 12 | yes | -0.61791 | 0.38812 | +23.08% |
| 11 | Meteorology | 13 | yes | -0.60793 | 0.38185 | +21.10% |
| 11 | Psychology | 13 | no | 0.93143 | 0.58504 | +85.53% |
| 12 | Atmospheric_Physics | 14 | yes | -0.59797 | 0.37559 | +19.11% |
| 12 | Oceanography | 14 | yes | -0.59797 | 0.37559 | +19.11% |
| 13 | Seismology | 15 | yes | -0.58813 | 0.36941 | +17.15% |
| 13 | Sociology | 15 | no | 0.92157 | 0.57885 | +83.57% |
| 14 | Geophysics | 16 | yes | -0.57846 | 0.36334 | +15.22% |
| 15 | Astronomy | 18 | no | 0.90749 | 0.57001 | +80.77% |
| 15 | Economics | 18 | no | 0.90749 | 0.57001 | +80.77% |
| 16 | Planetary_Science | 19 | no | 0.90303 | 0.56721 | +79.88% |
| 17 | Quantum_Gravity | 21 | yes | -0.53371 | 0.33523 | +6.31% |
| 18 | Particle_Astrophysics | 23 | yes | -0.51757 | 0.32509 | +3.10% |
| 18 | Astrophysics | 23 | no | 0.88648 | 0.55681 | +76.58% |
| 19 | Cosmology | 25 | yes | -0.50238 | 0.31555 | +0.07% |

Bulk-look D scan: D5: 0.4056, D6: 0.4120, D7: 0.4125, D8: 0.4099, D9: 0.4056, D10: 0.4002, D11: 0.3943, D12: 0.3881, D13: 0.3819, D14: 0.3756, D15: 0.3694, D16: 0.3633, D17: 0.3574, D18: 0.3516, D19: 0.3460, D20: 0.3405, D21: 0.3352, D22: 0.3301, D23: 0.3251, D24: 0.3202, D25: 0.3156

**Verdict on the clue.** The match is numerical, not structural. The two sides are different seed combinations: the product is built from S_cosm (the scalar engine at the Cosmology rung) and φ/(φ + cos θ_S); Ω_m is C_eff·C_factor·ln π. They differ by 0.07%, far inside Planck's uncertainty. Across the nest the same product runs from about 0.33 to 0.60, and in the bulk-look D scan it falls smoothly toward D = 25, where it is still above Ω_m; nothing forces equality. The H0 formula does rewrite exactly as 100·(1 − X) with X = 0.31555 ≈ Ω_m, which reads as 'a reference rate of 100 reduced by a matter-like fraction', but no engine definition ties X to energy released by black holes. It is listed as a coincidence to watch, not used.

## 2. Multi-scale variant (per-scale weights from Poof)

Poof = 0.153482; suction = 0.147034; nest generations = 20. Scale factors (total coupling ÷ scale-0 coupling):

- single scale: ×1.00000
- Poof^n per scale, infinite hierarchy: ×1.18131
- Poof^n per scale, 20 nest generations: ×1.18131
- (Poof+suction)^n per scale, infinite hierarchy: ×1.42963

Per-scale weights (Poof^n, relative to scale 0): n=0: 1.00000, n=1: 0.15348, n=2: 0.02356, n=3: 0.00362, n=4: 0.00055, n=5: 0.00009

| scenario | Ξ total | Ξ/IMF bound | H0 true | Ω_BH0 | BH share of DE | baryons left | CMB | BAO+BBN | BAO+CMB | lensing | local | w0 | wa |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IMF bound >20 M⊙; single scale; MD14 (Salpeter) | 0.0740 | 1.000 | 67.410 | 0.01437 | 0.0210 | 0.9904 | 67.356 | 67.222 | 67.374 | 67.407 | 67.449 | -1.0001 | -0.0063 |
| ceiling: all stars >8 M⊙; single scale; MD14 (Salpeter) | 0.1390 | 1.878 | 67.458 | 0.02695 | 0.0393 | 0.9820 | 67.356 | 67.236 | 67.390 | 67.452 | 67.494 | -1.0002 | -0.0119 |
| IMF bound >20 M⊙; Poof^n per scale, infinite hierarchy; MD14 (Salpeter) | 0.0874 | 1.181 | 67.420 | 0.01697 | 0.0247 | 0.9886 | 67.356 | 67.225 | 67.377 | 67.416 | 67.458 | -1.0001 | -0.0075 |
| IMF bound >20 M⊙; Poof^n per scale, 20 nest generations; MD14 (Salpeter) | 0.0874 | 1.181 | 67.420 | 0.01697 | 0.0247 | 0.9886 | 67.356 | 67.225 | 67.377 | 67.416 | 67.458 | -1.0001 | -0.0075 |
| IMF bound >20 M⊙; (Poof+suction)^n per scale, infinite hierarchy; MD14 (Salpeter) | 0.1058 | 1.430 | 67.434 | 0.02053 | 0.0299 | 0.9863 | 67.356 | 67.229 | 67.382 | 67.429 | 67.471 | -1.0002 | -0.0091 |
| IMF bound >20 M⊙; single scale; MF17 (Kroupa) | 0.1166 | 1.000 | 67.419 | 0.01546 | 0.0225 | 0.9892 | 67.356 | 67.225 | 67.377 | 67.415 | 67.457 | -1.0000 | -0.0077 |
| ceiling: all stars >8 M⊙; single scale; MF17 (Kroupa) | 0.2130 | 1.826 | 67.471 | 0.02819 | 0.0410 | 0.9803 | 67.356 | 67.241 | 67.395 | 67.465 | 67.507 | -1.0001 | -0.0141 |
| IMF bound >20 M⊙; Poof^n per scale, infinite hierarchy; MF17 (Kroupa) | 0.1378 | 1.181 | 67.430 | 0.01825 | 0.0266 | 0.9873 | 67.356 | 67.229 | 67.381 | 67.426 | 67.468 | -1.0000 | -0.0091 |
| IMF bound >20 M⊙; Poof^n per scale, 20 nest generations; MF17 (Kroupa) | 0.1378 | 1.181 | 67.430 | 0.01825 | 0.0266 | 0.9873 | 67.356 | 67.229 | 67.381 | 67.426 | 67.468 | -1.0000 | -0.0091 |
| IMF bound >20 M⊙; (Poof+suction)^n per scale, infinite hierarchy; MF17 (Kroupa) | 0.1668 | 1.430 | 67.446 | 0.02208 | 0.0322 | 0.9846 | 67.356 | 67.233 | 67.386 | 67.441 | 67.483 | -1.0001 | -0.0110 |

Spread and ordering:

- IMF bound >20 M⊙; single scale; MD14 (Salpeter): local − CMB = +0.093; order local_ladder > lensing > bao_cmb > cmb > bao_bbn
- ceiling: all stars >8 M⊙; single scale; MD14 (Salpeter): local − CMB = +0.138; order local_ladder > lensing > bao_cmb > cmb > bao_bbn
- IMF bound >20 M⊙; Poof^n per scale, infinite hierarchy; MD14 (Salpeter): local − CMB = +0.102; order local_ladder > lensing > bao_cmb > cmb > bao_bbn
- IMF bound >20 M⊙; Poof^n per scale, 20 nest generations; MD14 (Salpeter): local − CMB = +0.102; order local_ladder > lensing > bao_cmb > cmb > bao_bbn
- IMF bound >20 M⊙; (Poof+suction)^n per scale, infinite hierarchy; MD14 (Salpeter): local − CMB = +0.115; order local_ladder > lensing > bao_cmb > cmb > bao_bbn
- IMF bound >20 M⊙; single scale; MF17 (Kroupa): local − CMB = +0.101; order local_ladder > lensing > bao_cmb > cmb > bao_bbn
- ceiling: all stars >8 M⊙; single scale; MF17 (Kroupa): local − CMB = +0.151; order local_ladder > lensing > bao_cmb > cmb > bao_bbn
- IMF bound >20 M⊙; Poof^n per scale, infinite hierarchy; MF17 (Kroupa): local − CMB = +0.112; order local_ladder > lensing > bao_cmb > cmb > bao_bbn
- IMF bound >20 M⊙; Poof^n per scale, 20 nest generations; MF17 (Kroupa): local − CMB = +0.112; order local_ladder > lensing > bao_cmb > cmb > bao_bbn
- IMF bound >20 M⊙; (Poof+suction)^n per scale, infinite hierarchy; MF17 (Kroupa): local − CMB = +0.127; order local_ladder > lensing > bao_cmb > cmb > bao_bbn
- observed: local − CMB = 6.14

SMBH channel as a separate scale (Ω_DE from measured local SMBH mass density, Lacy et al. 2024, times the (1+z)³ weight): MD14 (Salpeter): local 2.41e-04, GWB 1.79e-03; MF17 (Kroupa): local 2.32e-04, GWB 1.71e-03

**Verdict on the multi-scale variant.** Letting the release repeat across a Poof-weighted hierarchy multiplies the coupling by at most 1/(1 − Poof) = 1.181 (×1.43 with Poof + suction). Starting from the IMF bound this stays a few percent above the single-scale run and closes only a small part of the 6.1 km/s/Mpc local-minus-CMB gap. Even starting from the extreme ceiling (all stars above 8 M⊙) the boost is the same 18%. The supermassive-black-hole scale adds Ω of order 10⁻⁴–10⁻³. A hierarchy helps only if the per-scale weight is close to 1 (many comparable scales), which Poof (0.1535) does not give.

## 3. FRB test: saloon doors (repeaters) vs paper rip (non-repeaters)

Data: vendor/chime-frb/chimefrbcat2_subset.csv.gz (sha256 6917b07bd48ebb7c8854d24f54609b6c6330bdbc53e79aa3e4eb4cee17d10b4c); 4147 events, 889 from repeating sources; 3339 sources, 81 repeaters. excluded_flag = 1 and sidelobe_flag = 1 rows dropped; one record per event_id.

Concept turned into signatures:

- Non-repeater = single tear ('a rock ripping through paper'): one event, no later bursts from the source.
- Repeater = damped oscillation ('saloon doors flapping until they come to rest'): a sequence of bursts whose energy falls by a roughly constant ratio from one burst to the next, possibly set by Poof (0.1535) or 1 − Poof (0.8465).
- Testable differences between the classes: width, bandwidth, fluence, number of sub-bursts, DM excess.

Source-level comparison (each source's median over its events; last row: share of sources with a multi-sub-burst event); 6 tests, no multiplicity correction:

| quantity | repeater sources | non-repeater sources | rep (median, or share) | non-rep (median, or share) | ratio | MW z | p (two-sided) | P(rep > non-rep) |
|---|---|---|---|---|---|---|---|---|
| boxcar width (s) | 81 | 3187 | 0.0074 | 0.0039 | 1.875 | 5.06 | 4.1e-07 | 0.664 |
| bandwidth (MHz) | 81 | 3187 | 172.2900 | 293.5059 | 0.587 | -6.34 | 2.3e-10 | 0.297 |
| fluence (Jy ms) | 81 | 2942 | 3.9172 | 3.1786 | 1.232 | 2.18 | 0.029 | 0.571 |
| DM excess, NE2001 (pc cm^-3) | 81 | 3258 | 330.3752 | 526.6073 | 0.627 | -6.09 | 1.1e-09 | 0.302 |
| DM excess, YMW16 (pc cm^-3) | 81 | 3258 | 326.3840 | 523.2307 | 0.624 | -5.92 | 3.2e-09 | 0.308 |
| source has ≥1 multi-sub-burst event (0/1) | 81 | 3258 | 0.4321 | 0.0424 | — | 15.63 | 4.5e-55 | 0.695 |

- Width ratio repeater/non-repeater (source medians): 1.88; FSOT panel 'repeater_width_class_ratio' = 5.0.
- FSOT puncture classifier (E = width_ms × fluence vs e·Poof = 0.4172), event level: repeater recall 1.000, non-repeater recall 0.001, balanced accuracy 0.501; source level: repeater recall 1.000, non-repeater recall 0.001. A source labelled non-repeater in Catalog 2 may be a repeater not yet seen to repeat; repeater labels are lower bounds on the repeating population.

Burst sequences within repeating sources (events in time order):

- Consecutive fluence ratio F_(i+1)/F_i: 678 pairs; fraction decreasing 0.496 (sign test p = 0.848); median ratio 1.006.
- Correlation of consecutive log-ratios: -0.502 over 565 triples; cluster-bootstrap 95% CI [-0.554, -0.435]; independent-burst null −1/2, p vs that null = 0.925. For independent bursts, log(F2/F1) and log(F3/F2) share −log F2, so their correlation is −1/2 for any fluence distribution. A damped oscillator with ratio q would instead give positive correlation.
- Waiting times: corr of consecutive log waiting times 0.548 (all gaps, permutation p = 0.331); intra-session 0.109 (permutation p = 0.694).
- Reference ratios: Poof = 0.1535, 1 − Poof = 0.8465.

| source | events | ratios | frac. decreasing | sign p | median ratio | longest decreasing run |
|---|---|---|---|---|---|---|
| FRB20220912A | 324 | 268 | 0.500 | 1.000 | 1.002 | 5 |
| FRB20180916B | 104 | 95 | 0.495 | 1.000 | 1.005 | 4 |
| FRB20190303A | 32 | 29 | 0.483 | 1.000 | 1.137 | 3 |
| FRB20201124A | 32 | 27 | 0.444 | 0.701 | 1.030 | 2 |
| FRB20190117A | 19 | 10 | 0.600 | 0.754 | 0.587 | 3 |
| FRB20190417A | 18 | 15 | 0.600 | 0.607 | 0.765 | 3 |
| FRB20180814A | 17 | 16 | 0.438 | 0.804 | 1.028 | 2 |
| FRB20190208A | 17 | 14 | 0.500 | 1.000 | 1.026 | 3 |
| FRB20200929C | 17 | 10 | 0.500 | 1.000 | 0.949 | 3 |
| FRB20191106C | 16 | 14 | 0.571 | 0.791 | 0.891 | 3 |
| FRB20181119A | 15 | 13 | 0.538 | 1.000 | 0.995 | 2 |
| FRB20220529A | 14 | 11 | 0.545 | 1.000 | 0.747 | 3 |
| FRB20190212A | 11 | 8 | 0.125 | 0.070 | 1.530 | 1 |
| FRB20181030A | 9 | 8 | 0.375 | 0.727 | 1.272 | 2 |
| FRB20210601A | 9 | 7 | 0.429 | 1.000 | 1.212 | 1 |
| FRB20190804E | 8 | 7 | 0.714 | 0.453 | 0.745 | 3 |
| FRB20190907A | 8 | 7 | 0.571 | 1.000 | 0.910 | 2 |
| FRB20220505A | 8 | 5 | 0.200 | 0.375 | 1.254 | 1 |
| FRB20190915D | 7 | 6 | 0.333 | 0.688 | 1.400 | 1 |
| FRB20190929E | 7 | 6 | 0.500 | 1.000 | 1.005 | 2 |
| FRB20190905A | 6 | 5 | 0.400 | 1.000 | 2.872 | 1 |
| FRB20201221B | 6 | 5 | 0.400 | 1.000 | 1.501 | 1 |

Sub-bursts within one event:

- repeater: 165 multi-sub-burst events; median sub-burst separation 9.24 ms; peak frequency steps down in 230 of 272 pairs (0.846, sign p = 1.4e-32).
- nonrepeater: 138 multi-sub-burst events; median sub-burst separation 5.94 ms; peak frequency steps down in 117 of 181 pairs (0.646, sign p = 1.0e-04).
- Fisher exact, downward fraction differs between classes: p = 1.5e-06.

**Verdict on the FRB test.** Class differences are real and large in Catalog 2: repeaters are wider, narrower in band, more often multi-component, and have lower DM excess, matching Pleunis et al. 2021 for width and bandwidth. The damped-oscillation signature is not seen in burst fluences: consecutive fluence ratios decrease in 50% of pairs, the median ratio is about 1, and the correlation of consecutive ratios equals the −1/2 expected for independent bursts. The one sequential pattern that is strong is spectral: sub-burst peak frequency steps downward in 85% of repeater pairs (65% for non-repeaters). That is the known downward drift; it is a frequency slide, not an amplitude decay. FSOT's e·Poof puncture threshold separates its 37 curated rows but not Catalog 2, where nearly every event of either class lies above it. Not tested: FAST burst lists for FRB 20121102A and FRB 20201124A (VizieR/CDS and figshare were not reachable from the box).

## Sources

- **chime-cat2**: CHIME/FRB Collaboration, 'The Second CHIME/FRB Catalog of Fast Radio Bursts', arXiv:2601.09399 (2026); data release 20251231, CADC doi:10.11570/25.0066. https://www.chime-frb.ca/catalogs/catalog2 — 4,539 bursts · 5,045 rows; Repeating sources 83 (catalog page). Column subset committed at vendor/chime-frb/chimefrbcat2_subset.csv.gz, sha256 6917b07b…0b4c; original CSV sha256 5108ada7…7a48.
- **chime-cat1**: CHIME/FRB Collaboration, 'The First CHIME/FRB Fast Radio Burst Catalog', ApJS 257, 59 (2021), arXiv:2106.04352. https://arxiv.org/abs/2106.04352 — Catalog 1 bursts are included in Catalog 2 (catalog1_flag).
- **chime-rep2023**: CHIME/FRB Collaboration, 'CHIME/FRB Discovery of 25 Repeating Fast Radio Burst Sources', ApJ (2023), doi:10.3847/1538-4357/acc6c1. https://doi.org/10.3847/1538-4357/acc6c1 — Source-level table only in the machine-readable release: 'Its individual-burst machine-readable values are not reproduced in the paper text, so no burst-row JSON is claimed here.'
- **pleunis2021**: Z. Pleunis et al., 'Fast Radio Burst Morphology in the First CHIME/FRB Catalog', ApJ 923, 1 (2021), arXiv:2106.04356. https://arxiv.org/abs/2106.04356 — Repeating sources have larger widths and narrower bandwidths than apparent non-repeaters (Catalog 1).
- **fsot-frb-orifice**: FSOT-2.1-Lean data/frb_orifice_outgassing_benchmark.json at commit 1864f72 (Damian's FSOT repository). https://github.com/dappalumbo91/FSOT-2.1-Lean/blob/1864f72c64ef7a54c3bb9e931f397e68d57068f1/data/frb_orifice_outgassing_benchmark.json — source: 'BH→WH orifice (CONCEPTS C2): POOF outgassing, saloon-door vs paper-rip'; note 'E=width_ms×fluence vs e·POOF; saloon-door vs paper-rip'; threshold_e_poof 0.41720791573923177; classifier 37 of 37; policy 'repeater_is_post_poof', 'oneshot_is_single_rip'; repeater_width_class_ratio computed 5.0 vs Particle D_eff=5.
- **omni-lock8**: FSOT-Omni-Solver LOCK8 §8.3 hub dynamics (toe-data data/rules/FSOT-Omni-Solver.jsonl, id fsot_omni_solver.phase3_locked8_lock8_md.00025). https://github.com/dappalumbo91/toe-data — 'kappa = (POOF + SUCTION) A_BLEED: inter-scale coupling (bleed) coefficient.'
- **lacy2024**: M. Lacy et al., 'Constraints on Cosmological Coupling from the Accretion History of Supermassive Black Holes', ApJL 961, L33 (2024). https://iopscience.iop.org/article/10.3847/2041-8213/ad1b5f — 'Using an estimate of the local SMBH mass density of ≈1.0 × 10^6 M⊙ Mpc−1 [sic; Mpc−3] ... we constrain ... k, to lie in the range 0 < k ≲ 2'; 'if we adopt such a mass density at z = 0 of ≈7.4 × 10^6 M⊙ Mpc−1 [sic], this makes k = 3 viable'
- **planck2018-vi-table2**: Planck Collaboration, 'Planck 2018 results. VI. Cosmological parameters', A&A 641, A6 (2020), arXiv:1807.06209v4, Table 2. https://arxiv.org/pdf/1807.06209v4 — TT,TE,EE+lowE+lensing: Ωb h² 0.02237 ± 0.00015, Ωc h² 0.1200 ± 0.0012, z* 1089.92, r* 144.43 Mpc, 100θ* 1.04110 ± 0.00031; T0 = 2.7255 K; N_eff = 3.046, one 0.06 eV neutrino. +BAO: H0 67.66 ± 0.42.
