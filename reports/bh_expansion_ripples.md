# FRB tears and flaps as gravitational-wave ripples, and the sub-burst damping test (hypothesis test)

**Status:** HYPOTHESIS TEST / PROPOSAL awaiting Damian's review (report-only; nothing stored, engine/freezes/rules untouched).

Data: `vendor/chime-frb/chimefrbcat2_subset.csv.gz` (sha256 `6917b07bd48ebb7c8854d24f54609b6c6330bdbc53e79aa3e4eb4cee17d10b4c`), CHIME/FRB Catalog 2, arXiv:2601.09399; selection as in reports/bh_expansion_followup.md.

## 1. Published GW limits for FRBs

| search | FRBs | printed result |
|---|---|---|
| LVK O3a × CHIME/FRB (ApJ 955, 155; arXiv:2203.12038) | 22 modelled (BNS/NSBH), 40 generic incl. 11 repeater bursts | no significant association; E_GW limits 10^51–10^57 erg over 70–3560 Hz; best 2.5×10^50 erg (FRB 20190425A, SG 70 Hz, D_L ≥ 12.6 Mpc); WNB 4.8–470×10^50 erg (same FRB); DS2P 5.8–6.4×10^54 erg (FRB 20190531B); repeater best 5.83–5.98×10^55 erg (FRB 20190825A, SG 1600 Hz, 148 Mpc); 'No event can be fully excluded' |
| same, FRB 20200120E (M81, 3.6 Mpc, repeater) | 1 | H1 only → RAVEN coincidence only, nothing significant, no energy limit |
| LVK O3 magnetar bursts (ApJ 966, 137, 2024; arXiv:2210.10931) | SGR 1935+2154 X-ray bursts (not FRB 200428 itself) | h_rss ≤ 3.6×10^-23 at 100 Hz; E_GW ≤ 1.5×10^44 erg; lowest E_GW/E_EM ratio 4.5×10^3 (published ApJ values) |
| LVK O4a all-sky bursts (LIGO-P2400601) | untriggered | strain sensitivity 2–10× better than O3; h_rss50 6×10^-23 (235 Hz Q=9, WNB 100–250 Hz) to 1.7×10^-22 (1304 Hz) |
| O3b, O4 FRB-triggered searches | — | none published that I could find (searched 9 Dec 2026); O3a remains the only LVK FRB-targeted paper |
| GW190425 ↔ FRB 20190425A (Moroianu+ 2023, Nat. Astron. 7, 579) | 1 | 2.8σ chance-coincidence claim, 2.5 h delay |
| critiques: Bhardwaj+ arXiv:2306.00948; Magaña Hernandez+ arXiv:2404.02496; Smartt+ arXiv:2309.11340 | | viewing angle p(θv>30°)≈99.99% vs on-axis needed for the FRB; odds O(5); prompt collapse favoured; no kilonova in UGC 10667 (141 Mpc) → association disfavoured |

Repeaters vs non-repeaters: O3a gives per-FRB limits for both; its repeater limits are weaker because the analysed repeaters were farther (≈148 Mpc) and the targeted model was a 1600 Hz f-mode.

## 2. What FSOT fixes for a tear and a flap

- fsot_compute.py defines no gravitational-wave quantity, no FRB energy fraction and no radiation efficiency; its FRB content is the orifice/outgassing panel (e·Poof threshold on width_ms × fluence). So the GW energy fraction ε = E_GW/E_radio is FREE.
- What the data fix (not FSOT): the timescales. A tear lasts one burst width; a flap repeats at the sub-burst spacing.

| class | events with D_L | median D_L (Mpc) | nearest-10% median D_L | median E_radio (erg) | median width (ms) | f_tear = 1/w (Hz) | median sub-burst gap (ms) | f_flap = 1/gap (Hz) |
|---|---|---|---|---|---|---|---|---|
| repeater | 516 | 1070 | 23 | 6.23e+38 | 8.85 | 113 | 8.611 | 116 |
| nonrepeater | 2902 | 2872 | 372 | 5.53e+39 | 3.93 | 254 | 5.575 | 179 |

- Waveform readings. Tear: one pulse, h(t) ∝ exp(−t²/2w²), band ≈ 1/w. Flap: ringdown h(t) = h₀ e^(−t/τ) sin(2πf t), f = 1/gap, τ = gap/ln(1/r), Q = πfτ = π/ln(1/r), where r is the amplitude ratio from one flap to the next.
- If r = Poof: Q = 1.68 (dies in about two cycles). If r = 1 − Poof: Q = 18.9. Neither is fixed by the engine; Section 4 tests r against the data.
- Distances come from DM excess (NE2001) through the mean Macquart relation with stated assumptions (f_d 0.844, halo 50, host 50 pc cm⁻³). Host 0 → median non-repeater D_L 3136 Mpc; host 150 → 2721 Mpc.

