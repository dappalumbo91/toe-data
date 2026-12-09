"""Incumbent formulas, pathways, results, and reasoning.

These rows record what the present theories already do with the ledger.
They are not candidate equations. Those stay in theory_run and prediction.
"""

from __future__ import annotations

import math
import sqlite3

THEORIES = [
    (
        "si",
        "SI 2019",
        "The unit system in which every other number in this ledger is written.",
        "The second, meter, kilogram, ampere, kelvin, and mole.",
        "Any dimensionless ratio. Fixing h or c changes the unit, not the physics.",
    ),
    (
        "qed",
        "Quantum electrodynamics",
        "The most precise working theory of light and charged leptons.",
        "The fine-structure constant, the electron anomaly, and the atomic scale built from them.",
        "The value of α. QED takes α from experiment and then predicts the series in α.",
    ),
    (
        "electroweak",
        "Electroweak Standard Model",
        "The working theory of the weak and electromagnetic forces and of fermion masses.",
        "W and Z masses, the Higgs mechanism, the Fermi constant, and the CKM matrix.",
        "The Yukawa couplings, the Higgs self-coupling, and the four CKM numbers. Those are measured inputs.",
    ),
    (
        "qcd",
        "Quantum chromodynamics",
        "The working theory of the strong force.",
        "Nucleon and hadron masses, and the part of nuclear moments that comes from quarks and gluons.",
        "A closed numerical nucleon mass at CODATA precision from a short formula. Lattice QCD can compute it, and that calculation is not stored here.",
    ),
    (
        "flavor",
        "Neutrino oscillations",
        "The working account of neutrino mixing.",
        "The PMNS angles and the two squared-mass differences.",
        "The absolute neutrino mass, the mass ordering as a theorem, and a reason for the angles.",
    ),
    (
        "gravity",
        "General relativity",
        "The working theory of gravity.",
        "Newtonian gravity, light deflection, redshift, horizons, and the absence of a fifth force.",
        "The value of G, the presence of dark matter, or the value of the cosmological constant.",
    ),
    (
        "cosmology",
        "Flat ΛCDM",
        "The working fit to the large-scale universe.",
        "The CMB peaks, BAO, supernova distances, and the derived expansion rate under its assumptions.",
        "Why the six parameters have the values they have, or a single Hubble constant that meets both the early and the local bar.",
    ),
    (
        "metrology",
        "Measurement conventions",
        "Reference values kept so laboratories can compare calibrations.",
        "The 1990 electrical conventions, standard gravity, and X-ray length units.",
        "A law of nature.",
    ),
]

