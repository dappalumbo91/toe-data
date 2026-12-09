"""Every constant or relation a candidate uses, with its printed source.

Values are copied as printed. Nothing here is fitted.
"""

PDG2026 = "F. Takahashi et al. (Particle Data Group), Int. J. Mod. Phys. A 41, 2630011 (2026)"

SOURCES = {
    "pdg2026-ckm-eq12.3-12.4": {
        "short": "PDG 2026 rev. 12, eqs. 12.3-12.4",
        "cite": PDG2026 + ", review 12 'CKM Quark-Mixing Matrix' (revised March 2026, Ceccucci, Ligeti, Sakai), eqs. (12.3) and (12.4)",
        "url": "https://pdg.lbl.gov/2026/reviews/rpp2026-rev-ckm-matrix.pdf",
        "sha256": "c6b23ae8572345c3ab739e233ea47a25e879f8534c9021a10e9ca1bd3bb8d433",
        "doi": None,
        "printed": "s12 = λ, s23 = Aλ², s13 e^{iδ} = V*ub = Aλ³(ρ+iη) = Aλ³(ρ̄+iη̄)√(1−A²λ⁴) / (√(1−λ²)[1−A²λ⁴(ρ̄+iη̄)]); "
                   "'CKM matrix written in terms of λ, A, ρ̄, and η̄ is unitary to all orders in λ'",
    },
    "nufit60-dm2-3l-definition": {
        "short": "NuFIT 6.0, JHEP 12 (2024) 216, Table 1 caption",
        "cite": "I. Esteban et al., 'NuFit-6.0: updated global analysis of three-flavor neutrino oscillations', JHEP 12 (2024) 216, arXiv:2410.05380, Table 1 caption",
        "url": "https://arxiv.org/pdf/2410.05380",
        "sha256": "66ff020fea48d04fe703e99559d625ed3d0bacfc36cbf619b8df16652d54194f",
        "doi": "10.1007/JHEP12(2024)216",
        "printed": "Note that ∆m²3ℓ ≡ ∆m²31 > 0 for NO and ∆m²3ℓ ≡ ∆m²32 < 0 for IO.",
    },
    "fields2020-sensitivities": {
        "short": "Fields et al., JCAP 03 (2020) 010, Tables II-III",
        "cite": "B. D. Fields, K. A. Olive, T.-H. Yeh, C. Young, 'Big-Bang Nucleosynthesis after Planck', JCAP 03 (2020) 010, arXiv:1912.01132, Table II and Table III",
        "url": "https://arxiv.org/pdf/1912.01132",
        "sha256": "fc8eee6da5e6cc8bc4f968cd5572f6de5f41760bdd58ae7b18588523abfcca46",
        "doi": "10.1088/1475-7516/2020/03/010",
        "printed": "Table II (run for η10 = 6.129), D/H column: η −1.597, Nν 0.396, n-decay 0.409. "
                   "Table III 'this work': η10 6.129, Nν 3, D/H 2.559 × 10−5. Adopted τn = 879.4 ± 0.6 s.",
        "eta10_ref": 6.129, "dh_ref": 2.559e-5, "a_eta": -1.597, "a_nnu": 0.396, "a_tau": 0.409, "tau_ref": 879.4,
    },
    "pdg2026-bbn-eq24.5-24.6": {
        "short": "PDG 2026 rev. 24, eqs. 24.5-24.6",
        "cite": PDG2026 + ", review 24 'Big Bang Nucleosynthesis' (revised August 2025), eqs. (24.5) and (24.6)",
        "url": "https://pdg.lbl.gov/2026/reviews/rpp2026-rev-bbang-nucleosynthesis.pdf",
        "sha256": "3974ac5699d7d830bf251e707945b6b838ce24bec334c5a07336e1b7a5b02ac3",
        "doi": None,
        "printed": "(η10)SBBN = 6.040 ± 0.118 (24.5); (Ωb h²)SBBN = 0.02205 ± 0.00043 (24.6)",
        "eta10": 6.040, "omega_b": 0.02205,
    },
    "bardin1988-width-scheme": {
        "short": "Bardin et al., PLB 206 (1988) 539",
        "cite": "D. Bardin, A. Leike, T. Riemann, M. Sachwitz, 'Energy-dependent width effects in e+e−-annihilation near the Z-boson pole', Phys. Lett. B 206 (1988) 539",
        "url": "https://doi.org/10.1016/0370-2693(88)91627-9",
        "sha256": None,
        "doi": "10.1016/0370-2693(88)91627-9",
        "printed": "fixed-width (pole) mass M̄ = M / √(1 + Γ²/M²), with M, Γ the running-width Breit–Wigner parameters",
    },
    "pdg2026-w-listing": {
        "short": "PDG 2026 W listing (Γ_W)",
        "cite": PDG2026 + ", W boson listing",
        "url": "https://pdg.lbl.gov/2026/listings/rpp2026-list-w-boson.pdf",
        "sha256": "f1905e46980fb732a525de5a1eaa58cb6a87ff97a9dc135e3d7935912ba1d2a1",
        "doi": None,
        "printed": "'The W-mass listed here corresponds to the mass parameter in a Breit-Wigner distribution with mass-dependent width.' "
                   "W WIDTH: 2.14 ± 0.05 OUR AVERAGE (GeV)",
        "gamma_w": 2.14,
    },
    "pdg2026-z-listing": {
        "short": "PDG 2026 Z listing (34 MeV)",
        "cite": PDG2026 + ", Z boson listing",
        "url": "https://pdg.lbl.gov/2026/listings/rpp2026-list-z-boson.pdf",
        "sha256": "722e1189a0fccba45107521274c8e5988852987cf85353c7205eb2500b1deb08",
        "doi": None,
        "printed": "'The Z-boson mass listed here corresponds to the mass parameter in a Breit-Wigner distribution with mass dependent width. "
                   "The value is 34 MeV greater than the real part of the position of the pole'",
        "z_shift_gev": 0.034,
    },
    "antusch2003-rg": {
        "short": "Antusch et al., NPB 674 (2003) 401",
        "cite": "S. Antusch, J. Kersten, M. Lindner, M. Ratz, 'Running neutrino masses, mixings and CP phases: analytical results and phenomenological consequences', Nucl. Phys. B 674 (2003) 401",
        "url": "https://doi.org/10.1016/j.nuclphysb.2003.09.050",
        "sha256": None,
        "doi": "10.1016/j.nuclphysb.2003.09.050",
        "printed": None,
        "summary": "(paraphrase, not a print) the running of the mixing angles depends on the absolute neutrino masses and on the scale the boundary condition is set at; not used numerically here",
    },
    "planck2018-vi-table1": {
        "short": "Planck 2018 VI, Table 1",
        "cite": "Planck Collaboration, 'Planck 2018 results. VI. Cosmological parameters', A&A 641, A6 (2020), arXiv:1807.06209v4, Table 1 and eq. (22)",
        "url": "https://arxiv.org/pdf/1807.06209v4",
        "sha256": "8e172730faf07c9f4ff3fdcc7043f76ed67df6f76066d47df30d693025b6ce77",
        "doi": "10.1051/0004-6361/201833910",
        "printed": "Table 1, Plik best fit: Ωb h² 0.022383, Ωc h² 0.12011, Ωm h² 0.14314; Plik marginalized: Ωm h² 0.1430 ± 0.0011 (also eq. 22). "
                   "'Note that Ωm includes the contribution from one neutrino with a mass of 0.06 eV.'",
        "wb_bf": 0.022383, "wc_bf": 0.12011, "wm_bf": 0.14314, "wm": 0.1430, "wm_unc": 0.0011,
    },
    "desi-dr2-table5": {
        "short": "DESI DR2 Results II, Table V",
        "cite": "DESI Collaboration, 'DESI DR2 Results II', Phys. Rev. D 112, 083515 (2025), arXiv:2503.14738v3, Table V (w_a column), CC BY 4.0",
        "url": "https://arxiv.org/pdf/2503.14738v3",
        "sha256": "1e82f26e4cc3901b16168cd147f252bfa804f9c3caad3f4f7e3532640d237841",
        "doi": None,
        "printed": "marginalized posterior means and 68% credible intervals, or 68% upper limits (Table V caption); rows in vendor/desi-dr2/desi_dr2_table5_wa.tsv",
    },
    "planck2018-vi-table2": {
        "short": "Planck 2018 VI, Table 2 (TT,TE,EE+lowE+lensing and +BAO columns)",
        "cite": "Planck Collaboration, 'Planck 2018 results. VI. Cosmological parameters', A&A 641, A6 (2020), arXiv:1807.06209v4, Table 2",
        "url": "https://arxiv.org/pdf/1807.06209v4",
        "sha256": "8e172730faf07c9f4ff3fdcc7043f76ed67df6f76066d47df30d693025b6ce77",
        "doi": "10.1051/0004-6361/201833910",
        "printed": "TT,TE,EE+lowE+lensing: Ωb h² 0.02237 ± 0.00015, Ωc h² 0.1200 ± 0.0012, H0 67.36 ± 0.54, Age 13.797 ± 0.023 Gyr, "
                   "z* 1089.92 ± 0.25, r* 144.43 ± 0.26 Mpc, 100θ* 1.04110 ± 0.00031. +BAO: H0 67.66 ± 0.42, Age 13.787 ± 0.020. "
                   "Section 3: 'We take T0 = 2.7255 K (Fixsen 2009)'; base model N_eff = 3.046 with one 0.06 eV neutrino.",
        "wb": 0.02237, "wc": 0.1200, "h": 0.6736, "age": 13.797, "z_star": 1089.92, "r_star": 144.43, "theta_star_100": 1.04110,
        "theta_star_100_unc": 0.00031, "r_star_unc": 0.26, "age_unc": 0.023, "t0": 2.7255, "neff": 3.046,
    },
    "hu-sugiyama-1996-e1": {
        "short": "Hu & Sugiyama 1996, eq. (E-1)",
        "cite": "W. Hu and N. Sugiyama, 'Small-scale cosmological perturbations: an analytic approach', ApJ 471, 542 (1996), arXiv:astro-ph/9510117, eq. (E-1)",
        "url": "https://arxiv.org/pdf/astro-ph/9510117",
        "sha256": "75240619e2b558d7a16dc16a5b1c26e9d145bc74a0e465813515740bb364e5e5",
        "doi": "10.1086/177989",
        "printed": "z* = 1048[1 + 0.00124(Ωb h²)^−0.738][1 + g1(Ω0 h²)^g2], g1 = 0.0783(Ωb h²)^−0.238[1 + 39.5(Ωb h²)^0.763]^−1, g2 = 0.560[1 + 21.1(Ωb h²)^1.81]^−1",
    },
    "desi-dr2-eq19-21": {
        "short": "DESI DR2 Results II, eqs. (19)-(21)",
        "cite": "DESI Collaboration, 'DESI DR2 Results II', Phys. Rev. D 112, 083515 (2025), arXiv:2503.14738v3, eqs. (19), (20), (21), CC BY 4.0",
        "url": "https://arxiv.org/pdf/2503.14738v3",
        "sha256": "1e82f26e4cc3901b16168cd147f252bfa804f9c3caad3f4f7e3532640d237841",
        "doi": None,
        "printed": "H0 = (68.51 ± 0.58) km s−1 Mpc−1 (DESI+BBN) (19); H0 = (68.45 ± 0.47) km s−1 Mpc−1 (DESI+BBN+θ*) (20); "
                   "Ωm = 0.3027 ± 0.0036, H0 = (68.17 ± 0.28) km s−1 Mpc−1 (DESI+CMB), correlation coefficient r = −0.975 (21). Flat ΛCDM.",
    },
    "prymordial": {
        "short": "PRyMordial (Burns, Tait, Valli 2024), commit 725d8a8",
        "cite": "A.-K. Burns, T. M. P. Tait, M. Valli, 'PRyMordial: the first three minutes, within and beyond the standard model', "
                "Eur. Phys. J. C 84, 86 (2024), arXiv:2307.07061; code github.com/vallima/PRyMordial commit 725d8a8db3ad5ea2630580d825c9d0d69ed76533 "
                "(2026-05-08), GPL-3.0",
        "url": "https://github.com/vallima/PRyMordial/tree/725d8a8db3ad5ea2630580d825c9d0d69ed76533",
        "sha256": None,
        "doi": None,
        "printed": "code output, not a print: vendor/bbn-prymordial/results.json (inputs, flags and outputs per run)",
    },
    "antusch2003-eq10": {
        "short": "Antusch et al. 2003, eqs. (4) and (10)",
        "cite": "S. Antusch, J. Kersten, M. Lindner, M. Ratz, Nucl. Phys. B 674 (2003) 401, arXiv:hep-ph/0305273, eqs. (4) and (10)",
        "url": "https://arxiv.org/pdf/hep-ph/0305273",
        "sha256": "f486eb2778dac7a43b2f14cb5cf774144a308eb545da8669ed4f29e4b3390a8b",
        "doi": "10.1016/j.nuclphysb.2003.09.050",
        "printed": "θ̇23 = −(C yτ²/32π²) sin 2θ23 (1/Δm²atm) [c12² |m2 e^iϕ2 + m3|² + s12² |m1 e^iϕ1 + m3|²/(1+ζ)] + O(θ13) (10); "
                   "C = −3/2 in the SM, C = 1 in the MSSM (4); Δm²atm := m3² − m2², ζ := Δm²sol/Δm²atm, t = ln(μ/μ0)",
        "C_SM": -1.5,
    },
    "antusch-maurer-2013-table1": {
        "short": "Antusch & Maurer 2013, Table 1 and eq. (23)",
        "cite": "S. Antusch and V. Maurer, 'Running quark and lepton parameters at various scales', JHEP 11 (2013) 115, arXiv:1306.6879v2, Table 1, eq. (23)",
        "url": "https://arxiv.org/pdf/1306.6879v2",
        "sha256": "fb539b4eb5c67ab0a60256ff52397601bf9d3c6b9181a0bcde241f27ba9ae5e9",
        "doi": "10.1007/JHEP11(2013)115",
        "printed": "SM: θ12^q 0.22735 ± 0.00072 (μ = MZ), 0.22736 (1 TeV, 3 TeV, 10 TeV); yτ/10⁻² 1.002950 (MZ), 1.02213 (1 TeV), 1.0280 (3 TeV), 1.0329 (10 TeV). "
                   "Eq. (23): θ12^q,SM ≃ θ12^q,MSSM; 'θ12 ... not affected by the threshold corrections and ... stable under the RG evolution'.",
        "theta12_mz": 0.22735, "theta12_10tev": 0.22736, "ytau_mz": 1.002950e-2, "ytau_10tev": 1.0329e-2,
    },
    "pdg2026-vud-neutron": {
        "short": "PDG 2026 rev. 67, eqs. (67.7)-(67.8)",
        "cite": PDG2026 + ", review 67 'Vud, Vus, the Cabibbo Angle, and CKM Unitarity', eqs. (67.5)-(67.8)",
        "url": "https://pdg.lbl.gov/2026/reviews/rpp2026-rev-vud-vus.pdf",
        "sha256": "a0d717b9e0695dd6b8768a430e8b7c971c3cb8fc237e9cb7e677c4619590cd0e",
        "doi": None,
        "printed": "|Vud^n,PDG| = 0.97441(28)τn(82)λ(13)ΔR(88)TOT (67.7); |Vud^n,best| = 0.97413(20)τn(35)λ(13)ΔR(42)TOT (67.8); "
                   "'the 2018 PDG value of 0.97420(21)'",
        "rows": [["neutron decay, PDG averages (67.7)", 0.97441, 0.00088], ["neutron decay, best values (67.8)", 0.97413, 0.00042],
                 ["superallowed, PDG 2018 (quoted in the text)", 0.97420, 0.00021]],
    },
}

