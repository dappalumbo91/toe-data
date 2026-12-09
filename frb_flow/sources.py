"""Literature and data sources for frb_flow. 'printed' holds text as printed; 'fetched' says whether that text was read from
the source in this session (True) or is a standard textbook statement not re-fetched (False)."""

SOURCES = {
    # ---------------------------------------------------------------- FRB data
    "xu2022": {
        "cite": "H. Xu et al., 'A fast radio burst source at a complex magnetized site in a barred galaxy', Nature 609, 685 (2022), "
                "arXiv:2111.11764; burst table distributed by PKU (CC BY 4.0, also figshare doi:10.6084/m9.figshare.19688818)",
        "url": "https://psr.pku.edu.cn/index.php/publications/frb20201124a/",
        "data_url": "https://psr.pku.edu.cn/upload/FRB20201124A_Pub1/burst-info_and_waiting-time.zip",
        "data_sha256": "98bb29f81ff5adfbc265f82223b9c9ee8b1fcb99135810055d561c84b1861e39",
        "printed": "Table header: 'Burst information for FRB20201124A detected by FAST, during April and May ... Column 1. "
                   "Barycentrical arrival time (BAT) @1500 MHz ... Columns 3-6, peak flux (Jy), error of peak flux (Jy), fluece (Jy "
                   "ms), error of fluence (Jy ms) ... Columns 7-8, equivalent width (ms) ... Column 9, bandwidth of signal (MHz)'. "
                   "figshare description: 'All parameters and waiting time of the 1863 bursts from repeating FRB 20201124A'.",
        "fetched": True,
    },
    "zhang2022-raa": {
        "cite": "Y.-K. Zhang et al., 'FAST Observations of an Extremely Active Episode of FRB 20201124A. II. Energy Distribution', "
                "Res. Astron. Astrophys. 22, 124002 (2022), doi:10.1088/1674-4527/ac98f7",
        "url": "https://iopscience.iop.org/article/10.1088/1674-4527/ac98f7",
        "printed": "'We find a double-peak distribution of the waiting time, which can be modeled with two log-normal functions "
                   "peaking at 51.22 ms and 10.05 s ... the waiting time distribution of FRB 20201124A in the previous active period "
                   "was also a bimodal distribution, but the characteristic timescale of the second (long-duration) peak was 135 s'. "
                   "'the energy distribution ... presents a clear bimodal distribution ... peaking at 2.27 × 10^37 erg and 2.28 × "
                   "10^38 erg'.",
        "fetched": True,
    },
    "atlas2023": {
        "cite": "Atlas of dynamic spectra of fast radio burst FRB 20201124A (FAST), arXiv:2301.01429",
        "url": "https://arxiv.org/abs/2301.01429",
        "printed": "'95% completeness fluence threshold is 53 mJy ms.'",
        "fetched": True,
    },
    "chime-cat2": {
        "cite": "CHIME/FRB Collaboration, 'The Second CHIME/FRB Catalog of Fast Radio Bursts', arXiv:2601.09399 (2026)",
        "url": "https://www.chime-frb.ca/catalogs/catalog2",
        "printed": "See vendor/chime-frb/SOURCES.md (column subset, sha256 6917b07b…0b4c).",
        "fetched": True,
    },
    "hewitt2022": {
        "cite": "D. M. Hewitt et al., 'Arecibo observations of a burst storm from FRB 20121102A in 2016', MNRAS (2022); data "
                "doi:10.5281/zenodo.7181266",
        "url": "https://zenodo.org/records/7181266",
        "printed": "README: 'Bursts_npys.tar contains numpy masked arrays of the majority of 445 (out of 478, ~93%) of the bursts "
                   "... named according to the TOA in Table B1 in the paper.' Only a 2.0 GB archive of dynamic spectra and a pandas "
                   "pickle of burst IDs; no plain burst-property table.",
        "fetched": True,
    },
    # ---------------------------------------------------------------- analogues
    "rayleigh1917": {
        "cite": "Lord Rayleigh, 'On the pressure developed in a liquid during the collapse of a spherical cavity', Phil. Mag. 34, 94 "
                "(1917); C. E. Brennen, 'Cavitation and Bubble Dynamics' (Oxford 1995; free online edition, Caltech), ch. 2",
        "url": "https://doi.org/10.1017/CBO9781107338760",
        "printed": "Rayleigh collapse time t_TC = 0.915 R_0 (ρ_L/(p_∞ − p_V))^(1/2); Rayleigh–Plesset equation "
                   "R R̈ + (3/2) Ṙ² = (p_B − p_∞(t))/ρ_L − 4ν_L Ṙ/R − 2S/(ρ_L R).",
        "fetched": False,
    },
    "minnaert1933": {
        "cite": "M. Minnaert, 'On musical air-bubbles and the sounds of running water', Phil. Mag. 16, 235 (1933)",
        "url": "https://doi.org/10.1080/14786443309462277",
        "printed": "Bubble natural frequency f_0 = (1/2πR_0) (3κ p_0/ρ)^(1/2).",
        "fetched": False,
    },
    "neppiras1980": {
        "cite": "E. A. Neppiras, 'Acoustic cavitation', Physics Reports 61, 159 (1980)",
        "url": "https://doi.org/10.1016/0370-1573(80)90115-5",
        "printed": "Transient (inertial) cavitation: a bubble grows and collapses violently once; stable cavitation: a bubble "
                   "oscillates nonlinearly about an equilibrium radius for many cycles while driven.",
        "fetched": False,
    },
    "barber1991": {
        "cite": "B. P. Barber & S. J. Putterman, 'Observation of synchronous picosecond sonoluminescence', Nature 352, 318 (1991)",
        "url": "https://doi.org/10.1038/352318a0",
        "printed": "'when sonoluminescence is driven by a resonant sound field, the bursts can occur in a continuously repeating, "
                   "regular fashion. These precise \"clock-like\" emissions can continue for hours ... These bursts represent an "
                   "amplification of energy by eleven orders of magnitude'.",
        "fetched": True,
    },
    "gompf1997": {
        "cite": "B. Gompf et al., 'Resolving Sonoluminescence Pulse Width with Time-Correlated Single Photon Counting', PRL 79, 1405 "
                "(1997)",
        "url": "https://doi.org/10.1103/PhysRevLett.79.1405",
        "printed": "'The pulse width at room temperature increases from about 60 ps at low gas concentrations and low driving "
                   "pressures to more than 250 ps at high gas concentrations and driving pressures at the upper sonoluminescence "
                   "threshold. The pulse shape is nearly Gaussian'.",
        "fetched": True,
    },
    "brenner2002": {
        "cite": "M. P. Brenner, S. Hilgenfeldt & D. Lohse, 'Single-bubble sonoluminescence', Rev. Mod. Phys. 74, 425 (2002)",
        "url": "https://doi.org/10.1103/RevModPhys.74.425",
        "printed": "Review: one flash per acoustic cycle; stable SBSL exists only in a window of driving pressure and dissolved gas "
                   "(diffusive and shape-stability thresholds).",
        "fetched": False,
    },
    "compressible-flow": {
        "cite": "J. D. Anderson, 'Modern Compressible Flow', 3rd ed. (McGraw-Hill 2003), ch. 5; A. H. Shapiro, 'The Dynamics and "
                "Thermodynamics of Compressible Fluid Flow' (Ronald 1953)",
        "url": "https://isbnsearch.org/isbn/9780072424430",
        "printed": "Choked (sonic) throat when p_b/p_0 ≤ (2/(γ+1))^(γ/(γ−1)); choked mass flow ṁ = C_d A p_0 (γ/(R T_0))^(1/2) "
                   "(2/(γ+1))^((γ+1)/(2(γ−1))), independent of downstream pressure. Isothermal tank blowdown: p_0(t) = p_0(0) "
                   "exp(−t/τ), τ = V/(C_d A (R T)^(1/2) Γ).",
        "fetched": False,
    },
    "hos2014": {
        "cite": "C. J. Hős, A. R. Champneys, K. Paul & M. McNeely, 'Dynamic behavior of direct spring loaded pressure relief valves "
                "in gas service: Model development, measurements and instability mechanisms', J. Loss Prev. Process Ind. 31, 70 "
                "(2014)",
        "url": "https://doi.org/10.1016/j.jlp.2014.06.005",
        "printed": "Spring-loaded relief valve: opens at set pressure, reseats at a lower pressure (blowdown); flutter/chatter "
                   "(rapid open–close cycling) when the flow supply cannot hold the valve open.",
        "fetched": False,
    },
    "chanson2009": {
        "cite": "H. Chanson, 'Current knowledge in hydraulic jumps and related phenomena. A survey of experimental results', Eur. J. "
                "Mech. B/Fluids 28, 191 (2009)",
        "url": "https://doi.org/10.1016/j.euromechflu.2008.06.004",
        "printed": "Bélanger equation h_2/h_1 = ((1 + 8 Fr_1²)^(1/2) − 1)/2; head loss ΔH = (h_2 − h_1)³/(4 h_1 h_2).",
        "fetched": False,
    },
    "landau-fluids": {
        "cite": "L. D. Landau & E. M. Lifshitz, 'Fluid Mechanics', 2nd ed. (Pergamon 1987), §§ 82–89 (shock waves)",
        "url": "https://isbnsearch.org/isbn/9780080339337",
        "printed": "Rankine–Hugoniot jump conditions; entropy increases across a shock, so a rarefaction shock is impossible "
                   "(the transition runs one way).",
        "fetched": False,
    },
    "burgers1948": {
        "cite": "J. M. Burgers, 'A mathematical model illustrating the theory of turbulence', Adv. Appl. Mech. 1, 171 (1948); "
                "Andersen et al., 'Anatomy of a bathtub vortex', PRL 91, 104502 (2003)",
        "url": "https://doi.org/10.1103/PhysRevLett.91.104502",
        "printed": "Burgers vortex: v_θ = Γ/(2πr) (1 − exp(−r²/r_c²)), r_c = (4ν/α)^(1/2): steady only while the axial strain "
                   "(inflow) α is supplied; Rankine vortex: solid-body core, 1/r outside.",
        "fetched": False,
    },
    "stick-slip": {
        "cite": "R. Burridge & L. Knopoff, 'Model and theoretical seismicity', BSSA 57, 341 (1967); B. van der Pol, 'On "
                "relaxation-oscillations', Phil. Mag. 2, 978 (1926); K. Shimazaki & T. Nakata, 'Time-predictable recurrence model "
                "for large earthquakes', GRL 7, 279 (1980)",
        "url": "https://doi.org/10.1029/GL007i004p00279",
        "printed": "Time-predictable model: the interval after an event is proportional to that event's slip; slip-predictable: "
                   "the slip is proportional to the interval before it.",
        "fetched": False,
    },
    "critical-damping": {
        "cite": "Standard result, e.g. K. Ogata, 'System Dynamics', 4th ed. (Pearson 2004), ch. 8",
        "url": "https://isbnsearch.org/isbn/9780131424623",
        "printed": "ẍ + 2ζω_0ẋ + ω_0²x = 0; ζ = 1 gives x(t) = (A + Bt)e^(−ω_0 t): the fastest return without overshoot.",
        "fetched": False,
    },
}