PATHWAYS = [
    (
        "si-2019",
        "si",
        "SI definitions",
        "c, h, e, k, and N_A are exact. The second is 9 192 631 770 periods of the cesium hyperfine frequency.",
        "1. Choose the second from the cesium frequency.\n2. Choose the meter so that c is exactly 299792458 m/s.\n3. Choose the kilogram so that h is exactly 6.62607015e-34 J s.\n4. Choose the ampere so that e is exactly 1.602176634e-19 C.\n5. Choose the kelvin so that k is exactly 1.380649e-23 J/K.\n6. Choose the mole so that N_A is exactly 6.02214076e23 /mol.\n7. Every exact derived constant in the table, such as R_K = h/e², follows at once.",
        "Before 2019 the kilogram was an artifact and several constants were measured. The revision turns the constants into the definitions and moves the uncertainty onto the realizations, such as a Kibble balance. A theory of everything is not asked to predict these exact digits. They are the grammar in which the measured dimensionless ratios are written. The reduced Planck constant in the ASCII listing is h/2π with the tail cut off, so that stored float is not the full exact value.",
        10,
    ),
    (
        "unit-bridge",
        "si",
        "Unit conversions",
        "E = m c², E = h ν, E = k T.",
        "1. Start from a quantity that already has a value.\n2. Multiply by c², by 1/h, or by 1/k to change the unit.\n3. Store the converted row. It is the same fact, not a new measurement.",
        "A row whose name says 'relationship', 'energy equivalent', or 'in MeV' does not contain new physics. It is the same quantity written so that a mass, a frequency, and a temperature can be compared. Closing one of these rows tests arithmetic and the unit system.",
        20,
    ),
    (
        "electrical-1990",
        "metrology",
        "1990 electrical conventions",
        "K_J-90 = 483597.9 GHz/V and R_K-90 = 25812.807 Ω, exactly, as conventional values.",
        "1. Keep the 1990 conventional Josephson and von Klitzing constants.\n2. Derive the 1990 conventional volt, ohm, and ampere from those two numbers.\n3. Use them only to read older calibrations.",
        "These are frozen numbers from the 1990 practical electrical scale. The 2019 SI replaced them with h and e. They remain in the table so a laboratory note written in volts-90 can still be translated. They are not present-day constants of nature.",
        30,
    ),
    (
        "conventional-reference",
        "metrology",
        "Agreed reference values",
        "g_n = 9.80665 m/s² exactly. The standard atmosphere is 101325 Pa exactly.",
        "1. Adopt the number by agreement.\n2. Use it as a reference point for instruments and tables.\n3. Do not treat a match to it as a test of a theory.",
        "Standard gravity and the standard atmosphere are round values chosen so that everyone reduces data the same way. Real local gravity and real air pressure vary. Matching 9.80665 tests nothing about gravitation.",
        40,
    ),
    (
        "qed-alpha",
        "qed",
        "Fine-structure constant",
        "α = e² / (4 π ε0 ℏ c), with ℏ = h / 2π.",
        "1. Measure a dimensionless electromagnetic observable, now usually an atom recoil or the electron anomaly.\n2. The CODATA adjustment returns one value of α.\n3. Define ε0, μ0, the von Klitzing resistance, and the Josephson constant from α and the exact e, h, and c.\n4. Hold α fixed when any later electromagnetic formula is evaluated.",
        "α is the dimensionless strength of electromagnetism. QED does not produce 1/137. It takes that number from experiment and then becomes extremely predictive. In the 2022 adjustment the recommended α is driven by recoil measurements of h/m and by the electron anomaly, tied together by the QED series. Once α, e, h, and c are set, the vacuum permittivity is defined by the formula above, and μ0 = 1/(ε0 c²). A match between that formula and the stored ε0 checks the ledger. It is not a second measurement of α. The same is true of R_K = h/e², which is now exact because h and e are exact.",
        50,
    ),
    (
        "qed-anomaly",
        "qed",
        "Electron anomaly",
        "a_e = α/(2π) + C2 (α/π)² + C3 (α/π)³ + … + hadronic + weak. g_e = −2 (1 + a_e).",
        "1. The Dirac equation gives g = −2 for an electron, so a_e = 0.\n2. Schwinger's one-loop graph gives the first correction, α/(2π).\n3. Higher loops, hadronic vacuum polarization, and the weak force add the rest of the series.\n4. CODATA evaluates that series inside the global adjustment and stores one recommended a_e and the matching g factor.",
        "The electron anomaly is the cleanest place where QED earns its keep. The leading term α/(2π) already lands within about 0.15 percent of the measured anomaly, and the remaining terms are what make the residual smaller than the experimental uncertainty. The stored CODATA anomaly is not a raw laboratory reading left untouched. Theory is inside the adjustment. Using that stored number as if it were an independent target for the same series would count the theory twice. The relation g = −2(1+a) is exact by definition of a, and the ledger should close on it.",
        60,
    ),
    (
        "qed-rydberg",
        "qed",
        "Atomic scale",
        "R∞ = α² m_e c / (2 h). a0 = ℏ / (m_e c α). λ_C = h / (m_e c).",
        "1. Take the measured α and the measured electron mass.\n2. Compute the Rydberg constant, the Bohr radius, and the Compton wavelength.\n3. Spectroscopy then reads 1/λ = R (1/n1² − 1/n2²), with reduced-mass and QED corrections on top.\n4. Chemistry at ordinary energy is this structure plus the Coulomb repulsion of many electrons.",
        "Once α, m_e, h, and c are known, the size and the spectrum of hydrogen are fixed. That is the correspondence the dial asks for: the same constants that set particle physics have to recover chemistry. The infinite-mass Rydberg formula is the leading term. Real lines also need the reduced mass, the Lamb shift, and nuclear size. Those corrections are smaller than the leading term by powers of the mass ratio or of α, and they are why a bare Rydberg quotient is not the last word on a precision line. Closing R∞ = α² m_e c / (2 h) against the stored Rydberg checks that the ledger obeyed its own definition.",
        70,
    ),
    (
        "atomic-units",
        "qed",
        "Atomic and natural units",
        "The hartree is E_h = α² m_e c². The Bohr radius is the unit of length.",
        "1. Set e, m_e, ℏ, and 4πε0 to convenient values inside the atomic system.\n2. Express energy, length, time, and the electromagnetic moments in those units.\n3. Convert back with E = hν or E = m c² when a result has to meet an SI number.",
        "Atomic units are a bookkeeping choice built on the electron mass and α. A 'natural unit' row is the same kind of bookkeeping with ℏ = c = 1. Neither row is a new observable. They exist so a formula written in hartrees can be compared with a formula written in joules.",
        80,
    ),
    (
        "electroweak-higgs",
        "electroweak",
        "Higgs mechanism",
        "m_f = y_f v / √2, with v = (√2 G_F)^(−1/2). m_H = √(2 λ) v.",
        "1. Measure G_F from the muon lifetime.\n2. Compute the vacuum value v from G_F.\n3. Write each fermion mass as a Yukawa coupling times v/√2.\n4. Read the Yukawa back out of the measured mass. Do not claim the mass was predicted.\n5. The Higgs mass likewise fixes λ. It does not explain λ.",
        "The Higgs mechanism is the Standard Model's account of why W, Z, and the fermions are massive while the photon is not. The vacuum value is fixed by the Fermi constant, which is measured. Each fermion still needs its own Yukawa coupling, and those couplings range from about 10^−6 for the electron to about 1 for the top. The theory explains the pattern of mass terms in the Lagrangian. It does not explain the pattern of numbers. Quark masses in this ledger are running MS-bar masses at a stated scale, which is a definition of the QCD coupling as well as a mass. Comparing a pole mass to an MS-bar mass without converting the scheme is a bookkeeping error, not a failed theory.",
        90,
    ),
    (
        "electroweak-bosons",
        "electroweak",
        "W and Z masses",
        "sin²θ_W |_{on-shell} = 1 − M_W² / M_Z². M_W² (1 − M_W²/M_Z²) = π α / (√2 G_F (1 − Δr)).",
        "1. Measure M_Z and M_W, or measure G_F, α, and M_Z and predict M_W through the radiative factor Δr.\n2. The on-shell weak angle is defined by the mass ratio.\n3. A different number, sin²θ_W(M_Z) in the MS-bar scheme, is about 0.231 and is not the CODATA on-shell row.\n4. Δr depends on the top mass and the Higgs mass. That is how those masses enter electroweak precision tests.",
        "At tree level the W and Z masses are both the Higgs vacuum value times a gauge coupling, so their ratio is the weak mixing angle. Loops shift the relation. The shift Δr is calculable once the top and Higgs masses are known, and that calculation is the real Standard Model prediction for M_W. The CODATA row called 'weak mixing angle' matches 1 − (M_W/M_Z)² using the CODATA mass ratio, so it is the on-shell definition, not the MS-bar value used in many collider papers. Treating 0.223 and 0.231 as two attempts at the same number mixes two schemes. The PDG 2024 masses are a later average than CODATA 2022, so their ratio is allowed to differ within the stated uncertainties.",
        100,
    ),
    (
        "ckm",
        "electroweak",
        "Quark mixing",
        "The CKM matrix is a 3×3 unitary matrix: three angles and one phase. |Vud|² + |Vus|² + |Vub|² = 1.",
        "1. Three generations of quarks give a unitary mixing matrix between the weak and mass eigenstates.\n2. Four numbers fix it. The magnitudes in the ledger are measured, not derived.\n3. Unitarity of the first row is the test the theory does make.\n4. A CP phase is allowed, and it is measured in K and B decays.",
        "The Standard Model does not predict the Cabibbo angle. It predicts that a single unitary matrix accounts for all flavor-changing charged currents, and that the first row sums to 1. The stored magnitudes are the direct PDG values, not a refit that forces unitarity. Summing those three numbers is only a reading: the official PDG unitarity fit includes correlations that are not in this ledger. The review's own statement of that fit is |Vud|² + |Vus|² + |Vub|² = 0.9983(7), a deficit of a little over two standard deviations. A 2024 SMEFT paper cites Δ_CKM = −1.48(53)×10^−3 and calls that 3σ. That citation is on the failure ledger. It does not replace this reading or the review's 2σ. The anomaly is a tension at the edge of the errors, not a discarded matrix.",
        110,
    ),
    (
        "pmns",
        "flavor",
        "Lepton mixing",
        "P(ν_α → ν_β) is fixed by the PMNS matrix and by Δm² L / (4E).",
        "1. Neutrinos are produced as flavor states and travel as mass states.\n2. The mismatch is the PMNS matrix: three angles and a phase, the lepton analogue of CKM.\n3. Oscillation experiments measure the angles and two squared-mass differences. They do not measure the absolute mass.\n4. NuFIT combines the experiments. With Super-Kamiokande atmospheric data, normal ordering is the best fit and inverted ordering is disfavored by Δχ² = 6.1.\n5. The absolute mass is bounded from below by the splittings and from above by cosmology.",
        "Oscillations explain flavor change with a small set of measured parameters. They do not explain why those parameters are large, unlike the small quark mixings, and they do not say whether the lightest neutrino is massless. The dial bar for every stored angle, phase, and splitting is the with-Super-Kamiokande normal-ordering row of NuFIT 6.0. sin²θ13 is 0.02215 +0.00056/−0.00058 and δ_CP is 212 +26/−41 degrees. The without-SK rows remain stored and are not the dial. NuFIT 6.1 was not loaded. The mass-squared sign is part of the result: normal ordering puts the closely spaced pair at the bottom.",
        120,
    ),
    (
        "nucleon-mass",
        "qcd",
        "Nucleon mass",
        "The proton mass is a QCD bound-state energy. About 99 percent of it is not the Higgs mass of the quarks.",
        "1. The up and down MS-bar masses are a few MeV.\n2. The proton mass is 938 MeV.\n3. The gap is binding energy, mostly the gluon field and the trace anomaly, computed in principle by lattice QCD.\n4. The neutron-proton difference, 1.293 MeV in this ledger, is a smaller QCD plus QED effect.\n5. The stored masses are measurements. A lattice number is not copied here.",
        "This is the sharp split inside the mass problem. Lepton masses are Higgs Yukawas. The proton mass is mostly QCD. A theory that generates the electron mass has not thereby generated the proton mass, and the dimensionless ratio m_p/m_e is large because those two mechanisms set very different scales. Lattice QCD, given the quark masses and α_s, does reproduce the nucleon mass, so the pathway is real. This database does not contain that lattice evaluation, so the dial bar remains the measured mass. The ratio m_p/m_e is dimensionless and is the right anchor to ask a deeper theory for. The Standard Model does not derive it.",
        130,
    ),
    (
        "qcd-hadron",
        "qcd",
        "Hadron spectrum",
        "Mesons and baryons are color-singlet bound states. The Monte Carlo mass is a measured Breit-Wigner parameter.",
        "1. Confine quarks and gluons into singlets.\n2. Identify each listing with a flavor and a spin.\n3. Take the mass and width from experiment.\n4. Use the width as the inverse lifetime of an unstable state, Γ = ℏ / τ.",
        "The PDG Monte Carlo table is the working catalog of hadrons. QCD is why the catalog has the shape it has: no free quarks, towers of excitations, and decays into lighter hadrons. QCD does not, in this ledger, supply a parameter-free mass for each line. The gluon is massless in the Lagrangian and does not appear as a free particle. Neutrino masses are left blank on purpose, because oscillation data do not give a unique mass.",
        140,
    ),
    (
        "measured-masses",
        "qcd",
        "Nuclear masses",
        "A nuclear mass is Z m_p + (A−Z) m_n minus the binding energy.",
        "1. Add the nucleon masses.\n2. Subtract the binding energy per nucleon, several MeV.\n3. The stored CODATA mass is the measurement, binding included.",
        "Deuteron, triton, helion, and alpha masses are measured nuclear data. The binding energy is a QCD and electromagnetic calculation in principle, and the table does not replace the measurement with that calculation. Mass ratios of these nuclei to the proton or the electron are dimensionless summaries of the same measurements.",
        150,
    ),
    (
        "nuclear-moments",
        "qcd",
        "Magnetic moments",
        "μ = g (e / 2m) S. For a point Dirac fermion, g = 2. The proton g factor is about 5.586.",
        "1. A point electron or muon has g = 2 plus the QED anomaly.\n2. A nucleon is composite, so its g factor is an integral over quarks and gluons and is far from 2.\n3. Nuclear moments of the deuteron, triton, and helion add the nuclear wavefunction.\n4. Shielded moments include the electron cloud of the atom. The shielding correction is atomic physics on top of the free moment.",
        "The Dirac value g = 2 is the right leading thought only for an elementary fermion. Applying it to the proton misses by a large factor, and that miss is evidence of structure, not a broken Dirac equation. The stored proton, neutron, and nuclear moments are measurements. Lattice calculations exist for the nucleon moments and are not the numbers in this table. A shielded moment is the wrong target for a free-particle formula.",
        160,
    ),
    (
        "moment-ratios",
        "qcd",
        "Moment ratios",
        "A moment ratio is the quotient of two magnetic moments.",
        "1. Divide the two measured moments.\n2. The result is dimensionless.\n3. It still inherits the two measurements. It is not a new prediction.",
        "Ratios cancel the nuclear magneton and are what experiments often quote. They belong next to the moments they are built from. Closing a ratio against the two absolute moments is arithmetic.",
        170,
    ),
    (
        "mass-ratios",
        "qcd",
        "Mass ratios",
        "A mass ratio is the quotient of two measured masses.",
        "1. Divide the two masses.\n2. Keep the quotient because a theory can be asked for a dimensionless number.\n3. Do not describe the division itself as that theory.",
        "m_p/m_e is the anchor the dial names. The other mass ratios in the CODATA list are the same kind of object for other particles. The Standard Model's account of why the proton-electron ratio is about 1836 is incomplete: the proton side is QCD and the electron side is a Yukawa.",
        180,
    ),
    (
        "muon-gminus2",
        "qed",
        "Muon anomaly",
        "a_μ = a_QED + a_EW + a_HVP + a_HLbL.",
        "1. Start from the same QED series as the electron, with muon-mass corrections.\n2. Add the electroweak loops, about 154 × 10^−11.\n3. Add the hadronic vacuum polarization and hadronic light-by-light scattering. Those two dominate the theory error.\n4. The 2025 white paper uses lattice QCD for the leading hadronic vacuum polarization because the data-driven estimates no longer agree with each other.\n5. Compare the total with the experimental world average. Do not compare it with the older CODATA anomaly, which predates the final Fermilab run.",
        "The muon anomaly is the same physics as the electron anomaly, made harder because the muon is heavy enough for hadrons to matter. The 2020 theory average sat below the Fermilab measurement. The 2025 lattice-based white paper moves the theory up. The ledger stores the experimental world average 116592071.5(14.5) × 10^−11 as the dial bar, the Fermilab-only result beside it, and the white-paper Standard Model value 116592033(62) × 10^−11 as theory, not as a measurement. Their difference is 38(63) × 10^−11. At the present precision the incumbent theory and the experiment agree. The hadronic piece is still the part that can move.",
        190,
    ),
    (
        "gr-newton",
        "gravity",
        "Newtonian and Einstein gravity",
        "G_μν + Λ g_μν = (8 π G / c⁴) T_μν. In the weak slow limit, ∇²Φ = 4 π G ρ.",
        "1. Take G from experiment.\n2. In the weak, slow limit the Einstein equation becomes Newton's law.\n3. The same limit gives gravitational redshift Δν/ν = ΔΦ/c² and light deflection twice the Newtonian angle.\n4. A horizon appears where the Newtonian escape speed would reach c. The incumbent classical theory still has a curvature singularity inside that horizon. Quantum gravity is supposed to remove it, and no established calculation in this ledger does so.",
        "General relativity is the most capable working theory of gravity, and G is one of its inputs. The CODATA uncertainty on G is enlarged because the laboratory experiments scatter by more than their stated errors. That is a measurement problem, not a modified-gravity result. Planck units built from G, ℏ, and c are derived units. Their uncertainty is mostly the uncertainty of G. They are not objects that have been measured with a ruler.",
        200,
    ),
    (
        "gr-tests",
        "gravity",
        "Equivalence and the inverse square",
        "GR gives α_Yukawa = 0 and η = 0. Experiments parametrize a deviation as V(r) = −GMm/r (1 + α e^(−r/λ)).",
        "1. The weak equivalence principle says composition does not affect free fall, so η = 0.\n2. In three spatial dimensions a massless graviton gives a pure inverse square, so the Yukawa strength α is 0.\n3. Torsion balances look for α at sub-millimeter λ. Lunar laser ranging looks for η and for a changing G.\n4. Atomic clocks look for Δν/ν = ΔΦ/c².\n5. The headline numbers are loaded: |α| < 1 at 38.6 μm, the Earth-Moon mass ratio, and the Skytree redshift. The exclusion contour, the lunar normal points, and the rest of the clock series are not copied.",
        "These tests are where a fifth force or a violation of equivalence would have shown up at laboratory and Earth-Moon scales. The incumbent prediction is boring on purpose: no extra strength, no composition dependence, and the redshift fixed by the potential. The headline results can be scored. A prediction at a different range or epoch is not scored by these rows, because the contours and normal points are not loaded. A theory that adds a long-range fifth force has to pass these tests and the cosmological tests with the same coupling.",
        210,
    ),
    (
        "planck-units",
        "gravity",
        "Planck units",
        "ℓ_P = √(ℏ G / c³). m_P = √(ℏ c / G). t_P = ℓ_P / c.",
        "1. Combine G, ℏ, and c into a length, a mass, a time, and a temperature.\n2. The uncertainty follows G.\n3. Use them as units. Do not treat the stored Planck length as a measured length.",
        "Planck units mark the scale where a naive quantum gravity would become strong. Building them from G, ℏ, and c does not constitute that theory. The ledger values are definitions plus the measured G.",
        220,
    ),
    (
        "lcdm",
        "cosmology",
        "Flat ΛCDM",
        "H(z) = H0 √(Ω_m (1+z)³ + Ω_Λ). The acoustic angle is θ_* = r_s / D_M.",
        "1. Six numbers are fit to the maps: Ω_b h², Ω_c h², 100θ_MC, τ, ln(10^10 A_s), and n_s.\n2. The sound horizon r_s is fixed mostly by the two densities. The angular-diameter distance D_M is fixed by the expansion history.\n3. Their ratio is the observed peak spacing, so the fit infers H0 under the assumption that the universe is flat and that dark energy is a cosmological constant.\n4. Ω_m, Ω_Λ, and σ8 are outputs of that same fit, not extra measurements.\n5. The local distance ladder measures H0 without those assumptions. Both numbers are dial bars. They are not averaged.",
        "The acoustic peaks are a standard ruler. Baryons change the odd and even peaks. Cold dark matter changes when matter comes to dominate radiation, which moves the peaks and the damping. The tilt n_s and the amplitude A_s describe the primordial spectrum. The optical depth τ describes reionization. Given flatness and w = −1, that set determines the present expansion rate. Planck 2018's TT,TE,EE+lowE+lensing column gives 67.36 ± 0.54 km/s/Mpc. The 2026 local ladder gives 73.50 ± 0.81. The incumbent theory does not have one formula that lands in both bars. That unresolved split is itself a result, and it is why the two rows stay separate. A theory that is not ΛCDM has to face the maps, which are registered and not stored as this single H0 number. Using 67.36 as if it were a local measurement would force every alternative through the ΛCDM derivation.",
        230,
    ),
    (
        "bbn",
        "cosmology",
        "Big-bang nucleosynthesis",
        "x = n/p ≈ exp(−Δm / T_f). After neutron decay, Y_p ≈ 2x / (1+x).",
        "1. Weak freeze-out fixes the neutron fraction from the neutron-proton mass difference and the expansion rate.\n2. Nearly all neutrons that survive until the deuterium bottleneck end up in helium-4.\n3. The baryon density Ω_b h², already fit from the CMB, fixes the deuterium abundance.\n4. N_eff changes the expansion rate and therefore the helium.\n5. The PDG 2024 recommended abundances are the observed bars and stay the results of these solutions.\n6. Fields et al. 2020 yields are quoted on the failure ledger. They are not written into these results.",
        "Standard BBN is the early-universe use of the same nuclear masses, the Fermi constant, and the baryon density. The PDG 2024 review says the observed helium and deuterium agree with the baryon density from the CMB. It draws a predicted band and does not quote one yield center in that review. Fields, Olive, Yeh, and Young 2020 do quote centers. Those centers live in theory_quote and are scored on the failure ledger. They are not measurements, and they do not replace the observed results stored here. The lithium row stays separate because the observed primordial lithium sits below that calculation. N_eff in the Standard Model, as quoted by Planck 2018, is 3.046. The extension fit gives 2.99 ± 0.17, which contains 3.046. The Fields abstract's BBN-only 2.86 ± 0.15 is a quote and is not substituted for either number.",
        240,
    ),
    (
        "catalogs",
        "cosmology",
        "Catalogs the scalars do not replace",
        "v²(r) = G M(r) / r. μ(z) = 5 log10(D_L / 10 pc). Ringdown frequencies are the Kerr quasi-normal modes.",
        "1. Rotation curves and lensing ask whether the luminous mass plus Newtonian or Einstein gravity accounts for the motion. It does not, in the outer parts of galaxies.\n2. ΛCDM adds a cold-dark-matter density. That density is a fit parameter, not a particle discovered in this ledger.\n3. Type Ia supernovae trace luminosity distance. For flat ΛCDM, D_L depends on Ω_m and H0.\n4. Black-hole ringdown frequencies in GR are fixed by mass and spin alone.\n5. SPARC curves and Pantheon+ distance moduli are loaded as inputs. No halo is fit, and no w is recomputed. Lensing maps and the strain remain outside the table.",
        "The scalar cosmological parameters are a compression of maps and catalogs. They are not a substitute for them. Galaxy rotation is the clearest example: Newtonian gravity with only the baryons fails in the outer disk, and the incumbent repair is a halo whose particle identity is unknown. ΛCDM predicts a population of halos, not a closed form for one galaxy. A dial that matches Ω_c h² and never looks at a rotation curve has not faced that repair. Supernova distances are how the local Hubble bar is built, and they are also the late-time test of the expansion history. Ringdown is the gravitational test that the merging object is a Kerr black hole. SPARC and Pantheon+ are now inputs. A pass still has to name one measurement. The quoted w0 is not a refit of Pantheon+.",
        250,
    ),
    (
        "thermal",
        "si",
        "Thermal radiation and the ideal gas",
        "σ = 2 π⁵ k⁴ / (15 c² h³). R = N_A k.",
        "1. Blackbody constants follow from h, c, and k.\n2. The molar gas constant follows from N_A and k and is exact.\n3. Loschmidt and Sackur-Tetrode numbers follow at a stated temperature and pressure.",
        "After the 2019 SI, anything built only from h, c, k, and N_A is exact even when the printed digits look measured. The CMB monopole temperature is not one of those. T_CMB is measured. The blackbody shape and the redshift law T(z) = T0 (1+z) are the theoretical part. The 2.725 K scale is an input.",
        260,
    ),
    (
        "length-metrology",
        "metrology",
        "Length standards and radii",
        "A charge radius is the slope of a form factor at zero momentum transfer. An X-ray unit is a historical wavelength standard.",
        "1. For a proton, extract the radius from spectroscopy or from scattering.\n2. The CODATA 2022 proton radius is 0.84075(64) fm.\n3. Silicon lattice spacings and the old X-ray units are material or historical standards.",
        "The proton radius is a measured size of a QCD bound state. It is an input to atomic spectroscopy, not an output of QED. The muonic-hydrogen discrepancy that once made two radii look viable was resolved in favor of the smaller value now stored. Angstrom-star and the copper and molybdenum X-units are legacy length units. Matching them tests a conversion history, not a force law.",
        270,
    ),
]


