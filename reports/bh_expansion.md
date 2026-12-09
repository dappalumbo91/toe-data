# Black-hole energy feeding expansion: H0 per probe (hypothesis test)

**Status:** HYPOTHESIS TEST / PROPOSAL awaiting Damian's review (report-only; nothing stored, engine/freezes/rules untouched). Every number below is a hypothesis test and proposal awaiting Damian's review; nothing is stored as a prediction.

**Hypothesis.** Damian (Dec 9, 2026): energy falling into black holes changes form and is distributed into the expansion; that is why H0 depends on the observable and the tool.

## Verdict

- Derived (no free parameter): with the measured star-formation history, a published IMF and every star above 20 M⊙ turned entirely into vacuum energy (an upper bound), black holes supply about 2% of dark energy and raise the true H0 by about 0.06 km/s/Mpc. That is 1% of the observed local-minus-CMB gap of 6.1. The hypothesis in this form does not explain the Hubble tension.
- Ordering: in the all-dark-energy fit the predicted order is local > lensing > BAO+CMB > BAO+BBN > CMB, the observed order except that DESI's BAO+BBN (68.51) sits above its BAO+CMB (68.17). The reason is the one Damian gave: the CMB-ΛCDM inference never sees energy that appeared after z ≈ 20, while local probes measure today's rate. In the derived case the shifts (≤ 0.1 km/s/Mpc) are smaller than the probe pipelines' own ±0.15 offsets, so no ordering is predicted there.
- If Ξ is instead FIT so black holes are all of dark energy (Croker et al. 2024's assumption), the true H0 is 70.4-70.7, BAO+BBN comes out 68.1-68.2 (DESI 68.51 ± 0.58), lensing 70.3-70.6 and CCHP TRGB is matched, but it needs 52-56× the IMF ceiling and consumes 53-56% of all baryons, leaving Ω_b h70 ≈ 0.020-0.021, below Macquart et al.'s 95% range (0.026-0.072), and the local ladder (H0DN 73.50 ± 0.81) is still missed by 3.6-3.9σ.
- Reaching SH0ES (73.04) needs Ξ ≈ 7.5 (≈100× the IMF ceiling), 98% of baryons converted and a negative leftover Λ; H0DN's 73.50 would need more baryons than exist. Energy conservation therefore caps how much of the tension black-hole conversion can carry.
- w0/wa: the derived bound is indistinguishable from ΛCDM (w0 ≈ −1.000, wa ≈ −0.007). The all-dark-energy fit gives wa ≈ −0.42 to −0.48 (the sign DESI prefers) but w0 ≈ −0.98 to −0.99, still 2.6-4.2σ from the DESI+CMB+SN w0 values.
- Direction: the model predicts isotropy. Pantheon+ Hubble-flow SNe show no significant dipole here (0.85% ± 1.19%), consistent with that; the cluster anisotropy of Migkas et al. (9%) is far above the ½·Ω_BH ≈ 0.7% ceiling of the derived case, so if real it is not this mechanism.
- FSOT: read as the true expansion rate, FSOT's H0 leaf (68.445) needs black holes to supply ~40% of dark energy (Ξ ≈ 1.47, 20× the IMF ceiling, 19% of baryons converted). The model says the CMB-ΛCDM inference stays at Planck's value whatever the true rate is, so to use this mechanism FSOT's single H0 leaf would have to be split into a true rate and a CMB-inferred rate.

## Literature (what is established, proposed, contested)

- **Established.** Black holes exist across ~10 decades of mass; Kerr fits short-timescale data. The cosmic star-formation rate density is measured to z ~ 8 (MD14, MF17). Energy-momentum is covariantly conserved; an exchange term between species is standard (interacting dark-sector models). Supermassive black holes hold only ~10^6 M⊙ Mpc⁻³ (Lacy et al. 2024). [md14, mf17, lacy2024]
- **Proposed.** Croker & Weiner (2019): bound relativistic material contributes to Friedmann's equations with its pressure; vacuum-interior black holes act as a dark-energy species. Farrah et al. (2023): SMBHs in red ellipticals grew by k = 3.11 +1.19 −1.33 (90%), k = 0 excluded at 99.98%; with k = 3 black holes from star formation could give Ω_Λ (with a free high-z SFRD slope, Pop III IMF and accretion). Croker et al. (2024): fit Ξ = 1.39 to DESI DR1 BAO+BBN assuming all dark energy is black holes, H0 = 69.94 ± 0.81, 30% of baryons consumed. Ahlen et al. (2025): the same conversion relaxes DESI DR2's neutrino-mass bound. [croker-weiner2019, farrah2023, croker2024, ahlen2025]
- **Contested.** Andrae & El-Badry (2023): with k = 3 Gaia BH1/BH2 would have formed below 2.2 M⊙ (combined probability both above the TOV limit 6.9%). Rodriguez (2023): NGC 3201 black holes and missing IMBHs disfavour k = 3. Amendola et al. (2024): LVK mergers give k < 2.1 (2σ, log-uniform delays) or k < 1.1 (CCBH-corrected). Lacy et al. (2024): SMBH accretion history gives 0 < k ≲ 2 unless the GWB-based SMBH density (7.4e6) is adopted. Lei et al. (2024): JWST AGN in early-type hosts give k = −0.03 ± 1.334 (68%), >2σ from k = 3. [andrae-elbadry2023, rodriguez2023, amendola2024, lacy2024, lei2024]
- **Direction.** Migkas et al. (2021): apparent 9% H0 variation toward (l, b) ∼ (280°, −15°), >5σ, possibly a ∼900 km/s bulk flow. Sorrenti et al. (2023): the Pantheon+ dipole amplitude roughly matches the CMB dipole but its direction differs at slightly more than 3σ; not significant for z_cut ≳ 0.05. [migkas2021, sorrenti2023]

## Equations

- Continuity with exchange (energy conserved, form changes): ρ̇_b + 3Hρ_b = −Q, ρ̇_X + 3H(1+w)ρ_X = +Q, Q = Ξ ψ(t) a^−3
- Vacuum-like new form w = −1 ⇔ black-hole mass ∝ a^k with k = −3w = 3 (Farrah et al. 2023 fn. 3; Croker et al. 2024 eq. 7)
- ρ_BH(z) = Ξ ∫_z^{z_form} ψ(z') (1+z')³ dt',  Δρ_b,comoving(z) = −Ξ ∫_z^{z_form} ψ dt',  dt = dz/((1+z)H)
- H²(z) = (8πG/3)[ρ_b,early(1+z)³ − Δρ_b(z)(1+z)³ + ρ_c + ρ_γ + ρ_ν + ρ_BH(z) + ρ_Λ,res], flat
- h is set by the CMB acoustic angle with early physics untouched: D_M(z*) = r*/θ* (Planck 2018 printed r*, θ*)
- Ξ_IMF bound = ∫_{20}^{100} m φ(m) dm / ∫_{0.1}^{100} m φ(m) dm (all mass of every star above 20 M⊙ converted)
- Each probe's reported H0 = that probe's standard flat-ΛCDM (or kinematic) fit applied to the model's observables

## Is the coupling derived or free?

- **k (how the converted energy dilutes): derived.** Energy conservation plus 'the new form is vacuum energy (w = −1)' gives k = 3 exactly. Any other form would dilute (k = −3w < 3) and feed expansion less, so w = −1 is the strongest case.
- **Ξ (how much mass becomes black hole per unit of star formation): not fixed by energy conservation.** Its physical ceiling for stellar collapse is the IMF mass fraction above 20 M⊙ (whole star converted, no ejecta): MD14 (Salpeter): 0.0740, MF17 (Kroupa): 0.1166. Taking every star above 8 M⊙ (an over-generous ceiling) gives MD14 (Salpeter): 0.1390, MF17 (Kroupa): 0.2130.
- Croker et al. 2024 instead **fit** Ξ = 1.39 to DESI BAO assuming black holes are all of dark energy. The 'all of dark energy' rows below do the same with θ*, and are labelled FIT.

Star-formation inputs (Planck background): MD14 (Salpeter): ∫ψdt = 8.059e+08, ∫ψ(1+z)³dt = 2.448e+10 M⊙ Mpc⁻³; MF17 (Kroupa): ∫ψdt = 5.727e+08, ∫ψ(1+z)³dt = 1.671e+10 M⊙ Mpc⁻³

Supermassive black holes (accretion history ∝ SFRD, MD14 Fig. 15), local mass densities from Lacy et al. 2024: MD14 (Salpeter): Ω_DE = 2.41e-04 (1.0e6 M⊙/Mpc³) or 1.79e-03 (7.4e6); MF17 (Kroupa): Ω_DE = 2.32e-04 (1.0e6 M⊙/Mpc³) or 1.71e-03 (7.4e6) — negligible.

## Scenarios

| scenario | kind | Ξ | Ξ / IMF bound | true H0 | Ω_BH | BH share of DE | baryons left | Ω_b h70 today | CPL w0 | CPL wa |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ΛCDM (no black-hole energy) | baseline | 0.0000 | 0.0 | 67.356 | 0.0000 | 0.0% | 100.0% | 0.0474 | -1.0000 | +0.0000 |
| Ξ = IMF bound, MD14 (Salpeter) | derived (upper bound) | 0.0740 | 1.0 | 67.410 | 0.0144 | 2.1% | 99.0% | 0.0470 | -1.0001 | -0.0063 |
| Ξ = IMF bound, MF17 (Kroupa) | derived (upper bound) | 0.1166 | 1.0 | 67.419 | 0.0155 | 2.3% | 98.9% | 0.0469 | -1.0000 | -0.0077 |
| Ξ fitted so black holes are all of dark energy, MD14 (Salpeter) | FIT (1 parameter, to θ*) | 4.1063 | 55.5 | 70.421 | 0.7357 | 100.0% | 46.5% | 0.0211 | -0.9897 | -0.4226 |
| Ξ fitted so black holes are all of dark energy, MF17 (Kroupa) | FIT (1 parameter, to θ*) | 6.0784 | 52.1 | 70.693 | 0.7390 | 100.0% | 43.7% | 0.0197 | -0.9821 | -0.4849 |

Baryon census check: Macquart et al. 2020 print Ω_b = 0.051 +0.021 −0.025 h70⁻¹ (95% confidence), so a surviving Ω_b h70 below 0.026 is outside their 95% range.

z_form sensitivity (MD14 bound): z_form 10: H0 67.410, z_form 20: H0 67.410, z_form 30: H0 67.410

## Probe code validated on the real data first

| probe | code on real data | printed |
|---|---|---|
| bao_bbn | H0 68.57, Ω_m 0.2971 | H0 68.51, Ω_m 0.2977 |
| bao_bbn_theta | H0 68.51, Ω_m 0.2955 | H0 68.45, Ω_m 0.2967 |
| bao_cmb | H0 68.29, Ω_m 0.3012 | H0 68.17, Ω_m 0.3027 |
| local_ladder | H0 73.21 | H0 73.04 |
| cmb | H0 67.36 | H0 67.36 |

## Predicted H0 per probe

| probe | how it is analysed | ΛCDM (no black-hole energy) | Ξ = IMF bound, MD14 (Salpeter) | Ξ = IMF bound, MF17 (Kroupa) | Ξ fitted so black holes are all of dark energy, MD14 (Salpeter) | Ξ fitted so black holes are all of dark energy, MF17 (Kroupa) |
|---|---|---:|---:|---:|---:|---:|
| H0_true | the model expansion rate today | 67.36 | 67.41 | 67.42 | 70.42 | 70.69 |
| cmb | flat-ΛCDM fit to the acoustic angle θ* with Planck ω_b, ω_c (z ≈ 1090) | 67.36 | 67.36 | 67.36 | 67.36 | 67.36 |
| bao_bbn | flat-ΛCDM fit of (Ω_m, H0) to DESI DR2 BAO, ω_b from BBN (0.02218), z 0.3-2.3 | 67.21 | 67.22 | 67.23 | 68.06 | 68.15 |
| bao_bbn_theta | as bao_bbn plus θ* | 67.21 | 67.23 | 67.23 | 68.62 | 68.77 |
| bao_cmb | flat-ΛCDM fit of (ω_c, H0) to DESI DR2 BAO + θ* + Planck ω_c prior (an approximation of the full CMB likelihood) | 67.36 | 67.37 | 67.38 | 68.37 | 68.48 |
| lensing | flat-ΛCDM time-delay distance, Ω_m from a supernova shape fit; range over 9 lens/source redshift pairs | 67.35 (67.35-67.36) | 67.41 (67.40-67.41) | 67.42 (67.41-67.42) | 70.29 (70.17-70.37) | 70.56 (70.44-70.64) |
| local_ladder | kinematic Hubble-flow fit (q0 = −0.55, j0 = 1) at the Pantheon+SH0ES Hubble-flow redshifts (z 0.023-0.15) | 67.40 | 67.45 | 67.46 | 70.32 | 70.58 |
| masers | kinematic fit at z 0.01-0.035 (maser galaxy range) | 67.37 | 67.43 | 67.44 | 70.38 | 70.65 |
| siren | kinematic fit at z = 0.01 | 67.36 | 67.42 | 67.43 | 70.40 | 70.67 |

## Against every H0 row (z = (prediction − value)/(printed error on the side facing the prediction); components printed separately are scored separately)

| row | ledger | probe | measured | FSOT leaf z | ΛCDM (no black-hole energy): pred (z) | Ξ = IMF bound, MD14 (Salpeter): pred (z) | Ξ = IMF bound, MF17 (Kroupa): pred (z) | Ξ fitted so black holes are all of dark energy, MD14 (Salpeter): pred (z) | Ξ fitted so black holes are all of dark energy, MF17 (Kroupa): pred (z) |
|---|---|---|---|---|---|---|---|---|---|
| #408 planck_2018_lcdm | yes | cmb | 67.36 ± 0.54 km s^-1 Mpc^-1 | 68pct: +2.01 | 67.36 (-0.01) | 67.36 (-0.01) | 67.36 (-0.01) | 67.36 (-0.01) | 67.36 (-0.01) |
| #409 h0dn_2026_local | yes | local_ladder | 73.50 ± 0.81 km s^-1 Mpc^-1 | 68pct: -6.24 | 67.40 (-7.53) | 67.45 (-7.47) | 67.46 (-7.46) | 70.32 (-3.93) | 70.58 (-3.60) |
| #410 h0dn_quoted_early | yes | cmb | 67.24 ± 0.35 km s^-1 Mpc^-1 | 68pct: +3.44 | 67.36 (+0.33) | 67.36 (+0.33) | 67.36 (+0.33) | 67.36 (+0.33) | 67.36 (+0.33) |
| #411 desi_dr2_bbn_bao | yes | bao_bbn | 68.51 ± 0.58 km s^-1 Mpc^-1 | 68pct: -0.11 | 67.21 (-2.25) | 67.22 (-2.22) | 67.23 (-2.22) | 68.06 (-0.78) | 68.15 (-0.62) |
| #438 planck_2018_lensing_bao | yes | bao_bbn | 67.9 +1.2 −1.3 km s^-1 Mpc^-1 | 68pct: +0.45 | 67.21 (-0.53) | 67.22 (-0.52) | 67.23 (-0.52) | 68.06 (+0.13) | 68.15 (+0.21) |
| #5574 tdcosmo_2025_flat_lcdm | yes | lensing | 71.6 +3.9 −3.3 km s^-1 Mpc^-1 | 68pct: -0.96 | 67.35 (-1.29) | 67.41 (-1.27) | 67.42 (-1.27) | 70.29 (-0.40) | 70.56 (-0.31) |
| #5575 h0licow_xiii_2020_flat_lcdm | yes | lensing | 73.3 +1.7 −1.8 km s^-1 Mpc^-1 | 68pct: -2.70 | 67.35 (-3.30) | 67.41 (-3.27) | 67.42 (-3.27) | 70.29 (-1.67) | 70.56 (-1.52) |
| #5576 mcp_2020_fiducial | yes | masers | 73.9 ± 3.0 km s^-1 Mpc^-1 | 68pct: -1.82 | 67.37 (-2.18) | 67.43 (-2.16) | 67.44 (-2.15) | 70.38 (-1.17) | 70.65 (-1.08) |
| #5577 gw170817_bright_siren | yes | siren | 70.0 +12.0 −8.0 km s^-1 Mpc^-1 | 68.3pct_credible: -0.19 | 67.36 (-0.33) | 67.42 (-0.32) | 67.43 (-0.32) | 70.40 (+0.03) | 70.67 (+0.06) |
| #5578 gwtc3_spectral_with_gw170817 | yes | siren | 68 +12 −8 km s^-1 Mpc^-1 | 68pct_credible: +0.04 | 67.36 (-0.08) | 67.42 (-0.07) | 67.43 (-0.07) | 70.40 (+0.20) | 70.67 (+0.22) |
| #5579 gwtc3_galaxy_catalog_gladeplus | yes | siren | 68 +8 −6 km s^-1 Mpc^-1 | 68pct_credible: +0.06 | 67.36 (-0.11) | 67.42 (-0.10) | 67.43 (-0.10) | 70.40 (+0.30) | 70.67 (+0.33) |
| DESI DR2 eq. (20), DESI+BBN+θ* | context | bao_bbn_theta | 68.45 ± 0.47 (68% credible) | 68% credible: -0.01 | 67.21 (-2.65) | 67.23 (-2.59) | 67.23 (-2.59) | 68.62 (+0.35) | 68.77 (+0.68) |
| DESI DR2 eq. (21), DESI+CMB | context | bao_cmb | 68.17 ± 0.28 (68% credible) | 68% credible: +0.98 | 67.36 (-2.91) | 67.37 (-2.84) | 67.38 (-2.83) | 68.37 (+0.71) | 68.48 (+1.10) |
| Planck 2018 VI Table 2, +BAO | context | bao_cmb | 67.66 ± 0.42 (68%) | 68%: +1.87 | 67.36 (-0.72) | 67.37 (-0.68) | 67.38 (-0.67) | 68.37 (+1.69) | 68.48 (+1.95) |
| SH0ES (Riess et al. 2022) | context | local_ladder | 73.04 ± 1.04 (total incl. systematics) | total incl. systematics: -4.42 | 67.40 (-5.43) | 67.45 (-5.38) | 67.46 (-5.37) | 70.32 (-2.62) | 70.58 (-2.36) |
| CCHP TRGB HST+JWST (Freedman et al. 2025) | context | local_ladder | 70.39 ± 1.22 (stat) ± 1.33 (sys) ± 0.7 (σ_SN) | stat: -1.59, sys: -1.46, σ_SN: -2.78 | 67.40 (-2.45, -2.25, -4.28) | 67.45 (-2.41, -2.21, -4.20) | 67.46 (-2.40, -2.21, -4.19) | 70.32 (-0.06, -0.05, -0.10) | 70.58 (+0.16, +0.14, +0.28) |
| CCHP TRGB JWST only | context | local_ladder | 68.81 ± 1.79 (stat) ± 1.32 (sys) | stat: -0.20, sys: -0.28 | 67.40 (-0.79, -1.07) | 67.45 (-0.76, -1.03) | 67.46 (-0.76, -1.03) | 70.32 (+0.84, +1.14) | 70.58 (+0.99, +1.34) |
| CCHP JAGB JWST only | context | local_ladder | 67.8 ± 2.17 (stat) ± 1.64 (sys) | stat: +0.30, sys: +0.39 | 67.40 (-0.19, -0.25) | 67.45 (-0.16, -0.21) | 67.46 (-0.16, -0.21) | 70.32 (+1.16, +1.54) | 70.58 (+1.28, +1.70) |
| Megamaser Cosmology Project (Pesce et al. 2020) | context | masers | 73.9 ± 3.0 (1σ) | 1σ: -1.82 | 67.37 (-2.18) | 67.43 (-2.16) | 67.44 (-2.15) | 70.38 (-1.17) | 70.65 (-1.08) |
| GW170817 standard siren (Abbott et al. 2017) | context | siren | 70.0 (+12.0/−8.0 68% credible) | 68% credible: -0.19 | 67.36 (-0.33) | 67.42 (-0.32) | 67.43 (-0.32) | 70.40 (+0.03) | 70.67 (+0.06) |
| TDCOSMO 2025 + Pantheon+ Ω_m | context | lensing | 71.6 (+3.9/−3.3 68%) | 68%: -0.96 | 67.35 (-1.29) | 67.41 (-1.27) | 67.42 (-1.27) | 70.29 (-0.40) | 70.56 (-0.31) |

## Spread and ordering

Observed: local − Planck = 6.14, DESI BAO+BBN − Planck = 1.15; local_ladder (73.5) > lensing (71.6) > bao_bbn (68.5) > bao_cmb (68.2) > cmb (67.4).

| scenario | local − CMB | BAO+BBN − CMB | predicted ordering |
|---|---:|---:|---|
| ΛCDM (no black-hole energy) | +0.04 | -0.15 | local_ladder > cmb > bao_cmb > lensing > bao_bbn |
| Ξ = IMF bound, MD14 (Salpeter) | +0.09 | -0.13 | local_ladder > lensing > bao_cmb > cmb > bao_bbn |
| Ξ = IMF bound, MF17 (Kroupa) | +0.10 | -0.13 | local_ladder > lensing > bao_cmb > cmb > bao_bbn |
| Ξ fitted so black holes are all of dark energy, MD14 (Salpeter) | +2.96 | +0.70 | local_ladder > lensing > bao_cmb > bao_bbn > cmb |
| Ξ fitted so black holes are all of dark energy, MF17 (Kroupa) | +3.23 | +0.79 | local_ladder > lensing > bao_cmb > bao_bbn > cmb |

## What would be required (Damian's method: adjust until it hits the target)

| target | H0 | Ξ needed (MD14) | × IMF bound | baryons left | residual Ω_Λ | BH share of DE |
|---|---:|---:|---:|---:|---:|---:|
| FSOT H0 leaf | 68.445 | 1.472 | 19.9 | 80.9% | +0.4259 | 39.5% |
| DESI DR2 BAO+BBN (ledger #411) | 68.510 | 1.559 | 21.1 | 79.7% | +0.4110 | 41.7% |
| SH0ES 2022 | 73.040 | 7.528 | 101.7 | 1.7% | -0.4881 | 163.1% |
| H0DN 2026 local (ledger #409) | 73.500 | 8.121 | 109.7 | -6.1% | -0.5659 | 172.6% |

## w0 / wa (DESI DR2 Table V rows, context only; w0 and wa are strongly correlated, so these single-number z's overstate independence)

| dataset | w0 | wa | ΛCDM (no black-hole energy): z_w0, z_wa | Ξ = IMF bound, MD14 (Salpeter): z_w0, z_wa | Ξ = IMF bound, MF17 (Kroupa): z_w0, z_wa | Ξ fitted so black holes are all of dark energy, MD14 (Salpeter): z_w0, z_wa | Ξ fitted so black holes are all of dark energy, MF17 (Kroupa): z_w0, z_wa |
|---|---:|---:|---|---|---|---|---|
| DESI+CMB+Pantheon+ | -0.838 | -0.62 | -2.95, +2.82 | -2.95, +2.79 | -2.95, +2.78 | -2.76, +0.90 | -2.62, +0.61 |
| DESI+CMB+Union3 | -0.667 | -1.09 | -3.78, +3.52 | -3.79, +3.50 | -3.78, +3.49 | -3.67, +2.15 | -3.58, +1.95 |
| DESI+CMB+DESY5 | -0.752 | -0.86 | -4.35, +3.74 | -4.35, +3.71 | -4.35, +3.71 | -4.17, +1.90 | -4.04, +1.63 |
| DESI+CMB | -0.42 | -1.75 | -2.76, +3.02 | -2.76, +3.01 | -2.76, +3.00 | -2.71, +2.29 | -2.68, +2.18 |

## Direction

- Model: isotropic: the black-hole vacuum energy enters Friedmann's equations as a spatial average (Croker & Weiner 2019), so the model predicts no H0 dipole beyond our own motion. If the energy instead stayed where the black holes are, the local fractional change would be about ½·Ω_BH·δ_BH (δ_BH the local black-hole over-density on the probed scale); no published δ_BH map is used, so only the bound ½·Ω_BH is given.
- ½·Ω_BH bound per scenario: ΛCDM (no black-hole energy): 0.00%, Ξ = IMF bound, MD14 (Salpeter): 0.72%, Ξ = IMF bound, MF17 (Kroupa): 0.77%, Ξ fitted so black holes are all of dark energy, MD14 (Salpeter): 36.78%, Ξ fitted so black holes are all of dark energy, MF17 (Kroupa): 36.95%
- Pantheon+SH0ES Hubble-flow SNe (238 unique, z 0.023-0.15, computed here with diagonal errors only, not a published result): monopole H0 73.21; dipole δH/H = 0.85% ± 1.19% toward (l, b) = (90°, 55°), 139° from Migkas et al.'s (280°, −15°) and 77° from the CMB dipole.
- All Pantheon+ SNe at z 0.01-0.05 (423): δH/H = 1.73% ± 0.97% toward (333°, 24°).
- Published: Migkas et al. 2021 report an apparent 9% H0 variation toward (l, b) ∼ (280° ± 35°, −15° ± 20°) at >5σ from clusters, possibly a ∼900 km/s bulk flow; Sorrenti et al. 2023 find the Pantheon+ dipole direction differs from the CMB dipole by slightly more than 3σ and is no longer significant for z_cut ≳ 0.05.

## FSOT tie-in

- FSOT's H0 leaf is one number. In this model one number is the TRUE (local) expansion rate, and the CMB-ΛCDM inference stays at Planck's value. So FSOT's leaf, read through the model, says black holes supply the share of dark energy listed under 'required' for the FSOT target.
- FSOT H0 leaf 68.445 needs Ξ = 1.472 with MD14 (19.9× the IMF bound).
- Candidate FSOT terms (listed, not used): A_bleed/A_in = 0.6281, |S_cosm|·A_bleed/A_in = 0.3156, Poof = 0.1535, suction = 0.1470, P_base = 0.2123, C_cosm = 0.0626
- No FSOT term is forced to equal Ξ or the black-hole share of dark energy; matching one after seeing the required value would be selection, not derivation. A_bleed ('bleed') has no defined link to black-hole mass conversion in the engine (A_bleed = sin(π/e)·φ/√2), so it is listed, not used.

## Sources

- **farrah2023**: D. Farrah et al., 'Observational evidence for cosmological coupling of black holes and its implications for an astrophysical source of dark energy', ApJL 944, L31 (2023), arXiv:2302.07878. https://arxiv.org/abs/2302.07878
- **croker-weiner2019**: K. S. Croker and J. L. Weiner, 'Implications of Symmetry and Pressure in Friedmann Cosmology. I. Formalism', ApJ 882, 19 (2019), arXiv:2107.06643. https://arxiv.org/abs/2107.06643
- **croker2024**: K. S. Croker et al., 'DESI dark energy time evolution is recovered by cosmologically coupled black holes', JCAP 10 (2024) 094, arXiv:2405.12282v3. https://arxiv.org/abs/2405.12282
- **ahlen2025**: S. P. Ahlen et al., 'Positive neutrino masses with DESI DR2 via matter conversion to dark energy', Phys. Rev. Lett. (2025), arXiv:2504.20338. https://arxiv.org/abs/2504.20338
- **andrae-elbadry2023**: R. Andrae and K. El-Badry, 'Constraints on the cosmological coupling of black holes from Gaia', A&A 673, L10 (2023), arXiv:2305.01307. https://arxiv.org/abs/2305.01307
- **rodriguez2023**: C. L. Rodriguez, 'Constraints on the Cosmological Coupling of Black Holes from the Globular Cluster NGC 3201', ApJL (2023), arXiv:2302.12386. https://arxiv.org/abs/2302.12386
- **amendola2024**: L. Amendola, D. C. Rodrigues, S. Kumar, M. Quartin, 'Constraints on cosmologically coupled black holes from gravitational wave observations and minimal formation mass', MNRAS 528, 2377 (2024), arXiv:2307.02474. https://arxiv.org/abs/2307.02474
- **lacy2024**: M. Lacy et al., 'Constraints on Cosmological Coupling from the Accretion History of Supermassive Black Holes', ApJL 961, L33 (2024). https://iopscience.iop.org/article/10.3847/2041-8213/ad1b5f
- **lei2024**: L. Lei et al., 'Black holes as the source of dark energy: a stringent test with high-redshift JWST AGNs', Sci. China Phys. Mech. Astron. 67, 229811 (2024), arXiv:2305.03408. https://arxiv.org/abs/2305.03408
- **md14**: P. Madau and M. Dickinson, 'Cosmic Star-Formation History', ARA&A 52, 415 (2014), arXiv:1403.0007, eq. (15) and Fig. 15. https://arxiv.org/pdf/1403.0007 (sha256 324864fc735b52fa35c6bc8beb920a362edb0d22a7c728bcee064f56a1160a57)
- **mf17**: P. Madau and T. Fragos, 'Radiation Backgrounds at Cosmic Dawn: X-Rays from Compact Binaries', ApJ 840, 39 (2017), arXiv:1606.07887, eq. (1). https://arxiv.org/pdf/1606.07887 (sha256 a7afea96117f897427c419b65f4939150292bec1960ed58e819620ec86cdb516)
- **kroupa2001**: P. Kroupa, 'On the variation of the initial mass function', MNRAS 322, 231 (2001), arXiv:astro-ph/0009005, eq. (2). https://arxiv.org/abs/astro-ph/0009005
- **desi-dr2-table4**: DESI Collaboration, 'DESI DR2 Results II', Phys. Rev. D 112, 083515 (2025), arXiv:2503.14738v3, Table IV, CC BY 4.0. https://arxiv.org/pdf/2503.14738v3 (sha256 1e82f26e4cc3901b16168cd147f252bfa804f9c3caad3f4f7e3532640d237841)
- **desi-dr2-eq14**: DESI Collaboration, 'DESI DR2 Results II', arXiv:2503.14738v3, eq. (14) and Table V. https://arxiv.org/pdf/2503.14738v3
- **planck2018-vi-table2**: Planck Collaboration, 'Planck 2018 results. VI. Cosmological parameters', A&A 641, A6 (2020), arXiv:1807.06209v4, Table 2. https://arxiv.org/pdf/1807.06209v4
- **planck2018-i**: Planck Collaboration, 'Planck 2018 results. I. Overview', A&A 641, A1 (2020), arXiv:1807.06205, Table 3. https://arxiv.org/abs/1807.06205
- **riess2022**: A. G. Riess et al., 'A Comprehensive Measurement of the Local Value of the Hubble Constant with 1 km s−1 Mpc−1 Uncertainty from the Hubble Space Telescope and the SH0ES Team', ApJL 934, L7 (2022), arXiv:2112.04510. https://arxiv.org/abs/2112.04510
- **freedman2025**: W. L. Freedman et al., 'Status Report on the Chicago-Carnegie Hubble Program (CCHP)', ApJ (2025), arXiv:2408.06153. https://arxiv.org/abs/2408.06153
- **pesce2020**: D. W. Pesce et al., 'The Megamaser Cosmology Project. XIII. Combined Hubble constant constraints', ApJL 891 (2020), arXiv:2001.09213. https://arxiv.org/abs/2001.09213
- **abbott2017**: LIGO Scientific and Virgo Collaborations et al., 'A gravitational-wave standard siren measurement of the Hubble constant', Nature 551, 85 (2017), arXiv:1710.05835. https://arxiv.org/abs/1710.05835
- **tdcosmo2025**: TDCOSMO Collaboration (S. Birrer et al.), 'TDCOSMO 2025: Cosmological constraints from strong lensing time delays', arXiv:2506.03023. https://arxiv.org/abs/2506.03023
- **brout2022**: D. Brout et al., 'The Pantheon+ Analysis: Cosmological Constraints', ApJ 938, 110 (2022), arXiv:2202.04077, Table 3. https://arxiv.org/abs/2202.04077
- **pantheon-data**: Pantheon+SH0ES data release, Pantheon+SH0ES.dat (Scolnic et al. 2022, Brout et al. 2022), vendored at vendor/Pantheon+SH0ES.dat. https://github.com/PantheonPlusSH0ES/DataRelease (sha256 1cb0fc379ef066afdc2ffd1857681cc478024570d8a3eba284fb645775198cf8)
- **migkas2021**: K. Migkas et al., 'Cosmological implications of the anisotropy of ten galaxy cluster scaling relations', A&A 649, A151 (2021), arXiv:2103.13904. https://arxiv.org/abs/2103.13904
- **sorrenti2023**: F. Sorrenti, R. Durrer, M. Kunz, 'The dipole of the Pantheon+SH0ES data', JCAP 11 (2023) 054, arXiv:2212.10328. https://arxiv.org/abs/2212.10328
- **macquart2020**: J.-P. Macquart et al., 'A census of baryons in the Universe from localized fast radio bursts', Nature 581, 391 (2020), arXiv:2005.13161. https://arxiv.org/abs/2005.13161
- **iau2015-b3**: IAU 2015 Resolution B3 (nominal solar parameters): (GM)⊙ nominal = 1.3271244 × 10^20 m³ s−2. https://www.iau.org/static/resolutions/IAU2015_English.pdf
