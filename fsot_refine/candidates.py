"""Candidate pieces. Each returns a dict with the leaves it re-evaluates.

All candidates are PROPOSALS AWAITING DAMIAN'S REVIEW. None edits the engine; each takes the pinned
engine's own seed values and adds one published piece.
"""
from __future__ import annotations

import cmath
import math

from .sources import SOURCES

STATUS = "proposal awaiting Damian's review"


def ckm_exact(seeds, meas, side_z):
    """PDG eq. (12.3)-(12.4): the exact standard parametrisation from FSOT's own (λ, A, ρ̄, η̄)."""
    lam, A, rb, eb = seeds["lambda"], seeds["A"], seeds["rho_bar"], seeds["eta_bar"]
    zb = complex(rb, eb)
    s13e = A * lam**3 * zb * math.sqrt(1 - A**2 * lam**4) / (math.sqrt(1 - lam**2) * (1 - A**2 * lam**4 * zb))
    s12, s23, s13 = lam, A * lam**2, abs(s13e)
    eid = s13e / s13  # e^{+iδ} (V_ub = s13 e^{-iδ}, the conjugate; magnitudes are unaffected)
    c12, c23, c13 = (math.sqrt(1 - s * s) for s in (s12, s23, s13))
    V = {
        "Vud": c12 * c13, "Vus": s12 * c13, "Vub": s13,
        "Vcd": abs(-s12 * c23 - c12 * s23 * s13 * eid), "Vcs": abs(c12 * c23 - s12 * s23 * s13 * eid), "Vcb": s23 * c13,
        "Vtd": abs(s12 * s23 - c12 * c23 * s13 * eid), "Vts": abs(-c12 * s23 - s12 * c23 * s13 * eid), "Vtb": c23 * c13,
    }
    row1 = V["Vud"] ** 2 + V["Vus"] ** 2 + V["Vub"] ** 2
    return {
        "id": "ckm-exact",
        "title": "CKM: exact standard parametrisation instead of truncated Wolfenstein expansions",
        "miss": ["Vud", "Vcs", "Vcb", "Vub"],
        "fsot_now": "The engine builds |V_ij| from truncated Wolfenstein series: |V_ud| = |V_cs| = sqrt(1−λ²) (lean_more overrides "
                    "|V_cs| = sqrt(1−λ²−A²λ⁴)), |V_cb| = Aλ², |V_ub| = Aλ³·sqrt(ρ²+η²) with ρ,η = ρ̄,η̄/(1−λ²/2), |V_tb| = 1−A²λ⁴/2.",
        "missing_piece": "PDG's exact map from (λ, A, ρ̄, η̄) to the unitary matrix, eqs. (12.3)-(12.4). No new parameter: "
                         "the four FSOT seeds are used as PDG defines them (λ = s12, Aλ² = s23).",
        "sources": ["pdg2026-ckm-eq12.3-12.4"],
        "new": {(k, "pdg_2026_magnitude"): v for k, v in V.items()},
        "notes": [f"row-1 sum |Vud|²+|Vus|²+|Vub|² = {row1:.12f} (unitary by construction)"],
    }


def dm2_convention(seeds, meas, side_z):
    """NuFIT's Δm²3ℓ definition, reading the engine's atmospheric splitting as Δm²32."""
    d32 = seeds["dm2_31_abs"]
    d21 = seeds["dm2_21"]
    return {
        "id": "dm2-3l-definition",
        "title": "Δm²3ℓ: read FSOT's atmospheric splitting as Δm²32 and add FSOT's own Δm²21",
        "miss": ["dm2_3l"],
        "fsot_now": "Δm²_atm = (G_Catalan·SUCTION)³·(1+(POOF·SUCTION)²) = %.6e eV², labelled dm2_31_abs in the engine and compared "
                    "directly with NuFIT Δm²3ℓ (NO), which NuFIT defines as Δm²31." % d32,
        "missing_piece": "NuFIT's printed definition Δm²3ℓ ≡ Δm²31 (NO) and the identity Δm²31 = Δm²32 + Δm²21. If the engine's "
                         "atmospheric expression is read as Δm²32 (the engine labels it dm2_31_abs; nothing printed fixes which "
                         "splitting the expression is), then Δm²31 = Δm²32(FSOT) + Δm²21(FSOT). "
                         "This is a re-labelling of an engine quantity, not new physics; it is a choice Damian has to make.",
        "sources": ["nufit60-dm2-3l-definition"],
        "new": {("dm2_3l", "with_SK_NO"): d32 + d21},
        "notes": [f"Δm²31 = {d32:.6e} + {d21:.6e} = {d32 + d21:.6e} eV²",
                  "risk: choosing the label after seeing the data is a look-elsewhere choice; the engine docstring names it Δm²_31"],
    }


