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
}