## 3. Excluded or testable? (ε = E_GW/E_radio is free)

| signal | O4a row used (type, f0, Q, h_rss50) | sample | D_L (Mpc) | E_GW needed (erg) | E_GW (M⊙c²) | ε needed |
|---|---|---|---|---|---|---|
| tear (non-repeater) | SG 235 Hz Q=9 6.0e-23 | class median | 2872 | 2.49e+55 | 1.39e+01 | 4.50e+15 |
| tear (non-repeater) | SG 235 Hz Q=9 6.0e-23 | nearest 10pct | 372 | 4.17e+53 | 2.33e-01 | 4.27e+15 |
| flap (repeater), r = Poof | SG 70 Hz Q=3 1.4e-22 | class median | 1070 | 1.67e+54 | 9.34e-01 | 2.68e+15 |
| flap (repeater), r = Poof | SG 70 Hz Q=3 1.4e-22 | nearest 10pct | 23 | 7.81e+50 | 4.37e-04 | 2.61e+15 |
| flap (repeater), r = 1 - Poof | SG 235 Hz Q=9 6.0e-23 | class median | 1070 | 3.46e+54 | 1.93e+00 | 5.54e+15 |
| flap (repeater), r = 1 - Poof | SG 235 Hz Q=9 6.0e-23 | nearest 10pct | 23 | 1.62e+51 | 9.05e-04 | 5.41e+15 |

- FRB 20190425A: Catalog 2 fluence 33.268 Jy ms over 400 MHz → E_radio 2.53e+36 erg at O3a's 12.6 Mpc lower bound; the O3a 70 Hz limit 2.5×10^50 erg therefore only excludes ε > 9.88e+13 for that event.
- M81 repeater FRB 20200120E (3.6 Mpc): an O4a-class search at 235 Hz would need E_GW ≈ 3.91e+49 erg.
- LISA (0.1 mHz–1 Hz) and pulsar timing arrays (nHz) cannot see millisecond tears or flaps: those sit at 10²–10³ Hz. The only slow 'flap' clock in FRBs is repeater activity, e.g. FRB 20180916B's 16.35 d period ↔ 7.1×10⁻⁷ Hz, which falls in the gap between PTA and LISA bands.

## 4. Sub-burst damping inside one event

- Energy per sub-burst is not in Catalog 2: in all 340 multi-component events, fluence differs between sub-burst rows in 0. So the energy-ratio test cannot be run on free, small CHIME data. FAST/Arecibo per-component tables were not reachable (VizieR/CDS and figshare fetches failed from the box). The test is run on what Catalog 2 does give per sub-burst: intrinsic width, peak frequency and arrival time (gaps).

| class | quantity | events | pairs | median ratio next/previous | 95% CI (event bootstrap) | IQR | frac decreasing | sign p | Poof / 1−Poof / 1 inside CI | within/total var (fixed-ratio p) |
|---|---|---|---|---|---|---|---|---|---|---|
| repeater | width_fitb (intrinsic sub-burst width) | 165 | 274 | 0.992 | 0.912–1.081 | 0.56–1.69 | 0.507 | 0.856 | 1 (no change) | 1.41 (p 1.000) |
| repeater | peak frequency | 165 | 274 | 0.942 | 0.932–0.952 | 0.90–0.97 | 0.846 | 1.4e-32 | none | 1.08 (p 0.806) |
| repeater | gap between sub-bursts | 66 | 101 | 0.983 | 0.879–1.176 | 0.63–2.05 | 0.515 | 0.842 | 1 (no change) | 1.51 (p 1.000) |
| nonrepeater | width_fitb (intrinsic sub-burst width) | 138 | 185 | 1.436 | 1.329–1.758 | 0.66–2.87 | 0.389 | 0.003 | none | 1.20 (p 0.945) |
| nonrepeater | peak frequency | 138 | 185 | 0.977 | 0.968–0.994 | 0.92–1.03 | 0.646 | 1.0e-04 | none | 1.39 (p 0.999) |
| nonrepeater | gap between sub-bursts | 31 | 46 | 1.047 | 0.880–1.322 | 0.75–1.54 | 0.500 | 1.000 | 1 (no change) | 0.99 (p 0.459) |

## Verdict

