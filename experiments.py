"""Published experiments that the dial still needed.

Every number here is copied from the cited paper or review.
A headline limit is not a stand-in for a contour, a map, or a waveform.
"""

from __future__ import annotations

import sqlite3


def seed_experiments(conn: sqlite3.Connection, add_measurement) -> None:
    def put(**row) -> None:
        row.setdefault("exact", 0)
        row.setdefault("truncated", 0)
        add_measurement(conn, row)

    # PDG 2024 review, section 24, equations 24.2–24.4. Observed abundances.
    put(
        observable_id="D_H",
        source_id="pdg-2024",
        quantity="D/H",
        variant="pdg_2024_recommended",
        value_text="(25.47 ± 0.29) × 10^-6",
        uncertainty_text="± 0.29 × 10^-6",
        value_real=25.47e-6,
        unc_plus=0.29e-6,
        unc_minus=0.29e-6,
        unit="1",
        confidence="1sigma",
        bar_role="experiment",
        use_for_dial=1,
        table_ref="PDG 2024 review 24, eq. (24.2)",
        notes="Recommended primordial deuterium from 11 high-redshift absorbers. The raw weighted error was 0.25, scaled by S = 1.137 because χ²/(N−1) = 1.295. A standard-BBN yield is drawn as a band in that review and is not stored as a second center.",
    )
    put(
        observable_id="Y_p",
        source_id="pdg-2024",
        quantity="Y_p",
        variant="pdg_2024_recommended",
        value_text="0.245 ± 0.003",
        uncertainty_text="± 0.003",
        value_real=0.245,
        unc_plus=0.003,
        unc_minus=0.003,
        unit="1",
        confidence="1sigma",
        bar_role="experiment",
        use_for_dial=1,
        table_ref="PDG 2024 review 24, eq. (24.3)",
        notes="Recommended primordial helium-4 mass fraction from extragalactic HII regions. The review says the ±0.003 is dominated by a systematic near ±0.002.",
    )
    put(
        observable_id="Y_p",
        source_id="planck-2018",
        quantity="Y_p",
        variant="planck_cmb_95",
        value_text="0.239 +0.024 −0.025 (95% CL)",
        uncertainty_text="95% CL +0.024 −0.025",
        value_real=0.239,
        unc_plus=0.024,
        unc_minus=0.025,
        unit="1",
        confidence="95pct",
        bar_role="extension",
        use_for_dial=0,
        table_ref="PDG 2024 review 24, quoting Planck TT,TE,EE+lowE+lensing",
        notes="CMB damping-tail helium mass fraction at 95% CL, without imposing the BBN Y_p(η) relation. Not the HII-region dial bar, and not a 1σ error.",
    )
    put(
        observable_id="Li7_H",
        source_id="pdg-2024",
        quantity="7Li/H",
        variant="pdg_2024_recommended",
        value_text="(1.6 ± 0.3) × 10^-10",
        uncertainty_text="± 0.3 × 10^-10",
        value_real=1.6e-10,
        unc_plus=0.3e-10,
        unc_minus=0.3e-10,
        unit="1",
        confidence="1sigma",
        bar_role="experiment",
        use_for_dial=1,
        table_ref="PDG 2024 review 24, eq. (24.4)",
        notes="Spite-plateau stars with −2.8 < [Fe/H] < −1.5. The same review says this should be read as a lower bound in the strict sense, because stellar depletion by a factor as large as about 1.8 is still allowed. The recommended center is what is stored. No standard-BBN lithium yield is quoted as a single number in that review.",
    )
    put(
        observable_id="tau_n",
        source_id="pdg-2024",
        quantity="neutron lifetime",
        variant="pdg_2024_bbn_input",
        value_text="879.4 ± 0.6 s",
        uncertainty_text="± 0.6 s",
        value_real=879.4,
        unc_plus=0.6,
        unc_minus=0.6,
        unit="s",
        confidence="1sigma",
        bar_role="experiment",
        use_for_dial=1,
        table_ref="PDG 2024 review 24.2, citing the N Baryons listing",
        notes="Experimental input that normalizes the neutron-proton interconversion rate in BBN. Not a derived abundance.",
    )

    # Super-Kamiokande lifetime limits. The dial bar is the canonical mode.
    put(
        observable_id="proton_decay",
        source_id="sk-proton-2020",
        quantity="tau/B(p→e+π0)",
        variant="sk_i_iv_epi0",
        value_text="> 2.4 × 10^34 yr",
        uncertainty_text="90% CL lower limit",
        value_real=2.4e34,
        unit="yr",
        limit_kind="lower",
        confidence="90pct",
        bar_role="experiment",
        use_for_dial=1,
        table_ref="Takenaka et al., Phys. Rev. D 102, 112011 (2020)",
        notes="450 kton·years, Super-Kamiokande I–IV, enlarged fiducial volume. No candidate in the p→e+π0 signal box. A predicted partial lifetime below this bound is below the limit.",
    )
    put(
        observable_id="proton_decay",
        source_id="sk-proton-2020",
        quantity="tau/B(p→μ+π0)",
        variant="sk_i_iv_mupi0",
        value_text="> 1.6 × 10^34 yr",
        uncertainty_text="90% CL lower limit",
        value_real=1.6e34,
        unit="yr",
        limit_kind="lower",
        confidence="90pct",
        bar_role="experiment",
        use_for_dial=0,
        table_ref="Takenaka et al., Phys. Rev. D 102, 112011 (2020)",
        notes="Same exposure. One candidate in the conventional fiducial volume, consistent with atmospheric-neutrino background. A different channel from the dial bar.",
    )
    put(
        observable_id="proton_decay",
        source_id="sk-proton-2024",
        quantity="tau/B(p→e+η)",
        variant="sk_i_v_eeta",
        value_text="> 1.4 × 10^34 yr",
        uncertainty_text="90% CL lower limit",
        value_real=1.4e34,
        unit="yr",
        limit_kind="lower",
        confidence="90pct",
        bar_role="experiment",
        use_for_dial=0,
        table_ref="Super-Kamiokande, Phys. Rev. D 110, 112011 (2024)",
        notes="0.373 Mton·years. No significant excess. Not the dial channel.",
    )
    put(
        observable_id="proton_decay",
        source_id="sk-proton-2024",
        quantity="tau/B(p→μ+η)",
        variant="sk_i_v_mueta",
        value_text="> 7.3 × 10^33 yr",
        uncertainty_text="90% CL lower limit",
        value_real=7.3e33,
        unit="yr",
        limit_kind="lower",
        confidence="90pct",
        bar_role="experiment",
        use_for_dial=0,
        table_ref="Super-Kamiokande, Phys. Rev. D 110, 112011 (2024)",
        notes="Same exposure as the e+η search. Not the dial channel.",
    )
    put(
        observable_id="proton_decay",
        source_id="sk-proton-2026",
        quantity="tau/B(p→e+π0π0)",
        variant="sk_i_v_epi0pi0",
        value_text="> 7.2 × 10^33 yr",
        uncertainty_text="90% CL lower limit",
        value_real=7.2e33,
        unit="yr",
        limit_kind="lower",
        confidence="90pct",
        bar_role="experiment",
        use_for_dial=0,
        table_ref="Super-Kamiokande, Phys. Rev. D 114, 072009 (2026)",
        notes="0.401 Mton·years. One candidate, consistent with background. Not the dial channel.",
    )
    put(
        observable_id="proton_decay",
        source_id="sk-proton-2026",
        quantity="tau/B(p→μ+π0π0)",
        variant="sk_i_v_mupi0pi0",
        value_text="> 4.5 × 10^33 yr",
        uncertainty_text="90% CL lower limit",
        value_real=4.5e33,
        unit="yr",
        limit_kind="lower",
        confidence="90pct",
        bar_role="experiment",
        use_for_dial=0,
        table_ref="Super-Kamiokande, Phys. Rev. D 114, 072009 (2026)",
        notes="Same exposure as the e+π0π0 search. Not the dial channel.",
    )

    # Lee et al. headline. The α(λ) contour is not this one point.
    put(
        observable_id="isl",
        source_id="lee-2020",
        quantity="|α| at λ = 38.6 μm",
        variant="lee_2020_gravitational_strength",
        value_text="|α| < 1 at λ = 38.6 μm (95% CL)",
        uncertainty_text="95% CL",
        value_real=1.0,
        unit="1",
        limit_kind="upper",
        confidence="95pct",
        bar_role="experiment",
        use_for_dial=1,
        table_ref="J. G. Lee et al., Phys. Rev. Lett. 124, 101101 (2020)",
        notes="Data at separations from 52 μm to 3.0 mm. Newtonian gravity fit the torques. Gravitational-strength Yukawa interactions are limited to ranges below 38.6 μm at 95% confidence. The exclusion contour between about 8 μm and 90 μm is not copied. GR predicts α = 0, which sits under this one point.",
    )

    # 2026 residual LLR test. The estimand is the Earth-Moon mass ratio, not a converted η.
    put(
        observable_id="llr_ep",
        source_id="llr-2026",
        quantity="Δ(m_g/m_i)_EM",
        variant="epm21_1970_2024",
        value_text="(0.900 ± 3.183) × 10^-14",
        uncertainty_text="± 3.183 × 10^-14",
        value_real=0.900e-14,
        unc_plus=3.183e-14,
        unc_minus=3.183e-14,
        unit="1",
        confidence="1sigma",
        bar_role="experiment",
        use_for_dial=1,
        table_ref="Ke et al., Phys. Rev. D 114, 084008 (2026)",
        notes="Preferred EPM21 solution after corrections for signal attenuation, solar radiation pressure, and retroreflector thermal response. Observations 1970–2024. This is the published Earth-Moon gravitational-to-inertial mass difference, not a Nordtvedt η converted in this ledger. GR predicts zero.",
    )
    put(
        observable_id="llr_ep",
        source_id="llr-2026",
        quantity="Δ(m_g/m_i)_EM",
        variant="inpop21_1970_2024",
        value_text="(0.496 ± 3.624) × 10^-14",
        uncertainty_text="± 3.624 × 10^-14",
        value_real=0.496e-14,
        unc_plus=3.624e-14,
        unc_minus=3.624e-14,
        unit="1",
        confidence="1sigma",
        bar_role="experiment",
        use_for_dial=0,
        table_ref="Ke et al., Phys. Rev. D 114, 084008 (2026)",
        notes="Same analysis on INPOP21. Consistent with zero. Not the dial row.",
    )
    put(
        observable_id="llr_ep",
        source_id="llr-2026",
        quantity="Δ(m_g/m_i)_EM",
        variant="de430_through_2016",
        value_text="(2.669 ± 7.048) × 10^-14",
        uncertainty_text="± 7.048 × 10^-14",
        value_real=2.669e-14,
        unc_plus=7.048e-14,
        unc_minus=7.048e-14,
        unit="1",
        confidence="1sigma",
        bar_role="experiment",
        use_for_dial=0,
        table_ref="Ke et al., Phys. Rev. D 114, 084008 (2026)",
        notes="Same analysis on DE430, observations through 2016. Not the dial row. Normal points are not copied.",
    )

    put(
        observable_id="redshift",
        source_id="takamoto-2020",
        quantity="redshift deviation α",
        variant="tokyo_skytree_450m",
        value_text="(1.4 ± 9.1) × 10^-5",
        uncertainty_text="± 9.1 × 10^-5",
        value_real=1.4e-5,
        unc_plus=9.1e-5,
        unc_minus=9.1e-5,
        unit="1",
        confidence="1sigma",
        bar_role="experiment",
        use_for_dial=1,
        table_ref="Takamoto et al., Nature Photonics 14, 411 (2020)",
        notes="Two transportable optical lattice clocks separated by 450 m at Tokyo Skytree. α parametrizes the fractional deviation from the general-relativistic redshift. GR predicts α = 0. A later write-up of the same campaign prints 1.3 rather than 1.4; the Nature Photonics abstract is the stored number.",
    )
    put(
        observable_id="redshift",
        source_id="bothwell-2022",
        quantity="fractional frequency gradient",
        variant="jila_millimetre",
        value_text="−1.00(12) × 10^-19 mm^-1",
        uncertainty_text="0.12 × 10^-19 mm^-1",
        value_real=-1.00e-19,
        unc_plus=0.12e-19,
        unc_minus=0.12e-19,
        unit="mm^-1",
        confidence="1sigma",
        bar_role="experiment",
        use_for_dial=0,
        table_ref="Bothwell et al., Nature 602, 420 (2022)",
        notes="Frequency gradient across a millimetre-scale strontium sample. The paper reports a gradient consistent with the gravitational redshift. It is a different quantity from the Skytree deviation parameter, so it is not a second dial bar.",
    )

    put(
        observable_id="lensing",
        source_id="planck-2018",
        quantity="A_φ",
        variant="mv_L8_400",
        value_text="1.011 ± 0.028",
        uncertainty_text="± 0.028",
        value_real=1.011,
        unc_plus=0.028,
        unc_minus=0.028,
        unit="1",
        confidence="1sigma",
        bar_role="experiment",
        use_for_dial=1,
        table_ref="Planck 2018 VIII, eq. (23), arXiv:1807.06210",
        notes="Minimum-variance lensing-potential amplitude over 8 ≤ L ≤ 400, with the CMB lensing spectrum marginalized. The ΛCDM amplitude is 1. Lensing maps are not copied.",
    )
    put(
        observable_id="lensing",
        source_id="planck-2018",
        quantity="σ8 Ω_m^0.25",
        variant="lensing_only",
        value_text="0.589 ± 0.020",
        uncertainty_text="± 0.020",
        value_real=0.589,
        unc_plus=0.020,
        unc_minus=0.020,
        unit="1",
        confidence="1sigma",
        bar_role="derived_under_lcdm",
        use_for_dial=0,
        table_ref="Planck 2018 VIII abstract",
        notes="Lensing reconstruction alone, with a baryon-density prior. Not the amplitude dial bar, and not the primary CMB σ8.",
    )
    put(
        observable_id="H0",
        source_id="planck-2018",
        quantity="H0",
        variant="planck_2018_lensing_bao",
        value_text="67.9 +1.2 −1.3 km s^-1 Mpc^-1",
        uncertainty_text="+1.2 −1.3",
        value_real=67.9,
        unc_plus=1.2,
        unc_minus=1.3,
        unit="km s^-1 Mpc^-1",
        confidence="68pct",
        bar_role="derived_under_lcdm",
        use_for_dial=0,
        table_ref="Planck 2018 VIII abstract",
        notes="Lensing reconstruction combined with BAO. An inference under that data combination. Not a local measurement and not a dial bar.",
    )

    # DESI DR2 Table IV. Baseline rows only. Systematics are inside the quoted errors.
    # Each bin is its own observable so the redshift series is not treated as one tension.
    bao = [
        ("bao_bgs_dv", "BGS", 0.295, "D_V/r_d", 7.942, 0.075, None),
        ("bao_lrg1_dm", "LRG1", 0.510, "D_M/r_d", 13.588, 0.167, -0.459),
        ("bao_lrg1_dh", "LRG1", 0.510, "D_H/r_d", 21.863, 0.425, -0.459),
        ("bao_lrg2_dm", "LRG2", 0.706, "D_M/r_d", 17.351, 0.177, -0.404),
        ("bao_lrg2_dh", "LRG2", 0.706, "D_H/r_d", 19.455, 0.330, -0.404),
        ("bao_lrg3elg_dm", "LRG3+ELG1", 0.934, "D_M/r_d", 21.576, 0.152, -0.416),
        ("bao_lrg3elg_dh", "LRG3+ELG1", 0.934, "D_H/r_d", 17.641, 0.193, -0.416),
        ("bao_elg2_dm", "ELG2", 1.321, "D_M/r_d", 27.601, 0.318, -0.434),
        ("bao_elg2_dh", "ELG2", 1.321, "D_H/r_d", 14.176, 0.221, -0.434),
        ("bao_qso_dm", "QSO", 1.484, "D_M/r_d", 30.512, 0.760, -0.500),
        ("bao_qso_dh", "QSO", 1.484, "D_H/r_d", 12.817, 0.516, -0.500),
        ("bao_lya_dm", "Lya", 2.330, "D_M/r_d", 38.988, 0.531, -0.431),
        ("bao_lya_dh", "Lya", 2.330, "D_H/r_d", 8.632, 0.101, -0.431),
    ]
    for obs, tracer, zeff, quantity, value, unc, corr in bao:
        corr_note = ""
        if corr is not None:
            corr_note = f" Correlation with the paired distance in this bin is r = {corr}."
        put(
            observable_id=obs,
            source_id="desi-dr2",
            quantity=quantity,
            variant=f"desi_dr2_{tracer.lower().replace('+', '_')}",
            value_text=f"{value} ± {unc}",
            uncertainty_text=f"± {unc}",
            value_real=value,
            unc_plus=unc,
            unc_minus=unc,
            unit="1",
            confidence="1sigma",
            bar_role="experiment",
            use_for_dial=1,
            table_ref="DESI DR2 Results II, Table IV, arXiv:2503.14738",
            notes=(
                f"{tracer} at z_eff = {zeff}. Mean and standard deviation of the marginalized posterior, "
                "with the paper's systematic error included. "
                "LRG3 and ELG1 split samples are omitted because the paper supersedes them with the combined bin."
                + corr_note
                + " A pass on one distance is not the DESI likelihood."
            ),
        )

    # GW150914 source parameters. 90% credible intervals, not 1σ dial bars.
    gw = [
        ("primary_mass", "primary mass", 36.0, 5.0, 4.0, "Msun", "36 +5 −4 Msun"),
        ("secondary_mass", "secondary mass", 29.0, 4.0, 4.0, "Msun", "29 +4 −4 Msun"),
        ("final_mass", "final mass", 62.0, 4.0, 4.0, "Msun", "62 +4 −4 Msun"),
        ("final_spin", "final spin", 0.67, 0.05, 0.07, "1", "0.67 +0.05 −0.07"),
        ("luminosity_distance", "luminosity distance", 410.0, 160.0, 180.0, "Mpc", "410 +160 −180 Mpc"),
        ("redshift", "redshift", 0.09, 0.03, 0.04, "1", "0.09 +0.03 −0.04"),
    ]
    for variant, quantity, value, plus, minus, unit, printed in gw:
        put(
            observable_id="gw150914",
            source_id="gw150914",
            quantity=quantity,
            variant=variant,
            value_text=printed,
            uncertainty_text="90% credible interval",
            value_real=value,
            unc_plus=plus,
            unc_minus=minus,
            unit=unit,
            confidence="90pct",
            bar_role="experiment",
            use_for_dial=0,
            table_ref="GWOSC GW150914 summary, detection-paper source parameters",
            notes="Abbott et al., Phys. Rev. Lett. 116, 061102 (2016). Source-frame masses. The 90% credible interval is not a 1σ dial bar. The strain and a scored ringdown frequency are not in this file.",
        )