def pmns_inverted(seeds, meas, side_z):
    """Test only: score the PMNS leaves against NuFIT 6.1's IO column (dials stay NO)."""
    new = {}
    for o in ("sin2_12", "sin2_23", "sin2_13", "delta_cp", "dm2_21"):
        new[(o, "with_SK_NO")] = ("alt", "with_SK_IO", seeds["pmns"][o])
    new[("dm2_3l", "with_SK_NO")] = ("alt", "with_SK_IO", -seeds["dm2_31_abs"])  # IO: Δm²3ℓ ≡ Δm²32 < 0
    return {
        "id": "pmns-inverted-ordering",
        "title": "θ23 octant: score the PMNS leaves against the inverted-ordering column (test, not a dial change)",
        "miss": ["sin2_23", "dm2_3l"],
        "fsot_now": "sin²θ23 = ψ_con·e/π = %.4f sits in the upper octant; NuFIT 6.1 NO (IC24 with SK) prints 0.470, IO prints 0.550." % seeds["pmns"]["sin2_23"],
        "missing_piece": "None added. The dial ordering is a scoring choice (NO is NuFIT's best fit); this only shows what the IO "
                         "column would do to every PMNS leaf together, with FSOT's atmospheric splitting read as Δm²32 < 0 per "
                         "NuFIT's IO definition.",
        "sources": ["nufit60-dm2-3l-definition"],
        "new": new,
        "notes": ["dials are not changed; NO remains the scored ordering"],
    }


def wz_width_scheme(seeds, meas, side_z):
    """Breit-Wigner running-width vs pole mass, if FSOT's m_W, m_Z were pole masses."""
    gw = SOURCES["pdg2026-w-listing"]["gamma_w"]
    mw_pole = seeds["m_W"]
    # invert M̄ = M/sqrt(1+Γ²/M²) for the running-width M, Γ fixed at the printed BW width
    mw = mw_pole
    for _ in range(50):
        mw = mw_pole * math.sqrt(1 + gw**2 / mw**2)
    mz = seeds["m_Z"] + SOURCES["pdg2026-z-listing"]["z_shift_gev"]
    return {
        "id": "wz-width-scheme",
        "title": "m_W, m_Z: pole-mass to running-width (Breit–Wigner) scheme",
        "miss": ["m_W"],
        "fsot_now": "m_W = (θ_S⁻⁶ C⁻⁴ γ² + e^e) MeV, m_Z = that/√(1−(POOF+K/6)); compared with PDG's Breit–Wigner (running-width) masses.",
        "missing_piece": "If the FSOT masses are pole (fixed-width) masses, PDG's listed masses are higher: by the printed 34 MeV for Z, "
                         "and by M − M̄ from Bardin et al. with the printed Γ_W = 2.14 GeV for W.",
        "sources": ["bardin1988-width-scheme", "pdg2026-w-listing", "pdg2026-z-listing"],
        "new": {("m_W", "pdg_mc_2026"): mw, ("m_Z", "pdg_mc_2026"): mz},
        "notes": [f"m_W shift +{(mw - mw_pole) * 1000:.1f} MeV, m_Z shift +34 MeV"],
    }


def dh_from_fsot_eta(seeds, meas, side_z):
    """Mainstream D/H chain: BBN D/H as a function of η, fed with the η FSOT's own cosmology implies."""
    F = SOURCES["fields2020-sensitivities"]
    P = SOURCES["pdg2026-bbn-eq24.5-24.6"]
    h = seeds["H0"] / 100.0
    omega_b = seeds["Omega_m"] * h * h - seeds["omega_c"]
    eta10 = omega_b * P["eta10"] / P["omega_b"]
    tau = meas[("tau_n", "pdg_2026_bbn_input")]["value_real"]
    dh = F["dh_ref"] * (eta10 / F["eta10_ref"]) ** F["a_eta"] * (tau / F["tau_ref"]) ** F["a_tau"]
    om = meas[("omega_b", "ttteee_lowE_lensing")]
    return {
        "id": "dh-bbn-eta",
        "title": "D/H: standard-BBN dependence on η, fed with the baryon density FSOT's own leaves imply",
        "miss": ["D_H"],
        "fsot_now": "D/H = 1/(π⁴e⁶) = %.5e, a pure number with no baryon density, neutron lifetime or N_eff in it." % seeds["D_H"],
        "missing_piece": "Mainstream D/H is a BBN output that falls as η^−1.6. FSOT has no η leaf, but its Ω_m, H0 and ω_c leaves imply "
                         "ω_b = Ω_m h² − ω_c (neutrino term omitted: it needs the absolute neutrino mass, which no source prints). "
                         "η10 uses PDG's printed pair (24.5)/(24.6); D/H uses Fields et al.'s printed sensitivities around their "
                         "printed reference point, with τn from toe-data #423 (PDG 2026) and Nν = 3.",
        "sources": ["fields2020-sensitivities", "pdg2026-bbn-eq24.5-24.6"],
        "new": {("D_H", "pdg_2026_recommended"): dh},
        "notes": [f"implied ω_b = {omega_b:.5f} vs Planck {om['value_text']} (toe-data #399): z = {side_z(omega_b, om['value_real'], om['unc_plus'], om['unc_minus']):+.1f}",
                  f"implied η10 = {eta10:.3f}; the sensitivities are log-derivatives at η10 = 6.129, so this is an extrapolation",
                  "this is an internal-consistency finding: FSOT's cosmology leaves and its D/H leaf do not agree through standard BBN"],
    }