Published limits: one FRB-targeted LVK search exists (O3a, 40 CHIME FRBs, 11 of them repeater bursts). It found nothing; its best limit is 2.5×10^50 erg (FRB 20190425A, 70 Hz), repeater limits are near 6×10^55 erg, and it excludes no model. I found no published O3b or O4 FRB-triggered search. O4a's all-sky search is 2–10× more sensitive in strain than O3. The GW190425–FRB 20190425A pairing (2.8σ) is disfavoured by three later analyses. FSOT's ripple: the engine fixes no GW energy fraction, so ε = E_GW/E_radio is free. The data fix the band: tears near 1/width ≈ 250 Hz (non-repeaters) and flaps near 1/gap ≈ 120 Hz (repeaters), both in the LIGO band and far outside LISA and PTA bands. A Poof damping reading gives Q ≈ 1.7 (r = Poof) or Q ≈ 19 (r = 1 − Poof). Because radio energy and GW reach both scale as distance², the ε an O4a-class search needs is almost the same for near and far events: about 3–6×10^15 times the isotropic radio energy (about 1–14 M⊙c² at the class-median distances). O3a already excludes only ε ≳ 10^14 for FRB 20190425A at its lower-bound distance. Any ε below ~10^14 is untested, and below ~10^15 is out of reach of O4. In plain terms: a ripple that carries energy comparable to the radio burst, or even a billion times more, is invisible to LIGO, so the idea is neither excluded nor testable unless FSOT supplies a much larger ε or a total burst energy (radio efficiency) that is far above the radio energy. Sub-burst damping: the energy test cannot be run, because Catalog 2 gives one fluence per event (0 of 340 multi-component events have per-sub-burst fluence). On the per-sub-burst quantities it does give: widths and gaps in repeaters show no consistent shrink (median next/previous 0.99 and 0.98, CIs include 1, sign tests p ≈ 0.85), and there is no fixed ratio per event (within-event spread is no smaller than shuffled). Peak frequency does step down by a steady-looking 0.942 (95% CI 0.932–0.952) in repeaters, 85% of pairs downward; that excludes both Poof (0.1535) and 1 − Poof (0.8465) and is the known sad-trombone drift. Null on damping, null on Poof.

## Sources

