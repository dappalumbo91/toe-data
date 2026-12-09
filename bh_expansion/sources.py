"""Every printed input or published result the black-hole expansion test uses. Values copied as printed; nothing fitted."""

SOURCES = {
    "farrah2023": {
        "cite": "D. Farrah et al., 'Observational evidence for cosmological coupling of black holes and its implications for an "
                "astrophysical source of dark energy', ApJL 944, L31 (2023), arXiv:2302.07878",
        "url": "https://arxiv.org/abs/2302.07878", "doi": None,
        "printed": "eq. (1) M(a) = M(a_i)(a/a_i)^k, a ≥ a_i; footnote 3 'For such objects, k = −3P/ρ'; eq. (2) k = 3.11 +1.19 −1.33 "
                   "(90% confidence); 'black hole production from the cosmic star formation history gives the value of Ω_Λ measured "
                   "by Planck'; Appendix A eq. (A1) uses the Madau & Fragos SFRD at z ≤ 4 and a free power law (z/4)^α at 4 < z ≤ 25, "
                   "with Pop III IMF and Eddington-ratio accretion options.",
    },
    "croker-weiner2019": {
        "cite": "K. S. Croker and J. L. Weiner, 'Implications of Symmetry and Pressure in Friedmann Cosmology. I. Formalism', "
                "ApJ 882, 19 (2019), arXiv:2107.06643",
        "url": "https://arxiv.org/abs/2107.06643", "doi": "10.3847/1538-4357/ab32da",
        "printed": "(summary, not a print) relativistic material inside bound objects contributes to the Friedmann source with its "
                   "pressure; objects with vacuum-energy interiors enter the averaged cosmology as a dark-energy species",
    },
    "croker2024": {
        "cite": "K. S. Croker et al., 'DESI dark energy time evolution is recovered by cosmologically coupled black holes', "
                "JCAP 10 (2024) 094, arXiv:2405.12282v3",
        "url": "https://arxiv.org/abs/2405.12282", "doi": "10.1088/1475-7516/2024/10/094",
        "printed": "dρ_DE/da + (3/a)ρ_DE(1+w) = Ξψ/(H a⁴) (eq. 6); BH DE: w := −1, dρ_DE/da = Ξψ/(H a⁴); dρ_b/da = −(3ρ_b/a + dρ_DE/da); "
                   "r_d = 55.154 exp[−72.3(ω_ν+0.0006)²] /((ω_c+ω_b^proj)^0.25351 (ω_b^proj)^0.12807) Mpc; 'we measure the fraction of "
                   "baryonic density converted into BHs, assuming that all DE is sourced by BH production'; 'Ξ = 1.39 implies that, on "
                   "average, 1.39 M⊙ of baryons convert into BH DE for every 1 M⊙ of stellar material produced'; 'H0 = (69.94 ± 0.81) "
                   "km s−1 Mpc−1'; 'the fraction of stellar mass in stars large enough to form BHs (m ≳ 20 M⊙) is f = 0.4' (Chabrier).",
    },
    "ahlen2025": {
        "cite": "S. P. Ahlen et al., 'Positive neutrino masses with DESI DR2 via matter conversion to dark energy', "
                "Phys. Rev. Lett. (2025), arXiv:2504.20338",
        "url": "https://arxiv.org/abs/2504.20338", "doi": "10.1103/yb2k-kn7h",
        "printed": "(title and abstract) CCBH matter-to-dark-energy conversion fitted to DESI DR2 relaxes the neutrino-mass bound",
    },
    "andrae-elbadry2023": {
        "cite": "R. Andrae and K. El-Badry, 'Constraints on the cosmological coupling of black holes from Gaia', A&A 673, L10 (2023), "
                "arXiv:2305.01307",
        "url": "https://arxiv.org/abs/2305.01307", "doi": "10.1051/0004-6361/202346350",
        "printed": "'We find a 77% probability that the mass of the BH in Gaia BH2 would have been below 2.2 M⊙ at formation ... For "
                   "Gaia BH1, the same probability is 70%'; 'the combined probability that both BHs could have been above the TOV limit "
                   "is only 6.9%'.",
    },
    "rodriguez2023": {
        "cite": "C. L. Rodriguez, 'Constraints on the Cosmological Coupling of Black Holes from the Globular Cluster NGC 3201', "
                "ApJL (2023), arXiv:2302.12386",
        "url": "https://arxiv.org/abs/2302.12386", "doi": "10.3847/2041-8213/acc9b6",
        "printed": "(summary) the BH mass function in NGC 3201 and the absence of intermediate-mass BHs in globular clusters disfavour k = 3",
    },
    "amendola2024": {
        "cite": "L. Amendola, D. C. Rodrigues, S. Kumar, M. Quartin, 'Constraints on cosmologically coupled black holes from "
                "gravitational wave observations and minimal formation mass', MNRAS 528, 2377 (2024), arXiv:2307.02474",
        "url": "https://arxiv.org/abs/2307.02474", "doi": "10.1093/mnras/stae143",
        "printed": "'we find, at 2σ level, that k < 2.1 for the standard log-uniform distribution, or k < 1.1 for the CCBH-corrected "
                   "distribution'; 'the required minimum CCBH mass value to eliminate the tensions for k = 3 should be lower than 0.5 M⊙'",
    },
    "lacy2024": {
        "cite": "M. Lacy et al., 'Constraints on Cosmological Coupling from the Accretion History of Supermassive Black Holes', "
                "ApJL 961, L33 (2024)",
        "url": "https://iopscience.iop.org/article/10.3847/2041-8213/ad1b5f", "doi": "10.3847/2041-8213/ad1b5f",
        "printed": "'Using an estimate of the local SMBH mass density of ≈1.0 × 10^6 M⊙ Mpc−1 [sic; Mpc−3] ... we constrain ... k, to "
                   "lie in the range 0 < k ≲ 2'; 'if we adopt such a mass density at z = 0 of ≈7.4 × 10^6 M⊙ Mpc−1 [sic], this makes "
                   "k = 3 viable'",
        "rho_smbh_local": 1.0e6, "rho_smbh_gwb": 7.4e6,
    },
    "lei2024": {
        "cite": "L. Lei et al., 'Black holes as the source of dark energy: a stringent test with high-redshift JWST AGNs', "
                "Sci. China Phys. Mech. Astron. 67, 229811 (2024), arXiv:2305.03408",
        "url": "https://arxiv.org/abs/2305.03408", "doi": "10.1007/s11433-023-2233-2",
        "printed": "'The best-fit value is k = −0.03 ± 1.334 (68% confidence interval), which deviates from the \"dark energy "
                   "hypothesis\" (i.e., k = 3) at a confidence level of >2σ'",
    },
    "md14": {
        "cite": "P. Madau and M. Dickinson, 'Cosmic Star-Formation History', ARA&A 52, 415 (2014), arXiv:1403.0007, eq. (15) and Fig. 15",
        "url": "https://arxiv.org/pdf/1403.0007", "doi": "10.1146/annurev-astro-081811-125615",
        "sha256": "324864fc735b52fa35c6bc8beb920a362edb0d22a7c728bcee064f56a1160a57",
        "printed": "ψ(z) = 0.015 (1+z)^2.7 / (1 + [(1+z)/2.9]^5.6) M⊙ year−1 Mpc−3 (15); Salpeter IMF φ(m) ∝ m^−2.35, 0.1 < m < 100 M⊙; "
                   "Fig. 15: 'The comoving rates of black hole accretion have been scaled up by a factor of 3,300 to facilitate visual "
                   "comparison to the star-formation history.'",
    },
    "mf17": {
        "cite": "P. Madau and T. Fragos, 'Radiation Backgrounds at Cosmic Dawn: X-Rays from Compact Binaries', ApJ 840, 39 (2017), "
                "arXiv:1606.07887, eq. (1)",
        "url": "https://arxiv.org/pdf/1606.07887", "doi": "10.3847/1538-4357/aa6af9",
        "sha256": "a7afea96117f897427c419b65f4939150292bec1960ed58e819620ec86cdb516",
        "printed": "ψ(z) = 0.01 (1+z)^2.6 / (1 + [(1+z)/3.2]^6.2) M⊙ yr−1 Mpc−3 (1); 'The normalization factor has been multiplied by "
                   "0.66 to convert SFRs from a Salpeter initial mass function (IMF) (Salpeter 1955) to a Kroupa IMF (Kroupa 2001)'; "
                   "cosmology (ΩM, ΩΛ, Ωb, h) = (0.3, 0.7, 0.046, 0.7).",
    },
    "kroupa2001": {
        "cite": "P. Kroupa, 'On the variation of the initial mass function', MNRAS 322, 231 (2001), arXiv:astro-ph/0009005, eq. (2)",
        "url": "https://arxiv.org/abs/astro-ph/0009005", "doi": "10.1046/j.1365-8711.2001.04022.x",
        "printed": "α1 = 1.3 for 0.08 ≤ m/M⊙ < 0.5, α2 = 2.3 for 0.5 ≤ m/M⊙ (ξ(m) ∝ m^−α)",
    },
    "desi-dr2-table4": {
        "cite": "DESI Collaboration, 'DESI DR2 Results II', Phys. Rev. D 112, 083515 (2025), arXiv:2503.14738v3, Table IV, CC BY 4.0",
        "url": "https://arxiv.org/pdf/2503.14738v3",
        "sha256": "1e82f26e4cc3901b16168cd147f252bfa804f9c3caad3f4f7e3532640d237841",
        "printed": "z_eff 0.295/0.510/0.706/0.934/1.321/1.484/2.330; r_M,H (correlation of DM/rd and DH/rd) LRG1 −0.459, LRG2 −0.404, "
                   "LRG3+ELG1 −0.416, ELG2 −0.434, QSO −0.500, Lyα −0.431. Values and 1σ errors are toe-data ledger rows 439-451.",
        "zeff": {"bgs": 0.295, "lrg1": 0.510, "lrg2": 0.706, "lrg3elg": 0.934, "elg2": 1.321, "qso": 1.484, "lya": 2.330},
        "r_mh": {"lrg1": -0.459, "lrg2": -0.404, "lrg3elg": -0.416, "elg2": -0.434, "qso": -0.500, "lya": -0.431},
    },
    "desi-dr2-eq14": {
        "cite": "DESI Collaboration, 'DESI DR2 Results II', arXiv:2503.14738v3, eq. (14) and Table V",
        "url": "https://arxiv.org/pdf/2503.14738v3",
        "printed": "Ωb h² = 0.02218 ± 0.00055 (14); Table V ΛCDM: DESI+BBN Ωm 0.2977 ± 0.0086, H0 68.51 ± 0.58; DESI+BBN+θ∗ Ωm 0.2967 ± "
                   "0.0045, H0 68.45 ± 0.47; DESI+CMB Ωm 0.3027 ± 0.0036, H0 68.17 ± 0.28. w0waCDM: DESI+CMB+Pantheon+ w0 −0.838 ± 0.055, "
                   "wa −0.62 +0.22 −0.19; DESI+CMB+Union3 w0 −0.667 ± 0.088, wa −1.09 +0.31 −0.27; DESI+CMB+DESY5 w0 −0.752 ± 0.057, "
                   "wa −0.86 +0.23 −0.20; DESI+CMB w0 −0.42 ± 0.21, wa −1.75 ± 0.58. 'marginalized posterior means and 68% credible "
                   "intervals'.",
        "wb_bbn": 0.02218,
    },
    "planck2018-vi-table2": {
        "cite": "Planck Collaboration, 'Planck 2018 results. VI. Cosmological parameters', A&A 641, A6 (2020), arXiv:1807.06209v4, Table 2",
        "url": "https://arxiv.org/pdf/1807.06209v4", "doi": "10.1051/0004-6361/201833910",
        "printed": "TT,TE,EE+lowE+lensing: Ωb h² 0.02237 ± 0.00015, Ωc h² 0.1200 ± 0.0012, z* 1089.92, r* 144.43 Mpc, 100θ* 1.04110 ± "
                   "0.00031; T0 = 2.7255 K; N_eff = 3.046, one 0.06 eV neutrino. +BAO: H0 67.66 ± 0.42.",
    },
    "planck2018-i": {
        "cite": "Planck Collaboration, 'Planck 2018 results. I. Overview', A&A 641, A1 (2020), arXiv:1807.06205, Table 3",
        "url": "https://arxiv.org/abs/1807.06205", "doi": "10.1051/0004-6361/201833880",
        "printed": "Table 3, HFI 2018 row: solar dipole amplitude 3362.08 ± 0.99 μK, direction l = 264.021° ± 0.011°, b = 48.253° ± 0.005°",
        "l": 264.021, "b": 48.253,
    },
    "riess2022": {
        "cite": "A. G. Riess et al., 'A Comprehensive Measurement of the Local Value of the Hubble Constant with 1 km s−1 Mpc−1 "
                "Uncertainty from the Hubble Space Telescope and the SH0ES Team', ApJL 934, L7 (2022), arXiv:2112.04510",
        "url": "https://arxiv.org/abs/2112.04510", "doi": "10.3847/2041-8213/ac5c5b",
        "printed": "'H0 = 73.04 ± 1.04 km s−1 Mpc−1, which includes systematic uncertainties'; Hubble-flow fit uses q0 = −0.55, j0 = 1",
    },
    "freedman2025": {
        "cite": "W. L. Freedman et al., 'Status Report on the Chicago-Carnegie Hubble Program (CCHP)', ApJ (2025), arXiv:2408.06153",
        "url": "https://arxiv.org/abs/2408.06153", "doi": None,
        "printed": "'H0 = 70.39 ± 1.22 (stat) ± 1.33 (sys) ± 0.70 (σSN), based on the TRGB method alone'; JWST only: 'H0 = 68.81 ± 1.79 "
                   "(stat) ± 1.32 (sys) for the TRGB, and H0 = 67.80 ± 2.17 (stat) ± 1.64 (sys) km s−1 Mpc−1 for the JAGB method'",
    },
    "pesce2020": {
        "cite": "D. W. Pesce et al., 'The Megamaser Cosmology Project. XIII. Combined Hubble constant constraints', ApJL 891 (2020), "
                "arXiv:2001.09213",
        "url": "https://arxiv.org/abs/2001.09213", "doi": None,
        "printed": "'we constrain the Hubble constant to be H0 = 73.9 ± 3.0 km s−1 Mpc−1 independent of distance ladders and the cosmic "
                   "microwave background'",
    },
    "abbott2017": {
        "cite": "LIGO Scientific and Virgo Collaborations et al., 'A gravitational-wave standard siren measurement of the Hubble "
                "constant', Nature 551, 85 (2017), arXiv:1710.05835",
        "url": "https://arxiv.org/abs/1710.05835", "doi": "10.1038/nature24471",
        "printed": "'70.0 +12.0 −8.0 km s−1 Mpc−1 (maximum a posteriori and 68% credible interval)'",
    },
    "tdcosmo2025": {
        "cite": "TDCOSMO Collaboration (S. Birrer et al.), 'TDCOSMO 2025: Cosmological constraints from strong lensing time delays', "
                "arXiv:2506.03023",
        "url": "https://arxiv.org/abs/2506.03023", "doi": None,
        "printed": "'Our primary result is based on the TDCOSMO-2025 sample, in combination with Ωm constraints from the Pantheon+ Type Ia "
                   "supernovae (SN) dataset. In the flat Λ cold dark matter (CDM), we find H0 = 71.6 +3.9 −3.3 km s−1 Mpc−1.'",
    },
    "brout2022": {
        "cite": "D. Brout et al., 'The Pantheon+ Analysis: Cosmological Constraints', ApJ 938, 110 (2022), arXiv:2202.04077, Table 3",
        "url": "https://arxiv.org/abs/2202.04077", "doi": "10.3847/1538-4357/ac8e04",
        "printed": "Table 3, Pantheon+ and SH0ES, Flat ΛCDM: ΩM 0.334 ± 0.018, H0 73.6 ± 1.1",
    },
    "pantheon-data": {
        "cite": "Pantheon+SH0ES data release, Pantheon+SH0ES.dat (Scolnic et al. 2022, Brout et al. 2022), vendored at "
                "vendor/Pantheon+SH0ES.dat",
        "url": "https://github.com/PantheonPlusSH0ES/DataRelease",
        "sha256": "1cb0fc379ef066afdc2ffd1857681cc478024570d8a3eba284fb645775198cf8",
        "printed": "columns zHD, MU_SH0ES, MU_SH0ES_ERR_DIAG, IS_CALIBRATOR, USED_IN_SH0ES_HF, RA, DEC",
    },
    "migkas2021": {
        "cite": "K. Migkas et al., 'Cosmological implications of the anisotropy of ten galaxy cluster scaling relations', "
                "A&A 649, A151 (2021), arXiv:2103.13904",
        "url": "https://arxiv.org/abs/2103.13904", "doi": None,
        "printed": "'we detect an apparent 9% spatial variation in the local H0 between (l,b) ∼ (280° +35° −35°, −15° +20° −20°) and the "
                   "rest of the sky ... assess the statistical significance of the anisotropy to be >5σ. This result could also be "
                   "attributed to a ∼900 km/s bulk flow'",
    },
    "sorrenti2023": {
        "cite": "F. Sorrenti, R. Durrer, M. Kunz, 'The dipole of the Pantheon+SH0ES data', JCAP 11 (2023) 054, arXiv:2212.10328",
        "url": "https://arxiv.org/abs/2212.10328", "doi": "10.1088/1475-7516/2023/11/054",
        "printed": "'while its amplitude roughly agrees with the dipole found in the cosmic microwave background ... the direction is "
                   "different with a significance of slightly more than 3σ ... For redshift cuts of order z_cut ≃ 0.05 and higher, the "
                   "dipole is no longer detected with high statistical significance.'",
    },
    "macquart2020": {
        "cite": "J.-P. Macquart et al., 'A census of baryons in the Universe from localized fast radio bursts', Nature 581, 391 (2020), "
                "arXiv:2005.13161",
        "url": "https://arxiv.org/abs/2005.13161", "doi": "10.1038/s41586-020-2300-2",
        "printed": "'a cosmic baryon density of Ωb = 0.051 +0.021 −0.025 h70^−1 (95% confidence)'",
    },
    "iau2015-b3": {
        "cite": "IAU 2015 Resolution B3 (nominal solar parameters): (GM)⊙ nominal = 1.3271244 × 10^20 m³ s−2",
        "url": "https://www.iau.org/static/resolutions/IAU2015_English.pdf", "doi": None,
        "printed": "(GM)N⊙ = 1.3271244 × 10^20 m³ s−2",
    },
}