ALL = [ckm_exact, dm2_convention, pmns_inverted, wz_width_scheme, dh_from_fsot_eta]


STOPPED = [
    {"id": "vud-radiative", "miss": "Vud",
     "fsot_now": "|V_ud| = sqrt(1−λ²) from FSOT's λ (unitary row).",
     "considered": "Superallowed-β radiative and nuclear-structure corrections (Δ_R^V, δ_NS).",
     "why_stopped": "Those corrections are applied when |V_ud| is extracted from ft values; they are already inside PDG's 0.97367 ± 0.00032. "
                    "Adding them to a Lagrangian-level prediction would double count. Any unitary FSOT row is bounded by the toe-lean "
                    "CKM theorem (no unitary matrix fits inside the ±1σ box); see the floor below."},
    {"id": "theta23-running", "miss": "sin2_23",
     "fsot_now": "sin²θ23 = ψ_con·e/π.",
     "considered": "Renormalisation-group running of θ23 from a high scale to low energy (Antusch et al. 2003).",
     "why_stopped": "The size of the running needs the absolute neutrino mass and the scale the FSOT value would be set at. No source "
                    "prints the absolute mass (toe-data #413 is only an upper bound) and FSOT states no scale. Branch stopped."},
    {"id": "theta23-msw", "miss": "sin2_23",
     "fsot_now": "sin²θ23 = ψ_con·e/π.",
     "considered": "MSW matter effects.",
     "why_stopped": "NuFIT's fitted angles are vacuum Lagrangian parameters; matter effects are already modelled inside the fit "
                    "(NuFIT 6.0 paper, JHEP 12 (2024) 216). Adding them to the prediction would double count."},
    {"id": "dh-tau-n", "miss": "D_H",
     "fsot_now": "D/H = 1/(π⁴e⁶).",
     "considered": "Neutron-lifetime correction (Fields Table II n-decay sensitivity 0.409) from τn = 879.4 s to PDG 2026's 878.4 s.",
     "why_stopped": "FSOT's D/H has no τn in it, so there is no reference lifetime to correct from. Assigning it one would be invented. "
                    "The τn piece is used only inside the dh-bbn-eta chain."},
    {"id": "h0-local-vs-cmb", "miss": "H0",
     "fsot_now": "H0 = 100·(1 + S_cosm·A_bleed/A_in) = one number scored against both Planck and H0DN.",
     "considered": "A published correction mapping an early-universe H0 to the local distance-ladder value.",
     "why_stopped": "None exists in mainstream physics: the 6.3σ separation between the two dial rows is the open Hubble tension "
                    "(failure h0-dial-bars). One number cannot sit inside both bars, and a value chosen to minimise the two z² "
                    "would be a fit, not a derivation. Branch stopped; see the non-dial rows below."},
    {"id": "w_a", "miss": "w_a",
     "fsot_now": "Lean freeze: w_a computed −1.020856, measured −1.018, sigma_equivalent 1.0 (data/contested_observables_closure.json).",
     "considered": "Scoring w_a against a toe-data measurement.",
     "why_stopped": "toe-data holds no w_a measurement, and the freeze's sigma_equivalent 1.0 is a stored number, not a z computed "
                    "from a printed uncertainty. Without a sourced DESI w_a record (value, uncertainty, data combination) there is "
                    "nothing to refine against. Needs a ledger row first."},
    {"id": "m_H", "miss": "m_H",
     "fsot_now": "m_H = (θ_S+e³)/C⁷/1000·(1+(POOF·SUCTION)²).",
     "considered": "Scheme or loop corrections between a predicted and a measured Higgs mass.",
     "why_stopped": "m_H is measured directly as a resonance mass and is an input of the SM, not a loop-corrected output; there is no "
                    "established correction to add. The m_H z (+0.84) is left as is."},
]