- **lvk-o3a-frb**: LIGO, Virgo and KAGRA Collaborations (R. Abbott et al.), 'Search for Gravitational Waves Associated with Fast Radio Bursts Detected by CHIME/FRB During the LIGO-Virgo Observing Run O3a', ApJ 955, 155 (2023), arXiv:2203.12038. <https://arxiv.org/abs/2203.12038>. Printed: Abstract: 'Triggers from 22 FRBs were analyzed with a search that targets compact binary coalescences ... A targeted search for generic gravitational-wave transients was conducted on 40 FRBs. We find no significant evidence ... values of order 10^51-10^57 erg ... central gravitational wave frequencies in the range 70-3560 Hz.' Sec. 5.5: 'For SG models, the most constraining estimate was 2.5 × 10^50 erg for the 70 Hz SG-A model and for the highest frequency model considered, SG-H at 1995 Hz, the upper limit was 7.9 × 10^54 erg. These values were obtained for the closest inferred burst in the sample, FRB 20190425A. The same burst yielded upper limit values in the range 4.8 − 470 × 10^50 erg for the WNB model. The DS2P model gave the best constraints, 5.8 − 6.4 × 10^54 erg, for FRB 20190531B.' Repeaters: 'A subset of 11 of the FRBs ... have been' repeaters (FRB 20180916B 7 events, FRB 20180814A 2, FRB 20190303A 2); 'The SG injection centered at 1600 Hz ... recovered 90% of the time at hrss = 2.62 × 10^−22. The distance to this event is 148.1 Mpc to 149.9 Mpc. This corresponds to an energy upper limit range of 5.83 × 10^55 erg to 5.98 × 10^55 erg' (FRB 20190825A). Eq. (5): E_GW = (2π²c³/5G) D_L² f0² h_rss² (Sutton 2013). FRB 20190425A distance: 'median distance of 133 Mpc and a range [13–386] Mpc at 90% confidence'; Table 4 lower bound 12.6 Mpc. FRB 20200120E (M81, 3.6 Mpc): only H1 data, RAVEN coincidence search only, no significant coincidence. 'No event can be fully excluded from any of the models we have considered'.
- **lvk-o3-magnetar**: LIGO, Virgo and KAGRA Collaborations (R. Abbott et al.), 'Search for gravitational-wave transients associated with magnetar bursts in Advanced LIGO and Advanced Virgo data from the third observing run', arXiv:2210.10931 (ApJ 2024). <https://arxiv.org/abs/2210.10931>. Printed: 'We place upper limits on the rms of the integrated incident gravitational-wave strain that reach 3.6 × 10^-23 /√Hz at 100 Hz for the short-duration search ... we derive upper limits on the emitted gravitational-wave energy of 1.5 × 10^44 erg ... for SGR 1935+2154 ... The lowest of these ratios [E_GW/E_EM] is 4.5 × 10^3.' (Published ApJ 966, 137 (2024) abstract, doi:10.3847/1538-4357/ad27d3, LIGO-P2100387-v12; supersedes the arXiv v1 abstract, see reports/discarded.jsonl. X-ray/gamma bursts of the FRB 200428 magnetar during O3; FRB 200428 itself, 28 Apr 2020, is after O3 ended.)
- **lvk-o4a-allsky-burst**: LIGO, Virgo and KAGRA Collaborations, 'All-sky search for short gravitational-wave bursts in the first part of the fourth LIGO-Virgo-KAGRA observing run', LIGO-P2400601 (submitted to PRD Aug 2025); data files LIGO-P2500636. <https://dcc.ligo.org/LIGO-P2400601/public>. Printed: 'we find improvements over previous searches by factors of 2 to 10 in terms of sensitivity to strain amplitude'. Table I h_rss50 (best pipeline, false-alarm rate 1/100 yr): SG f0=70 Hz Q=3 1.4e-22; SG 235 Hz Q=9 6e-23; SG 235 Hz Q=100 9e-23; SG 554 Hz Q=9 9e-23; SG 849 Hz Q=3 1.4e-22; SG 1304 Hz Q=9 1.7e-22; WNB 100 Hz 6e-23; WNB 250 Hz 6e-23; WNB 750 Hz 8e-23. All-sky (untriggered) values; an FRB-triggered search would be more sensitive.
- **moroianu2023**: A. Moroianu et al., 'An assessment of the association between a fast radio burst and binary neutron star merger', Nature Astronomy 7, 579-589 (2023), doi:10.1038/s41550-023-01917-x. <https://www.nature.com/articles/s41550-023-01917-x>. Printed: 'The FRB is located within the gravitational wave sky localization area, occurred 2.5 h after the gravitational wave event ... The chance probability ... is estimated to be 0.0052 (2.8σ).'
- **bhardwaj2023-bns**: M. Bhardwaj, A. Palmese, I. Magaña Hernandez, V. D'Emilio et al., 'Challenges for Fast Radio Bursts as Multi-Messenger Sources from Binary Neutron Star Mergers', arXiv:2306.00948. <https://arxiv.org/abs/2306.00948>. Printed: 'the GW data strongly support a highly off-axis configuration, with a probability ... p(θv > 30°) to be ≈99.99% ... Hence, we conclude that GW190425 is not related to FRB20190425A.'
- **maganahernandez2024**: I. Magaña Hernandez, V. D'Emilio, S. Morisaki, M. Bhardwaj et al., 'On the association of GW190425 with its potential electromagnetic counterpart FRB 20190425A', arXiv:2404.02496 (LIGO-P2100449). <https://arxiv.org/abs/2404.02496>. Printed: 'the odds for a coincident association are O(5) ... m_total = 3.42 (+0.34 −0.11) M⊙, leading to an increase on the probability of prompt collapse ... the association between GW190425 and FRB 20190425A is disfavoured'.
- **smartt2023**: S. J. Smartt et al., 'GW190425: Pan-STARRS and ATLAS coverage of the skymap and limits on optical emission associated with FRB190425', arXiv:2309.11340. <https://arxiv.org/abs/2309.11340>. Printed: 'UGC 10667 at a distance of 141 +/- 10 Mpc ... magnetar enhanced kilonova emission is ruled out by optical upper limits. The lack of detected optical emission ... disfavours, but does not disprove, the FRB-GW link'.
- **macquart2020**: J.-P. Macquart et al., 'A census of baryons in the Universe from localized fast radio bursts', Nature 581, 391 (2020), arXiv:2005.13161. <https://arxiv.org/abs/2005.13161>. Printed: Mean cosmic DM-redshift relation <DM_cosmic>(z) used for distances (form only; the adopted f_d, halo and host values below are this module's stated assumptions).
- **chime-r3-period**: CHIME/FRB Collaboration, 'Periodic activity from a fast radio burst source', Nature 582, 351 (2020), arXiv:2001.10275. <https://arxiv.org/abs/2001.10275>. Printed: FRB 20180916B activity period '16.35 ± 0.18 day'.
- **lisa-l3**: P. Amaro-Seoane et al., 'Laser Interferometer Space Antenna' (LISA L3 mission proposal), arXiv:1702.00786. <https://arxiv.org/abs/1702.00786>. Printed: LISA measurement band 0.1 mHz to 1 Hz.
- **nanograv15**: G. Agazie et al. (NANOGrav), 'The NANOGrav 15 yr Data Set: Evidence for a Gravitational-wave Background', ApJL 951, L8 (2023), arXiv:2306.16213. <https://arxiv.org/abs/2306.16213>. Printed: PTA band is nanohertz (lowest frequency 1/T for T ≈ 15 yr ≈ 2 nHz).