OVERRIDES = {
    "speed of light in vacuum": ("si-2019", "definition"),
    "Planck constant": ("si-2019", "definition"),
    "reduced Planck constant": ("si-2019", "definition"),
    "elementary charge": ("si-2019", "definition"),
    "Boltzmann constant": ("si-2019", "definition"),
    "Avogadro constant": ("si-2019", "definition"),
    "hyperfine transition frequency of Cs-133": ("si-2019", "definition"),
    "fine-structure constant": ("qed-alpha", "measured_input"),
    "inverse fine-structure constant": ("qed-alpha", "relation"),
    "vacuum electric permittivity": ("qed-alpha", "derived"),
    "vacuum mag. permeability": ("qed-alpha", "derived"),
    "characteristic impedance of vacuum": ("qed-alpha", "derived"),
    "von Klitzing constant": ("qed-alpha", "derived"),
    "Josephson constant": ("qed-alpha", "derived"),
    "conductance quantum": ("qed-alpha", "derived"),
    "inverse of conductance quantum": ("qed-alpha", "derived"),
    "mag. flux quantum": ("qed-alpha", "derived"),
    "elementary charge over h-bar": ("qed-alpha", "derived"),
    "electron mag. mom. anomaly": ("qed-anomaly", "adjusted"),
    "electron g factor": ("qed-anomaly", "relation"),
    "electron mag. mom.": ("qed-anomaly", "relation"),
    "muon mag. mom. anomaly": ("muon-gminus2", "adjusted"),
    "muon g factor": ("muon-gminus2", "relation"),
    "muon mag. mom.": ("muon-gminus2", "relation"),
    "electron mass": ("electroweak-higgs", "measured_input"),
    "muon mass": ("electroweak-higgs", "measured_input"),
    "tau mass": ("electroweak-higgs", "measured_input"),
    "proton mass": ("nucleon-mass", "measured_input"),
    "neutron mass": ("nucleon-mass", "measured_input"),
    "proton-electron mass ratio": ("mass-ratios", "relation"),
    "Fermi coupling constant": ("electroweak-bosons", "measured_input"),
    "weak mixing angle": ("electroweak-bosons", "relation"),
    "W to Z mass ratio": ("electroweak-bosons", "relation"),
    "Newtonian constant of gravitation": ("gr-newton", "measured_input"),
    "Newtonian constant of gravitation over h-bar c": ("gr-newton", "derived"),
    "proton rms charge radius": ("length-metrology", "measured_input"),
    "atomic mass constant": ("si-2019", "measured_input"),
    "unified atomic mass unit": ("si-2019", "measured_input"),
    "molar mass constant": ("si-2019", "derived"),
    "molar mass of carbon-12": ("si-2019", "derived"),
    "Faraday constant": ("si-2019", "derived"),
    "molar gas constant": ("thermal", "derived"),
    "Stefan-Boltzmann constant": ("thermal", "derived"),
    "electron charge to mass quotient": ("qed-rydberg", "relation"),
    "proton charge to mass quotient": ("nucleon-mass", "relation"),
    "electron volt": ("unit-bridge", "conversion"),
    "neutron-proton mass difference": ("nucleon-mass", "measured_input"),
}

