"""Sources for the per-row inputs of the v2 residual tables. Printed values are kept as printed; a value that is not
printed in a fetched source is left missing (None), never filled in."""
SOURCES = {
    "planck2018-zstar": {
        "cite": "Planck Collaboration, Planck 2018 results VI, A&A 641, A6 (2020), Table 2 (TT,TE,EE+lowE+lensing) (doi:10.1051/0004-6361/201833910, arXiv:1807.06209)",
        "url": "https://arxiv.org/abs/1807.06209", "printed": "z* 1089.92 ± 0.25 (as kept in fsot_rebuild/sources.py 'planck2018')",
        "fetched": False, "used_for": "redshift of the data behind the CMB-only H0 row #408 (z_lo = z_hi = 1089.92)"},
    "desi-dr2-zeff": {
        "cite": "DESI Collaboration, DESI DR2 Results II, Phys. Rev. D 112, 083515 (2025), Table IV (doi:10.1103/tr6y-kpc6, arXiv:2503.14738)",
        "url": "https://arxiv.org/abs/2503.14738", "printed": "BGS row z_eff = 0.295 ... Lyα row z_eff = 2.330 (as kept in data/records/procedural-generated-intelligence/measured.jsonl)",
        "fetched": False, "used_for": "lowest and highest printed DESI DR2 BAO effective redshift (0.295, 2.330)"},
    "wong2020-lenses": {
        "cite": "K. C. Wong et al., H0LiCOW XIII, MNRAS 498, 1420 (2020), Table 1 (arXiv:1907.04869)",
        "url": "https://arxiv.org/pdf/1907.04869v2", "sha256": "879f65dc8d29b1dd11b46ed7f15f8fbffb498d4d8695826876a64396660f4623",
        "printed": "Table 1 zd: B1608+656 0.6304, RXJ1131−1231 0.295, HE 0435−1223 0.4546, SDSS 1206+4332 0.745, WFI2033−4723 0.6575, PG 1115+080 0.311",
        "fetched": True, "used_for": "lowest and highest printed lens redshift of the six H0LiCOW lenses (0.295, 0.745)"},
    "tdcosmo2025-lenses": {
        "cite": "TDCOSMO Collaboration (S. Birrer et al.), arXiv:2506.03023 (A&A 2025), Table A.1, time-delay lenses",
        "url": "https://arxiv.org/pdf/2506.03023v4", "sha256": "e94a728864f3afe9cc7672b97918ff366863a55df183ba116c3ceff526a7f5c7",
        "printed": "Table A.1 zlens: DES J0408−5354 0.597, HE 0435−1223 0.455, PG 1115+080 0.311, RX J1131−1231 0.295, SDSS J1206+4332 0.745, B1608+656 0.630, WFI 2033−4723 0.657, WGD 2038−4008 0.228",
        "fetched": True, "used_for": "lowest and highest printed lens redshift of the TDCOSMO-2025 time-delay lenses (0.228, 0.745)"},
    "pesce2020-masers": {
        "cite": "D. W. Pesce et al., ApJL 891, L1 (2020) (arXiv:2001.09213)",
        "url": "https://arxiv.org/pdf/2001.09213v2", "sha256": "c9f2d2b626fee60d77928856d217a2cbe546f06c69cd9e7ac804f4ab652e731a",
        "printed": "Table 1 prints distances (Mpc) and velocities (km s−1) of the maser galaxies; no redshift is printed",
        "fetched": True, "used_for": "nothing: redshift left missing for the masers row #5576 (a velocity is not a printed redshift)"},
    "abbott2017-gw170817": {
        "cite": "B. P. Abbott et al., Nature 551, 85 (2017) (arXiv:1710.05835)",
        "url": "https://arxiv.org/pdf/1710.05835v1", "sha256": "092484465d79492675bdc69e7dbcc9ea1511cfb8b1e4eddf18dc78f9b31c92ed",
        "printed": "the paper gives a Hubble flow velocity for NGC 4993, not a redshift",
        "fetched": True, "used_for": "nothing: redshift left missing for siren row #5577"},
    "gwtc3-cosmo": {
        "cite": "R. Abbott et al. (LVK), ApJ 949, 76 (2023) (arXiv:2111.03604)",
        "url": "https://arxiv.org/pdf/2111.03604v2", "sha256": "0ec97718466f7de040acbafc7796528a536597f20de3474c6dc787db92df1f86",
        "printed": "no single printed redshift range for the event samples behind the two H0 rows was extracted",
        "fetched": True, "used_for": "nothing: redshift left missing for siren rows #5578, #5579"},
    "toedata-observable-domain": {
        "cite": "toe-data observable table (schema.sql `observable.domain_id`, `observable.dimensionless`; data/ rows built into toe.sqlite)",
        "url": "https://github.com/dappalumbo91/toe-data", "printed": "domain ids: constants, particle, early, late, precision",
        "fetched": False, "used_for": "held-out groups and the dimensionless flag of each scored leaf (a toe-data classification, not a measurement)"},
    "fsot-audit-scorecard": {
        "cite": "toe-data reports/fsot_data_map.json scorecard (fsot_audit), from the pinned FSOT-2.1-Lean engine AEB2AD (engine/FSOT-2.1-Lean, PROVENANCE.json)",
        "url": "https://github.com/dappalumbo91/toe-data/blob/main/reports/fsot_data_map.json",
        "printed": "per leaf: z, expression, blocks (number of building blocks in FSOT's closed form; 0 = no closed form, the value comes through a standard-physics relation)",
        "fetched": False, "used_for": "the leaf residuals z and the theory-side input 'blocks' (a property of FSOT's formula, not a measurement)"},
    "external-theories": {
        "cite": "toe-data data/external_theories/*.jsonl scored by toedata/external.py (reports/external_theories.json)",
        "url": "https://github.com/dappalumbo91/toe-data/tree/main/data/external_theories",
        "printed": "per prediction: genuineness label as recorded (output_claimed, conditional, selected_relation, fit, input), the first comparison's z and its uncertainty label",
        "fetched": False, "used_for": "outside-theory residuals and the genuineness inputs"},
}