CORRECTION_LIGHT_SOURCES = {
    "tdcosmo-2025": {"short": "TDCOSMO 2025", "cite": "TDCOSMO Collaboration (S. Birrer et al.), 'TDCOSMO 2025: Cosmological constraints from strong lensing time delays', arXiv:2506.03023 (A&A, 2025)",
                     "url": "https://arxiv.org/pdf/2506.03023", "sha256": "e94a728864f3afe9cc7672b97918ff366863a55df183ba116c3ceff526a7f5c7", "doi": "10.48550/arXiv.2506.03023"},
    "h0licow-xiii-2020": {"short": "H0LiCOW XIII", "cite": "K. C. Wong et al., 'H0LiCOW XIII. A 2.4% measurement of H0 from lensed quasars', MNRAS 498, 1420 (2020), arXiv:1907.04869",
                          "url": "https://arxiv.org/pdf/1907.04869", "sha256": "879f65dc8d29b1dd11b46ed7f15f8fbffb498d4d8695826876a64396660f4623", "doi": "10.1093/mnras/stz3094"},
    "mcp-2020": {"short": "Megamaser Cosmology Project XIII", "cite": "D. W. Pesce et al., 'The Megamaser Cosmology Project. XIII. Combined Hubble Constant Constraints', ApJL 891, L1 (2020), arXiv:2001.09213",
                 "url": "https://arxiv.org/pdf/2001.09213", "sha256": "c9f2d2b626fee60d77928856d217a2cbe546f06c69cd9e7ac804f4ab652e731a", "doi": "10.3847/2041-8213/ab75f0"},
    "gw170817-h0-2017": {"short": "GW170817 standard siren", "cite": "B. P. Abbott et al. (LIGO, Virgo, 1M2H, DES, DLT40, LCO, VINROUGE, MASTER), 'A gravitational-wave standard siren measurement of the Hubble constant', Nature 551, 85 (2017), arXiv:1710.05835",
                         "url": "https://arxiv.org/pdf/1710.05835", "sha256": "092484465d79492675bdc69e7dbcc9ea1511cfb8b1e4eddf18dc78f9b31c92ed", "doi": "10.1038/nature24471"},
    "gwtc3-cosmo-2023": {"short": "GWTC-3 cosmology", "cite": "R. Abbott et al. (LIGO, Virgo, KAGRA), 'Constraints on the cosmic expansion history from GWTC-3', ApJ 949, 76 (2023), arXiv:2111.03604",
                         "url": "https://arxiv.org/pdf/2111.03604", "sha256": "0ec97718466f7de040acbafc7796528a536597f20de3474c6dc787db92df1f86", "doi": "10.3847/1538-4357/ac74bb"},
    "howk-2012": {"short": "Howk et al. 2012", "cite": "J. C. Howk, N. Lehner, B. D. Fields, G. J. Mathews, 'Observation of interstellar lithium in the low-metallicity Small Magellanic Cloud', Nature 489, 121 (2012), arXiv:1207.3081",
                  "url": "https://arxiv.org/pdf/1207.3081", "sha256": "c8c9ac6a497eadab3393fd081a1c9ad01024b142937d37b5a797c5c2fae68762", "doi": "10.1038/nature11407"},
    "molaro-2024": {"short": "Molaro et al. 2024", "cite": "P. Molaro et al., 'Extragalactic 85Rb/87Rb and 6Li/7Li ratios in the Small Magellanic Cloud', A&A (2024), arXiv:2407.10818",
                    "url": "https://arxiv.org/pdf/2407.10818", "sha256": "c0dc4257f0d8265ea06be63cbd90221004513eaf7c416aff55f4d02aa54ae017", "doi": "10.48550/arXiv.2407.10818"},
    "h0dn-2026-tdcosmo-quote": {"short": "H0DN 2026, Sec. 4", "cite": "H0DN Collaboration, A&A 708, A166 (2026), arXiv:2510.23823, Sec. 4: 'We also find great agreement with the recent TDCOSMO results ... H0 = 71.6+3.9−3.3 ... compatible at ∼0.5σ'",
                                "url": "https://arxiv.org/pdf/2510.23823", "sha256": "5fcd0469c8c396abd4a1b25630bd467dcb067b1b19345f0ffa5f463c4b7c7feb", "doi": "10.1051/0004-6361/202557993"},
}