SI_EXACT = {
    "speed of light in vacuum",
    "Planck constant",
    "reduced Planck constant",
    "elementary charge",
    "Boltzmann constant",
    "Avogadro constant",
    "hyperfine transition frequency of Cs-133",
}

CONVENTIONAL = {
    "standard acceleration of gravity",
    "standard atmosphere",
    "standard-state pressure",
    "luminous efficacy",
}

MOLAR_SPECIAL = {
    "molar mass constant",
    "molar mass of carbon-12",
    "molar gas constant",
    "molar Planck constant",
}

ELECTRICAL = {
    "vacuum electric permittivity",
    "vacuum mag. permeability",
    "characteristic impedance of vacuum",
    "von Klitzing constant",
    "Josephson constant",
    "conductance quantum",
    "inverse of conductance quantum",
    "mag. flux quantum",
    "elementary charge over h-bar",
}

ROLE_NOTE = {
    "definition": "Fixed by definition. Changing the digits changes the unit system.",
    "conversion": "The same fact in another unit, through E=mc², E=hν, or E=kT.",
    "measured_input": "Measured. The incumbent theory uses this number and does not produce it.",
    "derived": "Computed from a defining relation. A match checks the ledger.",
    "relation": "Tied to other measured rows by a definition of the theory, not by a new observation.",
    "conventional": "An agreed reference for calibration, not a law.",
    "adjusted": "A recommended value that already includes the theoretical relation.",
}


def classify(name: str) -> tuple[str, str]:
    if name in OVERRIDES:
        return OVERRIDES[name]
    if name in SI_EXACT:
        return ("si-2019", "definition")
    if name.startswith("conventional value of"):
        return ("electrical-1990", "conventional")
    if name in CONVENTIONAL:
        return ("conventional-reference", "conventional")
    if "relationship" in name or "energy equivalent" in name or " in " in name:
        return ("unit-bridge", "conversion")
    if ("molar mass" in name or "relative atomic mass" in name or name.endswith(" mass in u")) and name not in MOLAR_SPECIAL:
        return ("unit-bridge", "conversion")
    if "mass ratio" in name:
        return ("mass-ratios", "relation")
    if "mag. mom. ratio" in name or "to Bohr magneton ratio" in name or "to nuclear magneton ratio" in name:
        return ("moment-ratios", "relation")
    if "anomal" in name:
        return ("muon-gminus2", "adjusted") if name.startswith("muon") else ("qed-anomaly", "adjusted")
    if name.startswith("atomic unit of") or name.startswith("natural unit of"):
        return ("atomic-units", "derived")
    if name.startswith("Planck "):
        return ("planck-units", "derived")
    if any(token in name for token in ("Rydberg", "Bohr radius", "Compton", "Hartree", "hartree", "classical electron", "Thomson", "quantum of circulation")):
        return ("qed-rydberg", "derived")
    if "magneton" in name:
        return ("qed-rydberg", "derived")
    if name in ELECTRICAL:
        return ("qed-alpha", "derived")
    if any(token in name for token in ("g factor", "gyromag", "mag. mom.", "shielding")):
        return ("nuclear-moments", "measured_input")
    if "rms charge radius" in name or "lattice" in name or name in {"Angstrom star", "Copper x unit", "Molybdenum x unit"}:
        return ("length-metrology", "measured_input")
    if name.startswith(("Sackur", "Loschmidt", "molar volume", "Wien")) or "radiation constant" in name or name.startswith("Stefan"):
        return ("thermal", "derived")
    if name == "Fermi coupling constant":
        return ("electroweak-bosons", "measured_input")
    if name in {"weak mixing angle", "W to Z mass ratio"}:
        return ("electroweak-bosons", "relation")
    if name.startswith("Faraday") or name in MOLAR_SPECIAL:
        return ("si-2019", "derived")
    if name.endswith(" mass") or name.endswith(" mass constant"):
        return ("measured-masses", "measured_input")
    if "quotient" in name:
        return ("qed-rydberg", "relation")
    raise SystemExit(f"no pathway for CODATA quantity: {name}")


def particle_account(pdg_ids: str, name: str) -> tuple[str, str, str]:
    first = int(pdg_ids.split()[0])
    if first in (12, 14, 16):
        return (
            "pmns",
            "open",
            "Mass left blank. Oscillations measure squared-mass differences, not a unique mass.",
        )
    if first in (1, 2, 3, 4, 5, 6, 11, 13, 15):
        return (
            "electroweak-higgs",
            "measured_input",
            "Mass is a Yukawa coupling times the Higgs vacuum value. The coupling is an input.",
        )
    if first == 22:
        return ("qed-alpha", "definition", "Massless because the electromagnetic gauge symmetry is unbroken.")
    if first == 21:
        return ("qcd-hadron", "definition", "Massless in the QCD Lagrangian, and confined, so it is not a free particle.")
    if first in (23, 24):
        return ("electroweak-bosons", "measured_input", "Mass set by the Higgs vacuum value and the SU(2)×U(1) couplings.")
    if first == 25:
        return ("electroweak-higgs", "measured_input", "Mass set by the Higgs self-coupling. That coupling is free.")
    return (
        "qcd-hadron",
        "measured_input",
        "Color-singlet bound state. The listed mass and width are measured Breit-Wigner parameters.",
    )


def q1(conn: sqlite3.Connection, quantity: str) -> sqlite3.Row:
    row = conn.execute(
        """
        SELECT id, value_real, unc_plus, exact, truncated, unit, value_text
        FROM measurement
        WHERE source_id = 'codata-2022' AND quantity = ?
        """,
        (quantity,),
    ).fetchone()
    if row is None or row["value_real"] is None:
        raise SystemExit(f"missing CODATA value: {quantity}")
    return row


def judge(computed: float, reference: float | None, unc: float | None, truncated: int) -> tuple[str, float | None]:
    if reference is None:
        return "computed_only", None
    residual = (computed - reference) / reference
    if truncated and abs(residual) < 1e-8:
        return "truncated_listing", residual
    if abs(residual) < 1e-9:
        return "closes", residual
    if unc not in (None, 0) and abs(computed - reference) <= unc:
        return "closes", residual
    return "off", residual


def closures(conn: sqlite3.Connection) -> dict[str, dict]:
    h = q1(conn, "Planck constant")["value_real"]
    c = q1(conn, "speed of light in vacuum")["value_real"]
    e = q1(conn, "elementary charge")["value_real"]
    k = q1(conn, "Boltzmann constant")["value_real"]
    n_a = q1(conn, "Avogadro constant")["value_real"]
    alpha = q1(conn, "fine-structure constant")["value_real"]
    m_e = q1(conn, "electron mass")["value_real"]
    g = q1(conn, "Newtonian constant of gravitation")["value_real"]
    hbar = h / (2 * math.pi)
    out = {}

    def add(check_id, pathway, formula, computed, quantity, required):
        ref = q1(conn, quantity)
        verdict, residual = judge(computed, ref["value_real"], ref["unc_plus"], ref["truncated"])
        out[check_id] = {
            "pathway_id": pathway,
            "formula": formula,
            "computed_real": computed,
            "reference_real": ref["value_real"],
            "reference_quantity": quantity,
            "relative_residual": residual,
            "verdict": verdict,
            "required": required,
            "detail": f"computed {computed:.12g} against {quantity} = {ref['value_real']:.12g}",
        }

    add("rydberg", "qed-rydberg", "R∞ = α² m_e c / (2 h)", alpha**2 * m_e * c / (2 * h), "Rydberg constant", True)
    add("compton", "qed-rydberg", "λ_C = h / (m_e c)", h / (m_e * c), "Compton wavelength", True)
    add("bohr", "qed-rydberg", "a0 = ℏ / (m_e c α)", hbar / (m_e * c * alpha), "Bohr radius", True)
    add("klitzing", "qed-alpha", "R_K = h / e²", h / e**2, "von Klitzing constant", True)
    add("josephson", "qed-alpha", "K_J = 2e / h", 2 * e / h, "Josephson constant", True)
    eps0 = q1(conn, "vacuum electric permittivity")["value_real"]
    add(
        "alpha-from-eps0",
        "qed-alpha",
        "α = e² / (4 π ε0 ℏ c)",
        e**2 / (4 * math.pi * eps0 * hbar * c),
        "fine-structure constant",
        True,
    )
    anomaly = q1(conn, "electron mag. mom. anomaly")["value_real"]
    add("electron-g", "qed-anomaly", "g_e = −2 (1 + a_e)", -2 * (1 + anomaly), "electron g factor", True)
    wz = q1(conn, "W to Z mass ratio")["value_real"]
    add("weak-angle", "electroweak-bosons", "sin²θ_W = 1 − (M_W/M_Z)²", 1 - wz**2, "weak mixing angle", True)
    add(
        "stefan",
        "thermal",
        "σ = 2 π⁵ k⁴ / (15 c² h³)",
        2 * math.pi**5 * k**4 / (15 * c**2 * h**3),
        "Stefan-Boltzmann constant",
        True,
    )
    add("faraday", "si-2019", "F = N_A e", n_a * e, "Faraday constant", True)
    add("gas-constant", "thermal", "R = N_A k", n_a * k, "molar gas constant", True)
    add("electron-volt", "unit-bridge", "1 eV = e × 1 V", e, "electron volt", True)
    m_n = q1(conn, "neutron mass")["value_real"]
    m_p = q1(conn, "proton mass")["value_real"]
    add("np-mass", "nucleon-mass", "m_n − m_p", m_n - m_p, "neutron-proton mass difference", True)
    m_n_mev = q1(conn, "neutron mass energy equivalent in MeV")["value_real"]
    m_p_mev = q1(conn, "proton mass energy equivalent in MeV")["value_real"]
    add(
        "np-split",
        "nucleon-mass",
        "Δm c² = m_n c² − m_p c²",
        m_n_mev - m_p_mev,
        "neutron-proton mass difference energy equivalent in MeV",
        True,
    )
    add(
        "planck-length",
        "planck-units",
        "ℓ_P = √(ℏ G / c³)",
        math.sqrt(hbar * g / c**3),
        "Planck length",
        False,
    )
    schwinger = alpha / (2 * math.pi)
    schwinger_rel = (schwinger - anomaly) / anomaly
    out["schwinger"] = {
        "pathway_id": "qed-anomaly",
        "formula": "a_e ≈ α / (2π)",
        "computed_real": schwinger,
        "reference_real": anomaly,
        "reference_quantity": "electron mag. mom. anomaly",
        "relative_residual": schwinger_rel,
        "verdict": "leading_term_only",
        "required": False,
        "detail": f"Schwinger term {schwinger:.12g} is {schwinger_rel:.4%} above the stored anomaly. Higher orders make up that gap.",
    }
    g_f = q1(conn, "Fermi coupling constant")["value_real"]
    vev = (math.sqrt(2) * g_f) ** -0.5
    out["higgs-vev"] = {
        "pathway_id": "electroweak-higgs",
        "formula": "v = (√2 G_F)^(−1/2)",
        "computed_real": vev,
        "reference_real": None,
        "reference_quantity": "Fermi coupling constant",
        "relative_residual": None,
        "verdict": "computed_only",
        "required": False,
        "detail": f"G_F = {g_f:.8g} GeV^−2 gives v = {vev:.6g} GeV. There is no separate vev row to close against.",
    }
    return out


def insert_checks(conn: sqlite3.Connection, found: dict[str, dict]) -> None:
    for check_id, row in found.items():
        conn.execute(
            """
            INSERT INTO closure_check (
              id, pathway_id, formula, computed_real, reference_real,
              reference_quantity, relative_residual, verdict, detail
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                check_id,
                row["pathway_id"],
                row["formula"],
                row["computed_real"],
                row["reference_real"],
                row["reference_quantity"],
                row["relative_residual"],
                row["verdict"],
                row["detail"],
            ),
        )
        if row["required"] and row["verdict"] not in ("closes", "truncated_listing"):
            raise SystemExit(f"closure {check_id} is {row['verdict']}: {row['detail']}")


def mid(conn: sqlite3.Connection, **keys) -> int:
    sql = "SELECT id FROM measurement WHERE 1=1"
    args: list = []
    for column in ("observable_id", "variant", "quantity", "use_for_dial", "source_id"):
        if column in keys and keys[column] is not None:
            sql += f" AND {column} = ?"
            args.append(keys[column])
    rows = conn.execute(sql, args).fetchall()
    if len(rows) != 1:
        raise SystemExit(f"measurement lookup {keys} matched {len(rows)}")
    return rows[0]["id"]


def add_solution(conn: sqlite3.Connection, row: tuple) -> None:
    conn.execute(
        """
        INSERT INTO solution (
          id, pathway_id, observable_id, measurement_id, role, formula,
          result_text, result_real, agreement, thought
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        row,
    )


def seed_solutions(conn: sqlite3.Connection, found: dict[str, dict]) -> None:
    vev = found["higgs-vev"]["computed_real"]
    schwinger = found["schwinger"]["computed_real"]
    schwinger_rel = found["schwinger"]["relative_residual"]
    rydberg_rel = found["rydberg"]["relative_residual"]

    vud, vus, vub = (0.97367, 0.22431, 0.00382)
    sud, sus, sub = (0.00032, 0.00085, 0.00020)
    ckm_sum = vud**2 + vus**2 + vub**2
    ckm_sigma = math.sqrt((2 * vud * sud) ** 2 + (2 * vus * sus) ** 2 + (2 * vub * sub) ** 2)
    ckm_z = (ckm_sum - 1) / ckm_sigma

    a_exp = 116592071.5e-11
    a_sm = 116592033e-11
    a_diff = a_exp - a_sm
    a_unc = math.sqrt((14.5e-11) ** 2 + (62e-11) ** 2)
    a_z = a_diff / a_unc

    n_eff_sm = 3.046
    n_eff_z = (2.99 - n_eff_sm) / 0.17

    dm21 = 7.49e-5
    dm3 = 2.513e-3
    nu_floor = math.sqrt(dm21) + math.sqrt(dm3)

    w_pdg = conn.execute("SELECT mass_GeV FROM pdg_particle WHERE name = 'W'").fetchone()[0]
    z_pdg = conn.execute("SELECT mass_GeV FROM pdg_particle WHERE name = 'Z'").fetchone()[0]
    pdg_ratio = w_pdg / z_pdg
    pdg_sin2 = 1 - pdg_ratio**2

    def M(observable=None, variant=None, quantity=None):
        if quantity:
            return mid(conn, quantity=quantity, source_id="codata-2022")
        if variant:
            return mid(conn, observable_id=observable, variant=variant)
        return mid(conn, observable_id=observable, use_for_dial=1)

    rows = []

    def S(sid, pathway, observable, measurement, role, formula, result, real, agreement, thought):
        rows.append((sid, pathway, observable, measurement, role, formula, result, real, agreement, thought))

    S(
        "alpha",
        "qed-alpha",
        "alpha",
        M("alpha"),
        "input",
        "α = e² / (4 π ε0 ℏ c)",
        "CODATA 2022 recommends α = 7.2973525643e-3. QED does not predict it. The ε0 identity closes against this same number.",
        q1(conn, "fine-structure constant")["value_real"],
        "input",
        "The chain starts here, and it starts from a measurement. Recoil experiments and the electron anomaly are reduced, through the QED series, to one α. Every later electromagnetic formula in the incumbent theory is evaluated at this α. Predicting α is a job for a deeper theory. Matching the stored ε0 to e²/(4πε0 ℏ c) only shows that the table used the definition.",
    )
    S(
        "alpha-inv",
        "qed-alpha",
        "alpha_inv",
        M("alpha_inv"),
        "relation",
        "α⁻¹ = 1/α",
        "α⁻¹ = 137.035999177. This is the reciprocal of the stored α, not a second observable.",
        q1(conn, "inverse fine-structure constant")["value_real"],
        "closes",
        "The inverse is the form spectroscopists quote. Asking a formula to hit both α and α⁻¹ is the same demand written twice. The dial can use either number.",
    )
    S(
        "h",
        "si-2019",
        "h",
        M(quantity="Planck constant"),
        "definition",
        "h = 6.62607015 × 10⁻³⁴ J s exactly.",
        "Exact by the 2019 SI. The kilogram is realized from this value. It is not a dial bar.",
        6.62607015e-34,
        "definition",
        "h became exact so the kilogram could be defined without a metal artifact. A theory may explain action scales in dimensionless form. It is not scored by reproducing the digits of an exact definition.",
    )
    S(
        "c",
        "si-2019",
        "c",
        M(quantity="speed of light in vacuum"),
        "definition",
        "c = 299792458 m/s exactly.",
        "Exact by the SI. The meter is this speed. It is not a dial bar.",
        299792458.0,
        "definition",
        "The meter is defined as the distance light travels in vacuum in 1/299792458 of a second. Special relativity takes c as the invariant speed. The digits are the unit choice.",
    )
    ev = found["electron-volt"]
    S(
        "electron-volt",
        "unit-bridge",
        None,
        M(quantity="electron volt"),
        "conversion",
        "1 eV = e × 1 V",
        f"The stored electron volt equals the elementary charge. Relative residual {ev['relative_residual']:.3g}.",
        ev["computed_real"],
        "closes",
        "One electron volt is the energy gained by an elementary charge across one volt. After the 2019 SI fixed e, that energy is exactly 1.602176634e-19 J. The row is the charge written as an energy. It is not a measured excitation.",
    )
    S(
        "G",
        "gr-newton",
        "G",
        M("G"),
        "input",
        "∇²Φ = 4 π G ρ",
        "CODATA 2022 gives G = 6.67430e-11 m³ kg⁻¹ s⁻², with an expanded uncertainty of 1.5e-15 because the experiments scatter.",
        q1(conn, "Newtonian constant of gravitation")["value_real"],
        "input",
        "Newton's constant is measured, mostly by laboratory torsion balances, and then inserted into Einstein's equation. General relativity does not produce its value. The enlarged uncertainty is the incumbent account of the disagreement among those balances. A deeper theory can be asked for the dimensionless combination G m_p² / (ℏ c), which is tiny. The ledger stores G itself in SI units.",
    )
    S(
        "mp-me",
        "mass-ratios",
        "mp_me",
        M("mp_me"),
        "relation",
        "m_p / m_e",
        "The stored ratio is 1836.152673426. It is the quotient of two measured masses with different origins.",
        q1(conn, "proton-electron mass ratio")["value_real"],
        "input",
        "Divide the CODATA proton mass by the CODATA electron mass. That arithmetic is not the theory. The theory's actual statement is that the electron mass is a Yukawa times v/√2 and the proton mass is a QCD binding energy. Nothing in the Standard Model sets their ratio to 1836. This is the cleanest dimensionless mass anchor in the dial.",
    )
    for obs, symbol, kind in (
        ("m_e", "m_e", "lepton"),
        ("m_mu", "m_μ", "lepton"),
        ("m_tau", "m_τ", "lepton"),
        ("m_u", "m_u", "quark"),
        ("m_d", "m_d", "quark"),
        ("m_s", "m_s", "quark"),
        ("m_c", "m_c", "quark"),
        ("m_b", "m_b", "quark"),
        ("m_t", "m_t", "quark"),
    ):
        scheme = "The light quarks are MS-bar masses at 2 GeV. Charm, bottom, and top in the dial use the Monte Carlo table and still need a scheme check."
        if kind == "lepton":
            scheme = "Charged-lepton masses are pole masses."
        S(
            obs,
            "electroweak-higgs",
            obs,
            M(obs),
            "input",
            f"{symbol} = y v / √2, v = {vev:.5g} GeV",
            f"The measured mass fixes the Yukawa. With v = {vev:.5g} GeV from G_F, y = {symbol} √2 / v. The mass itself is an input.",
            None,
            "input",
            f"The Higgs mechanism writes every fermion mass as a coupling times one vacuum value. The vacuum value is fixed by the muon lifetime through G_F, and this build computes v = {vev:.5g} GeV. The coupling is then just the mass rewritten. {scheme} A match to the measured mass after inserting the measured Yukawa is not a prediction.",
        )
    S(
        "m-p",
        "nucleon-mass",
        "m_p",
        M("m_p"),
        "input",
        "m_p is a QCD bound-state energy, not y v / √2.",
        "CODATA proton mass is 938.27208943 MeV. The up and down quark masses are a few MeV, so the proton is not a Higgs mass.",
        q1(conn, "proton mass energy equivalent in MeV")["value_real"],
        "input",
        "The incumbent account is lattice QCD, not the Higgs formula. Given Λ_QCD and the light quark masses, the nucleon mass is calculable, and that calculation is not stored in this ledger. The dial therefore faces the measured mass. Treating the proton with the lepton Yukawa formula misses the origin of almost all of its mass.",
    )
    split = found["np-split"]
    S(
        "np-split",
        "nucleon-mass",
        None,
        M(quantity="neutron-proton mass difference energy equivalent in MeV"),
        "relation",
        "Δm c² = m_n c² − m_p c²",
        f"Neutron minus proton is {split['computed_real']:.8g} MeV. Relative residual against the stored difference {split['relative_residual']:.3g}.",
        split["computed_real"],
        "closes",
        "The neutron is heavier than the proton by 1.29333251 MeV. That gap is measured. It is why a free neutron decays, and it is the input that sets how many neutrons remain when Big Bang nucleosynthesis begins. Subtracting the two stored masses reproduces the stored difference, in kilograms and in MeV. QCD plus the electromagnetic self-energy can compute the gap, and that calculation is not in this ledger. The number stays an input.",
    )
    S(
        "m-H",
        "electroweak-higgs",
        "m_H",
        M("m_H"),
        "input",
        "m_H = √(2 λ) v",
        f"PDG Monte Carlo mass 125.20 ± 0.11 GeV. With v = {vev:.5g} GeV this fixes λ and does not explain it.",
        125.20,
        "input",
        "Finding the Higgs boson confirmed the shape of the potential, one minimum and a massive radial mode. The height of that potential, λ, is read off the measured mass. The Standard Model does not say why λ has the value it has.",
    )
    S(
        "m-W",
        "electroweak-bosons",
        "m_W",
        M("m_W"),
        "input",
        "sin²θ_W = 1 − M_W²/M_Z², on shell.",
        f"PDG Monte Carlo M_W = {w_pdg} GeV. With the PDG Z mass the on-shell angle is {pdg_sin2:.6g}. The CODATA 2022 on-shell angle is 0.22305 ± 0.00023.",
        w_pdg,
        "input",
        "The tree-level relation ties M_W to G_F, α, and the weak angle. Loops add Δr, which depends on the top and Higgs masses, and that is the real prediction. This ledger stores the measured PDG mass as the bar and does not store a separate theory evaluation of Δr. The on-shell angle from the PDG masses and the CODATA 2022 angle are different releases of a definition, and they have to be compared inside the CODATA uncertainty rather than treated as two different observables.",
    )
    S(
        "m-Z",
        "electroweak-bosons",
        "m_Z",
        M("m_Z"),
        "input",
        "M_Z sets the scale of the resonance.",
        f"PDG Monte Carlo M_Z = {z_pdg} GeV. The ratio to the W mass defines the on-shell weak angle.",
        z_pdg,
        "input",
        "The Z mass is measured as a lineshape at LEP and is now an input to electroweak fits. The photon stays massless because one combination of the gauge symmetry is unbroken. That qualitative result is part of the same pathway.",
    )
    S(
        "a-mu",
        "muon-gminus2",
        "a_mu",
        M("a_mu", "world_average_2025"),
        "derived",
        "a_μ = a_QED + a_EW + a_HVP + a_HLbL",
        f"Experiment 116592071.5(14.5)×10⁻¹¹ minus the 2025 Standard Model value 116592033(62)×10⁻¹¹ is {a_diff/1e-11:.0f}(63)×10⁻¹¹, z = {a_z:.2f}. The incumbent theory sits inside the experimental bar.",
        a_sm,
        "consistent",
        "Dirac gives 0. Schwinger gives α/(2π), the same first step as for the electron. The muon is heavy, so hadrons enter. The white paper's lattice choice for the leading hadronic vacuum polarization is what moved the theory onto the measurement. The difference 38(63)×10⁻¹¹ is the result. The older claim of a discrepancy is not the current result. The dial bar remains the experiment. The Standard Model number is stored beside it so a later candidate can be compared with both.",
    )
    S(
        "schwinger",
        "qed-anomaly",
        None,
        M(quantity="electron mag. mom. anomaly"),
        "derived",
        "a_e = α/(2π) + higher orders",
        f"The Schwinger term is {schwinger:.10g}, {schwinger_rel:.4%} above the stored anomaly. The full series, not this term, is what CODATA adjusts.",
        schwinger,
        "leading_term",
        "This is the worked example of stopping too early. One loop explains why g is not exactly −2 and gets the size right at the part-per-thousand level. The stored anomaly is precise enough that the higher coefficients are required. Those coefficients are established QED. They are not re-evaluated in this build, because the CODATA anomaly already contains that evaluation.",
    )
    S(
        "rydberg-identity",
        "qed-rydberg",
        None,
        M(quantity="Rydberg constant"),
        "derived",
        "R∞ = α² m_e c / (2 h)",
        f"The identity closes against the stored Rydberg. Relative residual {rydberg_rel:.3g}.",
        found["rydberg"]["computed_real"],
        "closes",
        "Hydrogen spectroscopy is the correspondence check. The leading formula is fixed by α and m_e. Precision lines then add reduced mass, the Lamb shift, and the proton radius. A bare Rydberg match does not by itself certify a precision transition. It certifies that the ledger's α, m_e, and R∞ are one fact.",
    )
    for element in ("Vud", "Vus", "Vub", "Vcd", "Vcs", "Vcb", "Vtd", "Vts", "Vtb"):
        S(
            element,
            "ckm",
            element,
            M(element),
            "input",
            "V is unitary, with three angles and one phase.",
            "The stored magnitude is a direct PDG measurement. The theory does not predict this entry.",
            None,
            "input",
            "Each magnitude is measured in a decay or a production rate and then divided by a hadronic matrix element. The incumbent theory's own test is unitarity of the whole matrix, recorded on the first-row solution, not a derivation of any one entry.",
        )
    S(
        "ckm-row1",
        "ckm",
        "Vud",
        M("Vud"),
        "relation",
        "|Vud|² + |Vus|² + |Vub|² = 1",
        f"The three stored magnitudes, summed without correlations, give {ckm_sum:.5f}. A rough uncorrelated uncertainty is {ckm_sigma:.4f}, so the deficit is z ≈ {ckm_z:.2f}. The PDG review's correlated result is 0.9983(7).",
        ckm_sum,
        "tension",
        "Unitarity is the prediction. The reading of the stored direct magnitudes sits a little under 1, in the same place as the published Cabibbo-angle anomaly. Correlations are not in this ledger, so the z above is a reading of these three rows and not a replacement for the PDG fit. The anomaly is unresolved. It does not license replacing the matrix.",
    )
    for obs, meaning in (
        ("sin2_12", "solar angle"),
        ("sin2_23", "atmospheric angle"),
        ("sin2_13", "reactor angle"),
        ("delta_cp", "CP phase"),
        ("dm2_21", "solar splitting"),
        ("dm2_3l", "atmospheric splitting"),
    ):
        extra = ""
        if obs in ("sin2_13", "delta_cp"):
            extra = " This dial bar is the with-SK normal-ordering row. The without-SK row remains stored and is not the dial."
        S(
            obs,
            "pmns",
            obs,
            M(obs),
            "input",
            "P(ν_α → ν_β) from the PMNS matrix and Δm² L / 4E.",
            f"The stored {meaning} is a NuFIT 6.0 fit result, not a prediction.{extra}",
            None,
            "input",
            f"Oscillation data determine this {meaning}. The incumbent theory then predicts other channels and baselines from the same parameters. It does not explain why the number has the size it has. Mass ordering is part of the fit: with Super-Kamiokande data, normal ordering is preferred by Δχ² = 6.1.",
        )
    S(
        "nu-floor",
        "pmns",
        "sum_mnu",
        M("sum_mnu"),
        "relation",
        "If the lightest neutrino is massless, Σm_ν ≥ √(Δm²21) + √(Δm²3ℓ).",
        f"The normal-ordering floor from the stored splittings is {nu_floor:.4f} eV. Cosmology, in the Planck-plus-BAO fit, requires the sum to sit below 0.12 eV.",
        nu_floor,
        "lower_edge",
        "Oscillations set a floor and cosmology sets a ceiling. Both can be true. The Standard Model does not choose a sum inside that window. The floor assumes the lightest mass is zero and uses the with-SK atmospheric splitting together with the solar splitting. It is not itself the cosmological measurement.",
    )
    S(
        "cross-section",
        "qed-alpha",
        "cross_section",
        M("cross_section"),
        "input",
        "σ0_h = 12π / M_Z² × Γ(e+e−) Γ(hadrons) / Γ_Z².",
        "The PDG evaluation of the Z hadronic pole cross section is 41.4802 ± 0.0325 nb.",
        41.4802,
        "input",
        "This number is an input extracted from the Z lineshape, not a prediction stored beside it. The definition ties it to the partial widths. Far below the Z, the tree-level muon-pair cross section is 4πα²/(3s), which is a different process and is not this row. One pole value does not stand in for the energy-dependent hadronic series or for CERN Open Data. Those are still absent. A candidate that quotes a cross section at another energy is not scored by this bar.",
    )
    S(
        "t-cmb",
        "thermal",
        "T_cmb",
        M("T_cmb"),
        "input",
        "T(z) = T0 (1+z). The spectrum is a blackbody.",
        "Fixsen's monopole is 2.72548 ± 0.00057 K. The scale is measured. The shape and the redshift law are the theory.",
        2.72548,
        "input",
        "A hot early plasma leaves a blackbody. Expansion stretches it, so the temperature falls as 1/a. Nothing in that argument selects 2.725 K rather than some other scale. That scale is the measured energy density of the photon bath, and it is an input to BBN and to the CMB calculation.",
    )
    for obs, phrase in (
        ("omega_b", "baryon loading of the acoustic peaks"),
        ("omega_c", "epoch of matter-radiation equality"),
        ("theta_MC", "angular size of the sound horizon"),
        ("tau_re", "suppression from reionization"),
        ("ln_As", "height of the primordial spectrum"),
        ("n_s", "tilt of the primordial spectrum"),
    ):
        S(
            obs,
            "lcdm",
            obs,
            M(obs),
            "input",
            "θ_* = r_s(Ω_b h², Ω_c h²) / D_M(H0, Ω_m)",
            f"Planck 2018 TT,TE,EE+lowE+lensing fit parameter. It is an input that controls {phrase}.",
            None,
            "input",
            f"This number is fit, not derived. Inside base ΛCDM it controls {phrase}. The six parameters together are compressed from the maps. A theory that outputs this one number and ignores the others has not reproduced the fit.",
        )
    S(
        "H0-planck",
        "lcdm",
        "H0",
        M("H0", "planck_2018_lcdm"),
        "derived",
        "H0 is inferred from θ_* once flat ΛCDM fixes the expansion history.",
        "Under those assumptions Planck 2018 gives 67.36 ± 0.54 km/s/Mpc. This is not a local measurement.",
        67.36,
        "derived",
        "The peak spacing says how large the sound horizon looks on the sky. The sound horizon is fixed by the early densities. The distance that converts a length into an angle depends on H0. Flatness and a cosmological constant close the equation, so H0 comes out. Drop either assumption and this number is no longer the prediction. The maps, not this single output, are the observation.",
    )
    S(
        "H0-local",
        "catalogs",
        "H0",
        M("H0", "h0dn_2026_local"),
        "input",
        "Distance ladder: parallax, then Cepheids or tip of the red giant branch, then supernovae.",
        "The 2026 Local Distance Network baseline is 73.50 ± 0.81 km/s/Mpc. It does not use the CMB fit.",
        73.50,
        "tension",
        "This is a direct late-universe measurement of the present expansion rate. It disagrees with the ΛCDM inference from the CMB. The incumbent theories do not currently reconcile the two. Averaging them would hide the result the dial is supposed to face. Further comparison values, 67.24 ± 0.35 and the DESI DR2 figure 68.51 ± 0.58, are stored and are not dial bars.",
    )
    for obs, phrase in (
        ("Omega_m", "matter density"),
        ("sigma8", "amplitude of matter fluctuations"),
        ("Omega_L", "cosmological-constant density"),
    ):
        S(
            obs,
            "lcdm",
            obs,
            M(obs),
            "derived",
            "Output of the same six-parameter fit under flat ΛCDM.",
            f"The stored {phrase} is derived inside that fit. It is not an independent observation.",
            None,
            "derived",
            f"Once the six parameters and the flat ΛCDM assumptions are fixed, {phrase} is arithmetic. Scoring it as a new test on top of the six double-counts one fit.",
        )
    S(
        "N-eff",
        "bbn",
        "N_eff",
        M("N_eff"),
        "derived",
        "Standard Model N_eff = 3.046, as quoted by Planck 2018.",
        f"The extension fit gives 2.99 ± 0.17. The Standard Model value sits at z = {n_eff_z:.2f}, inside that bar.",
        n_eff_sm,
        "consistent",
        "Three neutrino species plus a small heating of the neutrinos by electron-positron annihilation produce N_eff slightly above 3. Planck 2018 uses 3.046 for that prediction. The measured extension parameter is loose enough to contain it. This does not measure the neutrino mass.",
    )
    S(
        "sum-mnu-limit",
        "lcdm",
        "sum_mnu",
        M("sum_mnu"),
        "open",
        "Σ m_ν < 0.12 eV at 95 percent, Planck plus BAO.",
        "An upper limit under that data combination. The oscillation floor is about 0.06 eV. The incumbent theory does not pick a value in between.",
        0.12,
        "open",
        "Massive neutrinos suppress structure slightly and shift the CMB. The published result is a limit, not a detection. A candidate that predicts a sum above 0.12 eV under the same assumptions is outside the limit. A candidate that predicts a sum below the oscillation floor is outside kinematics.",
    )
    S(
        "r-tensor",
        "lcdm",
        "r_tensor",
        M("r_tensor"),
        "open",
        "Base ΛCDM uses r = 0. Single-field slow roll would give r = 16 ε.",
        "Planck plus BAO, BICEP2, and Keck give r_0.002 < 0.06. No primordial tensor signal is stored as a detection.",
        0.0,
        "open",
        "The base fit simply does not include tensors. The limit is the incumbent constraint on the models that do. r = 0 sits under the limit, and many inflation models also sit under it. The ledger does not select one of those models. A claimed tensor spectrum has to land under this limit and, if it is large enough, appear in the registered CMB maps.",
    )
    S(
        "Y_p",
        "bbn",
        "Y_p",
        M("Y_p"),
        "input",
        "Y_p ≈ 2x/(1+x) after neutron freeze-out, with x the frozen neutron fraction.",
        "The PDG 2024 recommended primordial helium mass fraction is 0.245 ± 0.003. That observed number is the dial bar.",
        0.245,
        "input",
        "Standard BBN takes the baryon density, the neutron lifetime, and the neutron-proton mass difference, then follows the weak freeze-out and the nuclear network. The PDG review says this observed helium abundance agrees with deuterium and with the CMB baryon density. The review draws the predicted band in a figure and does not quote a single yield center. Fields equation (22) is quoted on the failure ledger and is not this result. A Planck damping-tail helium fraction at 95% confidence is stored beside the HII-region bar and is not the dial.",
    )
    S(
        "D_H",
        "bbn",
        "D_H",
        M("D_H"),
        "input",
        "D/H is fixed mostly by the baryon density once the deuterium-burning rates are measured.",
        "The PDG 2024 recommended primordial deuterium abundance is (25.47 ± 0.29) × 10^-6.",
        25.47e-6,
        "input",
        "Deuterium is destroyed in stars, so a high-redshift absorber is the closest proxy to the primordial value. The review's recommended center scales the weighted error because the 11 measurements scatter more than their quoted errors. It is the observed bar. The same review says the nuclear-rate uncertainty on the prediction is still larger than the observational error, and it does not publish one predicted center in the text. Fields equation (23) is quoted on the failure ledger and is not this result.",
    )
    S(
        "Li7_H",
        "bbn",
        "Li7_H",
        M("Li7_H"),
        "input",
        "Most mass-7 comes from 3He(α,γ)7Be, then electron capture.",
        "The PDG 2024 recommended primordial lithium abundance is (1.6 ± 0.3) × 10^-10.",
        1.6e-10,
        "input",
        "The Spite plateau in metal-poor halo stars is the observational route. The review says the lithium abundance points at a baryon density that disagrees with deuterium, which is the lithium problem, and that the quoted number should strictly be read as a lower bound because stars may have destroyed some lithium. This result stays the observed bar. Fields equation (25) is quoted on the failure ledger and is not written here.",
    )
    S(
        "tau-n",
        "bbn",
        "tau_n",
        M("tau_n"),
        "input",
        "The neutron lifetime normalizes Γ(n ↔ p).",
        "The PDG 2024 BBN review uses τ_n = 879.4 ± 0.6 s from the baryon listings.",
        879.4,
        "input",
        "A free neutron decays in about a quarter of an hour. That measured lifetime sets how many neutrons remain when the deuterium bottleneck opens. The Standard Model can compute the lifetime from the weak coupling and radiative corrections. This ledger stores the experimental value the BBN review actually inserts.",
    )
    S(
        "snia",
        "catalogs",
        "snia",
        None,
        "input",
        "μ(z) = 5 log10(D_L(z)/10 pc), with D_L from H(z).",
        "Pantheon+SH0ES supplies 1701 distance moduli. Planck 2018, combining supernovae with the CMB and BAO, quotes w0 = −1.03 ± 0.03. That w0 is not recomputed here.",
        -1.03,
        "quoted",
        "A type Ia supernova is used as a standardizable candle. The magnitude-redshift relation is the late-time expansion history. Each loaded modulus is an input, with only its diagonal uncertainty. The STAT+SYS covariance file is stored and hashed, and it is not applied to these rows, so one row is not the Pantheon+ likelihood, and the same supernova can appear under more than one survey id. The quoted w0 remains that other paper's combined fit. Flat ΛCDM says w0 = −1. This build does not refit either number.",
    )
    S(
        "rotation",
        "catalogs",
        "rotation",
        None,
        "input",
        "v²(r) = G M_baryon(r) / r plus a halo term.",
        "SPARC supplies 175 galaxies and 3391 observed velocities. Vdisk and Vbul are stored at M/L = 1. No halo is fit.",
        None,
        "input",
        "The luminous mass is estimated from the 3.6 μm light. Newtonian gravity with only those baryons predicts a falling outer curve. The observed curves stay flatter. ΛCDM adds cold dark matter, a density parameter already in the CMB fit, and expects a halo. It does not hand back one curve for one galaxy without a mass model. The points are inputs. A pass has to name one radius. Matching Ω_c h² does not score them. Forty galaxies have Vflat and its error stored as 0, which is how the table leaves that column unset.",
    )
    lens_z = (1.011 - 1.0) / 0.028
    S(
        "lensing",
        "catalogs",
        "lensing",
        M("lensing"),
        "derived",
        "A_φ scales the lensing-potential power spectrum. Flat ΛCDM predicts A_φ = 1.",
        f"Planck 2018 measures A_φ = 1.011 ± 0.028 over multipoles 8 to 400. The residual from 1 is z = {lens_z:.2f}.",
        1.0,
        "consistent",
        "The amplitude is the published scalar from the lensing reconstruction. It matches the amplitude predicted by the same ΛCDM parameters that fit the primary CMB. The maps themselves are not in this file, so a theory that changes the shape of the lensing spectrum and leaves the amplitude alone is not tested by this one number. A lensing-only constraint on σ8 Ω_m^0.25 is stored beside it and is not the dial bar.",
    )
    S(
        "ringdown",
        "gr-newton",
        "ringdown",
        M("ringdown", "frequency"),
        "input",
        "A damped sinusoid has frequency f and damping time τ. A Kerr quasi-normal frequency is fixed by mass and spin. This row does not evaluate that formula.",
        "Carullo, Del Pozzo, and Veitch measure f = 234 +11 −12 Hz and τ = 4.0 +1.5 −1.0 ms for GW150914, at 90% credibility.",
        234.0,
        "input",
        "The LIGO/Virgo detection papers say the signal sweeps from 35 to 250 Hz and that the post-peak decay is consistent with a Kerr ringdown. They do not publish this fitted frequency. The number here is the 2019 agnostic single-damped-sinusoid posterior. The same paper says the data do not select one (ℓ, m, n) label. The interval is 90% credible, so it is not a 1σ dial bar. An erratum exists and was not separately ingested. The strain series is not copied. Comparing this frequency with the remnant mass in solar masses would mix two units, and this solution does not do that.",
    )
    S(
        "isl",
        "gr-tests",
        "isl",
        M("isl"),
        "derived",
        "V(r) = −GMm/r (1 + α e^(−r/λ)). GR gives α = 0 at every range.",
        "Lee et al. 2020 limit a gravitational-strength Yukawa interaction, |α| = 1, to a range below 38.6 μm at 95% confidence. The stored dial point is |α| < 1 at that range.",
        0.0,
        "consistent",
        "The torsion balance measured torques from 52 μm to 3 mm and Newtonian gravity fit them. The one number in the ledger is the abstract's gravitational-strength statement. A candidate that predicts |α| > 1 at 38.6 μm is above that point. The rest of the exclusion contour is not loaded, so a prediction at a different range is not scored by this row.",
    )
    llr_z = 0.900 / 3.183
    S(
        "llr",
        "gr-tests",
        "llr_ep",
        M("llr_ep"),
        "derived",
        "Δ(m_g/m_i) = 0 in general relativity.",
        f"The 2026 EPM21 residual analysis gives (0.900 ± 3.183) × 10^-14. The residual from zero is z = {llr_z:.2f}.",
        0.0,
        "consistent",
        "Earth and Moon fall toward the Sun. A composition-dependent or self-energy-dependent force would shift their accelerations. The stored estimand is the Earth-Moon gravitational-to-inertial mass difference from that paper, not a Nordtvedt parameter converted here. INPOP21 and DE430 from the same paper are stored and are not dial bars. The lunar normal points are not copied.",
    )
    red_z = 1.4 / 9.1
    S(
        "redshift",
        "gr-tests",
        "redshift",
        M("redshift"),
        "derived",
        "Δν/ν = ΔΦ / c². A deviation parameter α is zero in general relativity.",
        f"Tokyo Skytree, with a 450 m clock separation, measures α = (1.4 ± 9.1) × 10^-5. The residual from zero is z = {red_z:.2f}.",
        0.0,
        "consistent",
        "Two optical lattice clocks compare the rate at which time passes at two heights. The incumbent prediction has no extra parameter once the potential difference is known. The JILA millimetre-scale gradient is a different quantity and is stored beside this bar. Pound–Rebka and the rest of the clock series are not loaded.",
    )
    S(
        "proton-decay",
        "electroweak-higgs",
        "proton_decay",
        M("proton_decay"),
        "open",
        "The Standard Model conserves baryon number perturbatively, so it predicts no observable proton decay.",
        "Super-Kamiokande sets τ/B(p→e+π0) > 2.4 × 10^34 yr at 90% confidence. No candidate was found in that channel.",
        None,
        "consistent",
        "Baryon number is an accidental symmetry of the renormalizable Standard Model, not a gauge symmetry. The incumbent theory therefore predicts a lifetime far above any present limit. The dial bar is the 2020 e+π0 search. The μ+π0, eta, and three-body limits are stored as other channels and are not that bar. A candidate that predicts a partial lifetime below 2.4 × 10^34 years in the dial channel is outside the limit.",
    )
    for obs in (
        "bao_bgs_dv",
        "bao_lrg1_dm",
        "bao_lrg1_dh",
        "bao_lrg2_dm",
        "bao_lrg2_dh",
        "bao_lrg3elg_dm",
        "bao_lrg3elg_dh",
        "bao_elg2_dm",
        "bao_elg2_dh",
        "bao_qso_dm",
        "bao_qso_dh",
        "bao_lya_dm",
        "bao_lya_dh",
    ):
        S(
            obs,
            "catalogs",
            obs,
            M(obs),
            "input",
            "The acoustic scale is r_d. The survey measures D_M/r_d, D_H/r_d, or D_V/r_d.",
            "DESI DR2 Table IV distance at this tracer and redshift. The uncertainty includes the paper's systematic budget.",
            None,
            "input",
            "A baryon acoustic peak is a standard ruler frozen at the drag epoch. Each stored distance is one measured ratio from the baseline sample. Paired transverse and radial distances in a bin are correlated, and bins are correlated with each other, so one row is not the DESI likelihood. Flat ΛCDM can be compared with the whole set. The split LRG3 and ELG1 samples are omitted because the paper replaces them with the combined bin.",
        )
    S(
        "gw150914",
        "gr-newton",
        "gw150914",
        M("gw150914", "final_mass"),
        "input",
        "The remnant mass and spin fix the Kerr ringdown.",
        "The detection paper reports a source-frame final mass of 62 +4 −4 solar masses at 90% credibility, with final spin 0.67 +0.05 −0.07.",
        62.0,
        "input",
        "These are measured source parameters from the full signal, not a ringdown frequency. The 90% credible intervals are wider than a 1σ bar and are not dial bars. The separate frequency on the ringdown observable is the Carullo et al. 2019 fit, not this mass. The strain is not loaded.",
    )

    for row in rows:
        add_solution(conn, row)

    required = {item[0] for item in conn.execute("SELECT id FROM observable WHERE required = 1")}
    covered = {row[2] for row in rows if row[2]}
    missing = required - covered
    if missing:
        raise SystemExit(f"observables without an incumbent solution: {sorted(missing)}")


def seed_established(conn: sqlite3.Connection) -> None:
    conn.executemany(
        "INSERT INTO theory (id, name, standing, covers, does_not_derive) VALUES (?, ?, ?, ?, ?)",
        THEORIES,
    )
    conn.executemany(
        """
        INSERT INTO pathway (id, theory_id, name, formula, steps, thought, sort_order)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        PATHWAYS,
    )
    found = closures(conn)
    insert_checks(conn, found)
    seed_solutions(conn, found)

    constants = conn.execute(
        """
        SELECT id, quantity, truncated FROM measurement
        WHERE source_id = 'codata-2022'
        """
    ).fetchall()
    for row in constants:
        pathway, role = classify(row["quantity"])
        note = ROLE_NOTE[role]
        if row["truncated"]:
            note += " The ASCII listing truncates this exact value, so the stored float is short of the full expansion."
        conn.execute(
            "INSERT INTO constant_account (measurement_id, pathway_id, role, note) VALUES (?, ?, ?, ?)",
            (row["id"], pathway, role, note),
        )

    particles = conn.execute("SELECT id, pdg_ids, name FROM pdg_particle").fetchall()
    for row in particles:
        pathway, role, note = particle_account(row["pdg_ids"], row["name"])
        conn.execute(
            "INSERT INTO particle_account (pdg_particle_id, pathway_id, role, note) VALUES (?, ?, ?, ?)",
            (row["id"], pathway, role, note),
        )

    conn.execute(
        """
        INSERT INTO checklist (id, section, item, status, detail)
        VALUES (
          'incumbent',
          'Reasoning',
          'Formulas, pathways, results, and chain of thought',
          'loaded',
          'Incumbent theories are in theory, pathway, solution, constant_account, and particle_account. Candidate equations stay in theory_run and prediction.'
        )
        """
    )

    n_sol = conn.execute("SELECT COUNT(*) AS n FROM solution").fetchone()["n"]
    n_acc = conn.execute("SELECT COUNT(*) AS n FROM constant_account").fetchone()["n"]
    n_codata = conn.execute("SELECT COUNT(*) AS n FROM measurement WHERE source_id = 'codata-2022'").fetchone()["n"]
    if n_acc != n_codata:
        raise SystemExit(f"constant accounts {n_acc} != CODATA rows {n_codata}")
    n_part = conn.execute("SELECT COUNT(*) AS n FROM particle_account").fetchone()["n"]
    n_pdg = conn.execute("SELECT COUNT(*) AS n FROM pdg_particle").fetchone()["n"]
    if n_part != n_pdg:
        raise SystemExit(f"particle accounts {n_part} != PDG rows {n_pdg}")
    off = conn.execute("SELECT id, verdict, detail FROM closure_check WHERE verdict = 'off'").fetchall()
    if off:
        raise SystemExit("off closures: " + "; ".join(f"{row['id']} {row['detail']}" for row in off))
    print(f"incumbent solutions {n_sol}; constant accounts {n_acc}; particle accounts {n_part}")
    for row in conn.execute("SELECT id, verdict, relative_residual FROM closure_check ORDER BY id"):
        residual = row["relative_residual"]
        shown = f"{residual:.3e}" if residual is not None else "—"
        print(f"  closure {row['id']:16} {row['verdict']:20} {shown}")
